# MBA

One installable PWA that holds the two MBA study apps. Install MBA once and open both from its home page. Each app can still be installed on its own.

**Home:** https://jeyamb.github.io/MBA/

| App | Link | Folder |
| --- | --- | --- |
| MBA Study Notebook | https://jeyamb.github.io/MBA/mba-notebook-pwa/ | [`mba-notebook-pwa/`](mba-notebook-pwa/) |
| MBA Study Guide | https://jeyamb.github.io/MBA/mba-study-guide/ | [`mba-study-guide/`](mba-study-guide/) |

## How it fits together

```
MBA/
├── index.html          home page: one card per app
├── manifest.json       MBA itself is installable (scope: the whole site)
├── sw.js               caches the home page only and leaves the app folders alone
├── icon-*.png
├── build.py            regenerates the home icons and sw.js
├── mba-notebook-pwa/   the notebook app (single page): index.html, manifest.json, sw.js, icons
└── mba-study-guide/    the study guide: index.html, one folder per subject, search, build-scripts/
```

- **Two levels of install.** The MBA manifest covers the whole site. Each app's manifest covers only its own folder, so opening an app and choosing *Install* installs just that app.
- **Offline.** Each app has its own service worker and cache (`mba-notebook-…`, `mba-study-guide-…`, `mba-home-…`). Each one deletes only its own old caches, because every site on `jeyamb.github.io` shares one origin.
- **Back to the home page.** When an app is opened from the MBA home page, a slim "← MBA" strip appears at the top of its main page. It skips the notebook's "Leave site?" check for that one tap, while closing the app still asks as before. It doesn't appear when an app is opened or installed on its own.
- **Data.** The notebook keeps progress in the browser (`mba-progress`, `mba-flash-known`, `mba-theme`). Data saved on another site address doesn't carry over.

## Where the apps come from

Each folder was added with `git subtree` from the original repository on leojai23, so its history is kept:

| Folder | Source |
| --- | --- |
| `mba-notebook-pwa/` | https://github.com/leojai23/mba-notebook-pwa |
| `mba-study-guide/` | https://github.com/leojai23/mba-study-guide |

Changes made here compared with the originals:

- Each service worker deletes only its own old caches. The cache versions were renamed `…-mba-1`.
- Each app's main page has the "← MBA" strip just before the end of the page, plus a one-line script right after `<meta charset>` that lets the strip skip the "Leave site?" check.

To bring in later changes from an original repository:

```
git subtree pull --prefix=mba-study-guide https://github.com/leojai23/mba-study-guide.git main
```

After a pull, check three things:

1. The app's `sw.js` still deletes only its own caches.
2. Both strip pieces are still in its `index.html`.
3. You bumped the app's cache name so browsers pick up the update.

## Updating the home page

1. Edit `index.html`.
2. Run `python build.py` to refresh `sw.js` with a new cache hash (needs Pillow for the icons).
3. Commit and push. GitHub Pages redeploys in about 1–3 minutes.
