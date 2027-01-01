# Al Nawawi Centre Website

A complete, portable WordPress website for **Al Nawawi Centre** — a proposed Islamic centre and mosque in Chester Hill, Western Sydney, headed by the Grand Mufti of Australia, Professor Dr Ibrahim Abu Muhammad.

The site is built as a self-sufficient package:

- **Custom block theme (`alnawawi`)** — green & gold "Emerald Heritage" design, block templates and patterns, no page builder, no external fonts or CDN dependencies.
- **Companion plugin (`alnawawi-core`)** — **Programs manager** (add/edit/remove/reorder programs shown on the home and Programs pages), Centre settings page, contact form (saves enquiries + emails), contact details shortcode, optional prayer-times shortcode, footer navigation.
- **Real starter content** — About, Our Team, Shari'ah College, Institute for Islamic Thought, Women, Youth, FAQ, Programs (Weekly Lessons, Quran College, Junior Halaqa as editable program entries + detail pages), News & Updates, Donate, Contact, Privacy Policy and four published posts, all editable in WordPress.
- **One-command server setup and operations** — provisioning, deployment, backups, restore/migration and domain changes via scripts in `infra/`.
- **Noob-friendly handover documentation** — plain-English guides for the customer and a technical runbook for whoever maintains the site.

---

## Live testbed (Comet VPS)

| | |
|---|---|
| Website | <https://64.44.30.69.sslip.io> |
| WordPress admin | <https://64.44.30.69.sslip.io/wp-admin/> |
| Admin username | `alnawawi_admin` |
| Admin password | Stored on the VPS in `/home/adminuser/alnawawi-credentials.txt` (root copy: `/root/alnawawi-credentials.txt`) |
| Host | Comet VPS `64.44.30.69` (`adminuser`, passwordless sudo) |
| Repository on server | `/opt/alnawawicentre` |
| WordPress files | `/var/www/alnawawicentre` |
| Server config | `/etc/alnawawi/site.env` |
| Backups | `/var/backups/alnawawicentre` — nightly at 03:30 UTC, kept 14 days |

> `64.44.30.69.sslip.io` is a free wildcard DNS name that points straight at the VPS IP, used as a test domain until `alnawawicentre.org.au` is pointed at the server. Search-engine indexing is intentionally off on `*.sslip.io` and enabled automatically for a real domain.

The live site is currently being used as the project **testbed**. The customer's production site is expected to live at `alnawawicentre.org.au` on any standard WordPress host.

---

## What is in this repository

```
alnawawicentre/
├── README.md                  ← you are here
├── .env.example               ← template for server/deployment settings (never commit .env)
├── infra/                     ← VPS provisioning, deployment, backup, restore, domain scripts
│   ├── lib/common.sh          ← shared helpers (env, WP-CLI, nginx, certificates)
│   ├── provision-vps.sh       ← one-command setup of a fresh Debian/Ubuntu VPS
│   ├── deploy-wordpress.sh    ← install WordPress core + config + content
│   ├── deploy-code.sh         ← deploy the custom theme and plugin
│   ├── seed-content.sh/.php   ← publish starter pages, posts, settings
│   ├── backup.sh              ← portable full backup archive + checksum
│   ├── restore.sh             ← restore a backup to any VPS + rewrite domain
│   ├── change-domain.sh       ← switch domain, issue/renew HTTPS, update URLs
│   ├── update.sh              ← git pull + deploy code
│   ├── status.sh              ← one-page health summary
│   └── templates/             ← nginx, PHP, fail2ban and backup systemd templates
├── wordpress/wp-content/
│   ├── themes/alnawawi/       ← custom block theme (templates, parts, patterns, style.css, theme.json)
│   └── plugins/alnawawi-core/ ← companion plugin (settings, contact form, shortcodes)
├── content/                   ← source content for starter pages and posts (editable block HTML)
├── design/                    ← design options/moodboard from the discovery phase
├── docs/
│   ├── RUNBOOK.md             ← technical operations guide (server, deploy, backup, troubleshoot)
│   ├── CUSTOMER-HANDOVER.md   ← plain-English guide for the customer
│   └── MIGRATION.md           ← moving the site to any hosting platform
└── backups/                   ← local scratch folder for backup archives (ignored by git)
```

### Portability principles

1. **Everything needed is in WordPress** — database + `wp-content` (theme, plugin, uploads) + `wp-config.php`. No server-specific hardcoding.
2. **Theme and plugin are self-contained** — no page-builder plugins, no third-party CDNs, no external font calls, no custom PHP outside the plugin.
3. **Two migration paths**:
   - **Any shared/cPanel host** → **All-in-One WP Migration** (already installed and active on the testbed): export from WP Admin → import on the new host. 512 MB free import limit; the current site is far below that.
   - **Any VPS** → `alnawawi-backup` produces `alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz` + `.sha256`; on the new server run `sudo alnawawi-restore <archive> --domain newdomain.com --email you@newdomain.com`. Full instructions in [docs/MIGRATION.md](docs/MIGRATION.md).
4. **URLs are rewritten automatically** by WordPress tooling (All-in-One WP Migration) or by `change-domain.sh` (VPS path), including the custom redirects from the old site's URLs.

---

## Quick start — developer

Requirements for VPS scripts: Debian 13 / Ubuntu 24.04+ on a fresh server (root/sudo access), a domain or `sslip.io` name pointing at the server IP.

```bash
# On the server
git clone https://github.com/ideas-unlimited/alnawawicentre.git /opt/alnawawicentre
cd /opt/alnawawicentre
cp .env.example .env        # edit DOMAIN, ADMIN_EMAIL, etc.
sudo ./infra/provision-vps.sh
```

`provision-vps.sh` is idempotent and will:

1. Install nginx, PHP 8.4 FPM, MariaDB, certbot, ufw, fail2ban, unattended-upgrades, WP-CLI, rsync.
2. Create the database and `/etc/alnawawi/site.env`.
3. Configure the firewall (22, 80, 443) and fail2ban.
4. Configure nginx (with security headers, login rate limiting, denied XML-RPC and uploads PHP), HTTPS via Let's Encrypt, and renewal.
5. Install WordPress core, `wp-config.php`, the custom theme and plugin, and starter content.
6. Install **All-in-One WP Migration** for shared-host portability.
7. Set up the nightly backup systemd timer and install the `alnawawi-*` helper commands in `/usr/local/bin`.

On the testbed, helper commands are available to the admin user (passwordless sudo):

| Command | What it does |
|---|---|
| `sudo alnawawi-status` | Health summary (services, HTTPS expiry, WordPress, disk, latest backups) |
| `sudo alnawawi-backup` | Create a full portable backup archive + `.sha256` |
| `sudo alnawawi-update` | Pull latest code from GitHub and deploy theme + plugin |
| `sudo alnawawi-deploy` | Deploy theme + plugin from `/opt/alnawawicentre` without git pull |
| `sudo alnawawi-change-domain NEW_DOMAIN` | Switch domain, rewrite URLs and request/renew HTTPS |
| `sudo alnawawi-restore <backup.tar.gz> [--domain NEW] [--email EMAIL]` | Restore a backup to this or a fresh server |

---

## Editing the site

- **Content** — log in to WordPress and edit Pages, Posts, Media and menus. Every page is built from standard core blocks and is safe to edit by non-technical users. See [docs/CUSTOMER-HANDOVER.md](docs/CUSTOMER-HANDOVER.md).
- **Theme / plugin code** — edit in `wordpress/wp-content/...` in this repo, commit, push, then on the VPS run `sudo alnawawi-update`.
- **Starter content** — update `content/pages/*.html` and `content/posts/*.html`, then run `sudo env SEED_FORCE=1 /opt/alnawawicentre/infra/seed-content.sh` to overwrite seeded pages/posts (use with care on a live site — it overwrites those pages).
- **Programs** — WP Admin → **Al Nawawi Centre → Programs**. Add, edit, remove or reorder program cards; each has a short description, optional link URL/text and display order. Program cards on the home page and Programs page update automatically. See **Al Nawawi Centre → Programs** and the customer guide.
- **Centre details** — WP Admin → **Al Nawawi Centre** (address, phone, email, optional prayer times). Contact details appear in the footer and on the Contact page.

---

## Backups and recovery

- Automatic nightly backup via `alnawawi-backup.timer` (03:30 UTC, 14-day retention) to `/var/backups/alnawawicentre`.
- Manual backup any time: `sudo alnawawi-backup`.
- Each archive is self-contained: `manifest.txt`, `database.sql`, `files/wp-content`, `wp-config.php`, plus a `.sha256` checksum.
- Restore on the same or a fresh VPS: `sudo alnawawi-restore /path/to/alnawawi-backup-*.tar.gz --domain newdomain.com --email you@newdomain.com`.
- Shared-host migration: **All-in-One WP Migration** (see [docs/MIGRATION.md](docs/MIGRATION.md)).

---

## Documentation

- **[docs/CUSTOMER-HANDOVER.md](docs/CUSTOMER-HANDOVER.md)** — start here if you are the site owner: logging in, editing pages, adding news, reading enquiries, making a backup, moving to a new host.
- **[docs/RUNBOOK.md](docs/RUNBOOK.md)** — day-to-day technical operations on the VPS.
- **[docs/MIGRATION.md](docs/MIGRATION.md)** — moving to shared hosting, cPanel, or another VPS, and the production cutover checklist for `alnawawicentre.org.au`.

---

## Content sources and credits

Content in this repository is based on the public material of Al Nawawi Centre (<https://alnawawicentre.org.au>) and `design/theme-options.html`, adapted for the new site. Program registration links (Google Forms) and WhatsApp group links point to the Centre's existing registration channels. The bank details shown on the Donate page are those published by the Centre via Salsabeel Care Limited.

If you are taking over maintenance: review `content/pages/donate.html` and `docs/CUSTOMER-HANDOVER.md` with the client before go-live to confirm bank details, contact email, registration links and any program timetables are current.
