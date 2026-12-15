#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
contract="$root/templates/VARIABLES.md"
actual="$(mktemp)"
documented="$(mktemp)"
trap 'rm -f "$actual" "$documented"' EXIT

# grep exit 1 means an empty result, not a read failure.
collect_matches() {
  local status
  LC_ALL=C grep "$@" || {
    status=$?
    if [[ "$status" -ne 1 ]]; then
      return "$status"
    fi
  }
}

collect_matches -rhoIE --exclude=VARIABLES.md '\{\{[^{}]+\}\}' \
  "$root/templates" "$root/projects/_template" | LC_ALL=C sort -u >"$actual"
# In the contract, a Markdown table's header identifies declaration
# columns. A source/description or canonical alias target is only a mention.
LC_ALL=C awk -F '|' '
function emit(cell) {
  while (match(cell, /`\{\{[^{}]+\}\}`/)) {
    print substr(cell, RSTART + 1, RLENGTH - 2)
    cell = substr(cell, RSTART + RLENGTH)
  }
}
/^[[:space:]]*\|/ {
  header = 0
  for (i = 2; i < NF; i++) {
    title = $i
    gsub(/^[[:space:]]+|[[:space:]]+$/, "", title)
    if (match(title, /^(Variable|Localized variable|Status variable|Evidence variable|Next-action variable)$/)) {
      if (!header) {
        for (j in declarations) delete declarations[j]
        header = 1
      }
      declarations[i] = 1
    }
  }
  if (!header) {
    for (i = 2; i < NF; i++) if (i in declarations) emit($i)
  }
  next
}
{ for (j in declarations) delete declarations[j] }
' "$contract" | LC_ALL=C sort -u >"$documented"

undocumented="$(comm -23 "$actual" "$documented")"
if [[ -n "$undocumented" ]]; then
  printf 'Undocumented template placeholders:\n%s\n' "$undocumented" >&2
  exit 1
fi

count="$(wc -l <"$actual" | tr -d '[:space:]')"
printf 'Template variable contract documents all %s placeholders.\n' "$count"
