# Migrating Al Nawawi Centre to Any Hosting Platform

The site is designed to be portable. There are two supported migration routes, plus a manual fallback. Choose based on where the site is going.

| Destination | Recommended route |
|---|---|
| Shared hosting / cPanel / managed WordPress (no root access) | **Option A — All-in-One WP Migration** (`.wpress` export → import) |
| Any VPS / cloud server with root or sudo access (Debian/Ubuntu) | **Option B — `alnawawi-backup` + `alnawawi-restore`** |
| Other platform / custom environment | **Option C — manual migration** (database + `wp-content` + `wp-config.php`) |

The site itself contains **no server-specific code**: the custom theme and plugin are standard WordPress, pages use core blocks, and the only external links are the Centre's own registration forms and WhatsApp groups. No page builder and no third-party CDN or font dependencies are used.

---

## Option A — All-in-One WP Migration (shared hosting / cPanel)

**All-in-One WP Migration** is already installed and active on the VPS testbed. Portability depends on it remaining available on both hosts (it is a free plugin in the WordPress.org directory).

### Step 1 — Export from the current site

1. Log in to the current site's WordPress admin.
2. Go to **All-in-One WP Migration → Export**.
3. Choose **Export To → File**.
4. Wait for the download; save the `.wpress` file safely (e.g. cloud storage).
   - The free plugin exports without size restriction but the **free import limit is 512 MB** per `.wpress` file. The current site is far below this (content + theme + plugin are only a few MB; uploads will grow it over time).
   - If the archive is larger than the new host's import limit, either buy the All-in-One WP Migration "Unlimited Extension" (removes the 512 MB import cap), or use Option B/C on a VPS where you control PHP limits, or migrate media separately.

### Step 2 — Prepare the new host

1. Order hosting that supports WordPress and PHP 8.1+ (PHP 8.2/8.3/8.4 recommended), MySQL/MariaDB.
2. Create a domain/subdomain (temporary or final) and install a fresh WordPress via the host's one-click installer (or let All-in-One WP Migration import into an empty WordPress).
3. Log in to the **new** WordPress admin.
4. Install and activate **All-in-One WP Migration** from **Plugins → Add New**.
5. Optional: increase the new host's upload/import limits if your `.wpress` file is large (`upload_max_filesize`, `post_max_size`, `max_execution_time`), or ask the host's support.

### Step 3 — Import

1. In the new site's admin: **All-in-One WP Migration → Import → Import From → File**.
2. Upload the `.wpress` file.
3. When prompted that existing data will be replaced, confirm to proceed.
4. Wait until it reports the import completed. All-in-One WP Migration performs search-replace of URLs from the old domain to the new domain during import.
5. Log in with the **old site's** admin credentials (the database was replaced). If you are locked out, reset the password with the new host's WP-CLI/phpMyAdmin or via All-in-One's recovery steps.
6. Re-save permalinks if any 404s appear: **Settings → Permalinks → Save Changes**.
7. Check **Settings → General** that the site address is the new domain.
8. Ask the host to provision a free SSL certificate (Let's Encrypt) and force HTTPS.

### Step 4 — Post-import checks

- [ ] Home page loads correctly, header/footer links and all pages return 200
- [ ] Images and any uploaded media load
- [ ] Contact form submission creates a message under **Al Nawawi Centre → Messages** and notification email delivers (configure SMTP if needed)
- [ ] **Al Nawawi Centre** settings show the correct address, phone, email
- [ ] No PHP warnings visible; theme and plugin are active
- [ ] All-in-One WP Migration is active for future backups
- [ ] Delete default WordPress sample content if present (the site's seeder manages this on VPS installs; on AIO imports the database is replaced so defaults should not exist)
- [ ] Search-engine visibility is enabled: **Settings → Reading → Discourage search engines** is unchecked for a real domain

### Old-domain redirects

The five nginx legacy redirects (`/our-team/`, `/imam-nawawi-shariah-college/`, `/nawawi-institute-for-islamic-thought/`, `/women-and-the-nawawi-centre/`, `/empowering-youth/`) are nginx rules on the VPS. On shared hosting with Apache/LiteSpeed, recreate them as 301 redirects using the host's redirect tool or a lightweight redirects plugin, or keep the pages' new URLs as the canonical destination. The old site's blog posts keep the same slug/title patterns where possible.

---

## Option B — Full backup + restore on a fresh VPS

Best when moving between VPS/cloud providers with root access (Debian 13 or Ubuntu 24.04+ recommended). Everything is scripted in `infra/`.

### Step 1 — Take a backup on the old server

```bash
sudo alnawawi-backup
# → /var/backups/alnawawicentre/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz (+ .sha256)
```

Copy both files to your workstation or directly to the new server:

```powershell
scp -i "$env:USERPROFILE\.ssh\comet_vps" `
  adminuser@64.44.30.69:/var/backups/alnawawicentre/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz* .
```

### Step 2 — Prepare the new server

1. Provision a fresh Debian/Ubuntu VPS with SSH key access and sudo.
2. Point the target domain's DNS `A` record to the new server's IP **before** running restore (needed for Let's Encrypt HTTPS). Wait for DNS propagation.
3. Open ports 80 and 443 in the provider's firewall/security group (and 22 for SSH).
4. Clone the repository and copy the backup onto the new server:

```bash
sudo git clone https://github.com/ideas-unlimited/alnawawicentre.git /opt/alnawawicentre
# copy backup files to e.g. /home/adminuser/
```

### Step 3 — Restore

```bash
sudo /opt/alnawawicentre/infra/restore.sh /home/adminuser/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz \
     --domain yourdomain.com --email admin@yourdomain.com
```

The script:

1. Detects a missing stack and runs `provision-vps.sh` with `SKIP_WORDPRESS=1 SKIP_CERTBOT=1` (installs nginx, PHP, MariaDB, WP-CLI, firewall, helper wrappers).
2. Verifies the `.sha256` checksum.
3. Downloads the exact WordPress version from the manifest (falls back to latest).
4. Creates `wp-config.php` with fresh salts, new database credentials and the restored table prefix; hardened constants applied.
5. Imports `database.sql`.
6. Restores `wp-content` (custom theme, plugin, uploads, languages).
7. Does **not** change the WordPress admin password — the old password from the backup works.
8. Runs `change-domain.sh yourdomain.com admin@yourdomain.com`, which rewrites URLs, renders the HTTPS nginx config and requests a Let's Encrypt certificate.

### Step 4 — Verify

```bash
sudo alnawawi-status
curl -I https://yourdomain.com/
curl -s https://yourdomain.com/ | grep -i '<title>'
sudo wp --allow-root --path=/var/www/alnawawicentre option get home
sudo wp --allow-root --path=/var/www/alnawawicentre plugin list
```

Check pages, menu links, contact form, Messages, Donate details and admin login. Update the admin email in **Settings → General** if needed, and configure SMTP.

### Notes and gotchas

- If DNS is not ready, use `<NEW_IP>.sslip.io` as `--domain` for the restore, then later run `sudo alnawawi-change-domain realdomain.com email@example.com` once DNS points to the new server.
- Nightly backups and `/usr/local/bin/alnawawi-*` wrappers are installed only when `provision-vps.sh` runs. On a fresh-server restore, `restore.sh` triggers provisioning, so wrappers + backup timer are installed automatically. Confirm with `systemctl list-timers alnawawi-backup.timer`.
- The backup excludes caches, upgrade temp folders and `ai1wm-backups/` (export files), which is intentional. Other installed plugin files under `wp-content/plugins` — including All-in-One WP Migration if present at backup time — are included and restored. Confirm with `wp plugin list` after restore; if the plugin is absent, install it from **Plugins → Add New**.
- PHP version: templates assume PHP 8.4 FPM (`php8.4-fpm` socket). `provision-vps.sh` detects/install a supported PHP version on the target OS; if the target OS provides only 8.2/8.3, adjust `templates/99-alnawawi.ini` and the nginx socket path via `site.env` / detection logic in `common.sh`.

---

## Option C — Manual migration (any platform)

Use if neither scripted option fits. You need shell/phpMyAdmin/database access on both sides.

1. **Files:** copy the whole `wp-content/` directory (especially `themes/alnawawi`, `plugins/alnawawi-core`, `uploads`) plus any custom `.htaccess`/nginx rules.
2. **Database:** export with `wp db export` or phpMyAdmin/mysqldump.
3. **Install WordPress core** on the new host (same or newer version) and create a new database.
4. **Import** the SQL dump into the new database (phpMyAdmin or `wp db import`).
5. **Generate `wp-config.php`** on the new host pointing at the new database, with fresh salts (`wp config shuffle-salts`) and the same table prefix as the dump (`nw_` by default).
6. **Copy theme, plugin, uploads** into the new `wp-content/`.
7. **Rewrite URLs** to the new domain:

```bash
wp search-replace 'https://old-domain.com' 'https://new-domain.com' --all-tables --precise
wp option update home 'https://new-domain.com'
wp option update siteurl 'https://new-domain.com'
wp rewrite flush --hard
```

   Also replace the old testbed URL if it was `https://64.44.30.69.sslip.io`. The custom theme uses root-relative links and `home_url()` at render time, so most links adapt automatically once `home`/`siteurl` are correct.
8. **Permalinks:** ensure `/%postname%/` and server rewrite rules are in place (Apache `.htaccess` or nginx `try_files`).
9. **HTTPS:** install a certificate (Let's Encrypt or host-provided) and force HTTPS.
10. **Verify** as in Option A Step 4.

---

## Production cutover checklist for `alnawawicentre.org.au`

The existing public site currently lives at `alnawawicentre.org.au` on another host. Nothing in this repo should be pointed at the real domain until the client approves content and is ready to go live.

1. **Client review** of all pages (vision text, team names/bios, programs, timetable, registration links, bank details, contact email, privacy policy).
2. **Confirm content accuracy** — bank details (Salsabeel Care Limited, BSB 082-356, Acc 337 889 781), email `info@alnawawicentre.org.au`, program days/times and registration/WhatsApp links.
3. **Explain the testbed URL** (`64.44.30.69.sslip.io`) to the client if they need to preview before DNS change.
4. **Lower DNS TTL** at the registrar (e.g. 300s) at least 24h before cutover, if possible.
5. **Take a fresh backup** of the current site (old host) and of the new site (`sudo alnawawi-backup`).
6. **Point DNS** `A` records for `alnawawicentre.org.au` and `www` to `64.44.30.69` (or final host IP). Keep old MX records untouched if email stays at the old provider — **do not delete MX/TXT records**.
7. **Switch the new site to the real domain** (on VPS):
   ```bash
   sudo alnawawi-change-domain alnawawicentre.org.au info@alnawawicentre.org.au
   ```
   This rewrites URLs, enables search-engine visibility (`blog_public=1`), renders nginx for the new domain and obtains HTTPS.
8. **Verify** `https://alnawawicentre.org.au`, `https://www.alnawawicentre.org.au` (if configured), all key pages, redirects from old URLs, contact form, admin login, SSL grade.
9. **Set up email delivery** (SMTP) for contact-form notifications and use an `@alnawawicentre.org.au` admin email.
10. **SEO:** submit sitemap (`/wp-sitemap.xml`), update Google Search Console, ensure old URLs 301 to new ones.
11. **Monitor** logs and uptime for 48–72 hours, then keep periodic off-server backups and retire the testbed credentials.
12. **Handover pack:** updated customer credentials (new admin password), this repo, exported `.wpress` backup, and the signed-off CUSTOMER-HANDOVER guide.

---

## What is not portable / needs attention on any host

- **Contact-form email:** WordPress `wp_mail()` relies on server mail. Configure SMTP on the destination for reliable notifications; messages are always stored in **Messages** regardless.
- **Backup automation & nginx redirects:** these are VPS-side features. On shared hosting use the host's backups/SSL/redirect tools and All-in-One WP Migration exports.
- **Server-level caching / PHP limits:** adjust to the host (upload size, memory, execution time) when importing large media files.
- **Domain-specific settings:** `home`/`siteurl` must always match the destination URL (handled by AIO, `change-domain.sh`, or the manual `wp search-replace`).
- **Email accounts / DNS records:** moving the website does not move mailboxes. Coordinate MX records and mailbox hosting separately.
- **Plugins outside the repo:** All-in-One WP Migration is installed from wp.org on the VPS. If you restore from a backup archive that includes its files, keep it active for future exports; otherwise install it again from wp.org. No other third-party plugins are required.
- **Programs** are stored in the WordPress database as the `anw_program` custom post type plus post meta, and are rendered by the Alnawawi Core plugin (from `wp-content/plugins/alnawawi-core`) and the `alnawawi` theme template/pattern. Every migration route includes them automatically (database + plugin/theme files); no manual step is needed. After migration, open **Al Nawawi Centre → Programs** to confirm the card list and display order, and check the home page and Programs page.
