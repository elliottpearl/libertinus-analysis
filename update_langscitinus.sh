#!/usr/bin/env bash
# Update the copies of Langscitinus in fonts/ (four OTFs, four SFDs, the
# license) from the local clone, all from one commit, and record that commit
# in fonts/LangscitinusSerif-VERSION.txt. Commits nothing.
#
#   ./update_langscitinus.sh             pull the clone (fast-forward only), then copy
#   ./update_langscitinus.sh --no-pull   copy from the clone as it is
#
# The clone is ../langscitinus; set LANGSCITINUS_DIR to use another.
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
clone=${LANGSCITINUS_DIR:-$root/../langscitinus}
dest=$root/fonts
version=$dest/LangscitinusSerif-VERSION.txt

die() { echo "update_langscitinus.sh: $*" >&2; exit 1; }

pull=1
case "${1:-}" in
    "") ;;
    --no-pull) pull=0 ;;
    *) die "unknown argument: $1 (only --no-pull)" ;;
esac

[ -e "$clone/.git" ] || die "no git clone at $clone"
[ -z "$(git -C "$clone" status --porcelain --untracked-files=no)" ] ||
    die "the clone has local changes; it should be an unmodified mirror: $clone"

if [ "$pull" = 1 ]; then
    git -C "$clone" pull --ff-only
fi
commit=$(git -C "$clone" rev-parse HEAD)

# Read the files from the commit itself into a temporary directory first, so
# that a missing file stops the update before anything in fonts/ changes.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
get() {  # path in the clone, file name in fonts/
    git -C "$clone" show "$commit:$1" > "$tmp/$2" || die "$1 is not in commit $commit"
}
for style in Regular Italic Semibold SemiboldItalic; do
    get "LangscitinusSerif-$style.otf" "LangscitinusSerif-$style.otf"
    get "sources/LangscitinusSerif-$style.sfd" "LangscitinusSerif-$style.sfd"
done
get OFL.txt LangscitinusSerif-OFL.txt

{
    echo "The LangscitinusSerif-* files in this directory are unmodified copies from"
    echo "https://github.com/langsci/langscitinus, written by update_langscitinus.sh."
    echo
    git -C "$clone" show -s --date=short --format='commit:  %H%ndate:    %cd%nsubject: %s' "$commit"
} > "$tmp/LangscitinusSerif-VERSION.txt"

old=$(sed -n 's/^commit: *//p' "$version" 2>/dev/null || true)

changed=0
for file in "$tmp"/*; do
    name=$(basename "$file")
    if ! cmp -s "$file" "$dest/$name"; then
        cp "$file" "$dest/$name"
        echo "updated  fonts/$name"
        changed=1
    fi
done
[ "$changed" = 1 ] || echo "fonts/ is already up to date."
echo "Langscitinus commit ${commit:0:7}"

if [ -n "$old" ] && [ "$old" != "$commit" ]; then
    echo
    echo "Langscitinus commits since ${old:0:7}:"
    git -C "$clone" log --no-merges --date=short --format='  %h %cd %s' "$old..$commit" ||
        echo "  (commit $old is not in the clone)"
fi
