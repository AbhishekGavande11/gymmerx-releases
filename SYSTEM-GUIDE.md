# LiftGenie: how the whole system works

Last updated: 16 December 2026 (app Version 1). The full technical guidebook is the PDF "LiftGenie Guidebook".
Versions are now plain numbers inside the app (Version 1, 2, 3...); the website shows no version number.
LiftGenie was called GymmerX until v1.12.0. Many technical names (repos, Firebase project, app ID, laptop folder) still say "gymmerx" on purpose: changing them would break logins, updates and saved data.

---

## 1. The big picture

```
                 YOU (developer)
                      |
   +------------------+-------------------+
   |                                      |
 App code                           Website code
 GitHub: AbhishekGavande11/gymmerx  GitHub: AbhishekGavande11/gymmerx-releases
 (private)                          (public)
   |                                      |
 GitHub Actions builds the APK      docs/          = website pages
   |                                docs/admin/    = admin dashboard
 Laptop signs it with your key      LiftGenie.apk  = file people download
   |                                deploy/        = publish script
 Desktop\GymmerX\Releases                 |
   |                                Cloud Shell runs the publish script
   +--> copy APK into gymmerx-releases    |
                                          v
                     Firebase project  gymmerx-dc2b6  (Google, free Spark plan)
                     - Authentication : user accounts (email + password)
                     - Firestore      : all user data (Mumbai server)
                     - Analytics      : app + website usage
                     - Remote Config  : in-app notice, daily tip, version info
                     - AI Logic       : Gemini for the meal scanner
                     - Hosting        : liftgenie.web.app (website + /admin)
                                        gymmerx.web.app (forwards to liftgenie)
                                          ^
                                          |
                     Users' phones: LiftGenie app signs in and syncs here
```

---

## 2. Where every piece lives

| Piece | Where | What it is |
|---|---|---|
| App source code | github.com/AbhishekGavande11/gymmerx (private) | React + Vite + Capacitor. Android and iOS projects inside. |
| App builds | GitHub → gymmerx → Actions | Every push builds `LiftGenie-release-unsigned` (APK) and an iOS test build. |
| Signing key | Laptop: `Desktop\GymmerX\Keys\gymmerx-release.jks` + `KEY-INFO.txt` | Proves updates come from you. **Never share it, back it up (USB / Drive).** If lost, users can't update over the old app. |
| Signed APKs | Laptop: `Desktop\GymmerX\Releases\` + `VERSIONS.txt` | Every version you released, with size and SHA-256. |
| Website + download file | github.com/AbhishekGavande11/gymmerx-releases (public) | `docs/` pages, `LiftGenie.apk` (and `GymmerX.apk` for old links). |
| Live website | https://liftgenie.web.app | Firebase Hosting, site "liftgenie". |
| Old address | https://gymmerx.web.app | Forwards every page to liftgenie.web.app. Keep it. |
| Admin dashboard | https://liftgenie.web.app/admin/ | See users, stats, send emails. Login = your app email + password. |
| Admin source | gymmerx repo, folder `admin/` | Built into one file, copied to `docs/admin/index.html`. |
| User database | Firebase console → project gymmerx-dc2b6 → Firestore | `users/{id}` with `logs`, `activities`, `foods` inside. |
| Security rules | gymmerx repo `firestore.rules` | Users see only their own data; admins can read all, never change. |
| Admin list | Firestore collection `admins` | One document per admin (your account ID is there). |
| Emails | Admin dashboard → Mail | Sent by hand from your Gmail for now. The automatic "Email Engine" (Apps Script) was never authorised. |
| Search Google | search.google.com/search-console | Property https://liftgenie.web.app/ verified, sitemap sent. Keep `docs/google7131bd7d0cf5f00b.html`. |

---

## 3. How to see your users

**Easiest: the admin dashboard**
1. Open https://liftgenie.web.app/admin/ (works on phone too).
2. Sign in with the same email and password you use in the app.
3. Overview shows total users, new sign-ups (last 30 days), active today / this week, workouts logged.
4. Users table: tap a user to see profile, workouts, food log, body weight, walks/runs, last active.
5. "Download CSV" / "Export everything" gives you an Excel-ready file.

**Raw data: Firebase console**
- Accounts list: https://console.firebase.google.com/project/gymmerx-dc2b6/authentication/users
  (email, sign-up date, last sign-in).
- All saved data: https://console.firebase.google.com/project/gymmerx-dc2b6/firestore/data
  open `users` → pick a user ID → see fields and sub-collections.
- Look only. Don't edit or delete documents here unless you mean to change a real user's data.

**Add another admin:** that person signs in on /admin, copies the ID shown, and you create a document with that ID in the `admins` collection. Delete the document to remove them.

---

## 4. How to track the website

**Visitors, pages, countries, devices, downloads: Google Analytics**
1. Open https://analytics.google.com and pick the property linked to Firebase project gymmerx-dc2b6.
2. Reports → Realtime: people on the site right now.
3. Reports → Engagement → Pages and screens: which pages are read.
4. Reports → Engagement → Events → `apk_download`: how many people tapped Download.
5. The app reports to the same property. To see only the website, add a filter **Hostname = liftgenie.web.app**.
   (Optional: create a separate Web stream in Admin → Data streams and replace `G-Z80M8YKDFT` in the three pages in `docs/` with the new ID.)

**Google search: Search Console** (https://search.google.com/search-console)
- Performance: what people searched, clicks and position on Google.
- Pages: which pages Google has indexed.

**Traffic and bandwidth: Firebase Hosting**
- https://console.firebase.google.com/project/gymmerx-dc2b6/hosting → site liftgenie → Usage.
- Free plan limit is 10 GB stored and 360 MB/day transfer. The APK is downloaded from GitHub, not Firebase, so it doesn't use this.

**App usage (inside the app)**
- https://console.firebase.google.com/project/gymmerx-dc2b6/analytics: daily active users, events such as workouts logged, app versions.

---

## 5. How to deploy (step by step)

### A. Change only the website
1. Edit files in `docs/` (GitHub's pencil icon is enough) and commit to `main`.
2. The **Publish website** action (`.github/workflows/publish-website.yml`) publishes it by itself in about a minute. Check Actions for a green tick.
   One-time setup: repository secret `FIREBASE_SERVICE_ACCOUNT` (see the handbook, section 12A).
   Fallback without the secret: in Cloud Shell run
   `rm -rf gx; git clone -q https://github.com/AbhishekGavande11/gymmerx-releases gx && python3 gx/deploy/firebase_deploy.py`

### B. Release a new app version
1. In the gymmerx repo set the next version: `src/lib/remote.ts` APP_VERSION = '2' and `android/app/build.gradle` versionName "2" with versionCode +1 (also `package.json` version 2.0.0). Push to `main`.
2. gymmerx → Actions → **Release APK** → Run workflow. It builds, signs, creates the GitHub Release and puts the APK on this site with the new size and SHA-256 (`deploy/new_release.py`). Secrets needed: see the handbook, section 12B and 12C.
3. Rewrite the "What's new" part of `docs/index.html` by hand (standing rule: every update is explained on the site).
4. Save a copy in `Desktop\GymmerX\Releases` and add a line to `VERSIONS.txt`.

### C. Update the admin dashboard
Change `admin/` in the gymmerx repo and push to `main`. The **Publish admin dashboard** action builds it, copies it to `docs/admin/index.html` here, and the site publishes itself.

### D. Change database security rules
1. Edit `firestore.rules` in the gymmerx repo.
2. Firebase console → Firestore → Rules → paste → **Publish**.

### E. Change in-app notice or tip (no new APK)
Firebase console → Remote Config → edit `notice` or `daily_tip` → Publish.

---

## 6. Laptop folder `Desktop\GymmerX`

| Folder | Use |
|---|---|
| `Releases` | All signed APKs + `VERSIONS.txt`. Keep. |
| `Keys` | Signing key. Keep safe, back up, never upload to GitHub. |
| `Admin` | Old offline copy of the dashboard. The online one at /admin is newer. |
| `Server` | Old v1.8.0 live-update files. Not used any more. Safe to archive. |

---

## 7. Things to fix before selling

- **21 January 2027:** Firebase turns App Check back on for the AI meal scanner. Add App Check (Play Integrity) before then, or the online scan stops (the offline scanner still works).
- Email Engine: authorise the Apps Script once (Run → Allow) if you want automatic welcome emails.
- Add a support email address to the privacy page.
- Play Store: needs a signed AAB, a closed test with 12 testers for 14 days, and the background-location declaration.
