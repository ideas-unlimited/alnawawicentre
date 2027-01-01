#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - install or update WordPress and the site
# =============================================================================
# - Downloads WordPress core on first run
# - Creates wp-config.php with unique salts and sensible defaults
# - Installs WordPress (first run only) and writes the admin credentials file
# - Deploys the custom theme + companion plugin from this repository
# - Seeds starter pages / options (never overwrites existing pages unless
#   SEED_FORCE=1 is set)
# - Requests a TLS certificate when DNS is ready and switches the site to HTTPS
#
# Safe to re-run. Must be run as root.
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

require_root "$@"

if [[ ! -f "${ENV_FILE}" && -f "${REPO_DIR}/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "${REPO_DIR}/.env"
  set +a
fi
load_site_env

: "${DOMAIN:?DOMAIN is required}"
: "${ADMIN_EMAIL:?ADMIN_EMAIL is required}"
: "${DB_PASS:?DB_PASS is required - run provision-vps.sh first}"

WP_LOCALE="${WP_LOCALE:-en_GB}"
WP_ENV_TYPE="${WP_ENV_TYPE:-production}"

log "Deploying WordPress to ${SITE_ROOT} for ${DOMAIN}"

# -----------------------------------------------------------------------------
# 1. WordPress core files
# -----------------------------------------------------------------------------
if [[ ! -f "${SITE_ROOT}/wp-load.php" ]]; then
  log "Downloading WordPress core (${WP_LOCALE}) ..."
  install -d -m 0755 -o www-data -g www-data "${SITE_ROOT}"
  if ! wp_cli core download --locale="${WP_LOCALE}" 2>/dev/null; then
    warn "Locale download failed, falling back to en_US."
    wp_cli core download --locale=en_US
  fi
  ok "WordPress core downloaded."
else
  ok "WordPress core already present."
fi
chown -R www-data:www-data "${SITE_ROOT}"

# -----------------------------------------------------------------------------
# 2. wp-config.php
# -----------------------------------------------------------------------------
if [[ ! -f "${SITE_ROOT}/wp-config.php" ]]; then
  log "Creating wp-config.php ..."
  wp_cli config create \
    --dbname="${DB_NAME}" \
    --dbuser="${DB_USER}" \
    --dbpass="${DB_PASS}" \
    --dbhost="localhost" \
    --dbprefix="${DB_PREFIX}" \
    --dbcharset="utf8mb4" \
    --dbcollate="utf8mb4_unicode_ci" \
    --skip-check >/dev/null
  wp_cli config set WP_DEBUG false --raw --type=constant >/dev/null
  wp_cli config set WP_DEBUG_DISPLAY false --raw --type=constant >/dev/null
  wp_cli config set WP_DEBUG_LOG false --raw --type=constant >/dev/null
  wp_cli config set DISALLOW_FILE_EDIT true --raw --type=constant >/dev/null
  wp_cli config set FS_METHOD direct --type=constant >/dev/null
  wp_cli config set WP_MEMORY_LIMIT 256M --type=constant >/dev/null
  wp_cli config set WP_MAX_MEMORY_LIMIT 512M --type=constant >/dev/null
  wp_cli config set WP_ENVIRONMENT_TYPE "${WP_ENV_TYPE}" --type=constant >/dev/null
  wp_cli config set WP_POST_REVISIONS 20 --raw --type=constant >/dev/null
  wp_cli config shuffle-salts >/dev/null
  chown www-data:www-data "${SITE_ROOT}/wp-config.php"
  chmod 0640 "${SITE_ROOT}/wp-config.php"
  ok "wp-config.php created."
else
  ok "wp-config.php already exists (left untouched)."
fi

# -----------------------------------------------------------------------------
# 3. WordPress installation (first run only)
# -----------------------------------------------------------------------------
write_credentials() {
  local scheme="http"
  cert_exists "${DOMAIN}" && scheme="https"
  local site_url="${scheme}://${DOMAIN}"
  local content
  content="$(cat <<EOF
Al Nawawi Centre - WordPress credentials
Generated: $(date -u +%Y-%m-%dT%H:%M:%SZ)

Website        : ${site_url}
Admin login    : ${site_url}/wp-admin/
Username       : ${WP_ADMIN_USER}
Password       : ${WP_ADMIN_PASSWORD}

IMPORTANT
- Change this password after your first login (Users -> Profile).
- Keep this file private; do not email or commit it to git.
- Database credentials live in ${ENV_FILE} (root only).
EOF
)"
  printf '%s\n' "${content}" > "${ROOT_CREDENTIALS_FILE}"
  chmod 0600 "${ROOT_CREDENTIALS_FILE}"
  chown root:root "${ROOT_CREDENTIALS_FILE}"
  if id adminuser >/dev/null 2>&1; then
    printf '%s\n' "${content}" > "${CREDENTIALS_FILE}"
    chown adminuser:adminuser "${CREDENTIALS_FILE}"
    chmod 0600 "${CREDENTIALS_FILE}"
  fi
  ok "Admin credentials written to ${CREDENTIALS_FILE} and ${ROOT_CREDENTIALS_FILE}"
}

if ! wp_cli core is-installed 2>/dev/null; then
  if [[ -z "${WP_ADMIN_PASSWORD:-}" ]]; then
    WP_ADMIN_PASSWORD="$(openssl rand -base64 32 | tr -dc 'A-Za-z0-9' | head -c 20)"
  fi
  SCHEME="http"
  cert_exists "${DOMAIN}" && SCHEME="https"
  log "Installing WordPress at ${SCHEME}://${DOMAIN} ..."
  wp_cli core install \
    --url="${SCHEME}://${DOMAIN}" \
    --title="${SITE_TITLE}" \
    --admin_user="${WP_ADMIN_USER}" \
    --admin_password="${WP_ADMIN_PASSWORD}" \
    --admin_email="${ADMIN_EMAIL}" \
    --skip-email >/dev/null
  save_site_env
  write_credentials
  ok "WordPress installed."
else
  ok "WordPress is already installed."
  # Keep a credentials file available for handover even on re-runs.
  if [[ ! -f "${CREDENTIALS_FILE}" && -n "${WP_ADMIN_PASSWORD:-}" ]]; then
    write_credentials
  fi
fi

# -----------------------------------------------------------------------------
# 4. Custom theme + companion plugin from this repository
# -----------------------------------------------------------------------------
"${INFRA_DIR}/deploy-code.sh"

# -----------------------------------------------------------------------------
# 5. Starter content (idempotent - existing pages are left alone)
# -----------------------------------------------------------------------------
"${INFRA_DIR}/seed-content.sh"

# -----------------------------------------------------------------------------
# 6. Housekeeping: remove bundled demo plugins, install migration helper
# -----------------------------------------------------------------------------
for plugin in hello akismet; do
  if wp_cli plugin is-installed "${plugin}" 2>/dev/null; then
    wp_cli plugin delete "${plugin}" >/dev/null
  fi
done

if ! wp_cli plugin is-installed all-in-one-wp-migration 2>/dev/null; then
  log "Installing All-in-One WP Migration (for no-code moving to shared hosting) ..."
  if wp_cli plugin install all-in-one-wp-migration --activate >/dev/null 2>&1; then
    ok "All-in-One WP Migration installed and active."
  else
    warn "Could not install All-in-One WP Migration right now (optional)."
  fi
fi

# -----------------------------------------------------------------------------
# 7. Domain, nginx and HTTPS
# -----------------------------------------------------------------------------
"${INFRA_DIR}/change-domain.sh" "${DOMAIN}" || warn "HTTPS setup incomplete - see messages above. The site is available over HTTP."

# Final permissions pass
chown -R www-data:www-data "${SITE_ROOT}"
ok "WordPress deployment complete."
