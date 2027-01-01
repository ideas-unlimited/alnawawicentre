#!/usr/bin/env bash
# =============================================================================
# Al Nawawi Centre - update code from the git repository and deploy it
# =============================================================================
# Pulls the latest commit (fast-forward only) and syncs the custom theme and
# plugin into the live site. Does not change page content or the database,
# and does not run WordPress core/plugin updates (do those in wp-admin or
# with: sudo wp --allow-root --path=/var/www/alnawawicentre core update).
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

require_root "$@"

if [[ ! -d "${REPO_DIR}/.git" ]]; then
  die "${REPO_DIR} is not a git checkout. Update your files manually and run: sudo alnawawi-deploy"
fi

log "Pulling latest code in ${REPO_DIR} ..."
git -C "${REPO_DIR}" pull --ff-only

"${INFRA_DIR}/deploy-code.sh"
ok "Update applied."
