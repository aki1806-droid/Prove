#!/usr/bin/env bash
# Installa (o aggiorna) l'app Permessi sindacali su un server Ubuntu che ha già nginx.
# Da lanciare come root:   bash installa.sh [dominio]
# Si può rilanciare quando si vuole: aggiorna il codice e non tocca i dati.
set -euo pipefail

DOMINIO="${1:-permessi.achillepagliaro.cloud}"
RAMO="${PERMESSI_RAMO:-claude/relaxed-albattani-01536v}"
BASE="https://raw.githubusercontent.com/aki1806-droid/prove/${RAMO}/app-permessi"
APP=/opt/permessi
DATI=/var/lib/permessi
PORTA=8018

[ "$(id -u)" = 0 ] || { echo "Va lanciato come root (sudo bash installa.sh)."; exit 1; }

echo "== 1/6 programmi che servono"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq python3-venv poppler-utils curl nginx certbot python3-certbot-nginx

echo "== 2/6 codice dell'app"
id permessi >/dev/null 2>&1 || useradd --system --home "$APP" --shell /usr/sbin/nologin permessi
mkdir -p "$APP/templates" "$DATI/copie" "$DATI/pdf"
for f in app.py modulo.py requirements.txt templates/app.html templates/accesso.html templates/richiesta.html templates/stato.html; do
  curl -fsSL "$BASE/$f" -o "$APP/$f.nuovo"
  mv "$APP/$f.nuovo" "$APP/$f"
done
[ -x "$APP/venv/bin/pip" ] || python3 -m venv "$APP/venv"
"$APP/venv/bin/pip" install -q --upgrade -r "$APP/requirements.txt"
chown -R root:root "$APP"
chown -R permessi:permessi "$DATI"
chmod 700 "$DATI"

echo "== 3/6 codice di attivazione"
if [ ! -f /etc/permessi.env ]; then
  printf 'PERMESSI_DATI=%s\nPERMESSI_CODICE=%s\n' "$DATI" "$(head -c 9 /dev/urandom | od -An -tx1 | tr -d ' \n')" > /etc/permessi.env
fi
chmod 600 /etc/permessi.env

echo "== 4/6 servizio"
cat > /etc/systemd/system/permessi.service <<EOF
[Unit]
Description=Permessi sindacali
After=network.target

[Service]
User=permessi
Group=permessi
WorkingDirectory=$APP
EnvironmentFile=/etc/permessi.env
ExecStart=$APP/venv/bin/gunicorn -w 1 --threads 8 -b 127.0.0.1:$PORTA --timeout 120 app:app
Restart=always
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$DATI

[Install]
WantedBy=multi-user.target
EOF

# copia di sicurezza ogni notte, si tengono le ultime 30
cat > /etc/cron.d/permessi-copia <<EOF
17 3 * * * permessi [ -f $DATI/permessi.sqlite ] && python3 -c "import sqlite3,datetime;a=sqlite3.connect('$DATI/permessi.sqlite');b=sqlite3.connect('$DATI/copie/permessi-'+datetime.date.today().isoformat()+'.sqlite');a.backup(b);b.close()" && ls -1t $DATI/copie/*.sqlite | tail -n +31 | xargs -r rm --
EOF

systemctl daemon-reload
systemctl enable -q permessi
systemctl restart permessi
sleep 2
curl -fsS -o /dev/null "http://127.0.0.1:$PORTA/accesso" || { echo "L'app non parte: journalctl -u permessi -n 40"; exit 1; }

echo "== 5/6 sito in nginx ($DOMINIO)"
SITO=/etc/nginx/sites-available/permessi
if [ ! -f "$SITO" ]; then
  cat > "$SITO" <<EOF
server {
    listen 80;
    listen [::]:80;
    server_name $DOMINIO;
    client_max_body_size 8m;
    location / {
        proxy_pass http://127.0.0.1:$PORTA;
        proxy_set_header Host \$host;
        proxy_set_header X-Forwarded-For \$remote_addr;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF
  ln -sf "$SITO" /etc/nginx/sites-enabled/permessi
fi
nginx -t
systemctl reload nginx

echo "== 6/6 certificato HTTPS"
if certbot --nginx -d "$DOMINIO" --non-interactive --agree-tos --register-unsafely-without-email --redirect; then
  HTTPS=ok
else
  HTTPS=no
fi

echo
echo "------------------------------------------------------------"
if [ "$HTTPS" = ok ]; then
  echo "Fatto. Apri:  https://$DOMINIO"
else
  echo "L'app gira, ma il certificato HTTPS non è stato rilasciato."
  echo "Di solito è il DNS non ancora attivo: riprova fra qualche minuto"
  echo "rilanciando questo stesso comando. Non usare l'app senza HTTPS."
fi
if [ ! -f "$DATI/permessi.sqlite" ] || [ "$(python3 -c "import sqlite3;print(sqlite3.connect('$DATI/permessi.sqlite').execute('select count(*) from utenti').fetchone()[0])" 2>/dev/null || echo 0)" = 0 ]; then
  echo "Codice di attivazione per il primo accesso:  $(grep PERMESSI_CODICE /etc/permessi.env | cut -d= -f2)"
fi
echo "------------------------------------------------------------"
