set -euo pipefail
cd /var/www/stratedgepronos.fr
for i in {1..32}; do
  [[ $(sha256sum public_html/admin/slate/live90/download.php | cut -d' ' -f1) = '24896c5f9faed7f5b52e22f53863be4573dc642f198c7698160659dcb628323d' ]] && break
  sleep 4
done
printf '%s\n' \
  '24896c5f9faed7f5b52e22f53863be4573dc642f198c7698160659dcb628323d  public_html/admin/slate/live90/download.php' \
  '1f53be6709fa7c43767ed6e8985f68211171d7088b27ef90cc7046eb15b2ba87  public_html/admin/slate/live90/assets/app.js' \
  'a9532cc9a9521ce79d42949d0029118790f2169080a56be159b624585522cc85  public_html/admin/slate/live90/assets/shell.html' | sha256sum --check -
name=StratEdge_Prompt_Analyste_V5_1.md
expected=4b0b03ccd0c20abd0b50e7a00e1404e16c9ba385a93221715043ab1637b145db
printf '%s  %s\n' "$expected" "/var/lib/stratedge/prompts/$name" | sha256sum --check -
# Test the installed PHP download handler in a disposable CLI fixture, not an actual admin session.
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
mkdir -p "$d/public/admin/slate/live90" "$d/public/includes"
cp public_html/admin/slate/live90/download.php "$d/public/admin/slate/live90/download.php"
printf '%s\n' '<?php function requireAdmin(): void { if (PHP_SAPI!=="cli" || getenv("TEST_ADMIN")!=="1") exit(1); }' > "$d/public/includes/auth.php"
TEST_ADMIN=1 php -r '$_GET["file"]="prompt"; require $argv[1];' "$d/public/admin/slate/live90/download.php" > "$d/download.md"
[[ $(stat -c %s "$d/download.md") == 58534 ]]
printf '%s  %s\n' "$expected" "$d/download.md" | sha256sum --check -
# Real route, anonymously: zero document content should be served.
code=$(curl --noproxy '*' --resolve stratedgepronos.fr:443:127.0.0.1 --max-time 10 -sS -o /dev/null -w '%{http_code}' 'https://stratedgepronos.fr/panel-x9k3m/slate/live90/download.php?file=prompt')
case "$code" in 301|302|303|307|308|401|403) ;; *) echo "Unexpected unauthenticated status: $code"; exit 1 ;; esac
echo "VERIFIED_V51 bytes=58534 anonymous=$code"
