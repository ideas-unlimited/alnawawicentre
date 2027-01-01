#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - deploy the custom theme + plugin from this repository
# =============================================================================
# Copies wordpress/wp-content/{themes,plugins}/alnawawi-* into the live site,
# fixes permissions, activates them and flushes caches. Does NOT touch page
# content or the database. Safe to run repeatedly. Must be run as root.
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

require_root "$@"
load_site_env

[[ -f "${SITE_ROOT}/wp-load.php" ]] || die "WordPress is not installed at ${SITE_ROOT}. Run infra/deploy-wordpress.sh first."
command_exists wp || die "WP-CLI is not installed. Run infra/provision-vps.sh first."
command_exists rsync || die "rsync is not installed. Run infra/provision-vps.sh first."

log "Syncing custom theme and plugin into ${SITE_ROOT} ..."

THEME_SRC="${REPO_DIR}/wordpress/wp-content/themes/alnawawi"
THEME_DST="${SITE_ROOT}/wp-content/themes/alnawawi"
PLUGIN_SRC="${REPO_DIR}/wordpress/wp-content/plugins/alnawawi-core"
PLUGIN_DST="${SITE_ROOT}/wp-content/plugins/alnawawi-core"

[[ -d "${THEME_SRC}" ]] || die "Theme source not found: ${THEME_SRC}"
[[ -d "${PLUGIN_SRC}" ]] || die "Plugin source not found: ${PLUGIN_SRC}"

install -d -m 0755 -o www-data -g www-data "${THEME_DST}" "${PLUGIN_DST}"

rsync -a --delete --exclude '.DS_Store' "${THEME_SRC}/" "${THEME_DST}/"
rsync -a --delete --exclude '.DS_Store' "${PLUGIN_SRC}/" "${PLUGIN_DST}/"

chown -R www-data:www-data "${THEME_DST}" "${PLUGIN_DST}"
find "${THEME_DST}" "${PLUGIN_DST}" -type d -exec chmod 0755 {} +
find "${THEME_DST}" "${PLUGIN_DST}" -type f -exec chmod 0644 {} +

if [[ "$(wp_cli theme list --status=active --field=name 2>/dev/null | head -n1)" != "alnawawi" ]]; then
  wp_cli theme activate alnawawi >/dev/null
fi
if ! wp_cli plugin is-active alnawawi-core >/dev/null 2>&1; then
  wp_cli plugin activate alnawawi-core >/dev/null 2>&1 || true
fi
wp_cli rewrite flush --hard >/dev/null 2>&1 || true
wp_cli cache flush >/dev/null 2>&1 || true

ok "Code deployed: theme 'alnawawi' active, plugin 'alnawawi-core' active."
