#!/usr/bin/env bash
set -euo pipefail

plugins=${PLUGINS:-https://github.com/a-cloud-dev/plugins}
releases=${RELEASES:-https://api.github.com/repos/a-cloud-dev/plugins/releases}
work=${WORK:?a folder for this run}

stop() {
  echo "$*" >&2
  exit 1
}

entry() {
  if [ -f index.json ]; then jq -r --arg app "$1" ".packages[] | select(.id == \$app) | .$2" index.json; fi
}

entries() {
  if [ -f index.json ]; then jq -r '.packages[] | "\(.id) \(.version) \(.sha256)"' index.json | LC_ALL=C sort; fi
}

load() {
  curl -fsSL --retry 3 --max-filesize 67108864 -o "$2" "$1"
}

address() {
  echo "$plugins/releases/download/$1-v$2/$1-$2.acpkg"
}

newest() {
  local page=1 found
  while :; do
    found=$(curl -fsSL --retry 3 ${GH_TOKEN:+-H "Authorization: Bearer $GH_TOKEN"} "$releases?per_page=100&page=$page")
    [ "$(jq length <<< "$found")" -gt 0 ] || break
    jq -c '.[]' <<< "$found"
    page=$((page + 1))
  done | jq -rs '
    [.[] | select((.draft or .prerelease) | not)
      | (.tag_name | capture("^(?<app>[a-z][a-z0-9-]{0,63})-v(?<version>[0-9]{1,9}[.][0-9]{1,9}[.][0-9]{1,9})$")) as $one
      | select(any(.assets[]; .name == "\($one.app)-\($one.version).acpkg" and .state == "uploaded"))
      | $one + {order: ($one.version | split(".") | map(tonumber))}]
    | group_by(.app)[] | max_by(.order) | "\(.app) \(.version)"'
}

is_newer() {
  jq -ne --arg now "$1" --arg last "$2" 'def order: split(".") | map(tonumber); ($now | order) > ($last | order)' > /dev/null
}

publish() {
  local app=$1 version=$2 last=$3 to=$4
  acloud-plugin publish --package "$work/new/$app-$version.acpkg" --at "$(address "$app" "$version")" --to "$to" \
    ${last:+--before "$work/before/$app-$last.acpkg"}
}

take() {
  local app=$1 version=$2 last=$3 new=$work/new/$1-$2.acpkg before=$work/before/$1-$3.acpkg trial=$work/trial/$1
  load "$(address "$app" "$version")" "$new" || return
  if [ -n "$last" ]; then
    load "$(entry "$app" downloadUrl)" "$before" || return
    [ "$(digest "$before")" = "$(entry "$app" sha256)" ] || stop "$app $last is not the published package" || return
    acloud-plugin publish --package "$before" --at "$(address "$app" "$last")" --to "$trial" || return
  fi
  acloud-plugin review "$new" ${last:+--before "$before"} > /dev/null || return
  publish "$app" "$version" "$last" "$trial"
}

digest() {
  shasum -a 256 "$1" | cut -d ' ' -f 1
}

rights() {
  awk -F '|' -v app=" $1 " '$2 == app { gsub(/[^0-9 ]/, "", $5); split($5, found, " "); print found[1]; exit }' "$work/review.md"
}

look() {
  local app version last why file before=()
  mkdir -p "$work/new" "$work/before" "$work/trial"
  export ACLOUD_CONFIG_DIR=$work/throwaway
  acloud-plugin keys > /dev/null
  newest > "$work/newest"
  : > "$work/list"
  : > "$work/refused"
  echo "Nothing new to sign." > "$work/review.md"
  while read -r app version; do
    last=$(entry "$app" version)
    if [ -n "$last" ] && ! is_newer "$version" "$last"; then continue; fi
    if ! why=$(take "$app" "$version" "$last" 2>&1 > /dev/null); then
      rm -f "$work/new/$app-$version.acpkg"
      printf '%s %s: %s\n' "$app" "$version" "$why" | sed "s|$work/new/||g" | tr -d '`' >> "$work/refused"
      continue
    fi
    if [ -n "$last" ]; then before+=(--before "$work/before/$app-$last.acpkg"); fi
    echo "$app $version" >> "$work/taken"
  done < "$work/newest"
  if [ -f "$work/taken" ]; then
    acloud-plugin review "$work"/new/*.acpkg ${before[0]+"${before[@]}"} > "$work/review.md"
    while read -r app version; do
      file=$work/new/$app-$version.acpkg
      echo "$app $version $(digest "$file") $(rights "$app")" >> "$work/list"
    done < "$work/taken"
  fi
  if [ -s "$work/refused" ]; then
    printf '\n## Not taken\n\n```text\n%s\n```\n' "$(cat "$work/refused")" >> "$work/review.md"
  fi
}

guard() {
  local at=${ENVIRONMENTS:?}/signing found branches
  found=$(curl -fsSL ${GH_TOKEN:+-H "Authorization: Bearer $GH_TOKEN"} "$at") || stop "The environment signing cannot be read: nothing is signed."
  branches=$(curl -fsSL ${GH_TOKEN:+-H "Authorization: Bearer $GH_TOKEN"} "$at/deployment-branch-policies") || stop "The branches of the environment signing cannot be read: nothing is signed."
  jq -e '[.protection_rules[] | select(.type == "required_reviewers") | .reviewers[]] | length > 0' <<< "$found" > /dev/null ||
    stop "The environment signing has no required reviewer: nothing is signed."
  jq -e '[.branch_policies[] | [.type, .name]] == [["branch", "main"]]' <<< "$branches" > /dev/null ||
    stop "The environment signing allows more than the branch main: nothing is signed."
}

listed() {
  [ -n "${LIST:-}" ] || stop "Nothing was reviewed."
  if grep -Evq '^[a-z][a-z0-9-]{0,63} [0-9]+[.][0-9]+[.][0-9]+ [0-9a-f]{64} [0-9]+$' <<< "$LIST"; then
    stop "The reviewed list is not readable."
  fi
}

sign() {
  local key=${REGISTRY_SIGNING_KEY:-} app version sha last
  unset REGISTRY_SIGNING_KEY
  listed
  [[ $key =~ ^[0-9a-f]{64}$ ]] || stop "REGISTRY_SIGNING_KEY is not 64 hex characters."
  export ACLOUD_CONFIG_DIR=$work/key
  mkdir -m 700 -p "$ACLOUD_CONFIG_DIR" "$work/signed"
  trap 'rm -f "$ACLOUD_CONFIG_DIR/signing.key"' EXIT
  (umask 077 && printf '%s\n' "$key" > "$ACLOUD_CONFIG_DIR/signing.key")
  acloud-plugin keys | grep -qF "$(cat public.key)" || stop "REGISTRY_SIGNING_KEY does not belong to public.key."
  while read -r app version sha _; do
    [ "$(digest "$work/new/$app-$version.acpkg")" = "$sha" ] || stop "$app $version is not the reviewed package."
    last=$(entry "$app" version)
    publish "$app" "$version" "$last" .
    cp -R "$app" "$work/signed/"
  done <<< "$LIST"
  cp index.json index.json.sig "$work/signed/"
}

is_signed() {
  local proof=$work/proof
  mkdir -p "$proof"
  printf '302a300506032b6570032100%s' "$(cat public.key)" | xxd -r -p > "$proof/key"
  xxd -r -p index.json.sig > "$proof/signature"
  openssl pkeyutl -verify -pubin -keyform DER -inkey "$proof/key" -rawin -in index.json -sigfile "$proof/signature" > /dev/null
}

keep() {
  local app version sha rights path at names
  listed
  [ "$(git ls-remote origin refs/heads/main | cut -f 1)" = "$(git rev-parse HEAD)" ] ||
    stop "main moved since the review: start again."
  names=$(cut -d ' ' -f 1 <<< "$LIST")
  [ -z "$(find "$work/signed" ! -type d ! -type f)" ] || stop "Only files can be kept."
  [ "$(find "$work/signed" -mindepth 1 -maxdepth 1 -exec basename {} \; | LC_ALL=C sort)" = \
    "$(printf '%s\nindex.json\nindex.json.sig\n' "$names" | LC_ALL=C sort)" ] ||
    stop "Something was signed that was not reviewed."
  entries | grep -vE "^($(paste -sd '|' - <<< "$names")) " > "$work/untouched" || true
  while read -r app; do git rm -rq --ignore-unmatch -- "$app"; done <<< "$names"
  cp -R "$work/signed/." .
  is_signed || stop "The signature of index.json is wrong."
  (cat "$work/untouched" && cut -d ' ' -f 1-3 <<< "$LIST") | LC_ALL=C sort | cmp -s - <(entries) ||
    stop "index.json does not list what was reviewed."
  jq -r '.packages[] | "\(.id)/\(.version)/" as $at | .artwork[] | "\(.sha256)  \($at)\(.path)"' index.json |
    shasum -a 256 -c - > /dev/null || stop "A picture is not the one of index.json."
  while read -r app; do git add -- "$app"; done <<< "$names"
  git add -- index.json index.json.sig
  {
    echo "feat: sign $(cut -d ' ' -f 1,2 <<< "$LIST" | paste -sd ',' - | sed 's/,/, /g')"
    echo
    while read -r app version sha rights; do
      echo "$app $version, $rights new rights, sha256 $sha"
    done <<< "$LIST"
    echo
    echo "Reviewed in ${RUN:?}"
  } | git commit -qF -
  git push -q origin HEAD:refs/heads/main
}

case ${1:-} in
  look | guard | sign | keep) "$1" ;;
  *) stop "usage: registry.sh look|guard|sign|keep" ;;
esac
