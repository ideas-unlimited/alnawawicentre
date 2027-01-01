#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - one-page health summary
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

if [[ -f "${ENV_FILE}" ]]; then
  load_site_env
fi

echo "Al Nawawi Centre - status"
echo "=========================="
if [[ -f "${ENV_FILE}" ]]; then
  echo "Domain        : ${DOMAIN:-not set}"
  echo "Site root     : ${SITE_ROOT}"
  if cert_exists "${DOMAIN:-}"; then
    CERT_END="$(openssl x509 -enddate -noout -in "/etc/letsencrypt/live/${DOMAIN}/cert.pem" 2>/dev/null | cut -d= -f2- || true)"
    echo "HTTPS         : yes (certificate valid until ${CERT_END:-unknown})"
  else
    echo "HTTPS         : no certificate installed yet"
  fi
else
  echo "Configuration : ${ENV_FILE} not found (has provision-vps.sh been run?)"
fi
echo

echo "Services"
for svc in nginx mariadb fail2ban cron alnawawi-backup.timer; do
  if systemctl is-active --quiet "${svc}" 2>/dev/null; then
    echo "  ${svc}: running"
  else
    echo "  ${svc}: NOT running"
  fi
done
if command_exists php; then
  PHP_VER="$(detect_php_version)"
  if systemctl is-active --quiet "php${PHP_VER}-fpm" 2>/dev/null; then
    echo "  php${PHP_VER}-fpm: running"
  else
    echo "  php${PHP_VER}-fpm: NOT running"
  fi
fi
echo

if command_exists wp && [[ -f "${SITE_ROOT}/wp-load.php" ]] && wp_cli core is-installed 2>/dev/null; then
  echo "WordPress"
  echo "  Version : $(wp_cli core version 2>/dev/null)"
  echo "  Site URL: $(wp_cli option get home 2>/dev/null)"
  echo "  Theme   : $(wp_cli theme list --status=active --field=name 2>/dev/null | head -n1)"
  echo "  Plugin  : $(wp_cli plugin list --status=active --field=name 2>/dev/null | paste -sd', ' -)"
else
  echo "WordPress: not installed"
fi
echo

echo "System"
echo "  Disk    : $(df -h / | awk 'NR==2 {print $3 " used of " $2 " (" $5 ")"}')"
echo "  Memory  : $(free -h | awk '/^Mem:/ {print $3 " used of " $2}')"
echo "  Uptime  : $(uptime -p 2>/dev/null || uptime)"
echo

echo "Latest backups"
if [[ -d "${BACKUP_DIR}" ]]; then
  ls -1t "${BACKUP_DIR}"/alnawawi-backup-*.tar.gz 2>/dev/null | head -n 5 | while read -r f; do
    echo "  $(basename "${f}") ($(du -h "${f}" | awk '{print $1}'))"
  done
  if ! ls "${BACKUP_DIR}"/alnawawi-backup-*.tar.gz >/dev/null 2>&1; then
    echo "  (no backups yet - run: sudo alnawawi-backup)"
  fi
else
  echo "  (no backup directory yet)"
fi
echo

echo "Useful commands"
echo "  sudo alnawawi-backup                       create a full portable backup"
echo "  sudo alnawawi-status                       show this summary"
echo "  sudo alnawawi-change-domain NEW_DOMAIN     switch domain / enable HTTPS"
echo "  sudo alnawawi-update                       pull latest code from git and deploy"
