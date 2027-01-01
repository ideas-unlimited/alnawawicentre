#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - seed starter content (pages, options, permalinks)
# =============================================================================
# Idempotent: existing pages are left untouched unless SEED_FORCE=1 is set.
# Usage: sudo SEED_FORCE=1 ./infra/seed-content.sh   # overwrite starter pages
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

require_root "$@"
load_site_env

[[ -f "${SITE_ROOT}/wp-load.php" ]] || die "WordPress is not installed yet."

log "Seeding starter content (SEED_FORCE=${SEED_FORCE:-0}) ..."
SEED_FORCE="${SEED_FORCE:-0}" wp_cli eval-file "${INFRA_DIR}/seed-content.php"
ok "Starter content seeded."
