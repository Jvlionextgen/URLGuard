#!/usr/bin/env bash
# Blocks direct pushes to main. All changes reach main through a pull request.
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

grep -Eq '(^|[[:space:]])git([[:space:]]|$)' <<< "$command" || exit 0
grep -Eq '(^|[[:space:]])push([[:space:]]|$)' <<< "$command" || exit 0

if grep -Eq '(^|[[:space:]])main([[:space:]]|$)|:main([[:space:]]|$)|:refs/heads/main' <<< "$command"; then
  block "Push to main blocked: all changes reach main through a pull request. Push to a feature branch and open a PR instead."
fi

exit 0
