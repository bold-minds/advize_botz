#!/usr/bin/env bash
# Wiring lint: dead reference files, frontmatter/filename mismatches, missing template reads.
# Run from anywhere; exits non-zero on any failure.
set -u
cd "$(dirname "$0")/.."
fail=0

# 1. Every references/ file is named in its skill's SKILL.md.
while IFS= read -r ref; do
  skill_dir="${ref%/references/*}"
  skill_md="$skill_dir/SKILL.md"
  rel="${ref#*/references/}"
  if ! grep -qF "$rel" "$skill_md"; then
    echo "FAIL: $ref is never mentioned in $skill_md"
    fail=1
  fi
done < <(find skills/*/references -type f -name '*.md' 2>/dev/null | sort)

# 2. Frontmatter name matches the skill directory / command filename.
for skill_md in skills/*/SKILL.md; do
  dir_name="$(basename "$(dirname "$skill_md")")"
  fm_name="$(grep -m1 '^name:' "$skill_md" | cut -d' ' -f2)"
  if [ "$dir_name" != "$fm_name" ]; then
    echo "FAIL: $skill_md frontmatter name '$fm_name' != directory '$dir_name'"
    fail=1
  fi
done
for cmd in commands/*.md; do
  file_name="$(basename "$cmd" .md)"
  fm_name="$(grep -m1 '^name:' "$cmd" | cut -d' ' -f2)"
  if [ "$file_name" != "$fm_name" ]; then
    echo "FAIL: $cmd frontmatter name '$fm_name' != filename '$file_name'"
    fail=1
  fi
done

# 3. Every command reads the shared engine.
for cmd in commands/*.md; do
  if ! grep -q 'shared/focus-template.md' "$cmd"; then
    echo "FAIL: $cmd never reads shared/focus-template.md"
    fail=1
  fi
done

# 4. Every gate file in calibrate-profile's table appears in its focus's command file.
declare -A gates=(
  [life]='profile.md'
  [business]='portfolio.md'
  [money]='money/ledger.md'
  [story]='stories/charter.md'
)
for focus in "${!gates[@]}"; do
  gate="${gates[$focus]}"
  if ! grep -qF "$gate" "commands/$focus.md"; then
    echo "FAIL: commands/$focus.md never names its gate file $gate"
    fail=1
  fi
  if ! grep -qF "$gate" skills/calibrate-profile/SKILL.md; then
    echo "FAIL: calibrate-profile/SKILL.md never names $focus's gate file $gate"
    fail=1
  fi
done

# 5. Skill writes stay inside the skill's operating focus (reads are legal everywhere).
#    Shared files (profile.md, patterns.md) are exempt per the template's shared-files rule.
#    calibrate-profile is exempt: it operates as whichever focus it onboards.
declare -A forbidden_writes=(
  [set-goals]='money/|plans/|stories/|builds/|initiatives/|portfolio\.md|decisions/'
  [hold-commitments]='money/|plans/|stories/|builds/|initiatives/|portfolio\.md|decisions/'
  [review-week]='money/|plans/|stories/|builds/'
  [demand-numbers]='money/|plans/|stories/|builds/|goals/|log/'
)
for skill in "${!forbidden_writes[@]}"; do
  hits=$(grep -nE "([Ss]ave|[Ww]rit|[Uu]pdat|[Aa]ppend|[Cc]reate|[Ff]old|[Ll]og)[^.]*\{kb_path\}/(${forbidden_writes[$skill]})" \
    "skills/$skill/SKILL.md" | grep -viE 'profile\.md|patterns\.md')
  if [ -n "$hits" ]; then
    echo "FAIL: skills/$skill writes outside its operating focus:"
    echo "$hits"
    fail=1
  fi
done

# 6. Bookshelf paths stay keyed by focus name — no other vocabulary.
if grep -rn 'shelf/' commands skills shared README.md --include='*.md' \
  | grep -v 'bookshelf/<focus>\|bookshelf/<author>\|bookshelf/life\|bookshelf/money\|bookshelf/story\|bookshelf/business\|bookshelf/career' \
  | grep 'shelf/'; then
  echo "FAIL: bookshelf path with unknown key (see lines above)"
  fail=1
fi

# 7. ${CLAUDE_PLUGIN_ROOT} references resolve inside the plugin.
while IFS= read -r hit; do
  file="${hit%%:*}"; rel=$(echo "$hit" | grep -oE '\$\{CLAUDE_PLUGIN_ROOT\}/[A-Za-z0-9_./-]+' | head -1)
  rel="${rel#\$\{CLAUDE_PLUGIN_ROOT\}/}"
  [ -e "$rel" ] || { echo "FAIL: $file points at $rel, missing"; fail=1; }
done < <(grep -rn 'CLAUDE_PLUGIN_ROOT' commands skills shared 2>/dev/null)

# 8. Nothing personal ships. A hardcoded grep for a real person's name is itself
#    a disclosure, so the author's own identifiers are read at runtime from
#    scripts/.private-identifiers (gitignored), one grep -E pattern per line.
path_hits=$(grep -rnE '/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+' commands skills shared 2>/dev/null)
email_hits=$(grep -rnE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' commands skills shared 2>/dev/null \
  | grep -v 'git@' | grep -viE '@x\.com|@example\.(com|org|net|test)')
ynab_hits=$(grep -rniE '\bynab\b' commands skills shared 2>/dev/null | grep -viE 'MCP or equivalent')
if [ -n "$path_hits" ] || [ -n "$email_hits" ] || [ -n "$ynab_hits" ]; then
  echo "FAIL: personal identifier in the plugin"
  [ -n "$path_hits" ] && echo "$path_hits"
  [ -n "$email_hits" ] && echo "$email_hits"
  [ -n "$ynab_hits" ] && echo "$ynab_hits"
  fail=1
fi

private_list="scripts/.private-identifiers"
if [ -f "$private_list" ]; then
  private_pattern=$(grep -vE '^[[:space:]]*(#|$)' "$private_list" | paste -sd '|' -)
  if [ -n "$private_pattern" ]; then
    private_hits=$(grep -rniE "$private_pattern" commands skills shared 2>/dev/null)
    if [ -n "$private_hits" ]; then
      echo "FAIL: private identifier in the plugin"
      echo "$private_hits"
      fail=1
    fi
  fi
else
  echo "WARN: $private_list not found — private-identifier patterns were not checked"
fi

if [ "$fail" -eq 0 ]; then
  echo "OK: wiring checks passed"
fi
exit "$fail"
