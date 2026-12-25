#!/usr/bin/env bash
# Blocks gh pr merge and gh pr close — user merges PRs manually.
payload=$(cat)
payload=${payload//$'\r'/ }
payload=${payload//$'\n'/ }
command=$(printf '%s' "$payload" | grep -oP '"command"\s*:\s*"\K(?:\\.|[^"\\])*' | head -n 1)
if [ -n "$command" ]; then
  command=$(printf '%s' "$command" | sed -e 's/\\\\/\x01/g' -e 's/\\n/ /g' -e 's/\\t/ /g' -e 's/\\r/ /g' -e 's/\\"/"/g' -e 's/\x01/\\/g')
else
  command=$(printf '%s' "$payload" | sed -e 's/\\\\/\x01/g' -e 's/\\n/ /g' -e 's/\\t/ /g' -e 's/\\r/ /g' -e 's/\\"/"/g' -e 's/\x01/\\/g')
fi

if echo "$command" | grep -Eq '(^|[[:space:]])gh[[:space:]]+pr[[:space:]]+(merge|close)([[:space:]]|$)'; then
  echo "Blocked: never merge or close PRs. The user reviews and merges manually." >&2
  exit 2
fi

exit 0
