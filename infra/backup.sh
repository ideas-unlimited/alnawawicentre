#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - portable full backup
# =============================================================================
# Creates a single self-contained archive under /var/backups/alnawawicentre:
#   alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz (+ .sha256 checksum)
#
# The archive contains:
#   manifest.txt      site URL, WordPress version, DB prefix, active theme/plugins
#   database.sql      complete WordPress database export
#   wp-config.php     copy of the configuration (for reference during recovery)
#   files/wp-content  uploads, themes, plugins (caches excluded)
#
# Restore on any new VPS with:  sudo alnawawi-restore <archive.tar.gz>
# Old backups are pruned automatically after BACKUP_RETENTION_DAYS (default 14).
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

require_root "$@"
load_site_env

LOG_FILE="/var/log/alnawawi-backup.log"
log_to_file() { printf '[%s] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >> "${LOG_FILE}" 2>/dev/null || true; }

[[ -f "${SITE_ROOT}/wp-load.php" ]] || { log_to_file "ERROR: WordPress not found at ${SITE_ROOT}"; die "WordPress is not installed at ${SITE_ROOT}."; }
wp_cli core is-installed 2>/dev/null || { log_to_file "ERROR: WordPress is not installed"; die "WordPress is not installed in the database."; }

install -d -m 0700 "${BACKUP_DIR}"
umask 077

STAMP="$(date -u +%Y%m%d-%H%M%S)"
FINAL_FILE="${BACKUP_DIR}/alnawawi-backup-${STAMP}.tar.gz"
TMP_DIR="$(mktemp -d /var/backups/alnawawi-work.XXXXXX)"
trap 'rm -rf "${TMP_DIR}"' EXIT

log "Starting backup ${STAMP} ..."

# -----------------------------------------------------------------------------
# 1. Database
# -----------------------------------------------------------------------------
log "Exporting database ..."
wp_cli db export "${TMP_DIR}/database.sql" --single-transaction --quick >/dev/null 2>"${TMP_DIR}/db-export.err" || {
  cat "${TMP_DIR}/db-export.err" >&2 || true
  log_to_file "ERROR: database export failed"
  die "Database export failed."
}
[[ -s "${TMP_DIR}/database.sql" ]] || die "Database export produced an empty file."

# -----------------------------------------------------------------------------
# 2. wp-content (uploads, themes, plugins, languages) - caches excluded
# -----------------------------------------------------------------------------
log "Copying wp-content (uploads, themes, plugins) ..."
mkdir -p "${TMP_DIR}/files"
rsync -a \
  --exclude 'cache/' \
  --exclude 'upgrade/' \
  --exclude 'upgrade-temp-backup/' \
  --exclude 'ai1wm-backups/' \
  --exclude 'debug.log' \
  --exclude '*.log' \
  --exclude '.DS_Store' \
  "${SITE_ROOT}/wp-content/" "${TMP_DIR}/files/wp-content/"

if [[ -f "${SITE_ROOT}/wp-config.php" ]]; then
  cp -p "${SITE_ROOT}/wp-config.php" "${TMP_DIR}/files/wp-config.php"
fi

# -----------------------------------------------------------------------------
# 3. Manifest (shell-sourceable KEY=value pairs)
# -----------------------------------------------------------------------------
SITE_URL="$(wp_cli option get home 2>/dev/null || echo "http://${DOMAIN}")"
WP_VERSION="$(wp_cli core version 2>/dev/null || echo unknown)"
DB_PREFIX_LIVE="$(wp_cli config get table_prefix 2>/dev/null || echo "${DB_PREFIX}")"
ACTIVE_THEME="$(wp_cli theme list --status=active --field=name 2>/dev/null | head -n1 || true)"
ACTIVE_PLUGINS="$(wp_cli plugin list --status=active --field=name 2>/dev/null | paste -sd, - || true)"
ADMIN_LOGINS="$(wp_cli user list --role=administrator --field=user_login 2>/dev/null | paste -sd, - || true)"

{
  echo "# Al Nawawi Centre backup manifest - sourceable shell variables"
  printf 'BACKUP_FORMAT=%q\n' "1"
  printf 'CREATED_UTC=%q\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf 'SITE_URL=%q\n' "${SITE_URL}"
  printf 'DOMAIN=%q\n' "$(url_host "${SITE_URL}")"
  printf 'WP_VERSION=%q\n' "${WP_VERSION}"
  printf 'WP_LOCALE=%q\n' "$(wp_cli option get WPLANG 2>/dev/null || true)"
  printf 'DB_PREFIX=%q\n' "${DB_PREFIX_LIVE}"
  printf 'ACTIVE_THEME=%q\n' "${ACTIVE_THEME}"
  printf 'ACTIVE_PLUGINS=%q\n' "${ACTIVE_PLUGINS}"
  printf 'ADMIN_LOGINS=%q\n' "${ADMIN_LOGINS}"
} > "${TMP_DIR}/manifest.txt"

# -----------------------------------------------------------------------------
# 4. Archive + checksum
# -----------------------------------------------------------------------------
log "Writing archive ..."
tar -czf "${FINAL_FILE}.partial" -C "${TMP_DIR}" manifest.txt database.sql files
mv "${FINAL_FILE}.partial" "${FINAL_FILE}"
chmod 0600 "${FINAL_FILE}"
chown root:root "${FINAL_FILE}"

( cd "${BACKUP_DIR}" && sha256sum "$(basename "${FINAL_FILE}")" > "$(basename "${FINAL_FILE}").sha256" )
chmod 0600 "${FINAL_FILE}.sha256"

# -----------------------------------------------------------------------------
# 5. Retention
# -----------------------------------------------------------------------------
RETENTION="${BACKUP_RETENTION_DAYS:-14}"
find "${BACKUP_DIR}" -maxdepth 1 -type f -name 'alnawawi-backup-*.tar.gz' -mtime +"${RETENTION}" -delete 2>/dev/null || true
# Remove orphaned checksum files
for sha in "${BACKUP_DIR}"/alnawawi-backup-*.tar.gz.sha256; do
  [[ -e "${sha}" ]] || continue
  [[ -e "${sha%.sha256}" ]] || rm -f "${sha}"
done

SIZE="$(du -h "${FINAL_FILE}" | awk '{print $1}')"
log_to_file "OK: ${FINAL_FILE} (${SIZE})"
ok "Backup complete: ${FINAL_FILE} (${SIZE})"
echo "  Checksum : ${FINAL_FILE}.sha256"
echo "  Retained : ${RETENTION} days in ${BACKUP_DIR}"
echo
echo "  To copy this backup to your computer, run this on your computer:"
echo "    scp -i <your-ssh-key> adminuser@$(server_public_ip):${FINAL_FILE} ."
