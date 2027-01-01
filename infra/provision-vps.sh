#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - VPS provisioner (Debian 12/13, Ubuntu 22.04/24.04)
# =============================================================================
# Sets up a complete, hardened WordPress stack from a blank server:
#   Nginx + PHP-FPM + MariaDB + Certbot (Let's Encrypt) + UFW + fail2ban +
#   WP-CLI + automated daily backups, then installs WordPress and the site.
#
# The script is idempotent: it is safe to run again on an already provisioned
# server (it will not wipe the website or database).
#
# Usage (as root or via sudo):
#   sudo DOMAIN=example.com ADMIN_EMAIL=you@example.com ./infra/provision-vps.sh
# or put the values in <repo>/.env first (see .env.example).
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

require_root "$@"

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
if [[ -f "${ENV_FILE}" ]]; then
  load_site_env
elif [[ -f "${REPO_DIR}/.env" ]]; then
  log "Loading configuration from ${REPO_DIR}/.env"
  set -a
  # shellcheck disable=SC1091
  source "${REPO_DIR}/.env"
  set +a
  load_site_env
else
  load_site_env
fi

: "${DOMAIN:?DOMAIN is required. Set it in ${REPO_DIR}/.env or pass DOMAIN=example.com}"
: "${ADMIN_EMAIL:?ADMIN_EMAIL is required. Set it in ${REPO_DIR}/.env or pass ADMIN_EMAIL=you@example.com}"

[[ "${DOMAIN}" =~ ^[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?$ ]] || die "DOMAIN '${DOMAIN}' is not a valid hostname."
[[ "${ADMIN_EMAIL}" == *@*.* ]] || die "ADMIN_EMAIL '${ADMIN_EMAIL}' does not look like an email address."
[[ "${SITE_ROOT}" == /var/www/* ]] || die "SITE_ROOT must live under /var/www (got '${SITE_ROOT}')."

export DEBIAN_FRONTEND=noninteractive
export NEEDRESTART_MODE=a

# -----------------------------------------------------------------------------
# 1. Operating system check
# -----------------------------------------------------------------------------
if [[ ! -r /etc/os-release ]]; then
  die "Cannot read /etc/os-release - unsupported operating system."
fi
# shellcheck disable=SC1091
source /etc/os-release
case "${ID}" in
  debian)
    [[ "${VERSION_ID}" == "12" || "${VERSION_ID}" == "13" ]] || warn "Tested on Debian 12/13, continuing on Debian ${VERSION_ID}."
    ;;
  ubuntu)
    [[ "${VERSION_ID}" == "22.04" || "${VERSION_ID}" == "24.04" ]] || warn "Tested on Ubuntu 22.04/24.04, continuing on Ubuntu ${VERSION_ID}."
    ;;
  *)
    die "Unsupported OS '${ID}'. This script supports Debian 12/13 and Ubuntu 22.04/24.04."
    ;;
esac
log "Provisioning on ${PRETTY_NAME} (${VERSION_CODENAME}) for ${DOMAIN}"

# -----------------------------------------------------------------------------
# 2. System packages
# -----------------------------------------------------------------------------
log "Installing system packages (this can take a few minutes on a fresh server) ..."
apt-get update -qq
apt-get install -y -qq --no-install-recommends \
  ca-certificates curl git unzip rsync tar openssl cron logrotate \
  nginx mariadb-server mariadb-client \
  php-fpm php-cli php-mysql php-curl php-gd php-intl php-mbstring php-xml php-zip php-bcmath \
  certbot python3-certbot-nginx \
  ufw fail2ban unattended-upgrades
ok "Packages installed."

PHP_VER="$(detect_php_version)"
[[ -n "${PHP_VER}" ]] || die "PHP installation could not be detected."
PHP_FPM_SERVICE="php${PHP_VER}-fpm"
log "Detected PHP ${PHP_VER} (${PHP_FPM_SERVICE})"

# -----------------------------------------------------------------------------
# 3. PHP configuration
# -----------------------------------------------------------------------------
install -m 0644 "${TEMPLATES_DIR}/99-alnawawi.ini" "/etc/php/${PHP_VER}/fpm/conf.d/99-alnawawi.ini"
install -m 0644 "${TEMPLATES_DIR}/99-alnawawi.ini" "/etc/php/${PHP_VER}/cli/conf.d/99-alnawawi.ini"
touch /var/log/php_errors.log
chown www-data:adm /var/log/php_errors.log
chmod 0640 /var/log/php_errors.log
cat > /etc/logrotate.d/alnawawi-php <<'EOF'
/var/log/php_errors.log {
    weekly
    rotate 8
    missingok
    notifempty
    compress
    delaycompress
    create 0640 www-data adm
}
EOF
ok "PHP tuned (uploads 128M, memory 256M, OPcache, errors logged only)."

# -----------------------------------------------------------------------------
# 4. Nginx global hardening
# -----------------------------------------------------------------------------
install -m 0644 "${TEMPLATES_DIR}/nginx-alnawawi.conf" /etc/nginx/conf.d/alnawawi.conf
ok "Nginx global configuration installed."

# -----------------------------------------------------------------------------
# 5. Services
# -----------------------------------------------------------------------------
systemctl enable --now nginx >/dev/null
systemctl enable --now mariadb >/dev/null
systemctl enable --now "${PHP_FPM_SERVICE}" >/dev/null
systemctl enable --now fail2ban >/dev/null
systemctl enable --now cron >/dev/null
ok "Services enabled and running."

# -----------------------------------------------------------------------------
# 6. MariaDB database and application user
# -----------------------------------------------------------------------------
if [[ -z "${DB_PASS:-}" ]]; then
  DB_PASS="$(generate_password)"
fi
# Basic sanity check to keep the SQL quoting below safe.
[[ "${DB_PASS}" =~ ^[A-Za-z0-9]+$ ]] || die "DB_PASS must be alphanumeric."
[[ "${DB_NAME}" =~ ^[A-Za-z0-9_]+$ ]] || die "DB_NAME must contain only letters, digits and underscores."
[[ "${DB_USER}" =~ ^[A-Za-z0-9_]+$ ]] || die "DB_USER must contain only letters, digits and underscores."

log "Ensuring database '${DB_NAME}' and user '${DB_USER}' exist ..."
mariadb --protocol=socket -uroot <<SQL
CREATE DATABASE IF NOT EXISTS \`${DB_NAME}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '${DB_USER}'@'localhost' IDENTIFIED BY '${DB_PASS}';
ALTER USER '${DB_USER}'@'localhost' IDENTIFIED BY '${DB_PASS}';
GRANT ALL PRIVILEGES ON \`${DB_NAME}\`.* TO '${DB_USER}'@'localhost';
DELETE FROM mysql.global_priv WHERE User='';
DROP DATABASE IF EXISTS test;
FLUSH PRIVILEGES;
SQL
ok "Database ready."

# Persist configuration before anything else uses it.
WP_ADMIN_EMAIL="${WP_ADMIN_EMAIL:-${ADMIN_EMAIL}}"
save_site_env

# -----------------------------------------------------------------------------
# 7. Firewall (UFW)
# -----------------------------------------------------------------------------
if command_exists ufw; then
  ufw allow OpenSSH >/dev/null
  ufw allow 'Nginx Full' >/dev/null
  ufw --force enable >/dev/null
  ok "Firewall enabled: SSH, HTTP (80) and HTTPS (443) allowed."
fi

# -----------------------------------------------------------------------------
# 8. fail2ban
# -----------------------------------------------------------------------------
install -m 0644 "${TEMPLATES_DIR}/fail2ban-alnawawi.local" /etc/fail2ban/jail.d/alnawawi.local
# The access log may not exist until nginx has served a request.
touch /var/log/nginx/alnawawi.access.log /var/log/nginx/alnawawi.error.log
chown www-data:adm /var/log/nginx/alnawawi.access.log /var/log/nginx/alnawawi.error.log
chmod 0640 /var/log/nginx/alnawawi.access.log /var/log/nginx/alnawawi.error.log
systemctl restart fail2ban
ok "fail2ban configured (SSH, nginx auth and bot-search jails)."

# -----------------------------------------------------------------------------
# 9. Automatic security updates
# -----------------------------------------------------------------------------
cat > /etc/apt/apt.conf.d/20auto-upgrades <<'EOF'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
APT::Periodic::AutocleanInterval "7";
EOF
systemctl enable --now unattended-upgrades >/dev/null 2>&1 || true
ok "Automatic security updates enabled."

# -----------------------------------------------------------------------------
# 10. WP-CLI
# -----------------------------------------------------------------------------
install_wp_cli() {
  if command_exists wp && wp --allow-root --version >/dev/null 2>&1; then
    ok "WP-CLI already installed ($(wp --allow-root --version))."
    return 0
  fi
  log "Installing WP-CLI ..."
  local tmp
  tmp="$(mktemp -d)"
  curl -fsSL --retry 3 -o "${tmp}/wp-cli.phar" https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar
  curl -fsSL --retry 3 -o "${tmp}/wp-cli.phar.sha512" https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar.sha512
  local expected actual
  expected="$(tr -d '[:space:]' < "${tmp}/wp-cli.phar.sha512")"
  actual="$(sha512sum "${tmp}/wp-cli.phar" | awk '{print $1}')"
  if [[ -z "${expected}" || "${expected}" != "${actual}" ]]; then
    rm -rf "${tmp}"
    die "WP-CLI checksum verification failed."
  fi
  install -m 0755 "${tmp}/wp-cli.phar" /usr/local/bin/wp
  rm -rf "${tmp}"
  ok "WP-CLI installed ($(wp --allow-root --version))."
}
install_wp_cli

# -----------------------------------------------------------------------------
# 11. Web root, log files, Let's Encrypt webroot
# -----------------------------------------------------------------------------
install -d -m 0755 -o www-data -g www-data "${SITE_ROOT}"
install -d -m 0755 "${LETSENCRYPT_WEBROOT}/.well-known/acme-challenge"
install -d -m 0700 "${BACKUP_DIR}"
install -d -m 0755 "${ETC_DIR}"
touch /var/log/nginx/alnawawi.access.log /var/log/nginx/alnawawi.error.log
chown www-data:adm /var/log/nginx/alnawawi.access.log /var/log/nginx/alnawawi.error.log
chmod 0640 /var/log/nginx/alnawawi.access.log /var/log/nginx/alnawawi.error.log

# -----------------------------------------------------------------------------
# 12. Daily backup timer
# -----------------------------------------------------------------------------
sed "s|__REPO_DIR__|${REPO_DIR}|g" "${TEMPLATES_DIR}/alnawawi-backup.service.tpl" > /etc/systemd/system/alnawawi-backup.service
install -m 0644 "${TEMPLATES_DIR}/alnawawi-backup.timer" /etc/systemd/system/alnawawi-backup.timer
systemctl daemon-reload
systemctl enable --now alnawawi-backup.timer >/dev/null
ok "Daily backup timer enabled (03:30 UTC, keeps ${BACKUP_RETENTION_DAYS} days)."

# -----------------------------------------------------------------------------
# 13. Convenience commands (/usr/local/bin/alnawawi-*)
# -----------------------------------------------------------------------------
install_wrapper() {
  local name="$1" target="$2" needs_root="${3:-yes}"
  local dest="/usr/local/bin/${name}"
  if [[ "${needs_root}" == "yes" ]]; then
    cat > "${dest}" <<EOF
#!/usr/bin/env bash
set -euo pipefail
if [[ "\${EUID}" -ne 0 ]]; then
  exec sudo -- "\$0" "\$@"
fi
exec "${target}" "\$@"
EOF
  else
    cat > "${dest}" <<EOF
#!/usr/bin/env bash
set -euo pipefail
exec "${target}" "\$@"
EOF
  fi
  chmod 0755 "${dest}"
}
install_wrapper alnawawi-backup        "${REPO_DIR}/infra/backup.sh"
install_wrapper alnawawi-restore       "${REPO_DIR}/infra/restore.sh"
install_wrapper alnawawi-change-domain "${REPO_DIR}/infra/change-domain.sh"
install_wrapper alnawawi-deploy        "${REPO_DIR}/infra/deploy-code.sh"
install_wrapper alnawawi-update        "${REPO_DIR}/infra/update.sh"
install_wrapper alnawawi-status        "${REPO_DIR}/infra/status.sh" yes
ok "Commands installed: alnawawi-backup, alnawawi-restore, alnawawi-change-domain, alnawawi-deploy, alnawawi-update, alnawawi-status"

# -----------------------------------------------------------------------------
# 14. WordPress + site
# -----------------------------------------------------------------------------
if [[ "${SKIP_WORDPRESS:-0}" == "1" ]]; then
  log "SKIP_WORDPRESS=1 - skipping WordPress installation."
else
  "${INFRA_DIR}/deploy-wordpress.sh"
fi

# -----------------------------------------------------------------------------
# 15. Summary
# -----------------------------------------------------------------------------
echo
printf '%s=====================================================================%s\n' "${C_GREEN}" "${C_RESET}"
printf '%s  Al Nawawi Centre - provisioned successfully%s\n' "${C_BOLD}" "${C_RESET}"
printf '%s=====================================================================%s\n' "${C_GREEN}" "${C_RESET}"
echo "  Website      : $(cert_exists "${DOMAIN}" && echo "https://${DOMAIN}" || echo "http://${DOMAIN}")"
echo "  WP admin     : $(cert_exists "${DOMAIN}" && echo "https://${DOMAIN}" || echo "http://${DOMAIN}")/wp-admin/"
echo "  Admin user   : ${WP_ADMIN_USER}"
echo "  Credentials  : ${CREDENTIALS_FILE} (root copy: ${ROOT_CREDENTIALS_FILE})"
echo "  Site files   : ${SITE_ROOT}"
echo "  Configuration: ${ENV_FILE}"
echo "  Backups      : ${BACKUP_DIR}"
echo
echo "  Next steps:"
echo "    - Log in to wp-admin and change the admin password."
echo "    - Fill in Centre Settings (address, phone, email, optional prayer times)."
echo "    - Run 'alnawawi-backup' after making changes; see docs/CUSTOMER-HANDOVER.md."
echo
