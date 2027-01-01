# Al Nawawi Centre Website — Technical Runbook

For the developer/maintainer. Covers the VPS testbed, deployment workflow, backups/restore, domain changes and troubleshooting. For moving to other hosting, see [MIGRATION.md](MIGRATION.md). For the customer guide, see [CUSTOMER-HANDOVER.md](CUSTOMER-HANDOVER.md).

---

## 1. Environments and access

| Item | Value |
|---|---|
| Repository | `https://github.com/ideas-unlimited/alnawawicentre` |
| Server | Comet VPS `64.44.30.69`, user `adminuser` (passwordless sudo) |
| SSH key (workstation) | `C:\Users\Home\.ssh\comet_vps` |
| Test domain | `64.44.30.69.sslip.io` (resolves to `64.44.30.69`) |
| Site URL | `https://64.44.30.69.sslip.io` |
| Admin URL | `https://64.44.30.69.sslip.io/wp-admin/` |
| WordPress admin user | `alnawawi_admin` |
| Credentials file | `/home/adminuser/alnawawi-credentials.txt` (root copy `/root/alnawawi-credentials.txt`) |
| Repo clone on server | `/opt/alnawawicentre` (root-owned) |
| Site root | `/var/www/alnawawicentre` |
| Server config | `/etc/alnawawi/site.env` (mode 600, root) |
| Backups | `/var/backups/alnawawicentre` (mode 700, root) |
| Backup log | `/var/log/alnawawi-backup.log` |
| Nginx logs | `/var/log/nginx/alnawawi.access.log`, `/var/log/nginx/alnawawi.error.log` |
| Certificates | `/etc/letsencrypt/live/64.44.30.69.sslip.io/` |

Server stack (Debian 13 trixie): nginx 1.26, PHP 8.4 FPM, MariaDB 11.8, certbot, ufw, fail2ban, unattended-upgrades, WP-CLI 3.0.1, rsync.

### Connecting from Windows

```powershell
ssh -o BatchMode=yes -i "$env:USERPROFILE\.ssh\comet_vps" adminuser@64.44.30.69
```

When piping PowerShell here-strings into `ssh ... "bash -s"`, normalise line endings first (`-replace "`r`n","`n"`) and avoid leaving a trailing `\r` on the last line. Prefer `scp` for transferring files.

WP-CLI direct invocation:

```bash
sudo wp --allow-root --path=/var/www/alnawawicentre <command>
```

---

## 2. Repository layout and what is deployed where

| Repo path | Deployed to / purpose |
|---|---|
| `infra/` | Shell scripts and templates. Not deployed to the site; executed from `/opt/alnawawicentre/infra/`. |
| `wordpress/wp-content/themes/alnawawi/` | rsynced to `/var/www/alnawawicentre/wp-content/themes/alnawawi/` by `deploy-code.sh` |
| `wordpress/wp-content/plugins/alnawawi-core/` | rsynced to `/var/www/alnawawicentre/wp-content/plugins/alnawawi-core/` by `deploy-code.sh` |
| `content/pages/*.html`, `content/posts/*.html` | Read by `seed-content.php`; imported into the database as pages/posts |
| `design/` | Reference mockups only; not deployed |
| `docs/` | Documentation |

**Not in git (runtime / secrets):** `.env`, `/etc/alnawawi/site.env`, `wp-config.php`, uploads, database, backups. These are covered by the backup archive and by All-in-One WP Migration exports.

### Helper commands installed by `provision-vps.sh`

Wrappers live in `/usr/local/bin/alnawawi-*` and re-exec the scripts in `/opt/alnawawicentre/infra/` with sudo:

- `sudo alnawawi-backup`
- `sudo alnawawi-restore <archive> [--domain NEW] [--email EMAIL]`
- `sudo alnawawi-change-domain NEW_DOMAIN [EMAIL]`
- `sudo alnawawi-deploy`
- `sudo alnawawi-update`
- `sudo alnawawi-status`

---

## 3. Deployment workflow

### Change theme, plugin or template code

```powershell
# Local
cd C:\Git\alnawawicentre
# edit files, test in a browser
git add -A
git commit -m "Describe change"
git push origin main
```

```bash
# On the VPS
sudo alnawawi-update        # git -C /opt/alnawawicentre pull --ff-only + deploy-code.sh
sudo alnawawi-status
```

`deploy-code.sh` rsyncs theme and plugin (with `--delete`), fixes ownership (`www-data`) and permissions, activates theme/plugin if needed and flushes rewrite rules/cache. It does **not** touch database content.

### Change starter content files

`seed-content.php` is idempotent: existing seeded pages/posts are skipped unless `SEED_FORCE=1`.

```bash
sudo env SEED_FORCE=1 /opt/alnawawicentre/infra/seed-content.sh
```

`SEED_FORCE=1` overwrites the pages and posts defined in the seeder (identified by `_anw_seeded` meta) and updates Centre contact settings. It also removes seeded pages/posts that are no longer in the seeder's list (for example the old placeholder Events page and starter posts). **Do not run with `SEED_FORCE=1` on a live site after the customer has edited those pages** — their edits would be overwritten. On a live site, edit content in WordPress instead, or only add new content files.

Content files support the `{{HOME_URL}}` placeholder, replaced with the current site URL at seed time.

### Change nginx templates

Edit `infra/templates/nginx-site*.conf.tpl`, push/pull, then re-render and reload:

```bash
sudo bash -c 'source /opt/alnawawicentre/infra/lib/common.sh; load_site_env; render_nginx_config; nginx -t && systemctl reload nginx'
```

The renderer picks the HTTPS template when `/etc/letsencrypt/live/$DOMAIN/fullchain.pem` exists, otherwise the HTTP-only template.

Security hardening already in the nginx templates:

- Plain HTTP redirects to HTTPS (except ACME challenges)
- `Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`
- Login rate limiting (`limit_req` on `/wp-login.php`, zone defined in `/etc/nginx/conf.d/alnawawi.conf`)
- Deny `xmlrpc.php`, dotfiles (except `.well-known`), `wp-config.php`, readme/license/wp-cli.yml, and PHP execution under `wp-content/uploads`
- 128 MB upload limit (`client_max_body_size`)
- 301 redirects for legacy page URLs (`/our-team/` → `/about/our-team/`, `/imam-nawawi-shariah-college/`, `/nawawi-institute-for-islamic-thought/`, `/women-and-the-nawawi-centre/`, `/empowering-youth/`)

### Plugin defaults

`alnawawi-core.php` defaults prayer times blank (no invented timetable). Address/email are seeded by `seed-content.php` and editable in **WP Admin → Al Nawawi Centre**. Shortcodes:

- `[alnawawi_contact_details]` — address/email from settings
- `[alnawawi_contact_form]` — nonce + honeypot + 45s IP rate limit; saves `anw_message` (Messages menu) and best-effort `wp_mail()` to the configured email
- `[alnawawi_prayer_times]` — optional timetable, only rows with saved values are rendered
- `[alnawawi_footer_menu]` — footer page links
- `[alnawawi_programs]` — renders published program cards (optional `limit="3"`); used by the home pattern and the Programs page

### Programs manager

- Custom post type `anw_program`, shown under **WP Admin → Al Nawawi Centre → Programs**.
- Uses the classic editor so the **Program card & link** meta box is always available: `_anw_program_summary`, `_anw_program_link`, `_anw_program_link_text`; display order is the post's `menu_order`.
- Links may be relative (`/programs/lessons/`, resolved with `home_url()` so the site stays portable) or absolute `https://` URLs (opened in a new tab). If no link is set, the card links to the program's own page at `/program/<slug>/`, rendered by `templates/single-anw_program.html`.
- The home page pattern (`patterns/programs.php`) calls `do_shortcode( '[alnawawi_programs]' )` inside a `wp:html` block because a `wp:shortcode` block inside a template pattern is not executed by the front-page template. The Programs page uses a normal `wp:shortcode` block in post content.
- Seeder creates the three starter programs (Weekly Lessons, Quran College, Junior Halaqa) marked `_anw_seeded`. `SEED_FORCE=1` updates only those seeded programs and removes seeded ones that are no longer in the seeder's list; programs added in WP Admin are untouched by the seeder.
- After changing program links/ordering in WP admin no code deploy is needed; cards update immediately. If rewrite rules are reset, `wp rewrite flush --hard` restores `/program/<slug>/` URLs.

---

## 4. WordPress configuration

`deploy-wordpress.sh` creates `wp-config.php` with:

- `WP_DEBUG`, `WP_DEBUG_DISPLAY`, `WP_DEBUG_LOG` false
- `DISALLOW_FILE_EDIT` true
- `FS_METHOD` direct
- `WP_MEMORY_LIMIT` 256M, `WP_MAX_MEMORY_LIMIT` 512M
- `WP_ENVIRONMENT_TYPE` production
- `WP_POST_REVISIONS` 20

Database prefix is `nw_` by default (set in `site.env`). `blog_public` is set to 0 automatically by `change-domain.sh` when the domain ends in `.sslip.io`, and 1 for a real domain. Permalinks: `/%postname%/`.

Installed plugins on the testbed:

- **Alnawawi Core** (custom, in repo)
- **All-in-One WP Migration** (installed from wp.org in `deploy-wordpress.sh`; used for shared-host portability, 512 MB free import limit)

Active theme: **Alnawawi** (custom block theme, `theme.json` version 3, templates under `templates/`, header/footer under `parts/`, home patterns under `patterns/`).

Front page: static page `home` rendered by `templates/front-page.html`, which composes patterns `hero`, `pillars`, `vision`, `programs`, `news`, `donate`. Header and footer are hard-coded patterns with root-relative links (`/programs/`, `/about/`, `/about/our-team/`, `/contact/`, `/donate/`) so they work on any domain without menu reconfiguration.

---

## 5. Backups

- Systemd timer `alnawawi-backup.timer` runs `alnawawi-backup.service` daily at 03:30 UTC.
- Script: `infra/backup.sh` → `/var/backups/alnawawicentre/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz` + `.sha256`.
- Archive contents: `manifest.txt`, `database.sql`, `files/wp-content` (uploads, themes, plugins, languages; caches/upgrade/ai1wm-backups excluded), `files/wp-config.php`.
- Permissions: backups `root:root` 0600, directory 0700.
- Retention: 14 days (`BACKUP_RETENTION_DAYS` overrideable).
- Log: `/var/log/alnawawi-backup.log`.

Manual backup:

```bash
sudo alnawawi-backup
```

Copy a backup to your workstation:

```powershell
scp -i "$env:USERPROFILE\.ssh\comet_vps" adminuser@64.44.30.69:/var/backups/alnawawicentre/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz .
scp -i "$env:USERPROFILE\.ssh\comet_vps" adminuser@64.44.30.69:/var/backups/alnawawicentre/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz.sha256 .
```

Check the timer:

```bash
systemctl list-timers alnawawi-backup.timer
systemctl status alnawawi-backup.timer
journalctl -u alnawawi-backup.service -n 50
```

---

## 6. Restore / disaster recovery

### Same-domain restore on the existing VPS

```bash
sudo alnawawi-restore /var/backups/alnawawicentre/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz
```

Without `--domain`, it uses the domain in `/etc/alnawawi/site.env`. Restoring overwrites the live database and `wp-content` — always take a fresh backup first if the current state matters.

### Restore to a brand-new VPS

On the new server (fresh Debian/Ubuntu with sudo):

```bash
# copy repo + backup to the server first, e.g.
#   scp alnawawi-backup-*.tar.gz* adminuser@NEW_IP:/home/adminuser/
#   ssh adminuser@NEW_IP 'sudo git clone https://github.com/ideas-unlimited/alnawawicentre.git /opt/alnawawicentre'
#   ssh adminuser@NEW_IP 'sudo bash -c "cd /opt/alnawawicentre && cp .env.example .env"'

sudo /opt/alnawawicentre/infra/restore.sh /home/adminuser/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz \
     --domain newdomain.com --email admin@newdomain.com
```

`restore.sh` will:

1. Provision the stack if missing (nginx, PHP, MariaDB, WP-CLI, firewall) with `SKIP_WORDPRESS=1 SKIP_CERTBOT=1`.
2. Verify the `.sha256` checksum.
3. Download the same WordPress core version recorded in the manifest.
4. Write `wp-config.php` with fresh salts and the new server's DB credentials, preserving the restored table prefix.
5. Import the database and restore `wp-content` (including the custom theme/plugin and uploads).
6. Preserve the existing WordPress admin passwords from the backup.
7. Call `change-domain.sh newdomain.com admin@newdomain.com` to rewrite URLs, render nginx for the new domain and issue a Let's Encrypt certificate (DNS must point at the new server and port 80 reachable first).
8. Print the site URL, admin URL and admin usernames. Password is unchanged; reset with WP-CLI if unknown:

```bash
sudo wp --allow-root --path=/var/www/alnawawicentre user update <login> --user_pass='NEW-STRONG-PASSWORD'
```

Notes:

- The target domain must already resolve to the new server IP before running restore, otherwise Let's Encrypt fails. If DNS is not ready, run with `SKIP_CERTBOT` semantics by pointing the domain first, or temporarily use `<IP>.sslip.io` as the domain and change it later with `sudo alnawawi-change-domain realdomain.com email@example.com`.
- Provisioning installs `/usr/local/bin/alnawawi-*` wrappers on the new server as part of `provision-vps.sh`.
- If the new server's `/etc/alnawawi/site.env` does not exist, provisioning creates it; `restore.sh` updates the DB prefix after reading the manifest.

---

## 7. Changing domain / going live on `alnawawicentre.org.au`

Prerequisite: DNS `A` record for the domain (and `www` if used) points to the server's public IP, and no other server is answering HTTP for that domain. Ports 80 and 443 must reach nginx.

```bash
sudo alnawawi-change-domain alnawawicentre.org.au info@alnawawicentre.org.au
```

What it does (see `infra/change-domain.sh`):

- Updates `DOMAIN` / `ADMIN_EMAIL` in `/etc/alnawawi/site.env`
- Updates WordPress `home` and `siteurl`
- Runs a search-replace across the database from the old URL to the new one
- Sets `blog_public=1` for real domains (0 for `*.sslip.io`)
- Updates the WordPress admin email if provided
- Renders nginx for the new domain and obtains/renews the TLS certificate via certbot webroot
- Reloads nginx

Then verify:

```bash
curl -I https://alnawawicentre.org.au/
curl -s https://alnawawicentre.org.au/ | grep -i '<title>'
sudo wp --allow-root --path=/var/www/alnawawicentre option get home
sudo alnawawi-status
```

Also remember:

- Update the WordPress admin email in **Settings → General** to an address the customer monitors; test the contact form to confirm email delivery (consider an SMTP plugin).
- Keep the old site online until DNS propagates and the new site is verified, then set up 301 redirects at the old host if the old site had indexed URLs not covered by the five nginx redirects.
- Ensure the customer owns the domain registrar account and has the DNS records documented.
- Renewal of Let's Encrypt certificates is handled by certbot's systemd timer; test with `sudo certbot renew --dry-run`.

---

## 8. Troubleshooting

| Symptom | Checks / fixes |
|---|---|
| 502 Bad Gateway | `sudo systemctl status php8.4-fpm nginx`; check `/var/log/nginx/alnawawi.error.log`; confirm PHP socket path in rendered nginx config matches `site.env`. |
| 403 on a page or asset | Check file ownership (`www-data`) and permissions (`find wp-content -type f -exec chmod 0644`). Also nginx denies dotfiles and php under uploads by design. |
| HTTPS certificate missing / browser warning | `sudo certbot certificates`; confirm DNS resolves to this server; `sudo certbot renew --dry-run`; re-run `sudo alnawawi-change-domain $DOMAIN $ADMIN_EMAIL` if needed. |
| PHP fatal after deploy | Check `php -l` locally or `php -l` on server; check nginx error log; roll back via git and `sudo alnawawi-update`. |
| Contact form shows error | Nonce expired (reload page and retry); rate limit is 45 seconds per IP; check `wp post list --post_type=anw_message`. Check `wp-config.php` doesn't block form POST. |
| No contact-form email | Messages are always saved under **Al Nawawi Centre → Messages**. Email depends on the server's mail setup; install an SMTP plugin or configure mail relay. Test with a real mailbox. |
| Seeder fails "Content file not found" | Repo clone outdated or content files missing; `sudo git -C /opt/alnawawicentre pull --ff-only`. |
| nginx config test fails after template edit | Run `nginx -t` for the exact error, fix template, re-render. Remember Debian's `snippets/fastcgi-php.conf` already contains `try_files` — do not add a duplicate. |
| WordPress asks to update plugins/core | Core minor updates are auto-enabled; major updates should be tested on the testbed: backup first (`sudo alnawawi-backup`), update via WP-CLI (`wp core update`), check the site, then note the change. |
| Disk filling up | Check `/var/backups/alnawawicentre` retention and `du -sh /var/log/nginx/*`; rotate logs if needed; old backups can be copied off-server and removed. |
| fail2ban will not start ("section 'sshd' already exists") | A pre-existing `/etc/fail2ban/jail.local` on the server contains a duplicate `[sshd]` section. Back up that file, comment out the duplicate block (or remove the stray section), then run `sudo fail2ban-client -t && sudo systemctl restart fail2ban`. Confirm with `sudo fail2ban-client status`. |
| WP-CLI `--format` error | WP-CLI 3.x uses `--format=<value>` only where supported; omit `--format=table` (default table output works) or use `--format=csv`. |

Useful diagnostics:

```bash
sudo alnawawi-status
sudo tail -n 100 /var/log/nginx/alnawawi.error.log
sudo journalctl -u php8.4-fpm -n 50 --no-pager
sudo wp --allow-root --path=/var/www/alnawawicentre plugin list
sudo wp --allow-root --path=/var/www/alnawawicentre theme list
sudo wp --allow-root --path=/var/www/alnawawicentre post list --post_type=page --fields=ID,post_title,post_name,post_status
```

---

## 9. Security and maintenance checklist

- [x] UFW allows only OpenSSH, 80/tcp, 443/tcp
- [x] fail2ban with `alnawawi` jail (`/etc/fail2ban/jail.d/alnawawi.local`)
- [x] Unattended security upgrades enabled
- [x] WordPress file editing disabled (`DISALLOW_FILE_EDIT`)
- [x] XML-RPC disabled at nginx
- [x] Login rate limiting at nginx
- [x] PHP execution blocked in uploads
- [x] `.env` and `/etc/alnawawi/site.env` mode 600; credentials files root/admin only
- [x] Nightly backups with checksum and 14-day retention
- [ ] After go-live: change admin password, set real admin email, enable SMTP, confirm `blog_public=1`, set up uptime monitoring, remove/relocate testbed credentials note
- [ ] Keep WordPress core, theme and plugins updated monthly; test after updates
- [ ] Periodically copy a backup off the server
- [ ] Review users and remove unused admin accounts

---

## 10. Known limitations / next steps

- **Prayer times:** no confirmed timetable is published on the site. The shortcode and settings exist; front-page timetable pattern was removed to avoid showing invented times. If the Centre supplies official times, fill them under **Al Nawawi Centre** and add a timetable section/page.
- **Email deliverability:** contact form uses `wp_mail()` best-effort; configure SMTP for reliable notifications.
- **Performance:** TTFB on the small VPS is around 1–1.5s uncached; fine for launch, can be improved later with a page cache plugin (if compatible) or server-level FastCGI cache. Do not add a cache plugin that breaks the contact form or admin.
- **Media:** old-site images were not migrated (only the site's real text content and contact/bank details were recreated). Add photographs/logo via **Media** and the WordPress editor when the client supplies approved assets.
- **Program timetable:** verify days/times and registration/WhatsApp links with the Centre before go-live; source content came from the old public website and may be outdated.
- **Old-site redirects:** five legacy page redirects are configured; if analytics show other old URLs, add more `location =` rules to both nginx templates and redeploy.
