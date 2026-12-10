set -euo pipefail
umask 077
[[ $(date -u +%F) == 2026-12-10 ]]
stage=$(mktemp -d /run/stratedge-prompt-install.XXXXXX)
dst=/var/lib/stratedge/prompts
expected=4b0b03ccd0c20abd0b50e7a00e1404e16c9ba385a93221715043ab1637b145db
name=StratEdge_Prompt_Analyste_V5_1.md
trap 'rm -rf -- "$stage"; if [[ -n ${out:-} ]]; then rm -f -- "$out"; fi' EXIT
install_prompt() {
  if [[ -f "$dst/$name" ]] && [[ $(sha256sum < "$dst/$name" | cut -d' ' -f1) == "$expected" ]]; then
    echo 'PROMPT_ALREADY_INSTALLED'; return
  fi
  openssl cms -decrypt -binary -inform DER -in "$stage/packet.der" -recip /run/stratedge-prompt-v51/recipient.pem -inkey /run/stratedge-prompt-v51/key.pem -out "$stage/doc.gz"
  gzip -dc "$stage/doc.gz" > "$stage/document"
  [[ $(stat -c %s "$stage/document") == 58534 ]]
  printf '%s  %s\n' "$expected" "$stage/document" | sha256sum --check -
  install -d -m 0750 -o root -g www-data "$dst"
  out=$(mktemp "$dst/.prompt-XXXXXX")
  install -o root -g www-data -m 0640 "$stage/document" "$out"
  mv -T -- "$out" "$dst/$name"; out=''
  sudo -n -u www-data sha256sum "$dst/$name"
  rm -f /run/stratedge-prompt-v51/key.pem /run/stratedge-prompt-v51/recipient.pem
  rmdir /run/stratedge-prompt-v51
  echo 'PROMPT_PRIVATE_READY'
}
