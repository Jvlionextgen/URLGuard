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
armed=0
mapfile -t -d '' segments < <(tr ';|&\n' '\0\0\0\0' <<< "$command")
for segment in "${segments[@]}"; do
  [ -z "$segment" ] && continue
  grep -Eq '(^|[[:space:]])git([[:space:]]|$)' <<< "$segment" || continue
  read -r -a words <<< "$segment"
  i=0
  sub=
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
    commit|commit-tree|merge|cherry-pick) armed=1 ;;
    *)
      alias_value=$(git -C "${CLAUDE_PROJECT_DIR:-.}" config --get "alias.$sub" 2>/dev/null) || alias_value=
      grep -Eqi '(^|[[:space:]])(commit|commit-tree|merge|cherry-pick)([[:space:]]|$)' <<< "$alias_value" && armed=1
      ;;
  esac
done
[ "$armed" = 1 ] || exit 0
repo=${CLAUDE_PROJECT_DIR:-.}
current_branch=$(git -C "$repo" rev-parse --abbrev-ref HEAD 2>/dev/null) || current_branch=
if [ "$current_branch" = "main" ] || [ "$current_branch" = "master" ]; then
  block "Commit blocked: never commit directly on '$current_branch'. Create a feature branch first (git checkout -b feat/..., fix/..., etc.)."
fi
claude_identity() {
  if [ -z "$1$2" ]; then return 0; fi
  if [[ ${1,,} =~ (^|[^[:alnum:]_])claude([^[:alnum:]_]|$) ]]; then return 0; fi
  if [[ ${2,,} == *anthropic.com* ]]; then return 0; fi
  return 1
}
claude_value() {
  if [[ ${1,,} =~ (^|[^[:alnum:]_])claude([^[:alnum:]_]|$) ]]; then return 0; fi
  if [[ ${1,,} == *anthropic* ]]; then return 0; fi
  return 1
}
ident_failure_message() {
  echo "Commit blocked: the resolved git ${1} identity is '${2}', which is Claude or empty. Commits must use the identity of the person running this session. Ask the user for their git name and email (never invent or reuse another person's), then run in this repo: git config user.name \"<name>\" and git config user.email \"<email>\", then retry."
}
while IFS= read -r inline_pair; do
  [ -z "$inline_pair" ] && continue
  inline_value=${inline_pair##*=}
  inline_value=${inline_value//\"/}
  if claude_value "$inline_value"; then
    block "$(ident_failure_message 'command-line' "$inline_pair")"
  fi
done < <(grep -Eoi -- '-c[[:space:]]+user\.(name|email)="?[^[:space:]]+' <<< "$command")
while IFS= read -r config_pair; do
  [ -z "$config_pair" ] && continue
  config_value=${config_pair##*[[:space:]]}
  config_value=${config_value//\"/}
  if claude_value "$config_value"; then
    block "$(ident_failure_message 'command-line' "$config_pair")"
  fi
done < <(grep -Eoi 'config([[:space:]]+--[a-z-]+)*[[:space:]]+user\.(name|email)[[:space:]]+"?[^[:space:]&;|]+' <<< "$command")
while IFS= read -r file_arg; do
  [ -z "$file_arg" ] && continue
  file_path=${file_arg#--file=}
  file_path=${file_path#-F=}
  file_path=${file_path#-F }
  file_path=${file_path#--file }
  [ "$file_path" = - ] && continue
  if [ -f "$file_path" ] && grep -Eiq 'co-authored-by[[:space:]]*:[[:space:]]*"?(claude|anthropic)|claude-session:|generated (with|by) \[?claude code|claude\.ai/code/session|noreply@anthropic\.com' "$file_path"; then
    block "Commit blocked: the message file ${file_path} carries Claude/Anthropic attribution. Remove every Claude/Anthropic attribution trailer."
  fi
done < <(grep -Eo '(-F|--file)(=|[[:space:]]+)?[^[:space:]&;|]+' <<< "$command")
if grep -Eq -- '--amend' <<< "$command"; then
  head_fields=$(git -C "$repo" log -1 --format='%an|%ae|%cn|%ce' 2>/dev/null) || head_fields=
  if [ -n "$head_fields" ]; then
    IFS='|' read -r head_author_name head_author_email head_committer_name head_committer_email <<< "$head_fields"
    if claude_identity "$head_author_name" "$head_author_email" || claude_identity "$head_committer_name" "$head_committer_email"; then
      block "$(ident_failure_message 'head' "${head_author_name:-${head_committer_name:-Claude}} (${head_author_email:-${head_committer_email:-}})")"
    fi
  fi
fi
for role in AUTHOR COMMITTER; do
  ident=$(git -C "$repo" var "GIT_${role}_IDENT" 2>/dev/null) || ident=
  if [ -z "$ident" ]; then
    block "$(ident_failure_message "${role,,}" '<none>')"
  fi
  name=${ident%% <*}
  email=${ident#*<}
  email=${email%%>*}
  if claude_identity "$name" "$email"; then
    block "$(ident_failure_message "${role,,}" "$ident")"
  fi
done
messages=$(grep -Eo "(^|[[:space:]])(-[a-z]*m|--message)(=|[[:space:]]+)(\"[^\"]*\"|'[^']*'|[^[:space:]]+)" <<< "$command")
if [ -n "$messages" ]; then
  count=$(printf '%s\n' "$messages" | grep -c .)
  if [ "$count" -gt 1 ]; then
    block "Commit blocked: use a single -m with the full message."
  fi
  subject=$(printf '%s\n' "$messages" | sed -nE '1s/^[[:space:]]*(-[a-z]*m|--message)(=|[[:space:]]+)//p')
  subject=${subject#\"}
  subject=${subject%\"}
  subject=${subject#\'}
  subject=${subject%\'}
  [ -n "$subject" ] ||
    block "Commit blocked: the -m message is empty."
  printf '%s' "$subject" | grep -Eq '^(feat|fix|refactor|test|docs|chore|build)(\([a-z0-9-]+\))?: ' ||
    block "Commit blocked: the subject must start with feat|fix|refactor|test|docs|chore|build, an optional (scope) and ': '. Got: $subject"
  [ "${#subject}" -lt 72 ] ||
    block "Commit blocked: the subject is ${#subject} characters, must be under 72. Got: $subject"
fi
