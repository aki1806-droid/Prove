#!/usr/bin/env bash
# Installa il Simulatore Higgsfield su una VPS Ubuntu con nginx, protetto da password.
# Uso (da root, nel terminale del pannello Hostinger):
#   bash <(curl -fsSL https://raw.githubusercontent.com/aki1806-droid/Prove/claude/affectionate-galileo-083lwg/progetti/higgsfield-simulatore/installa-vps.sh)
# Rilanciarlo aggiorna i file; la password resta quella già impostata.
set -euo pipefail

RAMO="claude/affectionate-galileo-083lwg"
BASE="https://raw.githubusercontent.com/aki1806-droid/Prove/${RAMO}/progetti/higgsfield-simulatore"
DIR="/var/www/simulatore"
UTENTE="${UTENTE:-achille}"

echo "== Installo nginx, htpasswd e firewall"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q nginx apache2-utils ufw curl

echo "== Scarico i file dell'app"
mkdir -p "$DIR"
for f in index.html connettore.json api.json servizi.json; do
  curl -fsSL "$BASE/$f" -o "$DIR/$f.nuovo"
  mv "$DIR/$f.nuovo" "$DIR/$f"
done
chown -R www-data:www-data "$DIR"

if [ ! -f /etc/nginx/.simulatore_pw ]; then
  echo "== Scegli la password per l'utente '$UTENTE' (non viene mostrata)"
  htpasswd -c /etc/nginx/.simulatore_pw "$UTENTE"
fi
chown root:www-data /etc/nginx/.simulatore_pw
chmod 640 /etc/nginx/.simulatore_pw

echo "== Configuro nginx"
cat > /etc/nginx/sites-available/simulatore <<'CONF'
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name _;
    root /var/www/simulatore;
    index index.html;
    auth_basic "Simulatore Higgsfield";
    auth_basic_user_file /etc/nginx/.simulatore_pw;
    add_header X-Content-Type-Options nosniff;
    location / { try_files $uri $uri/ =404; }
    location ~* \.json$ { add_header Cache-Control "no-cache"; }
}
CONF
rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/simulatore /etc/nginx/sites-enabled/simulatore
nginx -t
systemctl enable --now nginx
systemctl reload nginx

echo "== Firewall: aperte solo SSH, HTTP e HTTPS"
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw --force enable

IP=$(curl -fsS -4 https://ifconfig.me 2>/dev/null || hostname -I | awk '{print $1}')
echo
echo "Fatto. Apri http://$IP/ e accedi con utente '$UTENTE' e la password scelta."
