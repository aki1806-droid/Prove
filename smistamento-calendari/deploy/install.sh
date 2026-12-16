#!/usr/bin/env bash
# Installa/aggiorna Smistamento Calendari su Ubuntu (VPS). Uso:
#   DOMINIO=esempio.it ADMIN_EMAIL=... ADMIN_PASSWORD=... bash install.sh
# Al primo avvio crea l'amministratore; nelle esecuzioni successive aggiorna solo il codice.
set -euo pipefail
: "${DOMINIO:?serve DOMINIO}"
SRC="$(cd "$(dirname "$0")/.." && pwd)"
DEST=/opt/smistamento-calendari
DATI=/var/lib/smistamento-calendari

apt-get update -qq
apt-get install -y -qq python3 python3-venv rsync curl debian-keyring debian-archive-keyring apt-transport-https gnupg >/dev/null
if ! command -v caddy >/dev/null; then
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -qq && apt-get install -y -qq caddy >/dev/null
fi

id smistamento >/dev/null 2>&1 || useradd --system --home "$DATI" --shell /usr/sbin/nologin smistamento
mkdir -p "$DEST" "$DATI"
rsync -a --delete --exclude data --exclude __pycache__ "$SRC/app/" "$DEST/app/"
python3 -m venv "$DEST/venv"
"$DEST/venv/bin/pip" install -q -r "$DEST/app/requirements.txt"
chown -R smistamento:smistamento "$DATI"
chmod 700 "$DATI"

ENVF=/etc/smistamento-calendari.env
if [ ! -f "$ENVF" ]; then
  : "${ADMIN_EMAIL:?serve ADMIN_EMAIL al primo avvio}" "${ADMIN_PASSWORD:?serve ADMIN_PASSWORD al primo avvio}"
  umask 077
  cat > "$ENVF" <<EOT
SECRET_KEY=$(python3 -c 'import secrets;print(secrets.token_hex(32))')
DB_PATH=$DATI/smistamento.db
ADMIN_EMAIL=$ADMIN_EMAIL
ADMIN_PASSWORD=$ADMIN_PASSWORD
ADMIN_NOME=${ADMIN_NOME:-Amministratore}
COOKIE_SECURE=1
EOT
fi

cat > /etc/systemd/system/smistamento-calendari.service <<EOT
[Unit]
Description=Smistamento Calendari
After=network.target

[Service]
User=smistamento
Group=smistamento
WorkingDirectory=$DEST/app
EnvironmentFile=$ENVF
ExecStart=$DEST/venv/bin/gunicorn -w 1 --threads 8 -b 127.0.0.1:8010 app:app
Restart=always
NoNewPrivileges=true
ProtectSystem=strict
ReadWritePaths=$DATI /tmp
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOT

mkdir -p /etc/caddy/conf.d
grep -q 'import conf.d' /etc/caddy/Caddyfile 2>/dev/null || {
  # Caddyfile di default (pagina di benvenuto su :80): lo sostituiamo con l'import dei siti
  if grep -q '^:80' /etc/caddy/Caddyfile 2>/dev/null; then cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.orig; echo 'import conf.d/*' > /etc/caddy/Caddyfile;
  else echo 'import conf.d/*' >> /etc/caddy/Caddyfile; fi; }
cat > /etc/caddy/conf.d/smistamento-calendari <<EOT
$DOMINIO {
    encode gzip
    header Strict-Transport-Security "max-age=31536000"
    reverse_proxy 127.0.0.1:8010
}
EOT

# backup giornaliero del database (14 giorni)
cat > /etc/cron.daily/smistamento-calendari-backup <<EOT
#!/bin/sh
mkdir -p /var/backups/smistamento-calendari
sqlite3 $DATI/smistamento.db ".backup /var/backups/smistamento-calendari/db-\$(date +%F).db" 2>/dev/null || cp $DATI/smistamento.db /var/backups/smistamento-calendari/db-\$(date +%F).db
find /var/backups/smistamento-calendari -name 'db-*.db' -mtime +14 -delete
EOT
chmod 755 /etc/cron.daily/smistamento-calendari-backup

systemctl daemon-reload
systemctl enable --now smistamento-calendari
systemctl restart smistamento-calendari
systemctl reload caddy || systemctl restart caddy
sleep 2
curl -fsS http://127.0.0.1:8010/salute && echo " — app attiva su https://$DOMINIO"
