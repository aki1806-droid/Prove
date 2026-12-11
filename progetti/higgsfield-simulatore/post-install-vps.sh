#!/usr/bin/env bash
# Post-install Hostinger: installa il Simulatore Higgsfield senza domande.
# La password del sito viene generata e salvata in /root/simulatore-password.txt (leggibile solo da root).
set -euo pipefail
exec > >(tee -a /root/simulatore-install.log) 2>&1

RAMO="claude/affectionate-galileo-083lwg"
BASE="https://raw.githubusercontent.com/aki1806-droid/Prove/${RAMO}/progetti/higgsfield-simulatore"
DIR="/var/www/simulatore"
UTENTE="achille"

export DEBIAN_FRONTEND=noninteractive
for i in 1 2 3 4 5; do apt-get update -q && break || sleep 15; done
apt-get install -y -q nginx apache2-utils ufw curl openssl

mkdir -p "$DIR"
for f in index.html connettore.json api.json servizi.json; do
  for i in 1 2 3 4 5; do curl -fsSL "$BASE/$f" -o "$DIR/$f" && break || sleep 10; done
done
chown -R www-data:www-data "$DIR"

PW=$(openssl rand -base64 18 | tr -d '/+=' | cut -c1-16)
htpasswd -bc /etc/nginx/.simulatore_pw "$UTENTE" "$PW"
chown root:www-data /etc/nginx/.simulatore_pw
chmod 640 /etc/nginx/.simulatore_pw
umask 077
printf 'Simulatore Higgsfield\nutente: %s\npassword: %s\n' "$UTENTE" "$PW" > /root/simulatore-password.txt
unset PW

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
systemctl enable nginx
systemctl restart nginx

ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw --force enable

echo "SIMULATORE INSTALLATO"
