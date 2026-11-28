#!/usr/bin/env bash

usage() {
    printf 'Usage: bash %s "<review_prompt>" [file ...]\n' "${0##*/}"
}

if [[ ${1:-} == --help || ${1:-} == -h ]]; then
    usage
    exit 0
fi
if [[ ! ${1:-} =~ [^[:space:]] ]]; then
    usage >&2
    printf 'The review prompt cannot be empty.\n' >&2
    exit 2
fi

if ! gemini_cli=$(type -P gemini-api); then
    printf '%s\n' \
        'Install gemini-api and make it available on the PATH used by Codex.' \
        'https://aistudio.google.com/docs/cli#install' >&2
    exit 1
fi

scratch=$(mktemp -d "${TMPDIR:-/tmp}/consult-gemini.XXXXXXXX") || exit 1
trap 'rm -rf -- "$scratch"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
prompt_file=$scratch/prompt
review_file=$scratch/review
error_file=$scratch/error
printf '%s\n' "$1" > "$prompt_file" || exit 1
shift

shopt -s nocasematch
sensitive_name() {
    case ${1##*/} in
        *.env*|*secret*|*credential*) return 0 ;;
        *) return 1 ;;
    esac
}

inputs=()
for path in "$@"; do
    if sensitive_name "$path"; then
        printf 'Skipping potentially sensitive file %s.\n' "$path" >&2
        continue
    fi
    case $path in
        /*) local_path=$path ;;
        *) local_path=./$path ;;
    esac
    if [[ ! -f $local_path ]] || ! resolved=$(realpath "$local_path"); then
        printf 'Could not find a regular file at %s.\n' "$path" >&2
        exit 1
    fi
    if sensitive_name "$resolved"; then
        printf 'Skipping potentially sensitive file %s.\n' "$path" >&2
        continue
    fi
    if [[ ! -r $resolved ]]; then
        printf 'Could not read %s.\n' "$path" >&2
        exit 1
    fi

    case $path in
        *.png|*.jpg|*.jpeg|*.webp)
            inputs+=(--input "$resolved")
            ;;
        *)
            if ! {
                printf '\nFile %s\n\n' "${path##*/}" &&
                iconv -f UTF-8 -t UTF-8 "$resolved" &&
                printf '\n'
            } >> "$prompt_file"; then
                printf 'Could not read %s as UTF-8 text.\n' "$path" >&2
                exit 1
            fi
            ;;
    esac
done

model=${GEMINI_MODEL:-}
model=${model#"${model%%[![:space:]]*}"}
model=${model%"${model##*[![:space:]]}"}
model=${model:-gemini-4-hydrogen}
fallback_model=gemini-3.5-flash-lite
review_query='[.steps[]? | select(.type == "model_output") | .content[]? | select(.type == "text") | .text] | join("")'

request_review() {
    local status_pattern='(^|[,{[:space:]])"status_code"[[:space:]]*:[[:space:]]*([1-5][0-9]{2})([},[:space:]]|$)'
    request_exit=0
    http_status=
    "$gemini_cli" generate --model "$model" --stdin --stream=false --no-interactive \
        --body '{"store":false}' --agent-mode --jq "$review_query" "${inputs[@]}" \
        < "$prompt_file" > "$review_file" 2> "$error_file" || request_exit=$?
    if [[ $request_exit != 0 && $(< "$error_file") =~ $status_pattern ]]; then
        http_status=${BASH_REMATCH[2]}
    fi
}

request_review
if [[ $http_status == 503 || $http_status == 504 ]]; then
    printf 'Model %s returned HTTP %s. Retrying in 1 second.\n' "$model" "$http_status" >&2
    sleep 1
    request_review
    if [[ -n $http_status && $model != "$fallback_model" ]]; then
        printf 'Retry for %s failed with HTTP %s. Switching to %s.\n' "$model" "$http_status" "$fallback_model" >&2
        model=$fallback_model
        request_review
    fi
fi

if [[ $request_exit != 0 ]]; then
    if [[ -n $http_status ]]; then
        printf 'Gemini API request for %s failed with HTTP %s.\n' "$model" "$http_status" >&2
    else
        printf 'gemini-api exited with status %s.\n' "$request_exit" >&2
    fi
    if [[ $request_exit == 3 || $http_status == 401 || $http_status == 403 ]]; then
        printf '%s\n' \
            'Check your API key and model access. Set GEMINI_API_KEY or run gemini-api configure --interactive.' \
            'https://aistudio.google.com/apikey' >&2
    elif [[ $http_status == 404 ]]; then
        printf 'Check the model name or set GEMINI_MODEL to an available model.\n' >&2
    elif [[ $http_status == 429 ]]; then
        printf 'Check your Gemini API quota or try again later.\n' >&2
    fi
    exit 1
fi

if ! grep -q '[^[:space:]]' "$review_file"; then
    printf 'Gemini returned no review text.\n' >&2
    exit 1
fi
cat "$review_file"
