#!/usr/bin/env bash
payload=$(cat)
payload=${payload//$'\r'/ }
payload=${payload//$'\n'/ }
block() { echo "$1" >&2; exit 2; }
attribution='co-authored-by[[:space:]]*:[[:space:]]*"?(claude|anthropic)|claude-session:|generated (with|by) \[?claude code|claude\.ai/code/session|noreply@anthropic\.com'
for key in title body message commit_message; do
  field=$(printf '%s' "$payload" | grep -oP "\"$key\"\s*:\s*\"\K(?:\\\\.|[^\"\\\\])*" | head -n 1)
  [ -z "$field" ] && continue
  field=$(printf '%s' "$field" | sed -e 's/\\\\/\x01/g' -e 's/\\n/ /g' -e 's/\\t/ /g' -e 's/\\r/ /g' -e 's/\\"/"/g' -e 's/\x01/\\/g' -e 's/\\"/"/g')
  if grep -Eiq "$attribution" <<< "$field"; then
    block "Blocked: the \"${key}\" sent to GitHub carries Claude/Anthropic attribution. Remove every Claude/Anthropic attribution trailer."
  fi
done
