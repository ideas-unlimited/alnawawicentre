#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - deploy the five customer demo sites (theme selection)
#
# Serves the static demo sites built by demo-sites/build.py on five subdomains:
#   demo1.<DOMAIN>  Emerald Heritage
#   demo2.<DOMAIN>  Grand Green
#   demo3.<DOMAIN>  Emerald Modern
#   demo4.<DOMAIN>  Ornamental Classic
#   demo5.<DOMAIN>  Sandstone Editorial
#
# Run on the VPS as root (or via ssh from the workstation):
#   sudo infra/deploy-demos.sh [--with-https]
#
# Additive to infra/templates/nginx-site*.conf - it never touches the main
# site config. Safe to re-run; only the demo doc roots and this one nginx
# include are managed.
#
# DOMAIN comes from /etc/alnawawi/site.env (defaults to 64.44.30.69.sslip.io).
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

require_root "$@"

RUN_HTTPS=0
for arg in "$@"; do
  [[ "${arg}" == "--with-https" ]] && RUN_HTTPS=1
done
# ---------------------------------------------------------------------------
# Locate the built demos. Either they were pushed to /tmp/anc-demos/ or the
# repo itself is on this machine (demo-sites/out/).
# ---------------------------------------------------------------------------
DEMO_SRC=""
for candidate in /tmp/anc-demos "${REPO_DIR}/demo-sites/out"; do
  if [[ -d "${candidate}" && -d "${candidate}/demo1-emerald-heritage" ]]; then
    DEMO_SRC="${candidate}"
    break
  fi
done
[[ -n "${DEMO_SRC}" ]] || die "No built demos found. Run demo-sites/build.py and copy demo-sites/out to /tmp/anc-demos first."

DOMAIN="${DOMAIN:-64.44.30.69.sslip.io}"
load_site_env
DOMAIN="${DOMAIN:-64.44.30.69.sslip.io}"

DEMOS=(
  "demo1-emerald-heritage"
  "demo2-grand-green"
  "demo3-emerald-modern"
  "demo4-ornamental"
  "demo5-sandstone-editorial"
)

DEMOS_ROOT="/var/www/anc-demos"

log "Publishing demo doc roots under ${DEMOS_ROOT} ..."
install -d -m 0755 "${DEMOS_ROOT}"
for demo in "${DEMOS[@]}"; do
  rsync -a --delete "${DEMO_SRC}/${demo}/" "${DEMOS_ROOT}/${demo}/"
  chown -R www-data:www-data "${DEMOS_ROOT}/${demo}"
  find "${DEMOS_ROOT}/${demo}" -type d -exec chmod 0755 {} +
  find "${DEMOS_ROOT}/${demo}" -type f -exec chmod 0644 {} +
done

# ---------------------------------------------------------------------------
# One nginx include with five server blocks (HTTP; optional certbot upgrade)
# ---------------------------------------------------------------------------
log "Writing nginx demo config ..."
CONF="/etc/nginx/sites-available/anc-demos.conf"
{
  for demo in "${DEMOS[@]}"; do
    sub="${demo%%-*}"   # demo1..demo5
    cat <<EOF

server {
    listen 80;
    listen [::]:80;
    server_name ${sub}.${DOMAIN};

    root ${DEMOS_ROOT}/${demo};
    index index.html;

    charset utf-8;
    gzip on;
    gzip_types text/css application/javascript image/svg+xml;

    location ~* \.(jpg|jpeg|png|webp|svg|css|js)$ {
        expires 7d;
        add_header Cache-Control "public";
    }

    location / {
        try_files \$uri \$uri/ =404;
    }
}
EOF
  done
} > "${CONF}"

ln -sf "${CONF}" /etc/nginx/sites-enabled/anc-demos.conf
nginx -t
systemctl reload nginx
ok "Demos published on http://demo1.${DOMAIN} ... http://demo5.${DOMAIN}"

# ---------------------------------------------------------------------------
# Optional HTTPS: one certificate covering all five demo subdomains.
# Best effort - demo previews work fine over HTTP if issuance fails.
# ---------------------------------------------------------------------------
if [[ "${RUN_HTTPS}" -eq 1 ]]; then
  log "Requesting Let's Encrypt certificates for demo subdomains ..."
  domains_args=()
  for demo in "${DEMOS[@]}"; do domains_args+=(-d "${demo%%-*}.${DOMAIN}"); done
  if command_exists certbot; then
    certbot --nginx "${domains_args[@]}" --non-interactive --agree-tos \
      -m "${ADMIN_EMAIL:-admin@example.com}" --redirect \
      && ok "HTTPS enabled for demo subdomains." \
      || log "WARNING: certificate issuance failed - demos remain on HTTP."
  else
    log "WARNING: certbot not installed - demos remain on HTTP."
  fi
fi

ok "Demo deployment complete."
