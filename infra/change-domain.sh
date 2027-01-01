#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - change the site domain (and enable/refresh HTTPS)
# =============================================================================
# Switches the website to a new domain in one step:
#   1. updates the saved configuration
#   2. rewrites the Nginx site config
#   3. requests a Let's Encrypt certificate (if DNS points here)
#   4. replaces the old URL in the WordPress database (search-replace)
#   5. sets home/siteurl and enables search-engine visibility for real domains
#
# Usage:
#   sudo alnawawi-change-domain NEW_DOMAIN [NEW_ADMIN_EMAIL]
# Example:
#   sudo alnawawi-change-domain alnawawicentre.org admin@alnawawicentre.org
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

require_root "$@"
load_site_env

NEW_DOMAIN="${1:-}"
[[ -n "${NEW_DOMAIN}" ]] || die "Usage: sudo $0 NEW_DOMAIN [NEW_ADMIN_EMAIL]"
NEW_DOMAIN="${NEW_DOMAIN#http://}"; NEW_DOMAIN="${NEW_DOMAIN#https://}"; NEW_DOMAIN="${NEW_DOMAIN%%/*}"
[[ "${NEW_DOMAIN}" =~ ^[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?$ ]] || die "Invalid domain: ${NEW_DOMAIN}"

NEW_ADMIN_EMAIL="${2:-}"
if [[ -n "${NEW_ADMIN_EMAIL}" ]]; then
  [[ "${NEW_ADMIN_EMAIL}" == *@*.* ]] || die "Invalid email address: ${NEW_ADMIN_EMAIL}"
  ADMIN_EMAIL="${NEW_ADMIN_EMAIL}"
fi

WP_INSTALLED=0
OLD_URL=""
if [[ -f "${SITE_ROOT}/wp-load.php" ]] && wp_cli core is-installed 2>/dev/null; then
  WP_INSTALLED=1
  OLD_URL="$(wp_cli option get home 2>/dev/null || true)"
fi
OLD_DOMAIN="${OLD_URL:+$(url_host "${OLD_URL}")}"

log "Switching site domain: ${OLD_DOMAIN:-<none>} -> ${NEW_DOMAIN}"
DOMAIN="${NEW_DOMAIN}"
save_site_env

# Nginx: HTTP first (needed for the ACME challenge), certificate, then HTTPS.
render_nginx_config

CERT_OK=0
if ensure_certificate; then
  CERT_OK=1
fi

render_nginx_config

SCHEME="http"
[[ "${CERT_OK}" == "1" ]] && SCHEME="https"
NEW_URL="${SCHEME}://${DOMAIN}"

if [[ "${WP_INSTALLED}" == "1" ]]; then
  if [[ -n "${OLD_URL}" && "${OLD_URL}" != "${NEW_URL}" ]]; then
    log "Replacing ${OLD_URL} with ${NEW_URL} across the database ..."
    wp_cli search-replace "${OLD_URL}" "${NEW_URL}" --all-tables --precise --report-changed-only >/dev/null
  fi
  # If the old site was HTTP-only under the same domain, catch any remaining
  # absolute http:// links when we have just enabled HTTPS.
  if [[ "${CERT_OK}" == "1" && "${OLD_URL}" == "http://${DOMAIN}" ]]; then
    wp_cli search-replace "http://${DOMAIN}" "https://${DOMAIN}" --all-tables --precise --report-changed-only >/dev/null || true
  fi
  wp_cli option update home "${NEW_URL}" >/dev/null
  wp_cli option update siteurl "${NEW_URL}" >/dev/null

  # Keep staging/test domains out of search engines; index real domains.
  case "${DOMAIN}" in
    *.sslip.io|*.nip.io|*.example.com|localhost) PUBLIC=0 ;;
    *) PUBLIC=1 ;;
  esac
  wp_cli option update blog_public "${PUBLIC}" >/dev/null
  wp_cli rewrite flush --hard >/dev/null 2>&1 || true
  wp_cli cache flush >/dev/null 2>&1 || true
  ok "WordPress URL updated to ${NEW_URL}"
else
  warn "WordPress is not installed yet; nginx/certificate configured only."
fi

# Make sure certificate renewals reload nginx.
install -d -m 0755 /etc/letsencrypt/renewal-hooks/deploy
cat > /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh <<'EOF'
#!/usr/bin/env bash
systemctl reload nginx
EOF
chmod 0755 /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh

echo
if [[ "${CERT_OK}" == "1" ]]; then
  ok "Site is live with HTTPS: ${NEW_URL}"
else
  warn "Site is live over HTTP only: ${NEW_URL}"
  warn "Once DNS for ${DOMAIN} points to $(server_public_ip), run:"
  warn "  sudo alnawawi-change-domain ${DOMAIN}"
fi
