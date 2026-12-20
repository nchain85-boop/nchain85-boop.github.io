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

## 2. Supabase: database, login and screenshot storage

### 2a. Create the project
1. Go to https://supabase.com and press **Start your project**. Sign up (signing in with GitHub is easiest). No card is asked for on the Free plan.
2. Press **New project**. If asked for an organisation, create one on the **Free** plan.
3. **Name:** `portfolio`. **Database password:** press **Generate a password** and save it in your password manager (you won't need it day to day). **Region:** Europe West (London).
4. If you see options about the Data API, leave **Enable Data API** switched on. Leave any other options at their defaults.
5. Press **Create new project** and wait a minute or two for it to finish.

### 2b. Create the tables and access rules
1. In the left menu open **SQL Editor**, then press **New query**.
2. Open `supabase/setup.sql` in the repository (https://github.com/nchain85-boop/nchain85-boop.github.io/blob/main/supabase/setup.sql), press the **Copy raw file** button, and paste everything into the editor.
3. Press **Run**. It should finish with "Success. No rows returned". If Supabase warns that the query contains destructive operations, that refers to the `drop policy if exists` lines, which only replace the rules this script itself creates. Press **Run this query**.

### 2c. Create your admin login
1. Open **Authentication**, then **Users**, then **Add user**, then **Create new user**.
2. Enter your email and a strong password, tick **Auto Confirm User**, and press **Create user**.
3. Click your new user and copy its **User UID** (a long code like `3f2a9c1e-…`).
4. Go back to **SQL Editor**, open a new query, paste this with your UID in place of the example, and press **Run**:
   ```sql
   insert into public.admins (user_id) values ('PASTE-YOUR-USER-UID-HERE');
   ```

### 2d. Stop anyone else signing up
1. Open **Authentication**, then **Sign In / Providers**.
2. Switch off **Allow new users to sign up**, then press **Save changes**.

### 2e. Send Claude the two public values
1. Open **Project Settings** (the cog), then **Data API** (or **API**). Copy the **Project URL**.
2. Open **API Keys**. Copy the **anon public** key (it starts with `eyJ`). If you only see "publishable" and "secret" keys, copy the **publishable** key instead.
3. Paste both into the chat. Both are designed to be public.

> **Never copy or share the `service_role` or "secret" key.** It bypasses every access rule. This project never needs it.

## 3. Web3Forms: where enquiries are sent

1. Go to https://web3forms.com and enter the email address where you want enquiries to arrive. Press **Create Access Key**.
2. Web3Forms emails you the access key (a code like `a1b2c3d4-…`). Paste it into the chat. It's public by design and can only send mail to you.

## 4. The backup copy job

This job runs on its own every 3 days. To run it now (for example, right after adding projects):
1. In the repository, open the **Actions** tab. If GitHub asks, press **I understand my workflows, go ahead and enable them**.
2. Choose **Backup copy** on the left, then **Run workflow**, then the green **Run workflow** button.
3. After about a minute the run shows a green tick, and a commit called "Update backup copy" appears.

If GitHub ever emails you that the scheduled workflow was disabled, open Actions → Backup copy and press **Enable workflow**.
