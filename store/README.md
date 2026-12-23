# Store kit — SideQuest, then the Meta Horizon Store

Everything needed to list **Nia's Number Garden World** on Meta Quest.

| What | Where |
|---|---|
| Quest app (sideload / SideQuest / Meta upload) | [`quest/releases/NiasNumberGardenWorld-1.0.1.apk`](../quest/releases/NiasNumberGardenWorld-1.0.1.apk) |
| App bundle (only if a store asks for .aab) | `quest/releases/NiasNumberGardenWorld-1.0.1.aab` |
| Cover art, hero, logo, icons | [`store/art/`](art/) |
| Screenshots, 2560×1440 | [`store/screenshots/`](screenshots/) |
| Privacy policy page | https://mrimagemakers.github.io/NiasVRWorld/privacy.html |
| Rebuild the app | [`quest/build.sh`](../quest/build.sh) |

**App facts** — package name `com.pengamepublishing.niasgarden` (never change it), version 1.0.1 (code 2), opens in a Quest window ("2D" app mode) with **Enter VR** to step inside, Android target SDK 34, signed by PenGame Publishing, LLC.

**Updates are automatic.** The app opens the live site, so anything pushed to this repo shows up in the Quest app the next time it opens. A new APK is only needed when the app's name, icon or store version changes.

---

## Listing copy

**Name:** Nia's Number Garden World
*(Meta asks titles to avoid "VR"; the art uses this exact name.)*

**Short description (≤ 80 characters):**
Step into Nia's Magic Number Garden and play your way through math!

**Long description:**
> Step through the Magic Gate into the world of the book *Nia and the Number Garden* by Darnell E. Clark.
>
> Explore a sunny 3D garden with Nia and her friends — Freddy the Fraction Fox, Addie the Addition Ant, Gwenda the Fairy, Carlo the Counting Caterpillar, Subby the Subtraction Snail, Milly the Multiplication Moth, Skippy the Skip-Counting Squirrel and the Number Eight Butterfly.
>
> • Visit 20+ places from the book: the Addition Bridge, the Fraction Field, the Shape Greenhouse, the Sunflower Maze, the Pattern Pond, the Time Flower, the Market of Money and more.
> • Talk to each character and play their math game: counting, adding, subtracting, fractions, shapes, patterns, skip-counting, multiplying, telling time and money.
> • Hunt for all 24 Golden 8s hidden around the garden.
> • Catch number butterflies in the AR butterfly game.
> • Tap the map to travel anywhere instantly, or visit the Story Library & Bookshop.
> • Play in a window, or press Enter VR to stand inside the garden. Walk with the thumbstick or point and teleport; snap turning keeps it comfortable.
>
> Designed around early math concepts for young learners on the web, and for eligible Quest users and families on headset. No ads, no in-app purchases, no accounts — progress is saved on your headset.
>
> From PenGame Publishing's Bright Minds Explorers series.

**Genres / tags:** Education, Kids, Family, Exploration, Casual
**SideQuest tags:** education, kids, family, math, exploration, casual
**Developer / publisher:** PenGame Publishing, LLC
**Website:** https://pengamepublishing.com
**Support contact:** info@pengamepublishing.com

**Comfort:** Moderate — players can walk smoothly with the left thumbstick or teleport by pointing; turning is in snap steps, never smooth spinning.
**Play modes:** Sitting, Standing
**Input:** Touch controllers
**Devices:** Meta Quest 2, Quest 3, Quest 3S (subject to device testing and Meta age eligibility)
**Price:** Free
**Data collection (store privacy questions):** None. Progress is stored on the device only; no accounts, ads, analytics or tracking. The camera/passthrough is used live for the AR game only and is never recorded or sent.

---

## Art in `store/art/`

Key art: cinematic, film-style art of Nia in a sunlit Magic Number Garden, generated with Meshy (GPT Image 2) from the book's Nia and the game's garden, then upscaled. The text-free originals are in `store/art/source/`. Covers rebuild with `store/tools/keyart_cinematic.py`.

| File | Size | Used for |
|---|---|---|
| `hero-3000x900.png` | 3000×900 | Meta hero cover (title centred, inside the middle 80%) |
| `cover-landscape-2560x1440.png` | 2560×1440 | Meta cover landscape |
| `cover-square-1440x1440.png` | 1440×1440 | Meta cover square, SideQuest square |
| `cover-portrait-1008x1440.png` | 1008×1440 | Meta cover portrait |
| `mini-landscape-1080x360.png` | 1080×360 | Meta mini landscape |
| `logo-transparent.png` | 3077×1061 | Meta logo (transparent, under the 9000×1440 limit) |
| `icon-512x512.png` | 512×512 | Meta icon (same pink 8 as the app's launcher icon) |
| `spatialized-background-512x512.png` | 512×512 | Meta Spatialized Tile — background layer (solid garden) |
| `spatialized-foreground-512x512.png` | 512×512 | Meta Spatialized Tile — foreground layer (Nia, transparent, face inside the 392×392 safe area, no shadow) |
| `spatialized-background-180x180.png`, `spatialized-foreground-180x180.png` | 180×180 | Same two layers, if the form asks for 180×180 |
| `360-preview-equirect-7680x3840.jpg` | 7680×3840 | Meta 360 Preview (equirectangular, 2.16 MB, under the 2.3 MB cap): a real 360° render from the Magic Gate at 1.7 m eye height, no text |
| `icon-256x256.png` | 256×256 | SideQuest / extra |
| `sidequest-banner-1920x1080.png` | 1920×1080 | SideQuest banner |
| `trailer-cover-2560x1440.png` | 2560×1440 | Meta trailer cover image (same design as the landscape cover) |

**Trailer:** `NiasNumberGardenWorld-trailer-1080p.mp4` (44.5 s, 1920×1080, 30 fps, H.264 + AAC, original music). It's kept out of the repo because of its size (83 MB); rebuild it with `store/tools/trailer.py` and `store/tools/music.py`. It uses real in-game screenshots with camera moves and captions; footage recorded inside the Quest headset would make a stronger second version.

Every cover keeps the title between 20% and 70% of the height (out of the top 20% and bottom 30%), has no extra text, prices or badges, and uses the same design across sizes, as Meta's asset guidelines ask.
Screenshots in `store/screenshots/` (10, pick any 5 for Meta) are real 2560×1440 captures from the game in its Quest mode, with no logos or watermarks. Captures taken inside the headset (Meta button → camera) make good extra screenshots and a trailer.

---|---|---|
| `cover-landscape-2560x1440.png` | 2560×1440 | Meta cover landscape |
| `cover-square-1440x1440.png` | 1440×1440 | Meta cover square, SideQuest square |
| `cover-portrait-1008x1440.png` | 1008×1440 | Meta cover portrait |
| `hero-3000x900.png` | 3000×900 | Meta hero (title inside the middle 80%) |
| `mini-landscape-1080x360.png` | 1080×360 | Meta mini landscape |
| `logo-transparent.png` | 2180×712 | Meta logo (transparent) |
| `icon-512x512.png`, `icon-256x256.png` | 512 / 256 | Store icons |
| `sidequest-banner-1920x1080.png` | 1920×1080 | SideQuest banner |
| `trailer-cover-2560x1440.png` | 2560×1440 | Meta trailer cover image (same design as the landscape cover) |

**Trailer:** `NiasNumberGardenWorld-trailer-1080p.mp4` (44.5 s, 1920×1080, 30 fps, H.264 + AAC, original music). It's kept out of the repo because of its size (83 MB); rebuild it with `store/tools/trailer.py` and `store/tools/music.py`. It uses real in-game screenshots with camera moves and captions; footage recorded inside the Quest headset would make a stronger second version.

All cover art keeps the title out of the top and bottom 20%, carries no extra text or badges, and spells the name exactly as above.
Screenshots in `store/screenshots/` (10, pick any 5 for Meta) are real 2560×1440 captures from the game in its Quest mode. Captures taken inside the headset (Meta button → camera) make good extra screenshots and a trailer.

---

## Step 1 — SideQuest (fast, no review)

1. **Test on your Quest first.** Turn on Developer Mode for the headset in the Meta Horizon phone app, connect it to a computer with the SideQuest desktop app, and drag in `NiasNumberGardenWorld-1.0.1.apk`. On the headset it appears under **Library → Unknown Sources**. Check: it opens to the title screen, **Enter the Garden** works, **Enter VR** puts you inside, the controllers teleport and talk to characters.
2. Sign in at **sidequestvr.com** and open the **Developer Portal** → create a developer profile → **Create App**.
3. Fill in the name, short and long descriptions, tags, and the website from above. Upload the banner, square cover, icon and 4–8 screenshots.
4. **APK:** give SideQuest this direct download link —
   `https://github.com/Mrimagemakers/NiasVRWorld/raw/main/quest/releases/NiasNumberGardenWorld-1.0.1.apk`
   (or upload the file). Version 1.0.1.
5. Set the listing to **Private** first, try installing it from SideQuest on your headset, then switch it to **Public**.

## Step 2 — Meta Horizon Store (reviewed)

1. Go to **developers.meta.com/horizon**, create (or join) the **PenGame Publishing** organization and verify it. Meta requires a verified account and a payment method on file even for free apps.
2. **Create New App** → choose **Meta Horizon Store** → platform **Meta Quest (Android)** → name **Nia's Number Garden World**.
3. **Upload the build:** in the dashboard go to **Distribution → Builds → Upload** and pick `NiasNumberGardenWorld-1.0.1.apk`, release channel **ALPHA** first. Add your own account as an alpha tester and install it from the headset's Store to make sure it works.
4. **Store listing (Distribution → Store Listing):** copy, art and screenshots from above; privacy policy URL `https://mrimagemakers.github.io/NiasVRWorld/privacy.html`; support email; comfort, play modes, input and devices from above.
5. **Age rating:** complete the IARC questionnaire (no violence, no user chat, no purchases, no ads, no data collection). Answer the target-audience questions to say the app is designed for children; Meta applies extra review to apps for young users.
6. **Data use / privacy questions:** "No data collected" (see above).
7. Submit the ALPHA build for review → **Submit for Review**. Fix anything reviewers flag, upload a new build with a higher version (see `quest/build.sh`), and resubmit.

### Before you submit — checklist

- [ ] **Remove the browser bar (recommended).** Quest checks that the app and site belong together through a small file at `https://mrimagemakers.github.io/.well-known/assetlinks.json`. That address is the root of your GitHub Pages account, so it lives in a separate repository named **`Mrimagemakers.github.io`**. The existing root repository now includes Nia's certificate alongside the other PenGame apps. Verify the deployed root URL and headset behavior. Until then the app still works, with a thin address bar at the top of its window. (If you later move the game to its own domain, this repo's `.well-known/assetlinks.json` already has the file.)
- [ ] Keep the PenGame sign-in gate switched **off** for this game while it is in review, or describe the sign-in in the listing and privacy policy.
- [x] Add support email to the listing copy.
- [ ] Confirm the child's intended Quest audience with the publisher and complete Meta's age-group self-certification accurately. Quest's supported child age group is 10–12; do not market the headset version to children below the supported age.
- [x] Build and verify a newly signed APK from the backup-disabled manifest with the original signing key — done: `NiasNumberGardenWorld-1.0.1.apk` (version code 2, backup off, original key `51:CE:63…3F:6C`). The old 1.0.0 files were removed.
- [ ] Confirm third-party requests and any account/social/commerce functionality in the actual live Quest build before completing privacy and rating questions.
- [ ] Inside the Quest app, buttons that mention other companies' controllers, glasses or headsets are hidden automatically (Meta's rules forbid showing them). Keep it that way in future changes.

---

## The signing key — keep it safe

The app is signed with **`android.keystore`** (alias `android`). It was delivered to you separately and is **not** in this repo, on purpose — anyone holding it could publish updates as you.

- Keep the keystore and its password together in a safe place (a password manager plus a backup drive).
- **Every future update must be signed with this same key.** If it's lost, Meta and SideQuest treat a new key as a different app.
- Its certificate fingerprint (SHA-256), which also appears in `assetlinks.json`:
  `51:CE:63:0E:31:9B:18:DB:39:BF:CC:3D:3D:C4:9F:F6:5B:D5:46:B7:21:60:4E:F3:59:60:BB:85:8F:6F:3F:6C`
