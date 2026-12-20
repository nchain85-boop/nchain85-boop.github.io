# Portfolio Website Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A portfolio site on GitHub Pages where clients browse Nigel's projects (live embed, screenshots, live link), read his bio and send an enquiry, plus a login-protected admin page for managing all content in Supabase.

**Architecture:** A static site with no build step: HTML pages, one CSS file per surface, and ES modules. Shared logic lives in small pure modules under `js/lib/` that are unit-tested with Node's built-in test runner. Pages read live content from Supabase with a 4-second timeout and fall back to a committed `snapshot/` copy. A GitHub Actions job refreshes that copy every 3 days.

**Tech Stack:** HTML/CSS/vanilla JS modules; `@supabase/supabase-js` v2 from jsDelivr ESM, pinned to an exact version at least 2 weeks old (as of 20 Dec 2026, a 2.11x release from before 6 Dec); Supabase (Postgres + row level security, Auth, Storage); Web3Forms; GitHub Pages + Actions; Node 20+ `node --test` for tests (no npm dependencies).

**Spec:** [Portfolio website design spec](https://claude.ai/artifact/3z8qNHaSd6RUCgtHSf1obf), exported to `docs/superpowers/specs/2026-12-20-portfolio-design.md` in Task 1.

## Global Constraints

- Everything must stay on free plans with no payment card: Supabase Free, GitHub Free (public repo), Web3Forms Free.
- Repository: `nchain85-boop/nchain85-boop.github.io`, public, served from `main` at the root. Site URL: `https://nchain85-boop.github.io/`.
- The only keys in the repo are the Supabase project URL, the Supabase anon (public) key and the Web3Forms access key, all in `js/config.js`. The service-role key is never used anywhere, including CI.
- Every table has row level security on. Writes are allowed only for users listed in `public.admins`.
- Colours: ground `#0e2a2d`, text `#efe6d6`, muted text `#bfd0cc`, accent `#ff6b4a`. Type: Syne 800 (headline/titles), Inter Tight 400/600 (body).
- Motion: one headline entrance, the swipe rail and the card-to-page view transition. All are disabled under `prefers-reduced-motion: reduce`.
- Responsive from 360px wide. Touch targets ≥ 44px, inputs 16px, visible focus, text contrast ≥ 4.5:1.
- Content from Supabase or the snapshot is always inserted as text or escaped with `esc()`, never as raw HTML.
- Live fetch timeout: 4000 ms. Screenshots: longest side ≤ 1600px, WebP, ≤ 5 MB, bucket `screenshots` (public read).
- Snapshot job: cron `17 6 */3 * *` plus `workflow_dispatch`.
- Copy is sentence case. Buttons say what they do ("Save project", "Delete project", "Send enquiry").

## Review Focus

1. **A site that refuses embedding while "Embed works" is on**: the visitor sees a blank frame. Expect a visible "Not loading? View screenshots" link under every embed (Task 6 test: `embedFallbackLinkPresent`).
2. **A project with no screenshots**: the card and page must not show a broken image. Expect a typographic placeholder (Task 4 test: `cardWithoutScreenshotsUsesPlaceholder`).
3. **Admin text containing `<`, `&` or quotes**: it must display literally and never run (Task 3 test: `escEscapesAllFive`).
4. **A duplicate web address name**: expect "That web address name is already used by another project." instead of a raw database error (Task 8 test: `mapDbError duplicate slug`).
5. **The login expires mid-edit**: expect "Your login has expired. Sign in again; your changes are still in the form." with the form kept (Task 7 test: `mapDbError expired jwt`).
6. **Live data succeeds but nothing is published**: expect a "Projects coming soon" empty state, with no fallback to the snapshot (Task 3 test: `liveEmptyIsNotAFailure`).

---

## File structure

```
index.html                 home page
project.html               single project (?p=<slug>)
admin.html                 admin (noindex)
css/site.css               public look
css/admin.css              admin layout (imports tokens from site.css :root vars)
js/config.js               SUPABASE_URL, SUPABASE_ANON_KEY, WEB3FORMS_KEY, SUPABASE_JS_URL
js/supabase.js             createClient singleton
js/lib/esc.js              esc(str)
js/lib/slug.js             slugify(title)
js/lib/content.js          normalizeLive(), loadContent(), withTimeout()
js/lib/contact.js          validateEnquiry(), sendEnquiry()
js/lib/image.js            fitWithin(), compressToWebp() (browser), screenshotPath()
js/lib/errors.js           mapDbError()
js/lib/render.js           cardHtml(), placeholderHtml() (pure string builders)
js/home.js                 home page controller
js/project.js              project page controller
js/admin/main.js           auth gate + view switching
js/admin/projects.js       list, reorder, delete, edit form
js/admin/screenshots.js    upload, alt, reorder, delete
js/admin/settings.js       site text form
supabase/setup.sql         tables, RLS, storage bucket + policies, seed settings row
scripts/snapshot.mjs       backup job (Node, fetch, anon key)
scripts/check-rls.mjs      anonymous-write refusal check
.github/workflows/snapshot.yml
snapshot/data.json         committed backup (seeded empty)
snapshot/img/              committed backup images
tests/*.test.js            node --test
docs/SETUP.md              Nigel's step-by-step setup guide
docs/superpowers/specs/2026-12-20-portfolio-design.md
docs/superpowers/plans/2026-12-20-portfolio-plan.md
package.json               {"type":"module","scripts":{"test":"node --test tests/"}}
.nojekyll
```

**Content shape** (used by live, snapshot and every renderer):

```js
{ source: 'live'|'snapshot', generatedAt: string|null,
  settings: { display_name, headline, intro, bio, skills: string[], contact_email },
  projects: [{ slug, title, summary, description, live_url, embed_enabled: boolean,
               screenshots: [{ url, alt }] }] }   // projects sorted by sort_order
```

---

### Task 1: Repository, Pages and setup guide (part 1)

**Files:**
- Create: `index.html` (temporary "coming soon" page in the final colours), `.nojekyll`, `package.json`, `tests/smoke.test.js`, `docs/SETUP.md`, the spec and plan under `docs/superpowers/`

**Interfaces:** Produces the repo layout above and `npm test`.

- [ ] **Step 1:** Write `tests/smoke.test.js` asserting `1 + 1 === 2`, to prove the runner works.
- [ ] **Step 2:** Run `npm test`. Expected: 1 pass.
- [ ] **Step 3:** Write `docs/SETUP.md` section 1, "GitHub": create the public repo `nchain85-boop.github.io` (or Claude creates it once GitHub is connected), then Settings → Pages → Source "Deploy from a branch", `main`, `/ (root)`. Include where each button is.
- [ ] **Step 4:** Nigel follows section 1, then push.
- [ ] **Step 5: Verify:** `curl -sI https://nchain85-boop.github.io/` returns 200 and the page shows the coming-soon text.
- [ ] **Step 6:** Commit "scaffold repo and Pages".

### Task 2: Supabase schema, access rules and admin account

**Files:**
- Create: `supabase/setup.sql`, `scripts/check-rls.mjs`, `js/config.js`, `docs/SETUP.md` section 2 "Supabase"

**Interfaces:**
- Produces tables:
  - `projects(id uuid pk default gen_random_uuid(), slug text unique not null check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'), title text not null, summary text not null default '', description text not null default '', live_url text not null, embed_enabled boolean not null default true, published boolean not null default false, sort_order int not null default 0, created_at timestamptz default now(), updated_at timestamptz default now())`, with a trigger that sets `updated_at`
  - `project_screenshots(id uuid pk, project_id uuid not null references projects on delete cascade, path text not null, alt text not null default '', sort_order int not null default 0)`
  - `site_settings(id int pk check (id = 1), display_name text, headline text, intro text, bio text, skills text[] default '{}', contact_email text)`, seeded with row 1
  - `admins(user_id uuid pk references auth.users on delete cascade)`
- Function `public.is_admin() returns boolean` (security definer, `stable`, `set search_path = ''`): `exists(select 1 from public.admins where user_id = auth.uid())`.
- Policies: `projects` select `using (published or is_admin())`, insert/update/delete `is_admin()`. `project_screenshots` select where the parent project is published or `is_admin()`, writes `is_admin()`. `site_settings` select true, update `is_admin()`. `admins`: RLS on with no policies.
- Storage: bucket `screenshots`, public, `file_size_limit` 5242880, `allowed_mime_types` `{image/webp,image/png,image/jpeg}`. `storage.objects` insert/update/delete for `bucket_id = 'screenshots' and public.is_admin()`.
- `js/config.js` exports `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `WEB3FORMS_KEY` (empty until Task 5), `SUPABASE_JS_URL`.
- `scripts/check-rls.mjs` reads URL and key from `js/config.js` and, with no login, tries: insert into projects, update site_settings, delete from projects, select a draft (expects 0 rows), and upload to storage. Exit 0 only if all 5 are refused.

- [ ] **Step 1:** Write `supabase/setup.sql`. It must be re-runnable (`if not exists`, `drop policy if exists`).
- [ ] **Step 2:** Write SETUP section 2: create a free Supabase project (region London `eu-west-2`); run `setup.sql` in the SQL editor; Authentication → Users → Add user (your email and password, auto-confirm); run `insert into admins values ('<your user id>')`; Authentication → Sign In / Providers → turn off "Allow new users to sign up"; Settings → API → copy the Project URL and the anon public key into `js/config.js`. Include a warning in bold: never copy the `service_role` key.
- [ ] **Step 3:** Nigel follows section 2 and pastes the URL and anon key in the chat (both are public).
- [ ] **Step 4:** Write `scripts/check-rls.mjs`. Run `node scripts/check-rls.mjs`. Expected: `5/5 refused` and exit 0.
- [ ] **Step 5:** Commit "supabase schema, rules and RLS check".

### Task 3: Core libraries

**Files:**
- Create: `js/lib/esc.js`, `js/lib/slug.js`, `js/lib/content.js`, `tests/esc.test.js`, `tests/slug.test.js`, `tests/content.test.js`

**Interfaces:**
- `esc(value: unknown) -> string`: escapes `& < > " '`; `null`/`undefined` become `''`.
- `slugify(title: string) -> string`: lower case, accents stripped, non-alphanumerics become single `-`, trimmed, at most 60 characters.
- `withTimeout(promise, ms) -> Promise` rejects with `Error('timeout')`.
- `normalizeLive({ settings, projects, shots }, publicUrlFor: (path) => string) -> Content` (source `'live'`, generatedAt `null`).
- `loadContent({ fetchLive: () => Promise<Content>, fetchSnapshot: () => Promise<Content>, timeoutMs = 4000 }) -> Promise<Content>`.

- [ ] **Step 1: Write failing tests**
  - `escEscapesAllFive`: `esc(`<a href="x">'&'</a>`) === '&lt;a href=&quot;x&quot;&gt;&#39;&amp;&#39;&lt;/a&gt;'`; `esc(null) === ''`.
  - `slugify`: `'Harbour Coffee' → 'harbour-coffee'`, `'  Café — Menu!! ' → 'cafe-menu'`, a 100-character title gives ≤ 60 characters with no trailing `-`.
  - `normalizeLive` sorts projects and screenshots by `sort_order`, maps `path → url` through `publicUrlFor`, and turns `skills: null` into `[]`.
  - `loadContent`: live resolves → `source 'live'`; live rejects → snapshot; live hangs beyond `timeoutMs` (use 20 ms in the test) → snapshot; `liveEmptyIsNotAFailure` (live resolves with `projects: []` → returns live, empty).
- [ ] **Step 2:** `npm test`. Expected: FAIL, modules missing.
- [ ] **Step 3:** Implement the three modules.
- [ ] **Step 4:** `npm test`. Expected: all pass.
- [ ] **Step 5:** Commit "core libraries".

### Task 4: Home page

**Files:**
- Create: `index.html` (replaces the placeholder), `css/site.css`, `js/supabase.js`, `js/lib/render.js`, `js/home.js`, `tests/render.test.js`

**Interfaces:**
- `js/supabase.js` exports `supabase` (created from `SUPABASE_JS_URL` with URL + anon key) and `fetchLiveContent() -> Promise<Content>`, using `normalizeLive` and `storage.from('screenshots').getPublicUrl`.
- Add `fetchSnapshotContent(fetchImpl = fetch) -> Promise<Content>` to `js/lib/content.js` (`fetch('snapshot/data.json')`, source `'snapshot'`). Home and project pages both call `loadContent({ fetchLive: fetchLiveContent, fetchSnapshot: fetchSnapshotContent })`.
- `cardHtml(project) -> string`: an `<article>` with the first screenshot (`loading="lazy"`, alt), title, summary, a "View project" link to `project.html?p=<slug>`, and an "Open live site" link (`target="_blank" rel="noopener"`). All values go through `esc`.
- `placeholderHtml(title) -> string`: a teal block with the title's first letter in Syne, `aria-hidden="true"`.

- [ ] **Step 1: Write failing tests**
  - `cardHtml` contains `href="project.html?p=harbour-coffee"`, the escaped title, and `rel="noopener"`.
  - `cardWithoutScreenshotsUsesPlaceholder`: with `screenshots: []` there is no `<img`, and the placeholder markup is present.
  - A title of `<script>` renders as `&lt;script&gt;`.
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement `render.js`. Then build `index.html` and `site.css` per spec section "What visitors see" and look option D: header (name, Work/About/Contact), headline in two lines (second line coral), intro, swipe rail (`scroll-snap-type: x mandatory`, previous/next buttons ≥ 48px, left/right arrow keys), About (bio and skills list), and a contact section (form markup only; wired in Task 5). Set `view-transition-name: project-<slug>` on each card image for Task 6. Loading state: skeleton cards. Empty state: "Projects coming soon".
- [ ] **Step 4:** `npm test` passes. With a test project added in Supabase directly, serve locally (`python3 -m http.server`) and check at 360px, 768px and 1280px. The rail swipes, the buttons scroll by one card, and a reduced-motion setting removes the headline animation.
- [ ] **Step 5:** Commit "home page".

### Task 5: Contact form

**Files:**
- Create: `js/lib/contact.js`, `tests/contact.test.js`
- Modify: `js/home.js`, `docs/SETUP.md` section 3 "Web3Forms", `js/config.js`

**Interfaces:**
- `validateEnquiry({ name, email, message }) -> { ok: boolean, errors: { name?, email?, message? } }`. Messages: "Enter your name", "Enter an email address like name@example.com", "Tell me a little about what you need built" (minimum 10 characters).
- `sendEnquiry({ name, email, message, botcheck }, accessKey, fetchImpl = fetch) -> Promise<{ ok: boolean, message: string }>`: POSTs JSON to `https://api.web3forms.com/submit` with `access_key`, `subject: 'New portfolio enquiry from ' + name`, `from_name`, `email`, `message`, `botcheck`. If `botcheck` is set, it returns `{ ok: true }` without sending.

- [ ] **Step 1: Write failing tests:** validation cases for each field; `sendEnquiry` with a fake fetch checks the body fields and URL; a fake 500 or a thrown network error gives `{ ok:false, message:"Your enquiry didn't send. Check your connection and try again, or email me directly." }`; `botcheck` set means fetch is never called.
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement, then wire the form: inline field errors, the button disables while sending, success text "Thanks, your enquiry is on its way. I'll reply within two working days." and the form resets. The contact email is shown as text plus a `mailto:` link.
- [ ] **Step 4:** SETUP section 3: get a free access key at web3forms.com for your email, then paste it in the chat (it's public by design). `npm test` passes. Send a real test enquiry and Nigel confirms it arrived.
- [ ] **Step 5:** Commit "contact form".

### Task 6: Project page

**Files:**
- Create: `project.html`, `js/project.js`, `tests/project.test.js`
- Modify: `css/site.css`, `js/lib/render.js`

**Interfaces:**
- `embedHtml(project) -> string` (in render.js): returns `''` when `embed_enabled` is false. Otherwise it returns a container with a "Load live site" state, an `<iframe>` (src set only on activation, `sandbox="allow-scripts allow-same-origin allow-forms allow-popups"`, `title="Live preview of <title>"`), a "Tap to interact" overlay button, and a "Not loading? View screenshots" link.
- `neighbours(projects, slug) -> { prev, next, current }` (in project.js, exported for tests).

- [ ] **Step 1: Write failing tests:** `embedHtml` with `embed_enabled:false` returns `''`; `embedFallbackLinkPresent`; the iframe markup has no `src=` before activation; `neighbours` wraps from first to last; an unknown slug gives `current: null`.
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement the page per spec: title, description (paragraphs split on blank lines, as text), "Open live site", "Get in touch" (`index.html#contact`), tabs "Try it live" / "Screenshots" (ARIA tablist; Screenshots is the only tab when the embed is off), a screenshot rail with a full-size `<dialog>` viewer, and previous/next project links. The overlay is shown only on `(pointer: coarse)` and removed on tap. Add `@view-transition { navigation: auto; }` (inside a no-reduced-motion media query) and give the hero screenshot the matching `view-transition-name`. An unknown slug shows "This project isn't here any more." with a link home. `document.title` = project title + " | " + display name.
- [ ] **Step 4:** `npm test` passes. Browser check: an embeddable site loads after tapping "Try it live"; a site that refuses embedding shows the fallback link; on a 360px width with touch emulation the page scrolls past the embed; the card grows into the page in Chrome.
- [ ] **Step 5:** Commit "project page".

### Task 7: Admin sign-in and shell

**Files:**
- Create: `admin.html`, `css/admin.css`, `js/admin/main.js`, `js/lib/errors.js`, `tests/errors.test.js`

**Interfaces:**
- `mapDbError(error) -> string`: code `23505` with `slug` → "That web address name is already used by another project."; `PGRST301`, `401` or a message containing `JWT expired` → "Your login has expired. Sign in again; your changes are still in the form."; `42501` or a row-level-security message → "Your account isn't allowed to make changes."; anything else → "Something went wrong saving: " + message.
- `main.js` exports `requireAdmin() -> Promise<User|null>` and `showView(name: 'projects'|'edit'|'settings')`.

- [ ] **Step 1: Write failing tests** for each `mapDbError` branch (including `mapDbError duplicate slug` and `mapDbError expired jwt`).
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement. `admin.html` has `<meta name="robots" content="noindex">`, a sign-in form (email, password, "Sign in"), and a header with Projects / Site text / Sign out. Use `supabase.auth.signInWithPassword` and `onAuthStateChange`. A wrong password shows "That email and password don't match." An expired session returns to sign-in without clearing open forms.
- [ ] **Step 4:** `npm test` passes. Browser check: a wrong password is refused; Nigel's login works; signing out returns to the form; refreshing the page keeps the session.
- [ ] **Step 5:** Commit "admin sign-in".

### Task 8: Admin projects

**Files:**
- Create: `js/admin/projects.js`, `tests/admin-projects.test.js`

**Interfaces:**
- Pure helpers (exported, tested): `swapOrder(projects, index, dir: -1|1) -> Array<{id, sort_order}>` (the two rows to update); `projectFromForm(formData) -> object` (trims fields, fills `slug` from `slugify(title)` if it's empty, requires `live_url` to start with `https://`).
- UI: a list with up/down buttons, a Draft/Published marker, Edit, and Delete (an in-page confirm dialog: "Delete <title>? This also deletes its screenshots."). Delete removes storage files under `projects/<id>/` and then the row. The edit form has the fields from the spec, plus an embed preview panel (an iframe of `live_url` with the note "If this stays blank, the site blocks embedding. Turn off Embed works."). Save shows "Project saved" and errors go through `mapDbError`.

- [ ] **Step 1: Write failing tests:** `swapOrder` at the top with `dir -1` returns `[]`; a middle swap exchanges the two `sort_order` values; `projectFromForm` fills the slug, rejects `http://` and `javascript:` with "Enter the full web address, starting with https://".
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement. A new project gets `sort_order = max + 1`.
- [ ] **Step 4:** `npm test` passes. Browser check: add a draft (it's hidden on the public site), publish it (it appears), reorder (the public order follows), a duplicate slug shows the friendly message, and delete removes it.
- [ ] **Step 5:** Commit "admin projects".

### Task 9: Admin screenshots

**Files:**
- Create: `js/lib/image.js`, `js/admin/screenshots.js`, `tests/image.test.js`

**Interfaces:**
- `fitWithin(width, height, max = 1600) -> { width, height }` (scales down only, keeps the ratio, rounds).
- `screenshotPath(projectId, now = Date.now(), rand = Math.random) -> string`: `projects/<projectId>/<now>-<6 base36 chars>.webp`.
- `compressToWebp(file) -> Promise<Blob>` (browser only: `createImageBitmap` + `OffscreenCanvas`, or a canvas fallback; quality 0.82). It rejects with "That file isn't an image." for non-images.

- [ ] **Step 1: Write failing tests:** `fitWithin(3200, 1800) → {1600, 900}`; `fitWithin(800, 600)` is unchanged; `fitWithin(1000, 4000) → {400, 1600}`; `screenshotPath` matches `/^projects\/abc\/\d+-[a-z0-9]{6}\.webp$/`.
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement. Accept multiple files and drag-and-drop, upload one by one with per-file progress ("Uploading 2 of 5"), then insert `project_screenshots` rows. Alt text saves on blur. Reorder uses up/down buttons. Delete removes the file, then the row. The first screenshot is labelled "Card image".
- [ ] **Step 4:** `npm test` passes. Browser check: a 4000px PNG uploads as WebP ≤ 1600px (check its size in the Supabase Storage UI); reordering changes the card image on the public site; delete removes it from storage.
- [ ] **Step 5:** Commit "admin screenshots".

### Task 10: Admin site text

**Files:**
- Create: `js/admin/settings.js`

**Interfaces:** Reads and updates `site_settings` row 1. `skills` is edited as one item per line and saved as an array (blank lines dropped).

- [ ] **Step 1:** Implement the form (display name, headline, intro, bio, "What I build with", contact email) and "Save site text", with errors through `mapDbError`.
- [ ] **Step 2: Verify:** edit each field and reload the public home page. Each change shows, and HTML typed into the bio displays literally.
- [ ] **Step 3:** Commit "admin site text".

### Task 11: Backup copy job

**Files:**
- Create: `scripts/snapshot.mjs`, `tests/snapshot.test.js`, `.github/workflows/snapshot.yml`, `snapshot/data.json` (seed: empty settings, `projects: []`)
- Modify: `docs/SETUP.md` section 4 "Backup job"

**Interfaces:**
- `buildSnapshot(live: Content, imageName: (slug, index) => string, now: Date) -> Content` (exported, pure): source `'snapshot'`, `generatedAt` ISO string, each screenshot `url` replaced with `snapshot/img/<slug>-<index>.webp`.
- The script reads URL and anon key from `js/config.js`, fetches via the REST endpoints (`/rest/v1/...` with `apikey` header, published rows only), downloads images, deletes stale files in `snapshot/img/`, and writes `snapshot/data.json` (2-space JSON).
- Workflow: `on: schedule cron '17 6 */3 * *'` and `workflow_dispatch`; `permissions: contents: write`; Node 20; run the script; commit as `github-actions[bot]` with message `Update backup copy` (always commits, since `generatedAt` changes).

- [ ] **Step 1: Write failing tests:** `buildSnapshot` rewrites urls, keeps order, and sets `generatedAt` from `now`.
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement the script and workflow.
- [ ] **Step 4: Verify:** `node scripts/snapshot.mjs` locally writes data and images. SETUP section 4: Actions tab → "Backup copy" → Run workflow. The run goes green and a commit appears. Then set `SUPABASE_URL` to an invalid host in a local copy: the home and project pages render from the snapshot within about 4 seconds, with images.
- [ ] **Step 5:** Commit "backup copy job".

### Task 12: Launch checks

**Files:**
- Modify: `docs/SETUP.md` (final section "Day to day": adding a project, what to do if Supabase emails about pausing, re-enabling the job)

- [ ] **Step 1:** `npm test`. Expected: all pass.
- [ ] **Step 2:** `node scripts/check-rls.mjs`. Expected: `5/5 refused`.
- [ ] **Step 3:** `grep -rn "service_role" --exclude-dir=docs .` returns nothing. `js/config.js` holds only the URL, anon key and Web3Forms key.
- [ ] **Step 4:** On the live URL, check at 360px and 1280px: home, project (embed and screenshots), contact send, and admin add/edit/delete. Keyboard-only: every control is reachable with visible focus. Reduced motion: no animation.
- [ ] **Step 5:** Commit "launch checks and day-to-day guide", then push. Nigel replaces the sample content with real projects.
