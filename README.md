# inklayer.app

The InkLayer website, served by GitHub Pages at https://inklayer.app.

```sh
python3 build.py [path/to/InkLayer/store_assets/public_web/published]
```

`build.py` writes every page:

| Path | Page |
| --- | --- |
| `/`, `/index.zh-TW.html` | Home, from the copy in `build.py` |
| `/privacy/` (alias `privacy.html`), `/privacy.zh-TW.html` | Privacy Policy |
| `/support/` (alias `support.html`), `/support.zh-TW.html` | Support |
| `/404.html` | Not found |
| `/online-notebook/`, `/pdf-annotator/`, `/epub-reader/`, `/windows/`, `/vertical-chinese/`, `/webdav-notes/`, `/lecture-notes/`, `/goodnotes-alternative/`, `/notability-alternative/`, `/obsidian-alternative/` (and `*.zh-TW.html`) | Task and comparison pages, one per search intent, from the copy in `pages.py` |
| `/sitemap.xml`, `/robots.txt`, `/llms.txt`, `/llms-full.txt` | Generated sitemap (with `hreflang` alternates and `lastmod` from Git), crawler policy (welcoming major search and AI crawlers), and machine-readable Markdown summaries for AI indexing |

The privacy and support pages take their text from the InkLayer repository's
`store_assets/public_web/published/` (the pages the App Store links to) and
add this site's header and footer; change the text there, then rebuild.

The home page's `#android` section is the way into the Google Play closed test
(`ANDROID_GROUP`, `ANDROID_OPT_IN` in `build.py`). Replace it with the store
link when the Android app is public.

The home page claims only what the App Store version does; the next
version's features go under "New in …" (`soon*` in `build.py`), which says
which platforms have it. Images in `assets/img/` come
from the App Store screenshots (`cwebp`); `og-*.png` are the social cards.
Plain HTML and CSS, readable without JavaScript; motion respects
"Reduce Motion".

People rarely search for "InkLayer" (the name is shared with other
products). The task pages answer what they do search for, carry
`SoftwareApplication`, `FAQPage` and `BreadcrumbList` structured data, and
link to the Web App. Add a page by adding an entry to `TASK_PAGES`.
