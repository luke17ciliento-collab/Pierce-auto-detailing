#!/bin/bash
# Usage: up.sh <site_dir> <relative_path>...   Uploads each file to public_html/<relative_path> via TUS, overwriting.
source "$(dirname "$0")/up.env"  # up.env holds URL, AK, RK from hosting_files_generate-upload-url; never commit it; D="$1"; shift
for F in "$@"; do
  SIZE=$(stat -c%s "$D/$F")
  c1=$(curl -sS -o /dev/null -w '%{http_code}' -X POST "$URL/$F?override=true" -H "X-Auth: $AK" -H "X-Auth-Rest: $RK" -H "Tus-Resumable: 1.0.0" -H "Upload-Length: $SIZE" -H "Upload-Offset: 0")
  c2=$(curl -sS -o /dev/null -D - -X PATCH "$URL/$F?override=true" -H "X-Auth: $AK" -H "X-Auth-Rest: $RK" -H "Tus-Resumable: 1.0.0" -H "Content-Type: application/offset+octet-stream" -H "Upload-Offset: 0" --data-binary "@$D/$F" | tr -d '\r' | awk 'NR==1{c=$2} tolower($1)=="upload-offset:"{o=$2} END{print c" "o}')
  echo "$c1 $c2 size=$SIZE $F"
done
