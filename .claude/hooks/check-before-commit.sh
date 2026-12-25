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
      -C|-c|--git-dir|--work-tree|--namespace) i=$((i + 2)) ;;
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

resolve_tool() {
  local name=$1
  for candidate in "$repo/.venv/Scripts/$name" "$repo/.venv/bin/$name" "$repo/venv/Scripts/$name" "$repo/venv/bin/$name"; do
    [ -f "$candidate" ] && echo "$candidate" && return 0
  done
  command -v "$name" 2>/dev/null && return 0
  return 1
}

# Layer boundary check
if grep -rnE "(from|import) urlguard\.(application|infrastructure|interface)" "$repo/src/urlguard/domain/" 2>/dev/null; then
  echo "Commit blocked: domain layer must not import from application, infrastructure, or interface." >&2
  exit 2
fi

# Internal module import check (cross-layer must use __init__.py)
for layer in domain application infrastructure interface; do
  for other in domain application infrastructure interface; do
    [ "$layer" = "$other" ] && continue
    if grep -rnE "(from|import) urlguard\.$other\.[a-z0-9_]+" "$repo/src/urlguard/$layer/" 2>/dev/null; then
      echo "Commit blocked: $layer imports from $other's internal modules. Use 'from urlguard.$other import X' instead." >&2
      exit 2
    fi
  done
done

# Same check for tests (must use __init__.py imports)
for other in domain application infrastructure interface; do
  if grep -rnE "(from|import) urlguard\.$other\.[a-z0-9_]+" "$repo/tests/" 2>/dev/null; then
    echo "Commit blocked: tests import from $other's internal modules. Use 'from urlguard.$other import X' instead." >&2
    exit 2
  fi
done

# Test placement check (infra imports must not be in tests/unit/)
if grep -rlE "(from|import) urlguard\.infrastructure" "$repo/tests/unit/" 2>/dev/null; then
  echo "Commit blocked: tests/unit/ must only contain domain tests. Move infrastructure tests to tests/integration/." >&2
  exit 2
fi

ruff=$(resolve_tool ruff)
mypy=$(resolve_tool mypy)
pytest=$(resolve_tool pytest)

# Ruff lint
if [ -n "$ruff" ]; then
  output=$("$ruff" check "$repo/src/" "$repo/tests/" 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ]; then
    errors=$(echo "$output" | head -10)
    echo "Commit blocked: ruff check failed. Fix lint errors before committing." >&2
    [ -n "$errors" ] && echo "$errors" >&2
    exit 2
  fi
fi

# Ruff format
if [ -n "$ruff" ]; then
  output=$("$ruff" format --check "$repo/src/" "$repo/tests/" 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ]; then
    errors=$(echo "$output" | head -10)
    echo "Commit blocked: ruff format check failed. Run 'ruff format src/ tests/' first." >&2
    [ -n "$errors" ] && echo "$errors" >&2
    exit 2
  fi
fi

# Mypy type check
if [ -n "$mypy" ]; then
  output=$("$mypy" "$repo/src/" 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ]; then
    errors=$(echo "$output" | grep "error:" | head -10)
    echo "Commit blocked: mypy found type errors. Fix before committing." >&2
    [ -n "$errors" ] && echo "$errors" >&2
    exit 2
  fi
fi

# Pytest
if [ -n "$pytest" ]; then
  output=$("$pytest" "$repo/tests/unit/" -x -q 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ]; then
    summary=$(echo "$output" | tail -3)
    echo "Commit blocked: unit tests failed. Fix before committing." >&2
    [ -n "$summary" ] && echo "$summary" >&2
    exit 2
  fi
fi

exit 0
