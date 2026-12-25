#!/usr/bin/env bash
# Runs pytest + ruff + mypy before allowing a commit on staged Python files.
payload=$(cat)
payload=${payload//$'\r'/ }
payload=${payload//$'\n'/ }
command=$(printf '%s' "$payload" | grep -oP '"command"\s*:\s*"\K(?:\\.|[^"\\])*' | head -n 1)
if [ -n "$command" ]; then
  command=$(printf '%s' "$command" | sed -e 's/\\\\/\x01/g' -e 's/\\n/ /g' -e 's/\\t/ /g' -e 's/\\r/ /g' -e 's/\\"/"/g' -e 's/\x01/\\/g')
else
  command=$(printf '%s' "$payload" | sed -e 's/\\\\/\x01/g' -e 's/\\n/ /g' -e 's/\\t/ /g' -e 's/\\r/ /g' -e 's/\\"/"/g' -e 's/\x01/\\/g')
fi

armed=0
mapfile -t -d '' segments < <(tr ';|&\n' '\0\0\0\0' <<< "$command")
for segment in "${segments[@]}"; do
  [ -z "$segment" ] && continue
  grep -Eq '(^|[[:space:]])git([[:space:]]|$)' <<< "$segment" || continue
  read -r -a words <<< "$segment"
  i=0; sub=
  while [ "$i" -lt "${#words[@]}" ]; do
    word=${words[$i]}
    case $word in
      git) i=$((i + 1)) ;;
      -C|-c) i=$((i + 2)) ;;
      -*=*) i=$((i + 1)) ;;
      -*) i=$((i + 1)) ;;
      *=*) i=$((i + 1)) ;;
      *) sub=$word; break ;;
    esac
  done
  [ -z "$sub" ] && continue
  case $sub in
    commit|commit-tree) armed=1 ;;
  esac
done
[ "$armed" = 1 ] || exit 0

repo=${CLAUDE_PROJECT_DIR:-.}

changed=$(git -C "$repo" diff --cached --name-only -- '*.py')
[ -z "$changed" ] && exit 0

# Ruff lint
if command -v ruff &>/dev/null; then
  output=$(ruff check "$repo/src/" "$repo/tests/" 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ]; then
    errors=$(echo "$output" | head -10)
    echo "Commit blocked: ruff check failed. Fix lint errors before committing." >&2
    [ -n "$errors" ] && echo "$errors" >&2
    exit 2
  fi
fi

# Mypy type check
if command -v mypy &>/dev/null; then
  output=$(mypy "$repo/src/" 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ]; then
    errors=$(echo "$output" | grep "error:" | head -10)
    echo "Commit blocked: mypy found type errors. Fix before committing." >&2
    [ -n "$errors" ] && echo "$errors" >&2
    exit 2
  fi
fi

# Pytest
if command -v pytest &>/dev/null; then
  output=$(pytest "$repo/tests/unit/" -x -q 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ]; then
    summary=$(echo "$output" | tail -3)
    echo "Commit blocked: unit tests failed. Fix before committing." >&2
    [ -n "$summary" ] && echo "$summary" >&2
    exit 2
  fi
fi

exit 0
