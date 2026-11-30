#!/usr/bin/env bash
set -euo pipefail

sites=(
  beyondxin.com:site-beyondxin/dist
  books.beyondxin.com:site-books.beyondxin/dist
  notes.beyondxin.com:site-notes.beyondxin/site
  xgp.beyondxin.com:site-xgp.beyondxin/public
  navigation.beyondxin.com:site-navigation.beyondxin/.output/public
)
for site in "${sites[@]}"; do
  output=${site#*:}
  if [[ ! -s "$output/index.html" ]]; then
    echo "Missing site entry point: $output/index.html" >&2
    exit 1
  fi
done

key="$RUNNER_TEMP/site-deploy-key"
trap 'rm -f -- "$key"' EXIT
(umask 077; printf '%s\n' "$SSH_KEY" > "$key")
unset SSH_KEY
remote=(ssh -i "$key" -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=accept-new
        -p "${SSH_PORT:-22}" -l "$SSH_USER" -- "$SSH_HOST")

for site in "${sites[@]}"; do
  domain=${site%%:*}
  output=${site#*:}
  target="/home/www/html/$domain"
  echo "Publishing $domain"
  # Keep the inventory outside the build while enumerating its public files.
  (cd "$output" && find . -type f ! -path '*/.*' -print0 | LC_ALL=C sort -z) > "$RUNNER_TEMP/site-files"
  tar -czf - -C "$output" --null -T "$RUNNER_TEMP/site-files" | "${remote[@]}" "mkdir -p '$target' && tar -xzf - --no-same-owner -C '$target'"
  "${remote[@]}" "cat > '$target/.beyondxin-files.next'" < "$RUNNER_TEMP/site-files"
  "${remote[@]}" "bash -s -- '$target'" <<'FINISH_SITE'
set -euo pipefail
cd -P -- "$1"
if [[ -f .beyondxin-files ]]; then
  LC_ALL=C comm -z -23 .beyondxin-files .beyondxin-files.next |
    while IFS= read -r -d '' file; do
      relative=${file#./}
      [[ "$file" == ./* && -n "$relative" && "$relative" != /* && "/$relative/" != */.*/* ]]
      [[ "$(realpath -m -- "$file")" == "$PWD/"* ]]
      if [[ ! -d "$file" ]]; then rm -f -- "$file"; fi
    done
fi
mv -f -- .beyondxin-files.next .beyondxin-files
FINISH_SITE
done
