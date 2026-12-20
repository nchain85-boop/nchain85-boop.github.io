# Setting up your portfolio

These are the steps only you can do. Each one takes a few minutes, and all of them are free. You never need to enter a payment card.

## 1. GitHub: the repository and GitHub Pages

### 1a. Create the repository
1. Open https://github.com/new while signed in as **nchain85-boop**.
2. **Repository name:** `nchain85-boop.github.io` (exactly this, so the site lives at https://nchain85-boop.github.io/).
3. **Description** (optional): `Portfolio of websites and web apps`.
4. Choose **Public**. GitHub Pages is only free for public repositories, and nothing secret will ever be stored in it.
5. Leave **Add a README**, **.gitignore** and **license** all switched off, so the repository starts empty.
6. Press **Create repository**.

### 1b. Let Claude push to it
Claude needs permission to push to the new repository through the Claude GitHub App:
1. Open https://github.com/apps/claude/installations/select_target and choose **nchain85-boop**.
2. Under **Repository access**, either keep **All repositories** or pick **Only select repositories** and add `nchain85-boop.github.io`.
3. Press **Save** (or **Install**).

### 1c. Switch on GitHub Pages (after Claude's first push)
1. In the repository, open **Settings**, then **Pages** in the left menu. On a phone, Settings is in the repository's top menu; you may need to scroll it sideways.
2. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
3. Set **Branch** to `main` and the folder to `/ (root)`, then press **Save**.
4. After a minute or two, https://nchain85-boop.github.io/ shows the "coming soon" page.
