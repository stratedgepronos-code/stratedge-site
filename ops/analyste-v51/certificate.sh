set -euo pipefail
umask 077
[[ $(date -u +%F) == 2026-12-10 ]]
keydir=/run/stratedge-prompt-v51
install -d -o root -g root -m 0700 "$keydir"
if [[ ! -s "$keydir/recipient.pem" || ! -s "$keydir/key.pem" ]]; then
  openssl req -x509 -newkey rsa:3072 -sha256 -nodes -days 2 -subj '/CN=StratEdge-private-analyst-delivery' -keyout "$keydir/key.pem" -out "$keydir/recipient.pem" 2>/dev/null
fi
printf 'RECIPIENT_CERT='
base64 -w0 "$keydir/recipient.pem"
printf '\n'
