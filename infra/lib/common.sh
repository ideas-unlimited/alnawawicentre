#!/usr/bin/env bash
# Shared helpers for the Al Nawawi Centre infrastructure scripts.
# This file is meant to be sourced, not executed directly.

# Resolve repository paths regardless of where the script is called from.
COMMON_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INFRA_DIR="$(cd "${COMMON_DIR}/.." && pwd)"
REPO_DIR="$(cd "${INFRA_DIR}/.." && pwd)"
TEMPLATES_DIR="${INFRA_DIR}/templates"

ETC_DIR="/etc/alnawawi"
ENV_FILE="${ETC_DIR}/site.env"
CREDENTIALS_FILE="/home/adminuser/alnawawi-credentials.txt"
ROOT_CREDENTIALS_FILE="/root/alnawawi-credentials.txt"
BACKUP_DIR="/var/backups/alnawawicentre"
LETSENCRYPT_WEBROOT="/var/www/letsencrypt"
NGINX_SITE_AVAILABLE="/etc/nginx/sites-available/alnawawi.conf"
NGINX_SITE_ENABLED="/etc/nginx/sites-enabled/alnawawi.conf"

# Colours (disabled when not writing to a terminal)
if [[ -t 1 ]]; then
  C_RESET=$'\033[0m'; C_GREEN=$'\033[0;32m'; C_YELLOW=$'\033[0;33m'
  C_RED=$'\033[0;31m'; C_BLUE=$'\033[0;34m'; C_BOLD=$'\033[1m'
else
  C_RESET=""; C_GREEN=""; C_YELLOW=""; C_RED=""; C_BLUE=""; C_BOLD=""
fi

log()  { printf '%s[alnawawi]%s %s\n' "${C_BLUE}" "${C_RESET}" "$*"; }
ok()   { printf '%s[  ok  ]%s %s\n' "${C_GREEN}" "${C_RESET}" "$*"; }
warn() { printf '%s[ warn ]%s %s\n' "${C_YELLOW}" "${C_RESET}" "$*" >&2; }
die()  { printf '%s[ fail ]%s %s\n' "${C_RED}" "${C_RESET}" "$*" >&2; exit 1; }

require_root() {
  if [[ "${EUID}" -ne 0 ]]; then
    die "This script must be run as root. Try: sudo $0 $*"
  fi
}

command_exists() { command -v "$1" >/dev/null 2>&1; }

# Load the saved deployment configuration (if present). Explicit environment
# variables passed by the caller take precedence over the file.
load_site_env() {
  if [[ -f "${ENV_FILE}" ]]; then
    # shellcheck disable=SC1090
    set -a; source "${ENV_FILE}"; set +a
  fi
  SITE_ROOT="${SITE_ROOT:-/var/www/alnawawicentre}"
  DB_NAME="${DB_NAME:-alnawawi_wp}"
  DB_USER="${DB_USER:-alnawawi_wp}"
  DB_PREFIX="${DB_PREFIX:-nw_}"
  ADMIN_EMAIL="${ADMIN_EMAIL:-admin@example.com}"
  SITE_TITLE="${SITE_TITLE:-Al Nawawi Centre}"
  SITE_TAGLINE="${SITE_TAGLINE:-Faith, knowledge and community}"
  WP_ADMIN_USER="${WP_ADMIN_USER:-alnawawi_admin}"
  BACKUP_RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-14}"
}

# Save the deployment configuration with root-only permissions.
save_site_env() {
  install -d -m 0755 "${ETC_DIR}"
  local tmp
  tmp="$(mktemp "${ETC_DIR}/site.env.XXXXXX")"
  chmod 0600 "${tmp}"
  {
    echo "# Managed by the Al Nawawi Centre deployment scripts. Root-only."
    echo "# Generated/updated: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    local var
    for var in DOMAIN ADMIN_EMAIL SITE_TITLE SITE_TAGLINE SITE_ROOT WP_ADMIN_USER \
               WP_ADMIN_EMAIL DB_NAME DB_USER DB_PASS DB_PREFIX BACKUP_RETENTION_DAYS; do
      if [[ -n "${!var+x}" ]]; then
        printf '%s=%q\n' "${var}" "${!var}"
      fi
    done
  } > "${tmp}"
  mv "${tmp}" "${ENV_FILE}"
  chown root:root "${ENV_FILE}"
  chmod 0600 "${ENV_FILE}"
}

# Run WP-CLI against the site as root (the scripts always run as root).
wp_cli() {
  wp --allow-root --path="${SITE_ROOT}" "$@"
}

detect_php_version() {
  php -r 'echo PHP_MAJOR_VERSION . "." . PHP_MINOR_VERSION;' 2>/dev/null
}

php_socket_for() {
  local ver="$1"
  local sock="/run/php/php${ver}-fpm.sock"
  if [[ -S "${sock}" ]]; then echo "${sock}"; return 0; fi
  # Fall back to whatever socket the installed php-fpm pool defines.
  sock="$(find /run/php -maxdepth 1 -type s -name 'php*-fpm.sock' 2>/dev/null | sort | head -n1 || true)"
  [[ -n "${sock}" ]] && echo "${sock}" || echo "/run/php/php${ver}-fpm.sock"
}

generate_password() {
  # URL/DB/shell friendly: alphanumeric only, 28 chars.
  openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | head -c 28
}

cert_exists() {
  local domain="${1:-${DOMAIN:-}}"
  [[ -n "${domain}" && -s "/etc/letsencrypt/live/${domain}/fullchain.pem" && -s "/etc/letsencrypt/live/${domain}/privkey.pem" ]]
}

url_host() {
  local url="$1"
  url="${url#*://}"
  url="${url%%/*}"
  url="${url##*@}"
  url="${url%%:*}"
  echo "${url}"
}

url_scheme() {
  local url="$1"
  if [[ "${url}" == https://* ]]; then echo "https"; else echo "http"; fi
}

server_public_ip() {
  local ip=""
  ip="$(curl -4 -fsS --max-time 8 https://api.ipify.org 2>/dev/null || true)"
  if [[ -z "${ip}" ]]; then
    ip="$(curl -4 -fsS --max-time 8 https://ifconfig.me/ip 2>/dev/null || true)"
  fi
  if [[ -z "${ip}" ]]; then
    ip="$(hostname -I 2>/dev/null | awk '{print $1}')"
  fi
  echo "${ip}"
}

domain_resolves_to_server() {
  local domain="$1"
  local server_ip resolved
  server_ip="$(server_public_ip)"
  resolved="$(getent ahostsv4 "${domain}" 2>/dev/null | awk '{print $1}' | sort -u | tr '\n' ' ' || true)"
  [[ -n "${resolved}" ]] || return 1
  [[ " ${resolved} " == *" ${server_ip} "* ]]
}

# Render the nginx site config from the template. Uses an HTTPS server block
# only when a certificate for the domain already exists.
render_nginx_config() {
  local domain="${DOMAIN:?DOMAIN must be set}"
  local php_ver php_sock scheme
  php_ver="$(detect_php_version)"
  [[ -n "${php_ver}" ]] || die "PHP is not installed yet."
  php_sock="$(php_socket_for "${php_ver}")"

  install -d -m 0755 "${LETSENCRYPT_WEBROOT}/.well-known/acme-challenge"

  local tpl="${TEMPLATES_DIR}/nginx-site.conf.tpl"
  local tmp
  tmp="$(mktemp /tmp/alnawawi-nginx.XXXXXX)"

  if cert_exists "${domain}"; then
    # HTTPS template
    sed -e "s|__DOMAIN__|${domain}|g" \
        -e "s|__SITE_ROOT__|${SITE_ROOT}|g" \
        -e "s|__PHP_SOCK__|${php_sock}|g" \
        -e "s|__LETSENCRYPT_WEBROOT__|${LETSENCRYPT_WEBROOT}|g" \
        "${TEMPLATES_DIR}/nginx-site-ssl.conf.tpl" > "${tmp}"
    ok "Nginx config rendered with HTTPS for ${domain}"
  else
    sed -e "s|__DOMAIN__|${domain}|g" \
        -e "s|__SITE_ROOT__|${SITE_ROOT}|g" \
        -e "s|__PHP_SOCK__|${php_sock}|g" \
        -e "s|__LETSENCRYPT_WEBROOT__|${LETSENCRYPT_WEBROOT}|g" \
        "${tpl}" > "${tmp}"
    ok "Nginx config rendered (HTTP only) for ${domain}"
  fi

  install -m 0644 "${tmp}" "${NGINX_SITE_AVAILABLE}"
  rm -f "${tmp}"
  ln -sfn "${NGINX_SITE_AVAILABLE}" "${NGINX_SITE_ENABLED}"
  rm -f /etc/nginx/sites-enabled/default

  nginx -t >/dev/null 2>&1 || { nginx -t; die "Nginx configuration test failed."; }
  systemctl reload nginx
}

# Issue/renew a Let's Encrypt certificate using the webroot method.
# Returns 0 if a certificate exists afterwards, 1 if it could not be issued
# (for example, DNS is not pointing at this server yet).
ensure_certificate() {
  local domain="${DOMAIN:?DOMAIN must be set}"
  local email="${ADMIN_EMAIL:-admin@example.com}"

  if [[ "${SKIP_CERTBOT:-0}" == "1" ]]; then
    warn "SKIP_CERTBOT=1 - skipping Let's Encrypt certificate issuance."
    return 1
  fi
  if cert_exists "${domain}"; then
    ok "TLS certificate already exists for ${domain}."
    return 0
  fi
  if ! domain_resolves_to_server "${domain}"; then
    warn "DNS for ${domain} does not point to this server ($(server_public_ip))."
    warn "Create an A record for ${domain} -> $(server_public_ip), wait for DNS to propagate,"
    warn "then re-run: sudo /opt/alnawawicentre/infra/change-domain.sh ${domain}"
    return 1
  fi

  log "Requesting Let's Encrypt certificate for ${domain} ..."
  install -d -m 0755 "${LETSENCRYPT_WEBROOT}/.well-known/acme-challenge"
  if certbot certonly --non-interactive --agree-tos --no-eff-email \
       --email "${email}" --webroot --webroot-path "${LETSENCRYPT_WEBROOT}" \
       --domains "${domain}" --keep-until-expiring >/tmp/alnawawi-certbot.log 2>&1; then
    ok "TLS certificate issued for ${domain}."
    return 0
  fi
  warn "Certbot failed. Last log lines:"
  tail -n 20 /tmp/alnawawi-certbot.log >&2 || true
  return 1
}

service_is_active() {
  systemctl is-active --quiet "$1" 2>/dev/null
}
