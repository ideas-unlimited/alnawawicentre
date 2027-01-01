# Al Nawawi Centre Website — Customer Handover Guide

Welcome! This guide is written in plain English for anyone who is **not** familiar with web servers, Unix or code. It explains how to use and look after your website, and what to do if you ever need to move it to a different hosting company.

You do **not** need to know any programming to update the website. Everything you need is inside the normal WordPress admin screens.

---

## 1. What you have received

A complete WordPress website for **Al Nawawi Centre**, including:

- Home page, About Us, Our Team, Shari'ah College, Institute for Islamic Thought, Women, Empowering Youth, FAQ
- Programs: Weekly Lessons, Quran College, Junior Halaqa
- News & Updates (blog), Donate, Contact and Privacy Policy pages
- A custom green-and-gold design made specifically for Al Nawawi Centre
- A **Programs manager** so you can add, edit, reorder or remove programs without touching page layouts
- A contact form that saves every message in WordPress and emails you a notification
- Automatic nightly backups (on the VPS hosting used during the project)
- The ability to move the whole site to almost any WordPress hosting company — see Section 11

The website does **not** rely on any page-builder plugin. All pages are made with standard WordPress blocks, so they will keep working on any WordPress host and are easy to edit.

---

## 2. How to log in

1. Open your website address and add `/wp-admin/` at the end, for example:
   `https://yourdomain.com.au/wp-admin/`
2. Enter the username and password given to you separately.
3. You will arrive at the **WordPress Dashboard**.

> **Testbed during the project:** the site is currently demonstrated at
> <https://64.44.30.69.sslip.io> and the admin area is
> <https://64.44.30.69.sslip.io/wp-admin/>.
> The credentials are in `alnawawi-credentials.txt` on the server (your developer will hand these over securely). **Change the password before go-live.**
> When your real domain is connected, the address will be `https://alnawawicentre.org.au/wp-admin/`.

### First things to do after handover

- Change the admin password: **Users → Profile → Account Management → Set New Password**.
- Check **Settings → General** — site title, tagline, and the **Administration Email Address** (use an email you check regularly).
- Check **Al Nawawi Centre** in the left-hand menu (see Section 5) — confirm the address, email and optional prayer times.
- Check the **Donate** page — confirm the bank details and reference are still correct.
- Ask your developer to switch the site to your real domain and turn on search-engine visibility (see Section 11).

---

## 3. Where everything is in the Dashboard

On the left-hand side you will see the main menu:

| Menu | What it is for |
|---|---|
| **Dashboard** | Overview and quick links. |
| **Posts** | News articles and updates (shown on the home page and News & Updates page). |
| **Media** | Images and files you upload (logo, photos, flyers, PDFs). |
| **Pages** | All pages of the website: Home, About, Programs, Donate, Contact, etc. |
| **Al Nawawi Centre** | Centre settings (address, phone, email, prayer times), **Programs** manager, and **Messages** from the contact form. |
| **Appearance** | Theme settings — normally you do **not** need to change anything here. |
| **Plugins** | Installed add-ons. Do **not** delete or deactivate **Alnawawi Core** or **All-in-One WP Migration** — the site uses them. |
| **Users** | Your login accounts. |
| **Settings** | General site settings and permalinks. |

---

## 4. Editing a page (the everyday task)

1. Go to **Pages → All Pages**.
2. Hover over the page you want to change (for example **About Us**) and click **Edit**.
3. The page opens in the WordPress block editor. Click directly on the text you want to change and type.
4. To change a heading or paragraph style, use the toolbar that appears above the block.
5. To add a new block (text, image, button, list, quote), click the **+** button and choose what you want.
6. To change a link (for example a button), click the button block, then click the link icon and paste the new address.
7. When finished, click the blue **Update** button at the top right.

### Adding or replacing a photo

1. Go to **Media → Add New** and upload your image.
2. In the page editor, add an **Image** block (or click an existing image and choose **Replace**).
3. Choose **Upload** or **Media Library** and select your image.
4. Write a short **Alt text** describing the image (good for accessibility and search engines).
5. Click **Update**.

Tip: keep photos under about 2 MB each and around 1600 pixels wide so the website stays fast.

### Adding a new page

1. **Pages → Add New**.
2. Type the title and content.
3. In the right-hand sidebar, under **Page Attributes → Parent page**, choose where it should sit. For example, choose **About Us** as the parent so the page address becomes `/about/your-page/`.
4. Click **Publish**.
5. To add it to the header menu, ask your developer to update the header links (the header is part of the theme, not a normal editable menu). You can link to it from any page or the footer without developer help.

---

## 5. Centre details: address, email, prayer times

In the left menu click **Al Nawawi Centre**.

- **Contact details** — address, phone, email. These appear in the page footer and on the Contact page automatically. The email address is also where contact-form notifications are sent.
- **Prayer times** — optional. Fill in Fajr, Dhuhr, Asr, Maghrib, Isha and Jumu'ah if you want a timetable; leave a field blank to hide that row. The current design does not display a prayer timetable on the home page (the old site did not publish one either), so these fields can stay empty until you have confirmed times. If you later want a timetable shown on a page, ask your developer to add the `[alnawawi_prayer_times]` block/shortcode.
- Click **Save Changes** when done.

---

## 6. Managing programs (add, edit, reorder, remove)

The program cards shown on the **home page** and the **Programs page** are managed in one place. You do **not** need to edit the pages themselves.

### Add a new program

1. In the left-hand menu go to **Al Nawawi Centre → Programs**.
2. Click **Add New Program**.
3. Enter the **title** (for example "Sisters' Halaqa").
4. In the main editor, write the full program details (this is used if someone opens the program's own page).
5. In the **Program card & link** box below the editor:
   - **Short description** — one or two sentences shown on the home page and Programs page card.
   - **Link URL** — where the card button should go:
     - For a page on this website, enter a path starting with `/`, for example `/programs/sisters-halaqa/`.
     - For an external form or website, enter the full address starting with `https://`.
     - Leave it blank to link to the program's own page automatically.
   - **Link text** — the button label, for example `View lessons`. Leave blank for "View program".
   - **Display order** — lower numbers appear first (1, 2, 3...). Cards are numbered 01, 02, 03 automatically in this order.
6. Optional: set a **Featured Image** for the program's own page.
7. Click **Publish**. The new card appears on the home page and Programs page straight away.

### Edit a program

Go to **Al Nawawi Centre → Programs**, click the program title, make your changes and click **Update**.

### Change the order

Edit the **Display order** number in the **Program card & link** box: smaller numbers appear first. The admin list is sorted by this order too.

### Remove a program

Go to **Al Nawawi Centre → Programs**, hover over the program and click **Move to Bin**. You can restore it from the Bin if needed. If you remove all programs, the website shows a friendly "Programs will be announced soon" message until you publish another one.

### Program detail pages

Each program can have its own detail page. The three starter programs link to **Programs → Weekly Lessons / Quran College / Junior Halaqa** pages, which you can edit normally under **Pages**. If you change a registration or WhatsApp link, edit the relevant button on that page.

---

## 7. Reading messages from the contact form

When someone uses the Contact page form:

1. The message is **saved inside WordPress** under **Al Nawawi Centre → Messages** — so you never lose an enquiry, even if email delivery has a problem.
2. WordPress also tries to **email a notification** to the email address in **Al Nawawi Centre → Contact details**.

Click **Al Nawawi Centre → Messages** to see every enquiry with the sender's name, email, phone, subject and message.

> **About email:** basic WordPress email can sometimes land in spam or fail depending on hosting. For reliable delivery, your developer can set up a free SMTP plugin connected to your real mailbox (for example Google Workspace or your hosting provider's mailbox). Until then, always check **Messages** in the Dashboard.

---

## 8. Adding news / blog posts

1. Go to **Posts → Add New**.
2. Enter a **Title** and write the article.
3. Optionally add a **Featured image** in the right-hand sidebar.
4. Click **Publish**.
5. New posts automatically appear on the home page **News & resources** section and on the **News & Updates** page.

The site already includes four posts from the old website (Al Nawawi Centre Enters Exciting Stage 2, Morning & Evening Adhkar, Making the Perfect Du'a, Ramadan Planner).

---

## 9. The Donate page

- The **Donate** page lists bank details for **Salsabeel Care Limited**, BSB **082-356**, account **337 889 781**, reference **Al Nawawi Centre**. Please confirm these with the Centre's treasurer before going live, and update them in **Pages → Donate** if anything changes.
- Program detail pages (**Programs → Weekly Lessons / Quran College / Junior Halaqa**) contain registration links (Google Forms and WhatsApp groups). If a link changes, edit the relevant button on that page.
- To add, remove or reorder the program cards themselves, use **Al Nawawi Centre → Programs** (see Section 6).

---

## 10. Backups — your safety net

If your site is hosted on the VPS setup by your developer, a full backup is created **automatically every night** and the last 14 days are kept. Your developer can also make a backup on demand with one command.

From the WordPress Dashboard you can always make a portable backup yourself:

1. Go to **All-in-One WP Migration → Export**.
2. Choose **File** and click **Export To → File**.
3. Wait for the download to finish and save the `.wpress` file somewhere safe (for example Google Drive or OneDrive).

That `.wpress` file contains your entire site (content, media, theme, plugins, settings) and can be imported on any WordPress host. Keep the last few backups in different places.

---

## 11. Moving to another hosting company

Your website is **portable**. You can move it to any hosting company that supports WordPress (shared hosting, cPanel, another VPS, etc.) with the **All-in-One WP Migration** plugin that is already installed.

### The simple method (works on most shared hosts / cPanel)

1. **On your current site:** make an export as described in Section 10 (`All-in-One WP Migration → Export → File`).
   - The free version imports files up to **512 MB**. This site is much smaller than that.
   - If your new host asks for a different import limit or you have a huge site, the paid "unlimited" extension of All-in-One WP Migration removes the limit — or ask your developer to use the server-level method instead.
2. **On the new hosting account:** install WordPress (most hosts have a one-click installer).
3. Log in to the **new** WordPress admin → **Plugins → Add New** → search for **All-in-One WP Migration** → **Install Now** → **Activate**.
4. Go to **All-in-One WP Migration → Import** → **Import From → File** and upload the `.wpress` file you downloaded.
5. Accept the prompt to overwrite the database, and wait for the import to finish.
6. All-in-One WP Migration automatically updates the site address to the new domain.
7. Log in with your **existing** WordPress username and password.
8. Check the home page, a few other pages, the contact form and the Donate page.
9. Keep the website's domain pointing at the new host (your hosting company or domain registrar can help with DNS if needed).
10. Ask the new host to enable **HTTPS / SSL** (usually free with Let's Encrypt).

### If you have a VPS and a developer

The repository includes a one-command restore script. On a brand-new server:

```bash
sudo alnawawi-restore /path/to/alnawawi-backup-YYYYmmdd-HHMMSS.tar.gz \
     --domain yourdomain.com --email you@yourdomain.com
```

It installs the web server, PHP and database, imports your site, rewrites all links to the new domain and enables free HTTPS. See `docs/MIGRATION.md` for details.

### Before cancelling your old hosting

- Wait a few days and check that everything works on the new host.
- Keep your backup file in a safe place.
- Do not cancel the old hosting or change your domain's DNS until the new site is live and tested.
- If you have email accounts at the old host (for example `info@alnawawicentre.org.au`), moving the website does not automatically move email — plan that separately with your hosting provider.

---

## 12. Things to avoid

- Do **not** install random plugins or page builders; they are not needed and can slow or break the site.
- Do **not** delete or deactivate **Alnawawi Core** — the contact form, settings and footer links depend on it.
- Do **not** delete the **Alnawawi** theme or switch to another theme unless you intend to redesign the site.
- Avoid editing theme files inside **Appearance → Theme File Editor**; changes made there are harder to track. Ask your developer to change design/code in the project repository.
- Do **not** change **Settings → Permalinks** unless you know why; they are set to "Post name".
- When copying text from another program, use **Paste as plain text** (or paste into a paragraph block) so unwanted styling does not come along.

---

## 13. If something looks wrong

1. Check if you can still open the home page.
2. Try logging out and back in.
3. If you recently edited a page, use **Pages → Edit → Revisions** (in the right sidebar) to restore an earlier version.
4. If the site shows an error, contact your developer/hosting support with the exact message and the time it happened.
5. If you have access to the VPS, `sudo alnawawi-status` prints a simple health summary (services running, HTTPS certificate, latest backups).

---

## 14. Who to contact

Keep a note of your developer's contact details and your hosting company's support details here:

- Developer / maintainer: ______________________________
- Hosting support: ______________________________
- Domain registrar: ______________________________
- Email provider: ______________________________

Thank you, and may Al Nawawi Centre benefit the whole community.
