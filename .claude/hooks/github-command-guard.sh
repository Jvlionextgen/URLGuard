#!/usr/bin/env bash
payload=$(cat)
payload=${payload//$'\r'/ }
payload=${payload//$'\n'/ }
command=$(printf '%s' "$payload" | grep -oP '"command"\s*:\s*"\K(?:\\.|[^"\\])*' | head -n 1)
if [ -n "$command" ]; then
  command=$(printf '%s' "$command" | sed -e 's/\\\\/\x01/g' -e 's/\\n/ /g' -e 's/\\t/ /g' -e 's/\\r/ /g' -e 's/\\"/"/g' -e 's/\x01/\\/g' -e 's/\\"/"/g')
else
  command=$(printf '%s' "$payload" | sed -e 's/\\\\/\x01/g' -e 's/\\n/ /g' -e 's/\\t/ /g' -e 's/\\r/ /g' -e 's/\\"/"/g' -e 's/\x01/\\/g' -e 's/\\"/"/g')
fi
block() { echo "$1" >&2; exit 2; }
grep -Eqi 'api\.github\.com|(^|[[:space:]])gh([[:space:]]|$)' <<< "$command" || exit 0
attribution='co-authored-by[[:space:]]*:[[:space:]]*"?(claude|anthropic)|claude-session:|generated (with|by) \[?claude code|claude\.ai/code/session|noreply@anthropic\.com'
if grep -Eiq "$attribution" <<< "$command"; then
  block "Blocked: the GitHub command carries Claude/Anthropic attribution. Remove every Claude/Anthropic attribution trailer."
fi
while IFS= read -r argument; do
  [ -z "$argument" ] && continue
  file=${argument#@}
  [ -f "$file" ] || continue
  if grep -Eiq "$attribution" "$file"; then
    block "Blocked: the file ${file} sent to GitHub carries Claude/Anthropic attribution. Remove every Claude/Anthropic attribution trailer before sending it."
  fi
done < <(grep -Eo '(--body-file|--data-binary|--data-raw|--data|--input|-F|-d)(=|[[:space:]]+)[^[:space:]&;|]+' <<< "$command" | sed -E 's/^[^= ]+[= ]+//')
exit 0
