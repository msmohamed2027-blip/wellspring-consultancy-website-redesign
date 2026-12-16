# Wellspring Consultancy LLC website

The redesigned website for **wellspring-consultancy.com**. It's a fast static site: plain HTML, CSS and a small JavaScript file, with no framework, build server or database. It runs on the existing Hostinger hosting.

## What's in this folder

```
site/                      ← EVERYTHING IN HERE GETS UPLOADED (it is the website)
  index.html               Home
  about/ approach/ certifications/ contact/ privacy/ terms/
  services/                Services overview + 5 service pages
  404.html                 "Page not found" page
  assets/css/site.css      All styles (design system at the top)
  assets/js/site.js        Menu, animations, certificate viewer, map, contact form
  assets/img/              Optimized images (WebP + JPEG), logo, icons, social image
  assets/fonts/            Self-hosted fonts (Fraunces, Source Sans 3; SIL Open Font License)
  .htaccess                HTTPS redirect, security headers, caching, compression
  sitemap.xml robots.txt site.webmanifest favicon.ico
source-images/             Original photos, logo and certification badges (not uploaded)
tools/
  build_pages.py           Generates every HTML page, sitemap.xml and robots.txt
  optimize_images.py       Makes web-sized images from source-images/
  serve.py                 Local preview server
```

## Editing content

All page text lives in `tools/build_pages.py`: the `SERVICES`, `STEPS`, `PILLARS` and `CERTS` lists near the top, plus one function per page. After editing it, rebuild the pages:

```bash
python3 tools/build_pages.py
```

Preview locally, then open http://localhost:8080:

```bash
python3 tools/serve.py
```

To change photos, put the new original in `source-images/`, update the `PHOTOS` list in `tools/optimize_images.py`, then run:

```bash
python3 tools/optimize_images.py
```

You need Python 3.8+ and Pillow (`pip install Pillow`).

## Free hosting on GitHub Pages

The site is published free on GitHub Pages by `.github/workflows/pages.yml` every time `main` changes. The address is:

**https://msmohamed2027-blip.github.io/wellspring-consultancy-website-redesign/**

- To publish, push to `main`. To re-run by hand, use **Actions → Deploy website to GitHub Pages → Run workflow**.
- **One-time setting:** under **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**.
- Because the free address is a sub-folder, the workflow builds the pages with that path in front of every link. The copy of `site/` saved in the repository is built for `https://wellspring-consultancy.com`.

### Using wellspring-consultancy.com instead (still free)

GitHub Pages hosts a custom domain at no cost; you only keep paying for the domain itself.

1. In the repository, go to **Settings → Secrets and variables → Actions → Variables** and add `SITE_URL` = `https://wellspring-consultancy.com`. Then re-run the workflow, which also creates the `CNAME` file.
2. Under **Settings → Pages → Custom domain**, enter `wellspring-consultancy.com`, then tick **Enforce HTTPS** once it's offered.
3. At your domain's DNS provider, point the domain to GitHub, following GitHub's guide "Managing a custom domain for your GitHub Pages site":
   - Four `A` records for `@`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`.
   - A `CNAME` record for `www` pointing to `msmohamed2027-blip.github.io`.
   - Remove the old records that point to Hostinger. Leave email (`MX`) records alone, so info@ email keeps working.
4. In EmailJS, under **Account → Security**, allow whichever domains the site uses.

**Notes on GitHub Pages:**
- It ignores `.htaccess`, so the extra security headers and the redirects for old URLs don't apply there.
- HTTPS and compression are provided automatically.

## Deploying to Hostinger (alternative)

1. **Back up the current site.** In hPanel, open **Files → File Manager → public_html**, select everything, and **Compress** it to a zip. Download the zip.
2. **Upload the new site.** Upload the *contents* of `site/` (not the folder itself) into `public_html`, including the hidden `.htaccess` file. Overwrite `index.html` when asked. To upload by FTP instead, use the FTP details from hPanel's **Files → FTP Accounts** page.
3. **Check it live:**
   - Open the home page, every menu item and a service page, on both phone and desktop.
   - Visit `/sitemap.xml`, and visit a made-up URL to check the 404 page.
4. **Remove the old files.** Once the new site works, delete the old site's leftover files from `public_html`: `css/`, `js/`, `lib/`, `img/` and `ctg.jpg` (whatever is left from the old site). `.htaccess` already redirects the old badge image paths.
5. **HTTPS.** Make sure SSL is active under **Security → SSL** in hPanel. `.htaccess` already redirects everything to `https://wellspring-consultancy.com`.

If something goes wrong, unzip the backup from step 1 into `public_html` to restore the old site.

## Contact form (EmailJS)

**The form is switched on.** It sends inquiries through the **EmailJS account the old site already used** (service `service_zztau9k`, template `template_eqhprd2`) to info@wellspring-consultancy.com. It validates input and includes spam traps (a hidden field, a minimum fill time and a one-minute cooldown). It shows "sent" only after EmailJS confirms delivery. If sending fails, it shows an error, keeps what the visitor typed, and offers the email address and phone number.

Settings live in `FORM_CONFIG` at the top of `site/assets/js/site.js`.

**Before relying on it, in the EmailJS dashboard:**

1. Check that the service and template above still exist and are active, and that the email goes to info@wellspring-consultancy.com.
2. Under **Account → Security**, limit the key to the domains the site uses: `msmohamed2027-blip.github.io` and/or `wellspring-consultancy.com`. Consider turning on EmailJS's reCAPTCHA or rate limits too.
3. Optionally, add `{{organization}}` and `{{service}}` to the email template. Both are already included in the subject and message, so the existing template works unchanged.
4. **After uploading the site,** send a real test inquiry from the live Contact page and confirm it arrives. Check the spam folder too.

**To switch it off again:** set `enabled: false` in `site/assets/js/site.js`, run `python3 tools/build_pages.py`, and upload `site/assets/js/site.js` plus all the `.html` files. The form then tells visitors their message was *not* sent and offers a pre-filled email instead.

The EmailJS "public key" is meant to be visible in the browser; it is not a secret password. The site loads no tracking or analytics scripts.

## After launch (SEO)

- **Google Search Console:** add the domain, verify it, then submit `https://wellspring-consultancy.com/sitemap.xml`.
- **Google Business Profile:** create or claim one for Wellspring in St. Cloud, MN. This matters most for local searches like "education consulting St. Cloud MN".
- **Structured data:** check the home page with Google's Rich Results Test.
- **Rankings:** no website can guarantee them. Fresh, accurate content, a complete Business Profile and genuine links from local organizations help over time.

## Before launch: please confirm

- [ ] **Legal name.** The site says "Wellspring Consultancy LLC". The logo artwork says "Wellspring Consulting LLC", and structured data lists that as an alternate name.
- [ ] **Social links.** Check that LinkedIn, Facebook, Instagram and X (@wellspringmn) are correct and active.
- [ ] **Privacy Policy and Terms.** These are plain-language drafts that match how the site actually works. Have them reviewed by a qualified attorney.
- [ ] **Removed statistics.** The old "15 Projects Completed / 84 Satisfied Clients" counters were removed because they couldn't be verified. If they can be verified, add them to the home page.
- [ ] **Certification captions.** The captions repeat only the text on each badge. Add certification numbers or dates if you want to show them.
- [ ] **"DIE" renamed.** The old site's "DIE Training" now appears as "Diversity, Equity & Inclusion Training".
