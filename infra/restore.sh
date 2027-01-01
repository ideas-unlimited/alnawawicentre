#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - restore a backup onto a new (or existing) VPS
# =============================================================================
# Usage:
#   sudo alnawawi-restore /path/to/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz \
#        --domain newdomain.com --email admin@newdomain.com
#
# What it does:
#   1. Provisions the base stack (nginx, PHP, MariaDB, WP-CLI, firewall) if
#      it is not already present.
#   2. Verifies the backup checksum and extracts the archive.
#   3. Installs the same WordPress core version, imports the database and
#      restores wp-content (uploads, themes, plugins).
#   4. Rewrites all URLs to the new domain and requests a TLS certificate
#      via change-domain.sh.
#
# Works for both disaster recovery on the same server and migration to a
# brand-new server. The existing WordPress admin password is preserved from
# the backup database.
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

require_root "$@"

BACKUP_FILE=""
NEW_DOMAIN=""
NEW_EMAIL=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --domain) NEW_DOMAIN="${2:-}"; shift 2 ;;
    --email)  NEW_EMAIL="${2:-}"; shift 2 ;;
    -h|--help)
      sed -n '2,24p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    -*)
      die "Unknown option: $1"
      ;;
    *)
      [[ -z "${BACKUP_FILE}" ]] || die "Only one backup file may be given."
      BACKUP_FILE="$1"; shift
      ;;
  esac
done

[[ -n "${BACKUP_FILE}" ]] || die "Usage: sudo $0 /path/to/alnawawi-backup-*.tar.gz [--domain DOMAIN] [--email EMAIL]"
[[ -f "${BACKUP_FILE}" ]] || die "Backup file not found: ${BACKUP_FILE}"

# Make the path absolute before we start changing directories or running sudo.
BACKUP_FILE="$(cd "$(dirname "${BACKUP_FILE}")" && pwd)/$(basename "${BACKUP_FILE}")"

# -----------------------------------------------------------------------------
# 1. Base stack check / provisioning
# -----------------------------------------------------------------------------
STACK_READY=1
for bin in nginx wp php mariadb mysqldump; do
  command_exists "${bin}" || STACK_READY=0
done
[[ -f "${ENV_FILE}" ]] || STACK_READY=0

if [[ "${STACK_READY}" != "1" ]]; then
  log "Base stack not found - provisioning the server first ..."
  if [[ -z "${NEW_DOMAIN}" ]]; then
    if [[ -f "${REPO_DIR}/.env" ]]; then
      # shellcheck disable=SC1091
      set -a; source "${REPO_DIR}/.env"; set +a
      NEW_DOMAIN="${DOMAIN:-}"
      NEW_EMAIL="${NEW_EMAIL:-${ADMIN_EMAIL:-}}"
    fi
  fi
  [[ -n "${NEW_DOMAIN}" ]] || die "This is a fresh server: pass --domain NEWDOMAIN [--email you@example.com]."
  NEW_EMAIL="${NEW_EMAIL:-admin@${NEW_DOMAIN}}"

  DOMAIN="${NEW_DOMAIN}" \
  ADMIN_EMAIL="${NEW_EMAIL}" \
  SKIP_WORDPRESS=1 \
  SKIP_CERTBOT=1 \
  "${INFRA_DIR}/provision-vps.sh"
fi

load_site_env
if [[ -n "${NEW_DOMAIN}" ]]; then
  NEW_DOMAIN="${NEW_DOMAIN#http://}"; NEW_DOMAIN="${NEW_DOMAIN#https://}"; NEW_DOMAIN="${NEW_DOMAIN%%/*}"
  [[ "${NEW_DOMAIN}" =~ ^[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?$ ]] || die "Invalid domain: ${NEW_DOMAIN}"
  DOMAIN="${NEW_DOMAIN}"
fi
if [[ -n "${NEW_EMAIL}" ]]; then
  [[ "${NEW_EMAIL}" == *@*.* ]] || die "Invalid email address: ${NEW_EMAIL}"
  ADMIN_EMAIL="${NEW_EMAIL}"
fi
[[ -n "${DOMAIN:-}" ]] || die "No target domain. Pass --domain or configure ${ENV_FILE}."
[[ -n "${DB_PASS:-}" ]] || die "Database credentials missing in ${ENV_FILE}. Run provision-vps.sh first."

# Remember the target values: sourcing the backup manifest below defines its
# own DOMAIN/ADMIN_EMAIL variables from the old site.
TARGET_DOMAIN="${DOMAIN}"
TARGET_ADMIN_EMAIL="${ADMIN_EMAIL}"

# -----------------------------------------------------------------------------
# 2. Verify and extract archive
# -----------------------------------------------------------------------------
SHA_FILE="${BACKUP_FILE}.sha256"
if [[ -f "${SHA_FILE}" ]]; then
  log "Verifying backup checksum ..."
  ( cd "$(dirname "${BACKUP_FILE}")" && sha256sum -c "$(basename "${SHA_FILE}")" >/dev/null ) || die "Backup checksum verification failed!"
  ok "Checksum OK."
else
  warn "No .sha256 file found next to the backup - skipping checksum verification."
fi

TMP_DIR="$(mktemp -d /var/backups/alnawawi-restore.XXXXXX)"
trap 'rm -rf "${TMP_DIR}"' EXIT
log "Extracting backup ..."
tar -xzf "${BACKUP_FILE}" -C "${TMP_DIR}"
for f in manifest.txt database.sql files/wp-content; do
  [[ -e "${TMP_DIR}/${f}" ]] || die "Invalid backup archive: missing ${f}"
done
# shellcheck disable=SC1091
source "${TMP_DIR}/manifest.txt"
: "${SITE_URL:?manifest missing SITE_URL}"
: "${WP_VERSION:=latest}"
: "${DB_PREFIX:=nw_}"
# Restore the target host settings (the manifest carries the old site's ones).
DOMAIN="${TARGET_DOMAIN}"
ADMIN_EMAIL="${TARGET_ADMIN_EMAIL:-admin@${TARGET_DOMAIN}}"
ok "Backup created ${CREATED_UTC:-unknown} (WordPress ${WP_VERSION}, site ${SITE_URL})."

# Keep config consistent with the restored database table prefix.
save_site_env

# -----------------------------------------------------------------------------
# 3. WordPress core
# -----------------------------------------------------------------------------
install -d -m 0755 -o www-data -g www-data "${SITE_ROOT}"
log "Downloading WordPress ${WP_VERSION} ..."
if [[ "${WP_VERSION}" != "latest" && "${WP_VERSION}" != "unknown" ]]; then
  if ! wp --allow-root --path="${SITE_ROOT}" core download --version="${WP_VERSION}" --locale="${WP_LOCALE:-en_US}" --force; then
    warn "Exact core version ${WP_VERSION}/locale ${WP_LOCALE:-en_US} unavailable, downloading latest en_US."
    wp --allow-root --path="${SITE_ROOT}" core download --version="${WP_VERSION}" --locale=en_US --force
  fi
else
  wp --allow-root --path="${SITE_ROOT}" core download --locale="${WP_LOCALE:-en_US}" --force
fi
chown -R www-data:www-data "${SITE_ROOT}"

# -----------------------------------------------------------------------------
# 4. wp-config.php (fresh salts, new host DB credentials, restored table prefix)
# -----------------------------------------------------------------------------
if [[ -f "${SITE_ROOT}/wp-config.php" ]]; then
  rm -f "${SITE_ROOT}/wp-config.php"
fi
wp_cli config create \
  --dbname="${DB_NAME}" --dbuser="${DB_USER}" --dbpass="${DB_PASS}" \
  --dbhost="localhost" --dbprefix="${DB_PREFIX}" \
  --dbcharset="utf8mb4" --dbcollate="utf8mb4_unicode_ci" --skip-check >/dev/null
wp_cli config set WP_DEBUG false --raw --type=constant >/dev/null
wp_cli config set WP_DEBUG_DISPLAY false --raw --type=constant >/dev/null
wp_cli config set WP_DEBUG_LOG false --raw --type=constant >/dev/null
wp_cli config set DISALLOW_FILE_EDIT true --raw --type=constant >/dev/null
wp_cli config set FS_METHOD direct --type=constant >/dev/null
wp_cli config set WP_MEMORY_LIMIT 256M --type=constant >/dev/null
wp_cli config set WP_MAX_MEMORY_LIMIT 512M --type=constant >/dev/null
wp_cli config set WP_ENVIRONMENT_TYPE production --type=constant >/dev/null
wp_cli config set WP_POST_REVISIONS 20 --raw --type=constant >/dev/null
wp_cli config shuffle-salts >/dev/null
chown www-data:www-data "${SITE_ROOT}/wp-config.php"
chmod 0640 "${SITE_ROOT}/wp-config.php"

# -----------------------------------------------------------------------------
# 5. Database import
# -----------------------------------------------------------------------------
log "Importing database ..."
wp_cli db import "${TMP_DIR}/database.sql" >/dev/null
wp_cli option update home "${SITE_URL}" >/dev/null 2>&1 || true
wp_cli option update siteurl "${SITE_URL}" >/dev/null 2>&1 || true
ok "Database imported."

# -----------------------------------------------------------------------------
# 6. Files (uploads, themes, plugins, languages)
# -----------------------------------------------------------------------------
log "Restoring wp-content ..."
rm -rf "${SITE_ROOT}/wp-content"
cp -a "${TMP_DIR}/files/wp-content" "${SITE_ROOT}/wp-content"
chown -R www-data:www-data "${SITE_ROOT}/wp-content"
find "${SITE_ROOT}/wp-content" -type d -exec chmod 0755 {} +
find "${SITE_ROOT}/wp-content" -type f -exec chmod 0644 {} +

# Keep a copy of the original wp-config for reference (server-only, root-only).
if [[ -f "${TMP_DIR}/files/wp-config.php" ]]; then
  install -m 0600 -o root -g root "${TMP_DIR}/files/wp-config.php" /root/alnawawi-restored-wp-config.php
fi
ok "Files restored."

# -----------------------------------------------------------------------------
# 7. Update admin metadata for handover documents
# -----------------------------------------------------------------------------
RESTORED_ADMINS="$(wp_cli user list --role=administrator --field=user_login 2>/dev/null | paste -sd, - || true)"
if [[ -n "${RESTORED_ADMINS}" ]]; then
  WP_ADMIN_USER="${RESTORED_ADMINS%%,*}"
  save_site_env
fi

# -----------------------------------------------------------------------------
# 8. Domain rewrite + HTTPS
# -----------------------------------------------------------------------------
log "Rewriting URLs to ${DOMAIN} and configuring HTTPS ..."
"${INFRA_DIR}/change-domain.sh" "${DOMAIN}" "${ADMIN_EMAIL}" || warn "HTTPS setup incomplete; see messages above."

wp_cli rewrite flush --hard >/dev/null 2>&1 || true
wp_cli cache flush >/dev/null 2>&1 || true

echo
ok "Restore complete."
echo "  Site URL        : $(cert_exists "${DOMAIN}" && echo "https://${DOMAIN}" || echo "http://${DOMAIN}")"
echo "  Admin URL       : $(cert_exists "${DOMAIN}" && echo "https://${DOMAIN}" || echo "http://${DOMAIN}")/wp-admin/"
echo "  Admin account(s): ${RESTORED_ADMINS:-unknown}"
echo "  Password        : unchanged from the backup. If it is unknown, reset it with:"
echo "      sudo wp --allow-root --path=${SITE_ROOT} user update ${WP_ADMIN_USER} --user_pass='NEW-STRONG-PASSWORD'"
echo
