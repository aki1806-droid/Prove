#!/usr/bin/env bash
# Collega il Simulatore a un sottodominio e attiva https con Let's Encrypt.
# Uso (root, nel terminale della VPS):
#   bash <(curl -fsSL https://raw.githubusercontent.com/aki1806-droid/Prove/claude/affectionate-galileo-083lwg/progetti/higgsfield-simulatore/https-vps.sh)
set -euo pipefail
DOMINIO="${DOMINIO:-simulatore.achillepagliaro.cloud}"
CONF=/etc/nginx/sites-available/simulatore
IP=$(curl -fsS -4 https://ifconfig.me)

echo "== Controllo che $DOMINIO punti a questa VPS ($IP)"
for i in $(seq 1 30); do
  R=$(getent ahostsv4 "$DOMINIO" | awk 'NR==1{print $1}' || true)
  [ "$R" = "$IP" ] && break
  echo "   il DNS risponde '${R:-niente}', riprovo tra 20 s ($i/30)"; sleep 20
done
[ "$R" = "$IP" ] || { echo "Il DNS non punta ancora qui: riprova tra qualche minuto."; exit 1; }

echo "== Imposto il nome del sito in nginx"
sed -i "s/^\(\s*server_name\).*;/\1 $DOMINIO;/" "$CONF"
nginx -t && systemctl reload nginx

echo "== Installo certbot e chiedo il certificato"
export DEBIAN_FRONTEND=noninteractive
apt-get install -y -q certbot python3-certbot-nginx
certbot --nginx -d "$DOMINIO" --non-interactive --agree-tos --register-unsafely-without-email --redirect

systemctl reload nginx
echo
echo "Fatto: https://$DOMINIO/ (stesso utente e password di prima). Il certificato si rinnova da solo."
