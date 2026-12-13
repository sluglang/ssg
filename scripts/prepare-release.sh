#!/bin/sh
set -eu

repo=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
case ${SLUG_HOME:-} in
    /*) runner="$SLUG_HOME/bin/slug" ;;
    *) echo 'Set SLUG_HOME to the absolute path of the Slug release directory.' >&2; exit 1 ;;
esac
test -x "$runner" || { echo "Slug release executable is unavailable: $runner" >&2; exit 1; }

scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
mkdir "$scratch/first" "$scratch/second" "$scratch/consumer"
cd "$repo"
archive=$("$runner" pack . "$scratch/first")
repacked=$("$runner" pack . "$scratch/second")
cmp "$archive" "$repacked"

# Keep the site and the runner's working directory outside the SSG checkout.
cd "$scratch/consumer"
"$runner" "$archive" --help
"$runner" "$archive" init --project my-site
cat > my-site/site.toml <<'EOF'
[features]
search = true
EOF
printf '# Release smoke test\n\n[Read the guide](guide.md#first-steps)\n' > my-site/content/index.md
printf '# Guide\n\n## First steps\n' > my-site/content/guide.md
"$runner" "$archive" check --project my-site
test ! -e my-site/dist
"$runner" "$archive" build --project my-site
test -s my-site/dist/index.html
test -s my-site/dist/guide/index.html
grep -Fq 'href="/guide/#first-steps"' my-site/dist/index.html
cmp "$repo/assets/search.js" my-site/dist/assets/ssg-search.js

output="$repo/dist/release"
mkdir -p "$output"
archive_name=$(basename -- "$archive")
cd "$scratch/first"
shasum -a 256 "$archive_name" > SHA256SUMS
cp "$archive_name" SHA256SUMS "$output/"
printf 'Prepared %s and %s\n' "$output/$archive_name" "$output/SHA256SUMS"
