# Portfolio website design spec

Approved 2026-12-20. Live copy: https://claude.ai/artifact/3z8qNHaSd6RUCgtHSf1obf

## Purpose and goals

The site shows potential clients the websites and web apps Nigel builds, lets them try each one live, and makes it easy to ask him to build theirs.

**Goals**
- Visitors browse projects, try each live site in the page, and see screenshots.
- Visitors send an enquiry from any page.
- Nigel adds, edits, reorders and removes projects, and edits the headline, bio and contact email, from a login-protected admin page without touching code.
- It feels distinctive, with a wow factor that comes from clear hierarchy and fluid movement, and works well on phones.
- It costs nothing: no paid tier and no payment card anywhere.

**Not in scope:** blog, analytics, comments, payments, more than one admin, a custom domain (can be added later), per-project link previews on social media.

**Counts as a failure even if it works:** it looks like a template; a secret key ends up in the repository; anyone but Nigel can change content; the public site shows up blank because Supabase paused.

## What visitors see

Look option D: option A's layout in option B's colours.
- Colours: deep teal ground #0e2a2d, sand text #efe6d6, muted teal text #bfd0cc, coral accent #ff6b4a.
- Type: Syne (800) for the headline and titles, Inter Tight for body text.
- Motion: one headline entrance on load, the swipe row, and the card growing into the project page. All switched off under reduced motion.

**Home page, top to bottom**
1. Header with Nigel's name and links to Work, About and Contact.
2. Huge two-line headline plus one intro line, both editable in admin.
3. A row of project cards swiped sideways, with previous/next buttons on wider screens. Each card: first screenshot, title, one-line summary, "View project", "Open live site".
4. About: bio plus a list of what Nigel builds with. No photo.
5. Contact: name, email, "What do you need built?", sent via Web3Forms; email shown as a backup; clear sent/failed message; honeypot field.

**Project page** (own address, e.g. `project.html?p=harbour-coffee`)
- Title, full description, "Open live site", "Get in touch".
- Tabs "Try it live" and "Screenshots" (swipeable gallery, opens full size). If the embed is off, only screenshots.
- Live embed loads only when "Try it live" is opened.
- On touch screens a "Tap to interact" layer covers the embed.
- Where supported, the card visibly grows into the project page.
- Previous and next project links.

Works from 360px up, visible keyboard focus, readable contrast.

## Admin page

`admin.html`, not linked publicly, email + password login. Same colours, plainer layout.
- Projects list in display order with move up/down, published/draft marker, Edit, Delete (with confirmation; also removes screenshots).
- Add/edit: title, web address name (from title, editable), summary, description, live URL, "Embed works" switch, published switch, embed preview panel.
- Screenshots: multiple upload/drop, shrunk to ≤1600px WebP before upload, alt text, reorder, delete; first is the card image.
- Site text: headline, intro, bio, "what I build with" list, contact email (and display name).
- Sign out. Plain success/failure messages.
- Drafts are hidden from visitors.

## How it's built

Plain static site (HTML, CSS, JS modules, no build step) in a public GitHub repo served by GitHub Pages from main. Supabase holds data, login and screenshots.

| Table | Holds |
| --- | --- |
| projects | slug, title, summary, description, live URL, embed works, published, display order, timestamps |
| project_screenshots | project, file path, alt text, display order; cascade delete |
| site_settings | one row: display name, headline, intro, bio, skills list, contact email |
| admins | user IDs allowed to edit; unreadable from the browser |

Storage bucket `screenshots`, public, images ≤5 MB.

**Live data with a backup copy**
1. Browser asks Supabase for published content, waits up to 4 seconds.
2. On failure/timeout, loads `snapshot/data.json` and `snapshot/img/` from the site.
3. A GitHub Actions job every 3 days (and on demand) reads published content with the public key, downloads screenshots, writes `snapshot/` with a timestamp, commits; Pages redeploys.
4. This keeps the backup current, keeps Supabase awake, and keeps scheduled jobs from being disabled after 60 quiet days.

Contact form posts to Web3Forms with its (public-by-design) access key.

Testing: unit tests with Node for logic; browser checks at phone and desktop sizes; access rules tested by attempting anonymous writes.

## Security

- Repo holds only the Supabase URL, anon key and Web3Forms key. Service-role key never used, including CI.
- Email/password login; sign-ups disabled after Nigel's account exists.
- RLS on every table: public reads published content and site text; writes only if `auth.uid()` is in `admins`; drafts admin-only; `admins` has no read policy.
- Storage: public read; admin-only write; images ≤5 MB.
- Embeds run in a sandboxed iframe.
- Pre-launch: anonymous insert, edit, delete, draft read and upload must all be refused.

## Free-plan limits (checked 2026-12-20)

| Service | Limit | Fit |
| --- | --- | --- |
| Supabase | 500 MB DB, 1 GB storage, 50 MB/file, 5 GB egress, 2 projects, pauses after 7 quiet days | Plenty; backup job covers pausing |
| Firebase | Storage unavailable on Spark since late 2024 | Ruled out (needs card) |
| GitHub Pages | Free for public repos only | Fine |
| GitHub Actions | Scheduled jobs disabled after 60 days without activity | Job's commits count as activity |
| Web3Forms | 250 enquiries/month | Plenty |

## Approaches considered

| Approach | Trade-off | Decision |
| --- | --- | --- |
| Live with wake-up job | Instant edits; blank site if job stops | Not chosen |
| Live with backup copy | Instant edits; falls back to copy | **Chosen** |
| Fully pre-built | Never blank; edits wait for rebuild, admin-triggered rebuild needs a secret | Ruled out |

## Calls made (changeable)
- Drafts supported. Display name editable in admin. Screenshots compressed before upload. Backup every 3 days. No build step.
- Repository: `nchain85-boop.github.io` → `https://nchain85-boop.github.io/`.
