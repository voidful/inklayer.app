#!/usr/bin/env python3
"""Builds the inklayer.app pages.

    python3 build.py [path/to/store_assets/public_web/published]

The home pages (English and Traditional Chinese) come from the copy below.
The privacy policy and support pages come from the published copies in the
InkLayer repository (`store_assets/public_web/published/`), the same text the
App Store and Google Play link to, wrapped in this site's header and footer.
Every claim on the home page must hold for the version in the App Store;
the panel near the end lists what the latest version added.
"""

import hashlib
import html
from html.parser import HTMLParser
import json
import re
import sys
from datetime import date
from pathlib import Path

from pages import TASK_PAGES, TASK_UI

SITE = Path(__file__).resolve().parent
PUBLISHED = Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else Path.home()
    / "PycharmProjects/Codex/2026-10-08/task/InkLayer/store_assets/public_web/published"
)
APP_STORE = "https://apps.apple.com/app/id6824608659"
# The Android app is in Google Play closed testing: join the group, then opt in.
ANDROID_GROUP = "https://groups.google.com/g/inklayer-android-testers"
ANDROID_OPT_IN = "https://play.google.com/apps/testing/com.inklayer.inklayer"
SUPPORT_EMAIL = "support@eric-lam.com"
# The version on the App Store for iPhone and iPad and in the Web App.
# Update it with the "What's new" section (soon_* keys) at each release.
APP_VERSION = "1.9.0"
# Other products share the name. Search engines and AI assistants mix them up,
# so the structured data and llms.txt say which InkLayer this is.
DISAMBIGUATION = (
    "InkLayer at inklayer.app is a note-taking app for iPhone, iPad, Mac and the web, made by voidful. "
    "It is not the InkLayer JavaScript PDF SDK (inklayer.dev), the InkLayer Chrome drawing extension, "
    "or the InkLayer sketch-segmentation research project."
)
# write() swaps this for the date the page's content last changed.
DATE_TOKEN = "__DATE_MODIFIED__"

# --- Icons (24×24, stroked like the app's outlined icons) --------------------

def icon(paths: str) -> str:
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
    )


ICONS = {
    "account": icon('<circle cx="12" cy="8" r="3.5"/><path d="M5 20c1.2-3.6 4-5.5 7-5.5s5.8 1.9 7 5.5"/><path d="M4 4l16 16"/>'),
    "offline": icon('<path d="M2.5 9.5a14 14 0 0 1 5-3"/><path d="M12 5.5a14 14 0 0 1 9.5 4"/><path d="M6 13a9 9 0 0 1 4-2"/><path d="M15.5 12a9 9 0 0 1 2.5 1"/><circle cx="12" cy="18" r="1.2"/><path d="M3 3l18 18"/>'),
    "privacy": icon('<path d="M12 3l7 3v5c0 4.6-2.9 8.4-7 10-4.1-1.6-7-5.4-7-10V6z"/><path d="M9 12l2 2 4-4"/>'),
    "folder": icon('<path d="M3.5 7.5a2 2 0 0 1 2-2h4l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>'),
    "sync": icon('<path d="M20 11a8 8 0 0 0-14.3-4.6L4 8"/><path d="M4 4v4h4"/><path d="M4 13a8 8 0 0 0 14.3 4.6L20 16"/><path d="M20 20v-4h-4"/>'),
    "pencil": icon('<path d="M4 20l1-4L16.5 4.5a2.1 2.1 0 0 1 3 3L8 19z"/><path d="M14.5 6.5l3 3"/>'),
    "mic": icon('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0"/><path d="M12 17.5V21"/>'),
    "present": icon('<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8"/><path d="M12 16v4"/><path d="M10 8.5l4 1.8-4 1.7z"/>'),
    "eink": icon('<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8.5 8h7"/><path d="M8.5 11.5h7"/><path d="M8.5 15h4"/>'),
    "export": icon('<path d="M12 15V3.5"/><path d="M8 7.5l4-4 4 4"/><path d="M5 12v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/>'),
    "lock": icon('<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>'),
    "practice": icon('<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M12 4v16M4 12h16" stroke-dasharray="2 2.6"/>'),
    "review": icon('<path d="M20 12a8 8 0 1 1-2.3-5.7"/><path d="M20 3.5V8h-4.5"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>'),
    "form": icon('<path d="M6 3h9l4 4v13a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z"/><path d="M15 3v4h4"/><rect x="8" y="10.5" width="3.2" height="3.2" rx="0.6"/><path d="M13.5 12h3"/><path d="M8 17h8.5"/>'),
    "android": icon('<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M10.5 18.5h3"/>'),
    "web": icon('<circle cx="12" cy="12" r="9"/><path d="M3.6 9h16.8M3.6 15h16.8"/><path d="M12 3a13.5 13.5 0 0 1 0 18M12 3a13.5 13.5 0 0 0 0 18"/>'),
    "book": icon('<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H12v17H6.5A2.5 2.5 0 0 0 4 21z"/><path d="M20 5.5A2.5 2.5 0 0 0 17.5 3H12v17h5.5A2.5 2.5 0 0 1 20 21z"/>'),
    "vertical": icon('<path d="M17 5v14M17 19l-2.5-2.5M17 19l2.5-2.5"/><path d="M7 5h6M10 5v14M7.5 10.5h5"/>'),
    "flow": icon('<rect x="3" y="4" width="7" height="5" rx="1.2"/><rect x="14" y="15" width="7" height="5" rx="1.2"/><path d="M10 6.5h4a2 2 0 0 1 2 2V15"/>'),
    "pdf": icon('<path d="M6 3h9l4 4v13a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z"/><path d="M15 3v4h4"/><path d="M8.5 13c2-2.5 3.5 1.5 5.5-1s2.5 1 3 0"/>'),
    "canvas": icon('<rect x="3" y="3" width="8" height="8" rx="1.5"/><rect x="13" y="13" width="8" height="8" rx="1.5"/><path d="M13 7h4a2 2 0 0 1 2 2v2"/><path d="M11 17H7a2 2 0 0 1-2-2v-2"/>'),
    "install": icon('<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M12 7.5v6"/><path d="M9.5 11l2.5 2.5 2.5-2.5"/><path d="M8 20.5h8"/>'),
    "layers": icon('<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 12.5l9 5 9-5"/><path d="M3 17l9 5 9-5"/>'),
    "note": icon('<path d="M5 4h14v11l-5 5H5z"/><path d="M14 20v-5h5"/><path d="M8.5 8.5h7M8.5 12h4"/>'),
    "search": icon('<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>'),
    "variants": icon('<path d="M4 6h8M8 4v2M5.5 6c.5 3 2.5 5.5 6 7"/><path d="M10.5 6c-.7 3-2.6 5.5-6 7"/><path d="M13 20l3.5-9 3.5 9M14.3 17h4.4"/>'),
    "audio": icon('<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6"/><path d="M18 6.5a7.5 7.5 0 0 1 0 11"/>'),
    "library": icon('<rect x="4" y="4" width="4" height="16" rx="1"/><rect x="10" y="4" width="4" height="16" rx="1"/><path d="M16.5 5.2l3.3-.9 3 15-3.3.9z" transform="translate(-1.5 0)"/>'),
    "ai": icon('<path d="M12 3l1.7 4.3L18 9l-4.3 1.7L12 15l-1.7-4.3L6 9l4.3-1.7z"/><path d="M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9z"/>'),
}

# --- Hand-drawn ink ------------------------------------------------------------

CIRCLE = (
    '<svg class="circle" viewBox="0 0 400 100" preserveAspectRatio="none" aria-hidden="true">'
    '<path class="ink-stroke draw" style="--len:1100" stroke="var(--red-ink)" stroke-width="4" '
    'vector-effect="non-scaling-stroke" d="M30 22C120 4 300 2 372 22c34 10 30 40-6 54-70 26-250 26-320 8'
    'C2 72-6 44 34 26c40-16 110-20 170-18"/></svg>'
)
SCRIBBLE = (
    '<svg class="scribble" viewBox="0 0 260 120" aria-hidden="true"><path class="ink-stroke" '
    'stroke="currentColor" stroke-width="5" d="M8 80c30-60 60-60 70-10s40 40 60-10 50-50 70 0 30 30 44 10"/></svg>'
)


def layers_art(labels: dict) -> str:
    """Three sheets stacked, drawn in the app's three inks."""
    sheets = [
        ("var(--navy-ink)", 190, labels["pdf"]),
        ("var(--green-ink)", 120, labels["text"]),
        ("var(--red-ink)", 50, labels["ink"]),
    ]
    parts = []
    for color, y, label in sheets:
        parts.append(
            f'<path d="M70 {y}l170 0c14 0 22 4 30 12l58 52c6 6 2 10-6 10H150c-12 0-20-4-28-12l-58-52c-6-6-4-10 6-10z" '
            f'fill="var(--paper)" fill-opacity="0.92" stroke="{color}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<text class="layer-label" x="352" y="{y + 44}">{html.escape(label)}</text>'
        )
    # A little writing on the top sheet and a line of text on the middle one.
    parts.append(
        '<path class="ink-stroke" stroke="var(--red-ink)" stroke-width="3" '
        'd="M140 70c12-10 22 8 32-2s22 8 34-2 20 6 30 0"/>'
        '<path class="ink-stroke" stroke="var(--green-ink)" stroke-width="3" opacity="0.6" d="M150 142h90M162 154h60"/>'
    )
    return (
        '<div class="layers-art" role="img" aria-label="'
        + html.escape(labels["aria"])
        + '"><svg viewBox="0 0 460 300" aria-hidden="true">'
        + "".join(parts)
        + "</svg></div>"
    )


# --- Copy ---------------------------------------------------------------------

COPY = {
    "en": {
        "lang": "en",
        "file": "index.html",
        "other_file": "/index.zh-TW.html",
        "other_label": "繁體中文",
        "other_lang": "zh-Hant",
        "suffix": "en",
        "title": "InkLayer — Handwriting, PDFs, EPUBs and notes on one canvas",
        "description": "Handwriting, PDFs, EPUB books, Markdown notes and slide decks on one canvas, in files you own. For iPhone, iPad, Mac and Web. No account, no ads.",
        "nav": [("#features", "Features"), ("#next", "What's new"), ("#yours", "Your files"), ("#pricing", "Pricing"), ("/app/", "Web App"), ("/support/", "Support")],
        "cta": "Get InkLayer",
        "web_cta": "Open Web App",
        "android_cta": "Try the Android beta",
        "eyebrow": "For iPhone, iPad, Mac and the Web",
        "h1": 'Handwriting, PDFs and notes, on <span class="inked">one canvas{circle}</span>.',
        "lede": "InkLayer keeps every layer separate and every file yours: write on PDFs and EPUB books without altering them, set Chinese down the page, link Markdown notes, and present straight from the canvas.",
        "cta_note": "Free to download, or open straight in your browser · No account needed",
        "badge_alt": "Download on the App Store",
        "hero_alt": "InkLayer on a Mac: a canvas with notes, a PDF page and handwriting",
        "phone_alt": "InkLayer on iPhone: handwriting on a PDF",
        "promises": [("account", "No account"), ("offline", "Works offline"), ("privacy", "No ads, no tracking"), ("folder", "Files you own")],
        "features": [
            {
                "id": "pdf", "kicker": "PDF & EPUB annotation",
                "h2": 'Write on PDFs and books. <span class="marker">The original stays untouched.</span>',
                "p": "Mark up lecture slides, papers, contracts and EPUB books with Apple Pencil or a stylus. Your handwriting lives beside the file—following reflowed EPUB text at any size—while the source never changes.",
                "checks": ["Pens, highlighters, shapes and a full lasso", "Select text to translate, or lasso a passage into a note with its page number", "On-device handwriting recognition so every word stays searchable"],
                "img": "ipad-pdf", "alt": "InkLayer on iPad: a PDF with handwriting, highlights and drawings", "device": "tablet",
            },
            {
                "id": "layers", "kicker": "Layers",
                "h2": "Everything is a layer.",
                "p": "The PDF, typed text, handwriting and images stay separate. Hide what you don't need, lock what's finished, and choose where new ink goes.",
                "checks": ["Show, hide, fade and lock each layer", "Drag layers into the order you want", "Export searchable PDFs with or without your ink"],
                "art": {"pdf": "PDF", "text": "Text & images", "ink": "Handwriting", "aria": "Three layers: a PDF at the bottom, text and images above it, handwriting on top"},
            },
            {
                "id": "notes", "kicker": "Markdown & vertical Chinese",
                "h2": "Notes that link to each other.",
                "p": "Write in Markdown with links, backlinks, tags, maths and a graph of how ideas connect. Set notes, cards and PDF text boxes horizontally or down the page in Chinese, with one-step Simplified to Traditional conversion.",
                "checks": ["[[Links]], backlinks, tags and math equations", "Vertical Chinese layout with ink that turns with the text", "Convert Simplified to Traditional Chinese, words and all (软件 → 軟體)"],
                "img": "mac-note", "alt": "InkLayer on a Mac: a Markdown note with handwriting", "device": "window",
            },
            {
                "id": "canvas", "kicker": "Infinite canvas & slides",
                "h2": "A desk for ideas—and the talk.",
                "p": "Lay out pages, PDFs, EPUB excerpts, notes, flowcharts, video and recordings on one canvas, or turn them into slide decks with transitions, PowerPoint (.pptx) import/export and live audience Q&A.",
                "checks": ["Canvas resources list, flowcharts and filterable database tables", "Paper pages in white, cream or black with grids and lines", "Present full screen or share a live link for polls, word clouds and Q&A"],
                "img": "ipad-canvas", "alt": "InkLayer on iPad: a canvas of cards, a PDF and a mind map in ink", "device": "tablet",
            },
        ],
        "yours_h2": "Your notes. Your files.",
        "yours_p": "There's no cloud account to sign up for. A library is a folder on your device, and it stays readable without InkLayer.",
        "yours_link": ("/format/", "How the files are stored"),
        "cards": [
            ("folder", "Yours to keep", "A library is a folder of Markdown, PDFs and small sidecar files. Open it with other apps, or export passphrase-encrypted backups anywhere."),
            ("privacy", "Private by design", "No account, no ads, no analytics in the app. Handwriting, speech transcripts and translation run on your device, and nothing you write is sent to us."),
            ("sync", "Sync your way", "Keep your library in iCloud Drive, or sync it through your own Google Drive or WebDAV server across iPhone, iPad, Mac and the Web—never overwriting conflicts."),
        ],
        "chips": [("iCloud Drive", False), ("Google Drive", False), ("WebDAV", False)],
        "grid_h2": "Made for the way you work.",
        "grid": [
            ("pencil", "Apple Pencil & precision ink", "Pressure-sensitive pens, highlighters, precision eraser, full lasso (resize, rotate, recolor) and shapes that straighten themselves."),
            ("book", "EPUB books & read aloud", "Read EPUBs down the page or across in Song or Kai typefaces; write and highlight beside reflowed text, listen aloud and organize thousands of books."),
            ("vertical", "Vertical Chinese & variants", "Write down the page in notes, canvas cards and PDF text boxes; display books in Taiwan or Hong Kong forms and convert notes in one tap."),
            ("present", "Slides & live audiences", "Design slides by typing or by hand, import and export .pptx, present with transitions and a laser pointer, and run live polls and Q&A on phones."),
            ("mic", "Recordings & transcripts", "Record while you write, even with the screen locked, and replay ink stroke by stroke; on-device transcripts and live captions make lectures searchable."),
            ("practice", "Paper & practice sheets", "Ruled, grid, dotted, engineering, 田字格, 米字格 and four-line paper in white, cream or black, where ink switches light automatically."),
            ("flow", "Flowcharts, tables & recall", "Connect cards into flowcharts, organize documents in database tables, see all canvas resources at once, and quiz yourself with masking tape."),
            ("review", "Review & wordbook", "Pages marked as mistakes return after 1, 3, 7 and 14 days, and vocabulary lists keep every word beside the sentence it came from."),
            ("web", "InkLayer on the Web", "Open inklayer.app/app in any browser with zero sign-in, publish notes as web pages, and sync libraries with Google Drive or WebDAV."),
            ("ai", "Claude & ChatGPT on Mac", "With InkLayer Plus, let Claude or ChatGPT read recordings and canvases to create mind maps linked back to sources.", ("/mcp/", "Setup guide")),
            ("export", "PDF forms & export", "Fill PDF forms while keeping the original clean, and export searchable PDFs, PowerPoint decks (.pptx), images or video."),
            ("eink", "E-ink tablet mode", "Grayscale palette, high contrast and animations turned off so writing stays crisp on Android e-paper tablets."),
        ],
        "soon_badge": "New in 1.9.0",
        "soon_h2": "Easier reading, handier canvases.",
        "soon_p": "InkLayer 1.9.0 is on the App Store for iPhone and iPad, and in the Web App. The Mac update follows once Apple approves it.",
        "new_tiles": [
            ("pdf", [("new-pdf-before", "A lecture page on iPhone with wide margins and small text", "Before"), ("iphone-pdf", "The same page with its margins trimmed, so the text fills the screen", "Margins trimmed")], "PDFs you can read on a phone", "Trim the white margins and the text grows to fill the screen. Your handwriting stays where you wrote it."),
            ("comics", [("new-comics", "A comic page on iPhone, split from a two-page spread", "")], "Comics and novels", "Add CBZ comics and TXT novels to your books. Two-page spreads split into single pages."),
            ("night", [("new-dark", "A PDF with a dark page and light text; the ink keeps its colors", "")], "Dark pages at night", "Give any PDF dark pages. Pictures and ink stay clear."),
            ("lasso", [("new-lasso", "Handwriting on a canvas inside a selection box with handles to resize and rotate it", "")], "Circle it, then resize or turn it", "Lasso your handwriting and drag the handles. Change its color and thickness in the same place."),
        ],
        "soon": [
            ("A look like paper", "Warmer colors in light and dark, and colors that stay readable on e-paper screens."),
            ("Quicker canvases", "Double-click to write a card, and paste screenshots where you need them."),
            ("Notes on video frames", "Capture a frame from a lecture video, then tap below it and type."),
            ("Pages in your order", "Drag the pages of a notebook or PDF to rearrange them, and find and replace text in docs."),
            ("Find your place in a PDF", "Go to a page by its number, and highlight the words you select."),
            ("Share what you read", "Write a review on CultureLog with the book title filled in, or take a quote to Swaylia to make it a picture."),
        ],
        "guides_h2": "Guides & comparisons",
        "guides_p": "Pick the workflow you came for, read the open file format spec, or compare InkLayer honestly with Goodnotes, Notability and Obsidian.",
        "guides_extra": [
            ("/format/", "Open file format", "How Markdown, JSON Canvas, untouched PDFs and sidecar ink logs are stored."),
            ("/mcp/", "Claude & ChatGPT (MCP)", "Set up local AI apps on Mac to turn lecture recordings into timestamped notes."),
        ],
        "faq_h2": "Frequently asked questions",
        "faq": [
            ("What is InkLayer?", "InkLayer is a local-first note-taking, PDF annotation and EPUB reading app by voidful. It combines handwriting layers, Markdown notes with wikilinks, JSON Canvas boards, slides and synced lecture audio in plain files you own."),
            ("Is InkLayer free, and how much do Lifetime and Plus cost?", "Core tools—typing, PDF and EPUB reading, canvases, exports and iCloud, Google Drive or WebDAV sync—are free forever, with handwriting free in up to 3 documents. InkLayer Lifetime removes the handwriting limit with a one-time purchase (NT$590 in Taiwan). InkLayer Plus (NT$90/month, 7-day free trial) is optional for live audience slide links, hosted web page publishing and Mac MCP integration."),
            ("Which platforms does InkLayer support?", "InkLayer is available natively for iPhone, iPad and Mac on the App Store, and in any modern browser at inklayer.app/app (installable as an app on Windows and Chromebook). The Android app is in closed testing on Google Play: join from the Android section of this page, or use the Web App today."),
            ("Does InkLayer require an account or upload my notes?", "No. There is no InkLayer account, no ads and no in-app analytics or tracking. Notes stay in an ordinary folder on your device until you choose to sync via iCloud Drive, your own Google Drive or your own HTTPS WebDAV server."),
            ("Does InkLayer work with Obsidian or Goodnotes files?", "InkLayer uses real Markdown (.md) and JSON Canvas 1.0 (.canvas) files compatible with Obsidian, with handwriting kept beside them in sidecar .ink/ folders. From Goodnotes or Notability, export notes as PDFs and import them into InkLayer so new ink sits on its own layer."),
            ("What makes InkLayer's Chinese support different?", "Notes, canvas cards, PDF text boxes and EPUB books all support vertical Chinese layout, with handwriting that rotates with the text, Taiwan and Hong Kong character variants, and phrase-level Simplified-to-Traditional conversion."),
        ],
        "android_badge": "Android closed beta",
        "android_h2": "Try InkLayer on Android first.",
        "android_p": "The Android app is in closed testing on Google Play. It takes about two minutes to join, and it helps us reach the public release.",
        "android_steps": [
            ("Join the tester group", "Sign in with the Google account you use in the Play Store, then join.", ("Open Google Groups", ANDROID_GROUP, "tester_group")),
            ("Become a tester", "Open the test page with the same account and accept the invitation.", ("Open the test page", ANDROID_OPT_IN, "play_opt_in")),
            ("Install from Google Play", "Follow the download link on the test page. If it is not there yet, wait a few minutes and reload.", None),
        ],
        "android_note": "Please stay in the test for at least 14 days: Google Play counts continuous testers before it allows a public release. This is a test version, so keep a backup of important notes. Found a problem? Write to",
        "pricing_h2": "Free to start. Upgrade only for what you need.",
        "pricing_p": "Every reading, note-taking and sync feature works free forever. Pick Lifetime to remove the 3-document handwriting cap once, or add InkLayer Plus for live talks and Mac AI.",
        "plans": [
            {
                "id": "free",
                "badge": "Start here",
                "name": "Free",
                "price": "$0",
                "subprice": "Free download · Web App included",
                "fit": "Explore every core tool and keep editing in 3 handwritten documents forever.",
                "items": [
                    "All core tools: PDFs, EPUBs, Markdown, canvases, slides & Web App",
                    "Handwrite in up to 3 documents (edit those 3 anytime)",
                    "Unlimited typing, reading, iCloud / Google Drive / WebDAV sync & exports",
                ],
                "cta": ("/app/", "Open Web App", "web_app", "pricing_plan_cta_click", True),
                "secondary": (APP_STORE, "Download for iPhone, iPad & Mac", "app_store", "pricing_plan_cta_click"),
            },
            {
                "id": "lifetime",
                "badge": "Most popular · Pay once",
                "name": "InkLayer Lifetime",
                "price": "NT$590 once",
                "subprice": "No subscription · Regional App Store pricing",
                "fit": "For students, researchers & daily note-takers who want unlimited handwriting forever.",
                "items": [
                    "Unlock unlimited handwriting across all PDFs, notebooks, canvases & EPUBs",
                    "Includes all future on-device feature updates forever",
                    "One purchase for iPhone, iPad & Mac, with Family Sharing",
                ],
                "featured": True,
                "cta": (APP_STORE, "Unlock Lifetime in App Store", "app_store", "pricing_plan_cta_click", True),
            },
            {
                "id": "plus",
                "badge": "7-day free trial · Cloud & AI",
                "name": "InkLayer Plus",
                "price": "NT$90 / mo",
                "subprice": "First week free · Cancel anytime",
                "fit": "For teachers, presenters & Mac workflows needing live talks, web publishing & AI.",
                "items": [
                    "Share live slides as a phone link with polls, word clouds, Q&A & leaderboards",
                    "Publish notes and presentations as web pages (update or unpublish anytime)",
                    "Let Claude & ChatGPT on Mac (MCP) map recordings & canvases into linked notes",
                ],
                "plus": True,
                "cta": (APP_STORE, "Start 7-day free trial in App", "app_store", "pricing_plan_cta_click", True),
                "secondary": ("/mcp/", "How Claude & ChatGPT setup works →", "mcp_guide", "pricing_mcp_guide_click"),
            },
        ],
        "compare_h3": "How the tiers differ",
        "compare_p": "Lifetime removes the local handwriting limit forever; InkLayer Plus is an independent add-on for hosted audience tools and Mac AI workflows.",
        "compare_cols": ["Free", "Lifetime", "InkLayer Plus"],
        "compare_rows": [
            ("Markdown notes, EPUB reading & vertical Chinese", "✓ Included", "✓ Included", "✓ Included"),
            ("Web App (inklayer.app/app) & iCloud / Google Drive / WebDAV sync", "✓ Unlimited", "✓ Unlimited", "✓ Unlimited"),
            ("Handwriting in PDFs, canvases & EPUB books", "Up to 3 docs", "✓ Unlimited forever", "Uses Lifetime or 3-doc cap"),
            ("Future on-device feature updates & Family Sharing (iPhone/iPad/Mac)", "Core updates", "✓ Included forever", "While subscribed"),
            ("Live audience slide links (polls, word cloud, Q&A, leaderboard)", "—", "—", "✓ Included"),
            ("Publish notes & talks as hosted web pages", "—", "—", "✓ Included"),
            ("Connect Claude & ChatGPT on Mac via MCP", "—", "—", "✓ Included"),
        ],
        "plans_note": "Nothing you write is ever locked—with Free, Lifetime, or InkLayer Plus. NT$590 / NT$90 are Taiwan App Store prices; other regions match your local App Store tier.",
        "closing_h2": "Start on one canvas.",
        "closing_p": "Free to download, or open in your browser. No account needed.",
        "footer": [("/app/", "Web App"), ("/#android", "Android beta"), ("/mcp/", "Claude & ChatGPT"), ("/privacy/", "Privacy Policy"), ("/support/", "Support"), (f"mailto:{SUPPORT_EMAIL}", "Contact")],
        "skip": "Skip to content",
    },
    "zh": {
        "lang": "zh-Hant",
        "file": "index.zh-TW.html",
        "other_file": "/",
        "other_label": "English",
        "other_lang": "en",
        "suffix": "zh",
        "title": "InkLayer — 手寫、PDF、電子書與筆記，都在同一張畫布上",
        "description": "InkLayer 把手寫、PDF、EPUB 電子書、Markdown 筆記與簡報放在同一張畫布上，存成屬於你的檔案。支援 iPhone、iPad、Mac 與網頁版。不需要帳號，沒有廣告與追蹤。",
        "nav": [("#features", "功能"), ("#next", "新功能"), ("#yours", "你的檔案"), ("#pricing", "價格"), ("/app/", "網頁版"), ("/support.zh-TW.html", "支援")],
        "cta": "免費下載",
        "web_cta": "開啟網頁版",
        "android_cta": "試用 Android 測試版",
        "eyebrow": "支援 iPhone、iPad、Mac 與網頁版",
        "h1": '手寫、PDF 與筆記，<br>都在<span class="inked">同一張畫布{circle}</span>上。',
        "lede": "InkLayer 讓每一層各自分開，每個檔案都屬於你：在 PDF 與 EPUB 電子書上書寫而不改動原檔、用中文直排寫筆記、用連結串起想法，再把畫布直接變成簡報。",
        "cta_note": "免費下載，或直接在瀏覽器開啟 · 不需要帳號",
        "badge_alt": "在 App Store 下載",
        "hero_alt": "Mac 上的 InkLayer：放著筆記、PDF 頁面與手寫的畫布",
        "phone_alt": "iPhone 上的 InkLayer：在 PDF 上手寫",
        "promises": [("account", "不需要帳號"), ("offline", "離線也能用"), ("privacy", "沒有廣告與追蹤"), ("folder", "檔案屬於你")],
        "features": [
            {
                "id": "pdf", "kicker": "PDF 與電子書註記",
                "h2": '在任何 PDF 與書籍上書寫，<span class="marker">原檔一字不改。</span>',
                "p": "用 Apple Pencil 或觸控筆標註講義、論文、合約與 EPUB 電子書。手寫存在檔案旁邊，換字級重排時仍跟著原來的句子，原檔永遠不變。",
                "checks": ["原子筆、螢光筆、形狀與完整套索", "選取文字直接翻譯，或圈住一段連同頁碼擷取進筆記", "在裝置上辨識手寫，隨時搜尋得到"],
                "img": "ipad-pdf", "alt": "iPad 上的 InkLayer：有手寫、螢光筆與圖畫的 PDF", "device": "tablet",
            },
            {
                "id": "layers", "kicker": "圖層",
                "h2": "每一樣東西，都是一個圖層。",
                "p": "PDF、打字、手寫與圖片各自分開。隱藏用不到的、鎖住已完成的，也能指定新的筆跡要寫在哪一層。",
                "checks": ["每一層都能顯示、隱藏、調透明度與鎖定", "拖曳就能調整圖層順序", "匯出可搜尋 PDF 時自由決定是否帶上手寫"],
                "art": {"pdf": "PDF", "text": "文字與圖片", "ink": "手寫", "aria": "三個圖層：最下面是 PDF，中間是文字與圖片，最上面是手寫"},
            },
            {
                "id": "notes", "kicker": "Markdown 與中文直排",
                "h2": "會互相連結的筆記。",
                "p": "用 Markdown 寫筆記，支援雙向連結、反向連結、標籤、數學公式與關聯圖；筆記、畫布卡片與 PDF 文字框都能橫排或中文直排，並可一鍵簡繁轉換。",
                "checks": ["[[連結]]、反向連結、標籤與數學公式", "中文直排打字，手寫跟著文字自然轉向", "一鍵轉成繁體中文，連同慣用詞彙一起轉（软件→軟體）"],
                "img": "mac-note", "alt": "Mac 上的 InkLayer：有手寫的 Markdown 筆記", "device": "window",
            },
            {
                "id": "canvas", "kicker": "無限畫布與簡報",
                "h2": "一張放得下所有想法、也能直接上台的桌子。",
                "p": "把紙張、PDF、電子書摘錄、筆記、流程圖、影片與錄音排在無限畫布上，還能轉成投影片上台播放、匯出與匯入 PowerPoint (.pptx)，並透過連結讓現場觀眾互動。",
                "checks": ["畫布資源總覽、箭頭流程圖與可篩選資料庫表格", "白色、米黃與黑色紙張，方格橫線任選", "直接上台簡報，或分享連結進行觀眾投票、文字雲與提問"],
                "img": "ipad-canvas", "alt": "iPad 上的 InkLayer：卡片、PDF 與手繪心智圖組成的畫布", "device": "tablet",
            },
        ],
        "yours_h2": "你的筆記，你的檔案。",
        "yours_p": "沒有雲端帳號要你註冊。筆記庫就是你裝置上的一個資料夾，不開 InkLayer 也讀得到。",
        "yours_link": ("/format.zh-TW.html", "檔案怎麼存"),
        "cards": [
            ("folder", "永遠是你的", "筆記庫是由 Markdown、PDF 與附屬檔組成的資料夾。其他 App 打得開，也能隨時匯出並選擇用密語加密備份。"),
            ("privacy", "從設計就重視隱私", "App 內沒有帳號、沒有廣告、沒有追蹤。手寫辨識、語音逐字稿與翻譯都在裝置上完成，你寫的內容不會傳給我們。"),
            ("sync", "用你的方式同步", "支援 iCloud 雲碟、Google 雲端硬碟或你自己的 WebDAV 伺服器，在 iPhone、iPad、Mac 與網頁版間同步；衝突時兩邊版本都會保留。"),
        ],
        "chips": [("iCloud 雲碟", False), ("Google 雲端硬碟", False), ("WebDAV", False)],
        "grid_h2": "細節裡的用心。",
        "grid": [
            ("pencil", "Apple Pencil 與精準筆觸", "拿起就能寫：感壓筆觸、防誤觸、精準橡皮擦、完整套索（縮放、旋轉、換色），畫好的形狀自動修整。"),
            ("book", "EPUB 電子書與朗讀", "直排或橫排閱讀、明體與楷體任選，在字旁手寫和劃重點，筆跡跟著文字重排；支援語音朗讀與上千本書架整理。"),
            ("vertical", "中文直排與繁簡體系", "筆記、卡片與 PDF 文字框皆可直著寫；書籍可切換台灣或香港繁體字形，筆記一鍵轉成繁體並自動轉換用語。"),
            ("present", "簡報製作與現場互動", "打字或手寫編排投影片，支援匯出與匯入 .pptx、轉場動畫與雷射筆；分享連結即可開啟觀眾投票、文字雲與 Q&A。"),
            ("mic", "錄音與裝置端逐字稿", "邊寫邊錄，鎖定螢幕也不中斷，播放時筆跡同步重現；裝置端生成逐字稿與即時字幕，每句話都能搜尋。"),
            ("practice", "多樣紙張與練字紙", "橫線、方格、點陣、工程方格、田字格、米字格與四線三格，提供白紙、米黃紙與黑紙（黑紙自動切換淺色墨水）。"),
            ("flow", "流程圖、資料庫與遮蓋記憶", "把畫布卡片連成流程圖、用資料庫表格分類篩選文件、一覽畫布所有影音資源，還可用遮蓋膠帶考自己。"),
            ("review", "錯題與生字本複習", "標成錯題的頁面，會在第 1、3、7、14 天回到「今天複習」；生字本保留每個單字與原始出處句子。"),
            ("web", "瀏覽器網頁版", "免登入打開 inklayer.app/app 即可書寫，支援將筆記發布成網頁，並與 Google 雲端硬碟或 WebDAV 互通。"),
            ("ai", "Mac 串接 Claude 與 ChatGPT", "透過 InkLayer Plus，讓 Mac 上的 Claude 或 ChatGPT 整理錄音逐字稿與畫布心智圖，每個想法連回出處。", ("/mcp.zh-TW.html", "查看設定方式")),
            ("export", "PDF 表單與多格式匯出", "填寫 PDF 表單不改動原檔；可匯出可搜尋的 PDF、PowerPoint (.pptx) 簡報檔、圖片或筆跡重播影片。"),
            ("eink", "電子紙平板模式", "關閉介面動畫並提高灰階對比，讓 Android 電子紙平板書寫更流暢清晰。"),
        ],
        "soon_badge": "1.9.0 新功能",
        "soon_h2": "讀得更舒服，畫布更順手。",
        "soon_p": "InkLayer 1.9.0 已在 App Store（iPhone、iPad）和網頁版推出。Mac 版會在 Apple 審核通過後更新。",
        "new_tiles": [
            ("pdf", [("new-pdf-before", "iPhone 上的講義頁面，白邊很寬、字很小", "原本"), ("iphone-pdf", "同一頁去掉白邊後，文字填滿螢幕", "去掉白邊")], "在手機上也讀得清楚的 PDF", "去掉白邊，文字就放大到填滿螢幕。你寫的筆跡仍在原來的位置。"),
            ("comics", [("new-comics", "iPhone 上的漫畫，跨頁已拆成單頁", "")], "漫畫與小說", "把 CBZ 漫畫和 TXT 小說放進書庫，跨頁會自動拆成單頁。"),
            ("night", [("new-dark", "頁面變成深色的 PDF，文字變淺，筆跡保留顏色", "")], "晚上就用深色頁面", "任何 PDF 都能換成深色頁面，圖片和筆跡依然清楚。"),
            ("lasso", [("new-lasso", "畫布上的手寫內容被圈選，選取框上有縮放與旋轉的控制點", "")], "圈起來，就能縮放和旋轉", "用套索圈住手寫內容，拖曳控制點即可。顏色和粗細也在同一個地方改。"),
        ],
        "soon": [
            ("像紙一樣的外觀", "淺色與深色都換上更溫潤的配色，電子紙螢幕上的顏色也更清楚。"),
            ("畫布更順手", "按兩下就寫一張卡片，截圖可以直接貼上。"),
            ("在影片截圖下打字", "擷取上課影片的畫面，點一下底下的欄位就能直接打字。"),
            ("頁面自己排", "拖曳就能調整筆記本和 PDF 的頁面順序，文件也能搜尋並全部取代。"),
            ("PDF 找得更快", "輸入頁碼就能前往，選字後可以直接畫重點。"),
            ("分享讀到的內容", "帶著書名到 CultureLog 寫心得，或把佳句帶到語漪做成圖片。"),
        ],
        "guides_h2": "用法指南與競品比較",
        "guides_p": "依照你的使用情境快速了解 InkLayer、查看開放檔案格式規格，或比較 Goodnotes、Notability 與 Obsidian。",
        "guides_extra": [
            ("/format.zh-TW.html", "開放檔案格式", "了解 Markdown、JSON Canvas、不改動的 PDF 與附屬手寫檔如何儲存。"),
            ("/mcp.zh-TW.html", "Claude 與 ChatGPT（MCP）", "在 Mac 設定本機 AI 應用程式，將上課錄音整理成帶時間戳的筆記。"),
        ],
        "faq_h2": "常見問題",
        "faq": [
            ("InkLayer 是什麼？", "InkLayer 是由 voidful 開發的本機優先筆記、PDF 標註與 EPUB 閱讀應用程式。它把圖層手寫、支援雙向連結的 Markdown、JSON Canvas 畫布、簡報與錄音筆跡同步整合在一起，並存成屬於你自己的普通檔案。"),
            ("InkLayer 免費嗎？終身版與 InkLayer Plus 價格怎麼算？", "打字、PDF／EPUB 閱讀、畫布、匯出，以及 iCloud、Google 雲端硬碟或 WebDAV 同步永久免費，並可在最多 3 份文件內免費手寫。InkLayer 終身版採一次買斷（台灣 NT$590），解除手寫份數限制。InkLayer Plus（每月 NT$90，首 7 天免費）為選購訂閱，提供現場簡報觀眾互動連結、公開網頁發布與 Mac MCP AI 串接。"),
            ("InkLayer 支援哪些平台？", "目前提供 iPhone、iPad 與 Mac 原生 App Store 版本，以及任何新版瀏覽器都能使用的網頁版（inklayer.app/app，在 Windows 與 Chromebook 可安裝成 App）。Android 版正在 Google Play 封閉測試，可從本頁的「搶先試用 Android 版」加入，也可以先使用網頁版。"),
            ("需要註冊帳號嗎？我的筆記會被上傳嗎？", "不需要帳號，也沒有廣告或 App 內追蹤分析。筆記預設只存在裝置上的普通資料夾，只有在你自行啟用 iCloud 雲碟、Google 雲端硬碟或自己的 HTTPS WebDAV 伺服器時才會同步。"),
            ("可以和 Obsidian 或 Goodnotes 一起使用或搬移嗎？", "InkLayer 使用真實的 Markdown（.md）與 JSON Canvas 1.0（.canvas）格式，可與 Obsidian 互通；手寫筆跡則存在旁邊的 .ink/ 附屬資料夾。Goodnotes 或 Notability 的筆記可匯出成 PDF 後匯入 InkLayer，新筆跡會獨立放在新圖層上。"),
            ("InkLayer 的中文支援有什麼特色？", "Markdown 筆記、畫布卡片、PDF 文字框與 EPUB 電子書皆支援中文直排，手寫會跟著文字轉向；內建台灣與香港繁體字形，以及會連同慣用詞一併轉換的簡繁轉換（例如 軟件→軟體、視頻→影片）。"),
        ],
        "android_badge": "Android 封閉測試",
        "android_h2": "搶先試用 Android 版。",
        "android_p": "Android 版正在 Google Play 封閉測試。加入大約只要兩分鐘，也能幫助我們早日正式上架。",
        "android_steps": [
            ("加入測試群組", "請先登入你在 Play 商店使用的 Google 帳號，再加入群組。", ("前往 Google 網路論壇", ANDROID_GROUP, "tester_group")),
            ("成為測試人員", "用同一個帳號打開測試頁面，並接受邀請。", ("打開測試頁面", ANDROID_OPT_IN, "play_opt_in")),
            ("從 Google Play 安裝", "點測試頁面上的下載連結。如果還沒出現，請等幾分鐘再重新整理。", None),
        ],
        "android_note": "請至少參加測試 14 天，因為 Google Play 要看到持續參與的測試者，才會開放正式上架。這是測試版，重要的筆記請先備份。遇到問題請寄信到",
        "pricing_h2": "先免費開始，依你的使用情境選擇升級。",
        "pricing_p": "核心筆記與同步功能永久免費。需要無限文件手寫可一次買斷終身版；需要現場簡報互動、網頁發布與 Mac AI 串接可選 InkLayer Plus。",
        "plans": [
            {
                "id": "free",
                "badge": "免費開始",
                "name": "免費版",
                "price": "NT$0",
                "subprice": "免費下載 · 網頁版免登入直接用",
                "fit": "體驗所有核心筆記工具，並可在最多 3 份文件內永久手寫。",
                "items": [
                    "完整核心功能：PDF、EPUB、Markdown、畫布、簡報與網頁版",
                    "最多 3 份文件可手寫（已寫的 3 份可永久續寫與修改）",
                    "打字、閱讀、iCloud／Google 雲端硬碟／WebDAV 同步與匯出全無限制",
                ],
                "cta": ("/app/", "立即開啟網頁版", "web_app", "pricing_plan_cta_click", True),
                "secondary": (APP_STORE, "下載 App Store 版（iPhone / iPad / Mac）", "app_store", "pricing_plan_cta_click"),
            },
            {
                "id": "lifetime",
                "badge": "最多人選 · 一次買斷",
                "name": "InkLayer 終身版",
                "price": "NT$590 一次買斷",
                "subprice": "無須訂閱 · 買過就永遠屬於你",
                "fit": "最適合學生、研究與長期使用者，徹底解除手寫文件數量限制。",
                "items": [
                    "解除 3 份文件限制：所有 PDF、筆記本、畫布與 EPUB 無限手寫",
                    "包含未來所有裝置端功能更新，無後續年費",
                    "一次購買通用於 iPhone、iPad 與 Mac，支援家庭共享",
                ],
                "featured": True,
                "cta": (APP_STORE, "前往 App Store 解鎖終身版", "app_store", "pricing_plan_cta_click", True),
            },
            {
                "id": "plus",
                "badge": "首週免費試用 · 互動與 AI",
                "name": "InkLayer Plus",
                "price": "NT$90 / 月",
                "subprice": "首 7 天免費 · 可隨時在 App Store 取消",
                "fit": "最適合老師、簡報者與高效工作者，解鎖線上互動與 Mac AI 串接。",
                "items": [
                    "現場簡報分享連結：觀眾手機掃碼參與四選一投票、文字雲、提問與排行榜",
                    "將筆記與簡報發布成公開網頁，隨時編輯更新或下線",
                    "在 Mac 串接 Claude 與 ChatGPT（MCP），把錄音與畫布整理成連回出處的筆記",
                ],
                "plus": True,
                "cta": (APP_STORE, "前往 App 開始 7 天免費試用", "app_store", "pricing_plan_cta_click", True),
                "secondary": ("/mcp.zh-TW.html", "查看 Claude／ChatGPT 設定指南 →", "mcp_guide", "pricing_mcp_guide_click"),
            },
        ],
        "compare_h3": "方案差異一目了然",
        "compare_p": "終身版解除本機手寫份數限制；InkLayer Plus 則負責雲端現場簡報互動、網頁發布與 Mac AI 串接，兩者互不衝突，可各自獨立選購。",
        "compare_cols": ["免費版", "終身版", "InkLayer Plus"],
        "compare_rows": [
            ("Markdown 筆記、EPUB 電子書閱讀與中文直排", "✓ 完整包含", "✓ 完整包含", "✓ 完整包含"),
            ("網頁版（inklayer.app/app）與三平台雲端同步", "✓ 無限制", "✓ 無限制", "✓ 無限制"),
            ("在 PDF、畫布與 EPUB 電子書上手寫", "最多 3 份文件", "✓ 所有文件無限手寫", "依免費版 3 份或終身版無限"),
            ("未來裝置端功能更新與家庭共享（iOS / iPadOS / Mac）", "核心更新", "✓ 終身包含", "訂閱期間適用"),
            ("現場簡報觀眾互動連結（投票、文字雲、提問、排行榜）", "—", "—", "✓ 完整包含"),
            ("將筆記與簡報發布成公開網頁", "—", "—", "✓ 完整包含"),
            ("Mac 串接 Claude 與 ChatGPT（MCP 筆記庫授權）", "—", "—", "✓ 完整包含"),
        ],
        "plans_note": "不論使用免費版、終身版或 InkLayer Plus，你寫下的內容都不會被鎖住；顯示金額為台灣 App Store 定價，其他地區依當地商店匯率為準。",
        "closing_h2": "從一張畫布開始。",
        "closing_p": "免費下載或直接開啟網頁版，不需要帳號，打開就能寫。",
        "footer": [("/app/", "網頁版"), ("/index.zh-TW.html#android", "Android 試用"), ("/mcp.zh-TW.html", "AI 串接"), ("/privacy.zh-TW.html", "隱私權政策"), ("/support.zh-TW.html", "支援"), (f"mailto:{SUPPORT_EMAIL}", "聯絡我們")],
        "skip": "跳到內容",
    },
}

# --- Page parts -------------------------------------------------------------------

SCRIPT = """<script>
if ('IntersectionObserver' in window) document.documentElement.classList.add('js');
// Windows, Android and ChromeOS visitors can't use the App Store; lead with the Web App.
if (!/Mac|iPhone|iPad|iPod/.test(navigator.platform || navigator.userAgent)) document.documentElement.classList.add('web-first');
if (/Android/.test(navigator.userAgent)) document.documentElement.classList.add('android');
addEventListener('DOMContentLoaded', () => {
  // On Android the header button joins the beta instead of opening the App Store.
  const cta = document.querySelector('.header-cta');
  const beta = document.querySelector('.android-cta, .site-footer a[href$="#android"]');
  if (cta && beta && document.documentElement.classList.contains('android')) {
    cta.href = beta.getAttribute('href');
    cta.dataset.analyticsClick = 'cta_android_beta_click';
  }
  if (!('IntersectionObserver' in window)) return;
  const seen = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add('in');
        seen.unobserve(entry.target);
      }
    }
  }, { rootMargin: '0px 0px -10% 0px' });
  document.querySelectorAll('.reveal').forEach((el) => seen.observe(el));
});
</script>"""


def versioned(path: str) -> str:
    """The path with a content hash, so a cached copy never meets newer HTML."""
    return f"{path}?v={hashlib.sha256((SITE / path.lstrip('/')).read_bytes()).hexdigest()[:10]}"


FONTS = SITE / "assets/fonts"


def heading_characters() -> set:
    """Every character set in the serif: h1 to h3 on the built pages, tiles aside."""
    found = set()
    for page in SITE.rglob("*.html"):
        if "app" in page.relative_to(SITE).parts:
            continue
        body = re.sub(r'<article class="tile.*?</article>', "", page.read_text(encoding="utf-8"), flags=re.S)
        for heading in re.findall(r"<h[1-3][ >].*?</h[1-3]>", body, flags=re.S):
            found.update(html.unescape(re.sub(r"<[^>]+>", "", heading)))
    return found


def stamp_fonts() -> None:
    """Gives the font addresses in the stylesheet their content hashes."""
    css = SITE / "assets/css/site.css"
    css.write_text(
        re.sub(r'url\("(/assets/fonts/[^"?]+)[^"]*"\)', lambda m: f'url("{versioned(m[1])}")', css.read_text(encoding="utf-8")),
        encoding="utf-8",
    )


def check_fonts() -> None:
    covered = set((FONTS / "serif-tc.txt").read_text(encoding="utf-8"))
    missing = sorted(ch for ch in heading_characters() - covered if ord(ch) >= 0x2E80)
    if missing:
        print("headings use characters the serif lacks, run fonts.py:", "".join(missing))


def head(
    c: dict,
    title: str,
    description: str,
    path: str,
    alternate: str,
    page_type: str = "page",
    jsonld: list | None = None,
    indexable: bool = True,
) -> str:
    url = f"https://inklayer.app{path}"
    en_url = url if c["lang"] == "en" else f"https://inklayer.app{alternate}"
    og_locale = "en_US" if c["lang"] == "en" else "zh_TW"
    og_alt_locale = "zh_TW" if c["lang"] == "en" else "en_US"
    og_image = f"https://inklayer.app/assets/img/og-{c['suffix']}.png"
    if indexable:
        links = (
            '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">\n'
            f'  <link rel="canonical" href="{url}">\n'
            f'  <link rel="alternate" hreflang="{c["other_lang"]}" href="https://inklayer.app{alternate}">\n'
            f'  <link rel="alternate" hreflang="{c["lang"]}" href="{url}">\n'
            f'  <link rel="alternate" hreflang="x-default" href="{en_url}">\n'
            '  <link rel="sitemap" type="application/xml" title="Sitemap" href="https://inklayer.app/sitemap.xml">\n'
            '  <link rel="alternate" type="text/plain" title="InkLayer LLM summary" href="https://inklayer.app/llms.txt">'
        )
    else:
        links = '<meta name="robots" content="noindex">'
    ld = "".join(
        '\n  <script type="application/ld+json">'
        + json.dumps(item, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        + "</script>"
        for item in (jsonld or [])
    )
    return f"""<!doctype html>
<html lang="{c['lang']}" data-page-type="{page_type}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  <meta name="theme-color" content="#faf9f5" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#1c1b18" media="(prefers-color-scheme: dark)">
  {links}
  <link rel="icon" href="/favicon.png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="InkLayer">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:locale:alternate" content="{og_alt_locale}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(description)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{html.escape(title)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(description)}">
  <meta name="twitter:image" content="{og_image}">
  <meta name="twitter:image:alt" content="{html.escape(title)}">
  <meta name="apple-itunes-app" content="app-id=6824608659">
  <link rel="preload" href="{versioned('/assets/fonts/' + ('serif-latin' if c['suffix'] == 'en' else 'serif-tc') + '.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{versioned('/assets/css/site.css')}">
  <script src="/ga-config.js"></script>
  <script src="/analytics.js" defer></script>
  {SCRIPT}{ld}
</head>"""


def header(c: dict, home: bool) -> str:
    nav_links = []
    for href, label in c["nav"]:
        target = href if home or not href.startswith("#") else ("/" if c["suffix"] == "en" else "/index.zh-TW.html") + href
        if href == "/app/":
            click_attr = ' data-analytics-click="cta_web_app_click" data-analytics-topic="header"'
        else:
            click_attr = f' data-analytics-click="nav_click" data-analytics-topic="{html.escape(href.lstrip("#/") or "home")}"'
        nav_links.append(f'<a href="{target}"{click_attr}>{html.escape(label)}</a>')
    links = "".join(nav_links)
    home_href = "/" if c["suffix"] == "en" else "/index.zh-TW.html"
    return f"""<a class="skip" href="#main">{c['skip']}</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{home_href}" data-analytics-click="nav_click" data-analytics-topic="brand"><img src="/assets/img/icon-128.png" alt="" width="34" height="34">InkLayer</a>
    <nav class="nav" aria-label="InkLayer">{links}<a class="lang" href="{c['other_file']}" hreflang="{c['other_lang']}" lang="{c['other_lang']}" data-analytics-click="language_switch" data-analytics-topic="{html.escape(c['other_lang'])}">{c['other_label']}</a></nav>
    <a class="header-cta" href="{APP_STORE}" data-analytics-click="cta_app_store_click" data-analytics-topic="header">{html.escape(c['cta'])}</a>
  </div>
</header>"""


def footer(c: dict) -> str:
    footer_links = []
    for href, label in c["footer"]:
        if href == "/app/":
            click_attr = ' data-analytics-click="cta_web_app_click" data-analytics-topic="footer"'
        elif href.endswith("#android"):
            click_attr = ' data-analytics-click="cta_android_beta_click" data-analytics-topic="footer"'
        else:
            click_attr = f' data-analytics-click="footer_nav_click" data-analytics-topic="{html.escape(href.strip("/") or "home")}"'
        footer_links.append(f'<a href="{href}"{click_attr}>{html.escape(label)}</a>')
    links = "".join(footer_links)
    return f"""<footer class="site-footer">
  <div class="wrap">
    <a class="brand" href="{'/' if c['suffix'] == 'en' else '/index.zh-TW.html'}"><img src="/assets/img/icon-128.png" alt="" width="34" height="34">InkLayer</a>
    <span>© 2026 voidful</span>
    <nav aria-label="Footer">{links}<a href="{c['other_file']}" hreflang="{c['other_lang']}" lang="{c['other_lang']}" data-analytics-click="language_switch" data-analytics-topic="{html.escape(c['other_lang'])}">{c['other_label']}</a></nav>
    <nav class="footer-guides" aria-label="{'Guides' if c['suffix'] == 'en' else '用法'}">{task_links(c, 'footer')}</nav>
  </div>
</footer>"""


def badge(c: dict, placement: str = "hero") -> str:
    return (
        f'<a class="store-badge" href="{APP_STORE}" data-analytics-click="cta_app_store_click" data-analytics-topic="{html.escape(placement)}" data-analytics-placement="{html.escape(placement)}" data-analytics-cta-type="app_store">'
        f'<img src="/assets/img/app-store-badge.svg" alt="{html.escape(c["badge_alt"])}" width="162" height="54"></a>'
    )


def web_cta(c: dict, placement: str = "hero") -> str:
    return (
        f'<a class="web-cta" href="/app/" data-analytics-click="cta_web_app_click" data-analytics-topic="{html.escape(placement)}" data-analytics-placement="{html.escape(placement)}" data-analytics-cta-type="web_app">'
        f'{ICONS["web"]}<span>{html.escape(c["web_cta"])}</span></a>'
    )


def android_cta(c: dict, placement: str = "hero") -> str:
    """The way into the Android beta: a text link, or a button on Android."""
    home_path = "/" if c["suffix"] == "en" else "/index.zh-TW.html"
    return (
        f'<a class="android-cta" href="{home_path}#android" data-analytics-click="cta_android_beta_click" data-analytics-topic="{html.escape(placement)}" data-analytics-placement="{html.escape(placement)}" data-analytics-cta-type="android_beta">'
        f'{ICONS["android"]}<span>{html.escape(c["android_cta"])}</span></a>'
    )


def android_section(c: dict) -> str:
    steps = []
    for title, text, link in c["android_steps"]:
        action = ""
        if link:
            label, href, topic = link
            action = (
                f'<a class="plan-btn primary" href="{href}" target="_blank" rel="noopener" data-analytics-click="android_beta_step_click" '
                f'data-analytics-topic="{topic}" data-analytics-placement="android_section" data-analytics-cta-type="android_beta">{html.escape(label)}</a>'
            )
        steps.append(f"<li><h3>{html.escape(title)}</h3><p>{html.escape(text)}</p>{action}</li>")
    return f"""<section class="android-panel reveal" id="android" data-analytics-topic="android_beta" data-analytics-event="marketing_section_interest">
      <span class="panel-label">{html.escape(c['android_badge'])}</span>
      <h2>{html.escape(c['android_h2'])}</h2>
      <p>{html.escape(c['android_p'])}</p>
      <ol class="android-steps">{''.join(steps)}</ol>
      <p class="android-note">{html.escape(c['android_note'])} <a href="mailto:{SUPPORT_EMAIL}?subject=InkLayer%20Android" data-analytics-click="support_email_click" data-analytics-topic="android_beta">{SUPPORT_EMAIL}</a></p>
    </section>"""


IMG_DIMS = {
    "mac-canvas": (2000, 1250),
    "mac-note": (1600, 1000),
    "ipad-pdf": (1500, 1125),
    "ipad-canvas": (1500, 1125),
    "ipad-library": (1500, 1125),
    "iphone-pdf": (780, 1520),
    "new-pdf-before": (780, 1520),
    "new-comics": (780, 1520),
    "new-dark": (780, 1520),
    "new-lasso": (1600, 1000),
}


def picture(name: str, suffix: str, alt: str, attrs: str = 'loading="lazy" decoding="async"') -> str:
    width, height = IMG_DIMS[name]
    src = versioned(f"/assets/img/{name}-{suffix}.webp")
    return f'<img src="{src}" alt="{html.escape(alt)}" width="{width}" height="{height}" {attrs}>'


def device(kind: str, img: str) -> str:
    if kind == "window":
        return f'<div class="window"><div class="bar"><i></i><i></i><i></i></div>{img}</div>'
    return f'<div class="{kind}">{img}</div>'


def whats_new(c: dict) -> str:
    """The latest version: four pictures on color fields, then the rest as a list."""
    s = c["suffix"]
    tiles = []
    for kind, shots, heading, text in c["new_tiles"]:
        pictures = []
        for name, alt, caption in shots:
            img = picture(name, s, alt)
            if kind == "lasso":
                pictures.append(img.replace("<img ", '<img class="sheet" '))
            elif caption:
                pictures.append(f'<figure><figcaption>{html.escape(caption)}</figcaption>{device("phone", img)}</figure>')
            else:
                pictures.append(device("phone", img))
        wide = " wide" if kind in ("pdf", "lasso") else ""
        tiles.append(
            f'<li class="new-tile {kind}{wide} reveal"><div class="new-copy"><h3>{html.escape(heading)}</h3><p>{html.escape(text)}</p></div>'
            f'<div class="new-art">{"".join(pictures)}</div></li>'
        )
    rest = "".join(f"<li><strong>{html.escape(h)}</strong><span>{html.escape(p)}</span></li>" for h, p in c["soon"])
    return f"""<section class="whats-new" id="next" data-analytics-topic="whats_new" data-analytics-event="marketing_section_interest">
      <div class="section-head reveal">
        <p class="kicker">{html.escape(c['soon_badge'])}</p>
        <h2>{html.escape(c['soon_h2'])}</h2>
        <p>{html.escape(c['soon_p'])}</p>
      </div>
      <ul class="new-tiles">{''.join(tiles)}</ul>
      <ul class="new-list">{rest}</ul>
    </section>"""


def home(c: dict) -> str:
    s = c["suffix"]
    h1 = c["h1"].replace("{circle}", CIRCLE)
    promises = "".join(f"<li>{ICONS[i]}{html.escape(t)}</li>" for i, t in c["promises"])
    features = []
    for n, f in enumerate(c["features"]):
        checks = "".join(f"<li>{html.escape(x)}</li>" for x in f["checks"])
        media = layers_art(f["art"]) if "art" in f else device(f["device"], picture(f["img"], s, f["alt"]))
        features.append(
            f"""<section class="feature reveal{' flip' if n % 2 else ''}" id="{f['id']}" data-analytics-topic="feature_{f['id']}" data-analytics-event="marketing_section_interest">
      <div class="feature-copy">
        <p class="kicker">{html.escape(f['kicker'])}</p>
        <h2>{f['h2']}</h2>
        <p>{html.escape(f['p'])}</p>
        <ul class="checks">{checks}</ul>
      </div>
      <div class="media">{media}</div>
    </section>"""
        )
    chips = "".join(f'<span class="chip{" soon" if soon else ""}">{html.escape(t)}</span>' for t, soon in c["chips"])
    cards = []
    for n, (i, h, p) in enumerate(c["cards"]):
        extra = f'<div class="sync-row">{chips}</div>' if n == 2 else ""
        cards.append(f'<article class="card reveal"><div class="glyph">{ICONS[i]}</div><h3>{html.escape(h)}</h3><p>{html.escape(p)}</p>{extra}</article>')
    tile_items = []
    for entry in c["grid"]:
        i, h, p = entry[:3]
        link_html = ""
        if len(entry) == 4:
            href, label = entry[3]
            link_html = (
                f' <a class="tile-link" href="{html.escape(href)}" '
                f'data-analytics-click="pricing_mcp_guide_click" data-analytics-topic="capabilities_mcp" '
                f'data-analytics-plan="plus" data-analytics-placement="capabilities_grid" data-analytics-cta-type="mcp_guide">'
                f'{html.escape(label)}</a>'
            )
        tile_items.append(f'<article class="tile reveal"><h3>{ICONS[i]}{html.escape(h)}</h3><p>{html.escape(p)}{link_html}</p></article>')
    tiles = "".join(tile_items)
    plans = []
    for plan in c["plans"]:
        pid = plan["id"]
        cls = "plan reveal" + (" featured" if plan.get("featured") else "") + (" plus" if plan.get("plus") else "")
        lis = "".join(f"<li>{html.escape(x)}</li>" for x in plan["items"])
        cta_href, cta_label, cta_type, cta_event, cta_primary = plan["cta"]
        btn_cls = "plan-btn primary" if cta_primary else "plan-btn"
        actions = [
            f'<a class="{btn_cls}" href="{html.escape(cta_href)}" data-analytics-click="{cta_event}" data-analytics-topic="plan_{pid}" data-analytics-plan="{pid}" data-analytics-placement="pricing_card" data-analytics-cta-type="{cta_type}">{html.escape(cta_label)}</a>'
        ]
        if plan.get("secondary"):
            s_href, s_label, s_type, s_event = plan["secondary"]
            actions.append(
                f'<a class="plan-link" href="{html.escape(s_href)}" data-analytics-click="{s_event}" data-analytics-topic="plan_{pid}" data-analytics-plan="{pid}" data-analytics-placement="pricing_card" data-analytics-cta-type="{s_type}">{html.escape(s_label)}</a>'
            )
        plans.append(
            f'<article class="{cls}" data-analytics-plan-card="1" data-analytics-plan="{pid}" data-analytics-topic="plan_{pid}" data-analytics-event="pricing_plan_view">'
            f'<span class="plan-badge">{html.escape(plan["badge"])}</span>'
            f'<h3>{html.escape(plan["name"])}</h3>'
            f'<p class="price">{html.escape(plan["price"])}</p>'
            f'<p class="subprice">{html.escape(plan["subprice"])}</p>'
            f'<p class="plan-fit">{html.escape(plan["fit"])}</p>'
            f'<ul>{lis}</ul>'
            f'<div class="plan-actions">{"".join(actions)}</div>'
            f'</article>'
        )
    compare_headers = "".join(f"<th scope=\"col\">{html.escape(col)}</th>" for col in c["compare_cols"])
    compare_rows = []
    for feat, v_free, v_life, v_plus in c["compare_rows"]:
        cells = []
        for val in (v_free, v_life, v_plus):
            cell_cls = ' class="yes"' if val.startswith("✓") else ""
            cells.append(f"<td{cell_cls}>{html.escape(val)}</td>")
        compare_rows.append(f"<tr><th scope=\"row\">{html.escape(feat)}</th>{''.join(cells)}</tr>")
    compare_html = (
        f'<div class="compare-wrap reveal" data-analytics-topic="pricing_comparison" data-analytics-event="marketing_section_interest">'
        f'<div class="compare-head"><h3>{html.escape(c["compare_h3"])}</h3><p>{html.escape(c["compare_p"])}</p></div>'
        f'<div class="compare-scroll"><table class="compare-table"><thead><tr><th scope="col"></th>{compare_headers}</tr></thead><tbody>{"".join(compare_rows)}</tbody></table></div>'
        f'</div>'
    )
    guide_cards = [
        (
            task_path(p["slug"], c),
            p[s]["kicker"],
            p[s]["description"],
            p["slug"],
        )
        for p in TASK_PAGES
    ] + [
        (href, label, desc, href.strip("/").replace(".zh-TW.html", ""))
        for href, label, desc in c["guides_extra"]
    ]
    guides_html = "".join(
        f'<a class="guide-card reveal" href="{html.escape(href)}" '
        f'data-analytics-click="task_page_click" data-analytics-topic="{html.escape(slug)}" '
        f'data-analytics-placement="home_guides">'
        f'<strong>{html.escape(label)}</strong><span>{html.escape(desc)}</span></a>'
        for href, label, desc, slug in guide_cards
    )
    home_faq_html = "".join(
        f'<details class="faq-item"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>'
        for q, a in c["faq"]
    )
    return f"""{head(c, c['title'], c['description'], '/' if s == 'en' else '/index.zh-TW.html', c['other_file'], page_type='home', jsonld=home_jsonld(c))}
<body>
{header(c, True)}
<main id="main">
  <section class="hero" data-analytics-topic="hero" data-analytics-event="marketing_section_interest">
    <div class="wrap">
      <div class="hero-copy">
        <p class="eyebrow">{html.escape(c['eyebrow'])}</p>
        <h1>{h1}</h1>
        <p class="lede">{html.escape(c['lede'])}</p>
        <div class="cta-row">{badge(c, 'hero')}{web_cta(c, 'hero')}{android_cta(c, 'hero')}<span class="cta-note">{html.escape(c['cta_note'])}</span></div>
      </div>
      <div class="stage">
        {device('window', picture('mac-canvas', s, c['hero_alt'], 'fetchpriority="high"'))}
        {device('phone', picture('iphone-pdf', s, c['phone_alt']))}
      </div>
    </div>
  </section>
  <div class="wrap">
    <ul class="promises">{promises}</ul>
    <div id="features">
    {''.join(features)}
    </div>
    {whats_new(c)}
    <section id="yours" data-analytics-topic="yours" data-analytics-event="marketing_section_interest">
      <div class="section-head reveal"><h2>{html.escape(c['yours_h2'])}</h2><p>{html.escape(c['yours_p'])} <a href="{c['yours_link'][0]}" data-analytics-click="format_spec_click" data-analytics-topic="yours_section">{html.escape(c['yours_link'][1])}</a></p></div>
      <div class="cards">{''.join(cards)}</div>
    </section>
    <section data-analytics-topic="capabilities_grid" data-analytics-event="marketing_section_interest">
      <div class="section-head reveal"><h2>{html.escape(c['grid_h2'])}</h2></div>
      <div class="grid">{tiles}</div>
    </section>
    {android_section(c)}
    <section id="pricing" data-analytics-topic="pricing" data-analytics-event="marketing_section_interest">
      <div class="section-head reveal"><h2>{html.escape(c['pricing_h2'])}</h2><p>{html.escape(c['pricing_p'])}</p></div>
      <div class="plans">{''.join(plans)}</div>
      {compare_html}
      <p class="plans-note">{html.escape(c['plans_note'])}</p>
    </section>
    <section id="guides" data-analytics-topic="guides_hub" data-analytics-event="marketing_section_interest">
      <div class="section-head reveal"><h2>{html.escape(c['guides_h2'])}</h2><p>{html.escape(c['guides_p'])}</p></div>
      <div class="guides-grid">{guides_html}</div>
    </section>
    <section class="faq reveal" id="faq" data-analytics-topic="home_faq" data-analytics-event="marketing_section_interest">
      <h2>{html.escape(c['faq_h2'])}</h2>
      {home_faq_html}
    </section>
    <section class="closing reveal" data-analytics-topic="closing_cta" data-analytics-event="marketing_section_interest">
      {SCRIBBLE.replace('class="scribble"', 'class="scribble" style="left:-40px;top:20px"')}
      {SCRIBBLE.replace('class="scribble"', 'class="scribble" style="right:-30px;bottom:10px;transform:scaleX(-1)"')}
      <h2>{html.escape(c['closing_h2'])}</h2>
      <p>{html.escape(c['closing_p'])}</p>
      <div class="cta-row">{badge(c, 'closing')}{web_cta(c, 'closing')}{android_cta(c, 'closing')}</div>
    </section>
  </div>
</main>
{footer(c)}
</body>
</html>
"""


# --- Legal pages ---------------------------------------------------------------

LINKS = [
    ('src="inklayer_icon.png"', 'src="/assets/img/icon-128.png"'),
    ('href="inklayer_privacy_zh-TW.html"', 'href="/privacy.zh-TW.html"'),
    ('href="inklayer_privacy.html"', 'href="/privacy/"'),
    ('href="inklayer_support_zh-TW.html"', 'href="/support.zh-TW.html"'),
    ('href="inklayer_support.html"', 'href="/support/"'),
    ('href="inklayer_mcp_zh-TW.html"', 'href="/mcp.zh-TW.html"'),
    ('href="inklayer_mcp.html"', 'href="/mcp/"'),
    ('href="inklayer_zh-TW.html"', 'href="/index.zh-TW.html"'),
    ('href="inklayer.html"', 'href="/"'),
]


def _annotate_legal_body(body: str, page_type: str) -> str:
    body = re.sub(
        r'<a href="mailto:([^"]+)"',
        rf'<a href="mailto:\1" data-analytics-click="support_email_click" data-analytics-topic="{page_type}"',
        body,
    )
    heading_index = 0

    def _tag_heading(match: re.Match[str]) -> str:
        nonlocal heading_index
        heading_index += 1
        heading_text = re.sub(r"<[^>]+>", "", match.group(1)).strip()
        slug = re.sub(r"[^a-z0-9]+", "_", heading_text.lower()).strip("_")[:48]
        topic = f"{page_type}_{slug or f'section_{heading_index}'}"
        return f'<h2 data-analytics-topic="{topic}">{match.group(1)}</h2>'

    return re.sub(r"<h2[^>]*>(.*?)</h2>", _tag_heading, body, flags=re.S)


LEGAL_META = {
    ("format", "en"): "InkLayer open file format v1: ordinary folders with Markdown (.md), JSON Canvas 1.0 (.canvas), unmodified PDFs, layer metadata and append-only sidecar ink logs.",
    ("format", "zh"): "InkLayer 開放檔案格式第 1 版：普通資料夾內的純 Markdown（.md）、JSON Canvas 1.0（.canvas）、不改動原檔的 PDF、圖層資訊與只增不改的手寫筆跡紀錄。",
    ("privacy", "en"): "Read InkLayer's privacy policy: no account, no ads, no in-app analytics, local-first vaults, Google Drive & WebDAV sync, and purchase verification details.",
    ("privacy", "zh"): "InkLayer 隱私權政策：不需要帳號、沒有廣告與 App 內追蹤，筆記庫存在本機；說明 Google 雲端硬碟、WebDAV 同步、購買驗證與網頁版分析。",
    ("support", "en"): "Get help with InkLayer on iPhone, iPad, Mac and the Web: contact support, restore Lifetime or Plus purchases, cross-platform restore and refund guidance.",
    ("support", "zh"): "InkLayer 使用支援（iPhone、iPad、Mac 與網頁版）：聯絡信箱、終身版與 Plus 恢復購買、跨平台還原與商店退款說明。",
}

LEGAL_DATES = {
    "format": ("2026-11-04", "2026-11-04"),
    "mcp": ("2026-11-13", "2026-11-30"),
    "privacy": ("2026-10-20", "2026-12-01"),
    "support": ("2026-10-20", "2026-12-01"),
}


def legal(source: str, c: dict, path: str, alternate: str, page_type: str) -> str:
    text = (PUBLISHED / source).read_text()
    title = re.search(r"<title>(.*?)</title>", text, re.S).group(1).strip()
    description_match = re.search(r'<meta name="description" content="([^"]*)"', text)
    description = LEGAL_META.get(
        (page_type, c["suffix"]),
        html.unescape(description_match.group(1)) if description_match else title,
    )
    body = re.search(r"<main>(.*)</main>", text, re.S).group(1)
    body = re.sub(r'\s*<img src="inklayer_icon.png"[^>]*>', "", body, count=1)
    for a, b in LINKS:
        body = body.replace(a, b)
    left = re.findall(r'(?:href|src)="inklayer[^"]*"', body)
    assert not left, (source, left)
    body = _annotate_legal_body(body, page_type)
    # Fix header/footer language switcher to link to this page's translated twin.
    pc = dict(c, other_file=alternate)
    store_help = page_type in {"privacy", "support"}
    page_header = (
        f'<a class="skip" href="#main">{c["skip"]}</a>'
        '<header class="site-header"><div class="wrap"><span class="brand">'
        '<img src="/assets/img/icon-128.png" alt="" width="34" height="34">InkLayer'
        '</span></div></header>' if store_help else header(pc, False)
    )
    jsonld = legal_jsonld(c, path, title, description, page_type)
    return f"""{head(pc, title, description, path, alternate, page_type=page_type, jsonld=jsonld)}
<body>
{page_header}
<main id="main">
  <div class="wrap">
    <article class="doc">{body}</article>
  </div>
</main>
{"" if store_help else footer(pc)}
</body>
</html>
"""


# --- Task pages: one page per search intent -------------------------------------

SITE_URL = "https://inklayer.app"


def task_path(slug: str, c: dict) -> str:
    return f"/{slug}/" if c["suffix"] == "en" else f"/{slug}.zh-TW.html"


def task_links(c: dict, placement: str, skip: str = "") -> str:
    return "".join(
        f'<a href="{task_path(p["slug"], c)}" data-analytics-click="task_page_click" '
        f'data-analytics-topic="{p["slug"]}" data-analytics-placement="{placement}">'
        f'{html.escape(p[c["suffix"]]["kicker"])}</a>'
        for p in TASK_PAGES
        if p["slug"] != skip
    )


def org_node() -> dict:
    return {
        "@type": "Organization",
        "@id": f"{SITE_URL}/#organization",
        "name": "voidful",
        "url": f"{SITE_URL}/",
        "logo": {
            "@type": "ImageObject",
            "url": f"{SITE_URL}/apple-touch-icon.png",
            "width": 180,
            "height": 180,
        },
        "email": SUPPORT_EMAIL,
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer support",
            "email": SUPPORT_EMAIL,
            "url": f"{SITE_URL}/support/",
            "availableLanguage": ["en", "zh-Hant"],
        },
    }


def website_node() -> dict:
    return {
        "@type": "WebSite",
        "@id": f"{SITE_URL}/#website",
        "name": "InkLayer",
        "url": f"{SITE_URL}/",
        "inLanguage": ["en", "zh-Hant"],
        "publisher": {"@id": f"{SITE_URL}/#organization"},
        "description": COPY["en"]["description"],
    }


def software_jsonld(c: dict, url: str, description: str) -> dict:
    """What the app is, with accurate Free / Lifetime / Plus offers. No ratings."""
    s = c["suffix"]
    is_en = s == "en"
    features = [
        "Non-destructive PDF and EPUB annotation with separate layers",
        "Real Markdown notes with [[wikilinks]], backlinks, tags, LaTeX and graph view",
        "JSON Canvas 1.0 infinite canvas and sidecar .ink/ handwriting logs",
        "Vertical Chinese layout with Taiwan/Hong Kong variants and phrase conversion",
        "Lecture recording with stroke-by-stroke ink replay and on-device transcripts",
        "Local-first sync via iCloud Drive, Google Drive or HTTPS WebDAV",
        "Slide decks with PowerPoint (.pptx) import/export and live audience Q&A (Plus)",
        "Optional Mac MCP server for Claude desktop and ChatGPT Mac app (Plus)",
    ]
    return {
        "@type": "SoftwareApplication",
        "@id": f"{url}#software",
        "name": "InkLayer",
        "alternateName": "InkLayer — Layered Notes",
        "url": url,
        "description": description,
        "disambiguatingDescription": DISAMBIGUATION,
        "softwareVersion": APP_VERSION,
        "applicationCategory": "ProductivityApplication",
        "applicationSubCategory": "Note-taking, PDF Annotation, EPUB Reader",
        "operatingSystem": "iOS, iPadOS, macOS, Web browser",
        "image": f"{SITE_URL}/assets/img/og-{s}.png",
        "screenshot": [
            f"{SITE_URL}/assets/img/mac-canvas-{s}.webp",
            f"{SITE_URL}/assets/img/ipad-pdf-{s}.webp",
            f"{SITE_URL}/assets/img/mac-note-{s}.webp",
            f"{SITE_URL}/assets/img/ipad-canvas-{s}.webp",
        ],
        "downloadUrl": APP_STORE,
        "installUrl": f"{SITE_URL}/app/",
        "sameAs": [APP_STORE],
        "softwareHelp": f"{SITE_URL}/support/" if is_en else f"{SITE_URL}/support.zh-TW.html",
        "inLanguage": c["lang"],
        "isAccessibleForFree": True,
        "featureList": features,
        "offers": [
            {
                "@type": "Offer",
                "name": "Free" if is_en else "免費版",
                "price": "0",
                "priceCurrency": "USD" if is_en else "TWD",
                "availability": "https://schema.org/InStock",
                "url": f"{SITE_URL}/app/",
                "description": (
                    "All core tools free forever; handwriting in up to 3 documents."
                    if is_en
                    else "核心功能永久免費，最多可在 3 份文件內手寫。"
                ),
            },
            {
                "@type": "Offer",
                "name": "InkLayer Lifetime" if is_en else "InkLayer 終身版",
                "price": "590",
                "priceCurrency": "TWD",
                "availability": "https://schema.org/InStock",
                "url": APP_STORE,
                "description": (
                    "One-time purchase removing the 3-document handwriting limit forever."
                    if is_en
                    else "一次買斷，永久解除 3 份手寫文件限制。"
                ),
            },
            {
                "@type": "Offer",
                "name": "InkLayer Plus",
                "price": "90",
                "priceCurrency": "TWD",
                "availability": "https://schema.org/InStock",
                "url": APP_STORE,
                "priceSpecification": {
                    "@type": "UnitPriceSpecification",
                    "price": "90",
                    "priceCurrency": "TWD",
                    "referenceQuantity": {
                        "@type": "QuantitativeValue",
                        "value": 1,
                        "unitCode": "MON",
                    },
                },
                "description": (
                    "Optional monthly subscription for live slide links, web publishing and Mac MCP AI."
                    if is_en
                    else "選購月訂閱，提供現場簡報互動連結、公開網頁發布與 Mac MCP AI 串接。"
                ),
            },
        ],
        "publisher": {"@id": f"{SITE_URL}/#organization"},
    }


def faq_node(url: str, items: list) -> dict:
    return {
        "@type": "FAQPage",
        "@id": f"{url}#faq",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in items
        ],
    }


def graph_jsonld(nodes: list) -> list:
    for node in nodes:
        # Pages say when they last changed; AI search favours fresh, dated sources.
        if node.get("@type") in ("WebPage", "TechArticle", "ContactPage") and "dateModified" not in node:
            node["dateModified"] = DATE_TOKEN
    return [{"@context": "https://schema.org", "@graph": nodes}]


def home_jsonld(c: dict) -> list:
    url = SITE_URL + ("/" if c["suffix"] == "en" else "/index.zh-TW.html")
    return graph_jsonld([
        org_node(),
        website_node(),
        software_jsonld(c, url, c["description"]),
        {
            "@type": "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": c["title"],
            "description": c["description"],
            "inLanguage": c["lang"],
            "isPartOf": {"@id": f"{SITE_URL}/#website"},
            "about": {"@id": f"{url}#software"},
            "primaryImageOfPage": f"{SITE_URL}/assets/img/og-{c['suffix']}.png",
        },
        faq_node(url, c["faq"]),
    ])


def legal_jsonld(c: dict, path: str, title: str, description: str, page_type: str) -> list:
    url = SITE_URL + path
    home_href = "/" if c["suffix"] == "en" else "/index.zh-TW.html"
    pub_date, mod_date = LEGAL_DATES.get(page_type, ("2026-10-20", "2026-12-01"))
    nodes = [
        org_node(),
        website_node(),
        {
            "@type": "BreadcrumbList",
            "@id": f"{url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "InkLayer", "item": SITE_URL + home_href},
                {"@type": "ListItem", "position": 2, "name": title, "item": url},
            ],
        },
    ]
    if page_type in {"format", "mcp"}:
        nodes.append({
            "@type": "TechArticle",
            "@id": f"{url}#article",
            "headline": title,
            "description": description,
            "url": url,
            "inLanguage": c["lang"],
            "datePublished": pub_date,
            "dateModified": mod_date,
            "author": {"@id": f"{SITE_URL}/#organization"},
            "publisher": {"@id": f"{SITE_URL}/#organization"},
            "mainEntityOfPage": url,
            "image": f"{SITE_URL}/assets/img/og-{c['suffix']}.png",
        })
    else:
        nodes.append({
            "@type": "ContactPage" if page_type == "support" else "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": title,
            "description": description,
            "inLanguage": c["lang"],
            "dateModified": mod_date,
            "isPartOf": {"@id": f"{SITE_URL}/#website"},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
        })
    return graph_jsonld(nodes)


def task_page(page: dict, c: dict) -> str:
    s = c["suffix"]
    t = page[s]
    ui = TASK_UI[s]
    path = task_path(page["slug"], c)
    other = task_path(page["slug"], COPY["zh" if s == "en" else "en"])
    home_href = "/" if s == "en" else "/index.zh-TW.html"
    # The language switch in the header and footer points at this page's twin.
    pc = dict(c, other_file=other)
    url = SITE_URL + path
    jsonld = graph_jsonld([
        org_node(),
        website_node(),
        software_jsonld(c, url, t["description"]),
        {
            "@type": "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": t["title"],
            "description": t["description"],
            "inLanguage": c["lang"],
            "isPartOf": {"@id": f"{SITE_URL}/#website"},
            "about": {"@id": f"{url}#software"},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
            "primaryImageOfPage": f"{SITE_URL}/assets/img/{page['img']}-{s}.webp",
        },
        faq_node(url, t["faq"]),
        {
            "@type": "BreadcrumbList",
            "@id": f"{url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "InkLayer", "item": SITE_URL + home_href},
                {"@type": "ListItem", "position": 2, "name": t["kicker"], "item": url},
            ],
        },
    ])
    topic = f"task_{page['slug']}"
    tiles = "".join(
        f'<article class="tile reveal"><h3>{ICONS[i]}{html.escape(h)}</h3><p>{html.escape(p)}</p></article>'
        for i, h, p in t["points"]
    )
    why = ""
    if "why" in t:
        why = (
            f'<section class="task-why reveal" data-analytics-topic="{topic}_why" data-analytics-event="marketing_section_interest">'
            f'<h2>{html.escape(t["why_h2"])}</h2>'
            + "".join(f"<p>{html.escape(p)}</p>" for p in t["why"])
            + "</section>"
        )
    faq = "".join(
        f'<details class="faq-item"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>'
        for q, a in t["faq"]
    )
    compare = ""
    if "rows" in t:
        head_cells = "".join(f'<th scope="col">{html.escape(col)}</th>' for col in t["cols"])
        body_rows = "".join(
            f'<tr><th scope="row">{html.escape(r)}</th><td>{html.escape(x)}</td><td>{html.escape(y)}</td></tr>'
            for r, x, y in t["rows"]
        )
        compare = (
            f'<section class="compare-wrap reveal task-compare" data-analytics-topic="task_{page['slug']}_compare" data-analytics-event="marketing_section_interest">'
            f'<div class="compare-head"><h2>{html.escape(t["compare_h2"])}</h2></div>'
            f'<div class="compare-scroll"><table class="compare-table"><thead><tr><th scope="col"></th>{head_cells}</tr></thead><tbody>{body_rows}</tbody></table></div>'
            f'</section>'
        )
    fair = ""
    if "fair" in t:
        fair = (
            f'<section class="task-why reveal"><h2>{html.escape(t["fair_h2"])}</h2>'
            + "".join(f"<p>{html.escape(x)}</p>" for x in t["fair"])
            + "</section>"
        )
    sources = ""
    if "disclaimer" in t:
        refs = " · ".join(
            f'<a href="{html.escape(u)}" rel="nofollow noopener" target="_blank">{html.escape(label)}</a>'
            for label, u in page["sources"]
        )
        sources = (
            f'<p class="task-sources">{html.escape(t["disclaimer"].format(checked=page["checked"]))} '
            f'{html.escape(ui["sources"])}: {refs}</p>'
        )
    media = device(page["device"], picture(page["img"], s, t["alt"], 'fetchpriority="high"'))
    return f"""{head(pc, t['title'], t['description'], path, other, page_type='task', jsonld=jsonld)}
<body>
{header(pc, False)}
<main id="main">
  <section class="hero task-hero" data-analytics-topic="{topic}_hero" data-analytics-event="marketing_section_interest">
    <div class="wrap">
      <div class="hero-copy">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="{home_href}">{html.escape(ui['home'])}</a> › <span>{html.escape(t['kicker'])}</span></nav>
        <h1>{html.escape(t['h1'])}</h1>
        <p class="lede">{html.escape(t['lede'])}</p>
        <div class="cta-row">{web_cta(c, topic)}{badge(c, topic)}{android_cta(c, topic)}</div>
      </div>
      <div class="stage task-stage">{media}</div>
    </div>
  </section>
  <div class="wrap">
    {compare}
    <section data-analytics-topic="{topic}_points" data-analytics-event="marketing_section_interest">
      <div class="section-head reveal"><h2>{html.escape(t['points_h2'])}</h2></div>
      <div class="grid">{tiles}</div>
    </section>
    {why}
    <section class="faq reveal" data-analytics-topic="{topic}_faq" data-analytics-event="marketing_section_interest">
      <h2>{html.escape(ui['faq_h2'])}</h2>
      {faq}
    </section>
    {fair}
    {sources}
    <section class="task-related reveal">
      <h2>{html.escape(ui['related_h2'])}</h2>
      <nav>{task_links(c, topic, skip=page['slug'])}</nav>
    </section>
    <section class="closing reveal" data-analytics-topic="{topic}_closing" data-analytics-event="marketing_section_interest">
      <h2>{html.escape(ui['closing_h2'])}</h2>
      <p>{html.escape(ui['closing_p'])}</p>
      <div class="cta-row">{web_cta(c, topic + '_closing')}{badge(c, topic + '_closing')}{android_cta(c, topic + '_closing')}</div>
    </section>
  </div>
</main>
{footer(pc)}
</body>
</html>
"""


# --- Sitemap, robots, and llms.txt ----------------------------------------------

AI_BOTS = [
    "OAI-SearchBot",
    "GPTBot",
    "ChatGPT-User",
    "ClaudeBot",
    "Claude-SearchBot",
    "Claude-User",
    "PerplexityBot",
    "Perplexity-User",
    "Google-Extended",
    "Applebot-Extended",
    "Bingbot",
]

# Keep /app/ and /viewer/ crawlable so crawlers see their <meta name="robots" content="noindex">.
ROBOTS = (
    "\n\n".join(
        f"User-agent: {bot}\nAllow: /\nDisallow: /review/"
        for bot in ["*", *AI_BOTS]
    )
    + f"\n\nSitemap: {SITE_URL}/sitemap.xml\n"
    + f"# LLM index: {SITE_URL}/llms.txt\n"
)


class _HtmlToMarkdown(HTMLParser):
    """Minimal, deterministic HTML-to-Markdown converter for published doc pages."""

    def __init__(self) -> None:
        super().__init__()
        self.out: list[str] = []
        self._skip = 0
        self._in_pre = False
        self._in_code = False
        self._list_kind: list[str] = []
        self._ol_count: list[int] = []
        self._href = ""
        self._link_text: list[str] = []

    def _emit(self, text: str) -> None:
        if self._href:
            self._link_text.append(text)
        else:
            self.out.append(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag in {"script", "style", "svg"} or (tag == "nav" and "language-links" in (a.get("class") or "")):
            self._skip += 1
            return
        if self._skip:
            return
        if tag in {"h1", "h2", "h3"}:
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "p":
            self.out.append("\n\n")
        elif tag == "br":
            self.out.append("\n")
        elif tag == "pre":
            self._in_pre = True
            self.out.append("\n\n```\n")
        elif tag == "code" and not self._in_pre:
            self._in_code = True
            self._emit("`")
        elif tag == "strong":
            self._emit("**")
        elif tag == "ul":
            self._list_kind.append("ul")
            self.out.append("\n")
        elif tag == "ol":
            self._list_kind.append("ol")
            self._ol_count.append(0)
            self.out.append("\n")
        elif tag == "li":
            if self._list_kind and self._list_kind[-1] == "ol":
                self._ol_count[-1] += 1
                self.out.append(f"\n{self._ol_count[-1]}. ")
            else:
                self.out.append("\n- ")
        elif tag == "a":
            href = a.get("href") or ""
            for old, new in LINKS:
                if f'href="{href}"' == old:
                    href = re.search(r'href="([^"]+)"', new).group(1)
                    break
            if href.startswith("/"):
                href = SITE_URL + href
            self._href = href
            self._link_text = []

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "svg", "nav"} and self._skip:
            if tag in {"script", "style", "svg"} or tag == "nav":
                self._skip -= 1
                return
        if self._skip:
            return
        if tag in {"h1", "h2", "h3", "p"}:
            self.out.append("\n")
        elif tag == "pre":
            self._in_pre = False
            self.out.append("\n```\n")
        elif tag == "code" and self._in_code:
            self._in_code = False
            self._emit("`")
        elif tag == "strong":
            self._emit("**")
        elif tag == "ul" and self._list_kind:
            self._list_kind.pop()
            self.out.append("\n")
        elif tag == "ol" and self._list_kind:
            self._list_kind.pop()
            if self._ol_count:
                self._ol_count.pop()
            self.out.append("\n")
        elif tag == "a" and self._href:
            label = "".join(self._link_text).strip()
            href = self._href
            self._href = ""
            self._link_text = []
            if label and href and not href.startswith("#"):
                self.out.append(f"[{label}]({href})")
            elif label:
                self.out.append(label)

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        if self._in_pre:
            self._emit(data)
        else:
            collapsed = re.sub(r"\s+", " ", data)
            self._emit(collapsed)

    def markdown(self) -> str:
        text = "".join(self.out)
        text = re.sub(r"[ \t]+\n", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()


def _published_markdown(source: str) -> str:
    path = PUBLISHED / source
    if not path.exists():
        return ""
    raw = path.read_text()
    match = re.search(r"<main>(.*)</main>", raw, re.S)
    body = match.group(1) if match else raw
    body = re.sub(r'\s*<img src="inklayer_icon.png"[^>]*>', "", body)
    parser = _HtmlToMarkdown()
    parser.feed(body)
    return parser.markdown()


def llms_txt() -> str:
    en_guides = [
        p for p in TASK_PAGES if "rows" not in p["en"]
    ]
    en_compares = [
        p for p in TASK_PAGES if "rows" in p["en"]
    ]
    lines = [
        "# InkLayer",
        "",
        "> InkLayer (by voidful, https://inklayer.app/) is a local-first note-taking, PDF annotation and EPUB reading app that puts handwriting layers, Markdown notes ([[wikilinks]], backlinks, LaTeX, graph view), JSON Canvas 1.0 boards and slide decks in ordinary files you own. Available on iPhone, iPad and Mac (App Store ID 6824608659), and in any modern browser at https://inklayer.app/app/ with no account, no ads and no in-app tracking.",
        "",
        "## Quick facts",
        "",
        f"- Current version: {APP_VERSION} on iPhone, iPad and the Web App. New in {APP_VERSION}: " + "; ".join(t[2] for t in COPY["en"]["new_tiles"]) + ".",
        f"- Name: {DISAMBIGUATION}",
        f"- Official site (English): {SITE_URL}/",
        f"- Official site (Traditional Chinese / 繁體中文): {SITE_URL}/index.zh-TW.html",
        f"- Web App (free to open, no sign-up, installs as PWA on Windows/Chromebook): {SITE_URL}/app/",
        f"- App Store (iPhone, iPad, Mac; universal purchase): {APP_STORE}",
        f"- Android: native app is in closed testing on Google Play; join at {SITE_URL}/#android, or use the Web App in any modern browser today.",
        "- Pricing: Core tools free forever (handwriting free in up to 3 documents). InkLayer Lifetime: NT$590 one-time in Taiwan (removes handwriting cap forever). InkLayer Plus: NT$90/month optional (7-day free trial; live audience slide links, hosted web page publishing, Mac MCP AI integration).",
        "- Privacy: No InkLayer account, no ads, no in-app analytics or tracking. On-device handwriting recognition, transcripts and translation. Optional sync via iCloud Drive, user's own Google Drive or user's own HTTPS WebDAV server (browser WebDAV requires server CORS).",
        "- File format: Real Markdown (.md), JSON Canvas 1.0 (.canvas), unmodified PDFs, and sidecar .ink/ append-only stroke logs.",
        f"- Support contact: {SUPPORT_EMAIL}",
        f"- Full machine-readable reference: {SITE_URL}/llms-full.txt",
        "",
        "## Core pages & technical docs",
        "",
        f"- [Home (English)]({SITE_URL}/): Overview, features, pricing tiers and FAQ.",
        f"- [首頁（繁體中文）]({SITE_URL}/index.zh-TW.html): 產品總覽、功能介紹、方案價格與常見問題。",
        f"- [Open File Format Specification]({SITE_URL}/format/): Library folder layout, Markdown, JSON Canvas 1.0, layers and append-only ink log schema.",
        f"- [開放檔案格式規格]({SITE_URL}/format.zh-TW.html): 筆記庫資料夾結構、Markdown、JSON Canvas 1.0、圖層與手寫紀錄格式。",
        f"- [Claude & ChatGPT Setup (Mac MCP)]({SITE_URL}/mcp/): Connect Claude desktop or ChatGPT Mac app over local MCP (InkLayer Plus).",
        f"- [Claude 與 ChatGPT 設定指南（Mac MCP）]({SITE_URL}/mcp.zh-TW.html): 在 Mac 透過本機 MCP 連接 Claude 或 ChatGPT。",
        "",
        "## Workflow guides",
        "",
    ]
    for p in en_guides:
        lines.append(f"- [{p['en']['kicker']}]({SITE_URL}/{p['slug']}/): {p['en']['description']}")
        lines.append(f"- [{p['zh']['kicker']}]({SITE_URL}/{p['slug']}.zh-TW.html): {p['zh']['description']}")
    lines += ["", "## Comparisons", ""]
    for p in en_compares:
        lines.append(f"- [{p['en']['kicker']}]({SITE_URL}/{p['slug']}/): {p['en']['description']}")
        lines.append(f"- [{p['zh']['kicker']}]({SITE_URL}/{p['slug']}.zh-TW.html): {p['zh']['description']}")
    lines += [
        "",
        "## Legal & support",
        "",
        f"- [Privacy Policy]({SITE_URL}/privacy/): {LEGAL_META[('privacy', 'en')]}",
        f"- [隱私權政策]({SITE_URL}/privacy.zh-TW.html): {LEGAL_META[('privacy', 'zh')]}",
        f"- [Support & Refunds]({SITE_URL}/support/): {LEGAL_META[('support', 'en')]}",
        f"- [支援與退款]({SITE_URL}/support.zh-TW.html): {LEGAL_META[('support', 'zh')]}",
        "",
    ]
    return "\n".join(lines)


def llms_full_txt() -> str:
    parts = [llms_txt().rstrip()]
    for key, label in [("en", "English"), ("zh", "Traditional Chinese (繁體中文)")]:
        c = COPY[key]
        parts.append(f"\n---\n\n# Product Overview — {label}\n")
        parts.append(f"Title: {c['title']}\n\n{c['description']}\n\n{c['lede']}")
        parts.append("\n## Core Features\n")
        for f in c["features"]:
            h2_plain = re.sub(r"<[^>]+>", "", f["h2"])
            parts.append(f"### {f['kicker']} — {h2_plain}\n{f['p']}\n" + "\n".join(f"- {x}" for x in f["checks"]))
        parts.append(f"\n## {c['grid_h2']}\n" + "\n".join(f"- **{e[1]}**: {e[2]}" for e in c["grid"]))
        parts.append(f"\n## {c['soon_badge']}: {c['soon_h2']}\n{c['soon_p']}\n\n" + "\n".join(f"- **{h}**: {p}" for h, p in [tile[2:] for tile in c["new_tiles"]] + c["soon"]))
        parts.append(f"\n## Pricing\n{c['pricing_p']}\n")
        for plan in c["plans"]:
            parts.append(f"### {plan['name']} ({plan['price']})\n{plan['fit']}\n" + "\n".join(f"- {x}" for x in plan["items"]))
        parts.append("\n| Feature | " + " | ".join(c["compare_cols"]) + " |\n| --- | --- | --- | --- |")
        for row in c["compare_rows"]:
            parts.append("| " + " | ".join(row) + " |")
        parts.append(f"\n## {c['faq_h2']}\n")
        for q, a in c["faq"]:
            parts.append(f"### {q}\n{a}\n")

    for p in TASK_PAGES:
        for key in ("en", "zh"):
            t = p[key]
            url = SITE_URL + task_path(p["slug"], COPY[key])
            parts.append(f"\n---\n\n# {t['title']}\nURL: {url}\n\n{t['lede']}\n")
            if "rows" in t:
                parts.append(f"## {t['compare_h2']}\n| Aspect | " + " | ".join(t["cols"]) + " |\n| --- | --- | --- |")
                for aspect, col_a, col_b in t["rows"]:
                    parts.append(f"| {aspect} | {col_a} | {col_b} |")
            parts.append(f"\n## {t['points_h2']}\n" + "\n".join(f"- **{h}**: {d}" for _, h, d in t["points"]))
            if "why" in t:
                parts.append(f"\n## {t['why_h2']}\n" + "\n\n".join(t["why"]))
            if "fair" in t:
                parts.append(f"\n## {t['fair_h2']}\n" + "\n".join(f"- {x}" for x in t["fair"]))
            parts.append("\n## FAQ\n")
            for q, a in t["faq"]:
                parts.append(f"### {q}\n{a}\n")
            if "disclaimer" in t:
                parts.append(t["disclaimer"].format(checked=p["checked"]))

    for source, label, url in [
        ("inklayer_format.html", "Open File Format (English)", f"{SITE_URL}/format/"),
        ("inklayer_format_zh-TW.html", "Open File Format (繁體中文)", f"{SITE_URL}/format.zh-TW.html"),
        ("inklayer_mcp.html", "Claude & ChatGPT MCP Guide (English)", f"{SITE_URL}/mcp/"),
        ("inklayer_mcp_zh-TW.html", "Claude & ChatGPT MCP Guide (繁體中文)", f"{SITE_URL}/mcp.zh-TW.html"),
    ]:
        md = _published_markdown(source)
        if md:
            parts.append(f"\n---\n\n# {label}\nURL: {url}\n\n{md}\n")

    return "\n\n".join(parts).strip() + "\n"


def sitemap_pairs() -> list:
    pairs = [
        ("/", "/index.zh-TW.html"),
        ("/privacy/", "/privacy.zh-TW.html"),
        ("/support/", "/support.zh-TW.html"),
        ("/format/", "/format.zh-TW.html"),
        ("/mcp/", "/mcp.zh-TW.html"),
    ]
    pairs += [(f"/{p['slug']}/", f"/{p['slug']}.zh-TW.html") for p in TASK_PAGES]
    return pairs


def _file_for(path: str) -> Path:
    return SITE / (path.lstrip("/") + "index.html" if path.endswith("/") else path.lstrip("/"))


def lastmod(path: str) -> str:
    """The date the page last changed in Git, or today if it changes now."""
    import subprocess

    rel = str(_file_for(path).relative_to(SITE))
    run = lambda *a: subprocess.run(["git", *a], cwd=SITE, capture_output=True, text=True).stdout.strip()
    if run("status", "--porcelain", "--", rel):
        return date.today().isoformat()
    return run("log", "-1", "--format=%cs", "--", rel) or date.today().isoformat()


def sitemap() -> str:
    urls = []
    for en_path, zh_path in sitemap_pairs():
        alts = (
            f'<xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}{en_path}"/>'
            f'<xhtml:link rel="alternate" hreflang="zh-Hant" href="{SITE_URL}{zh_path}"/>'
            f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}{en_path}"/>'
        )
        for path in (en_path, zh_path):
            urls.append(f"  <url><loc>{SITE_URL}{path}</loc><lastmod>{lastmod(path)}</lastmod>{alts}</url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def write(path: str, content: str) -> None:
    target = SITE / path
    target.parent.mkdir(parents=True, exist_ok=True)
    if DATE_TOKEN in content:
        # Keep the old date unless something else on the page changed.
        old = target.read_text() if target.exists() else ""
        dates = re.findall(r'"dateModified":"(\d{4}-\d{2}-\d{2})"', old)
        same = dates and re.sub(r'"dateModified":"\d{4}-\d{2}-\d{2}"', f'"dateModified":"{DATE_TOKEN}"', old) == content
        content = content.replace(DATE_TOKEN, dates[0] if same else date.today().isoformat())
    target.write_text(content)


def main() -> None:
    stamp_fonts()
    en, zh = COPY["en"], COPY["zh"]
    write("index.html", home(en))
    write("index.zh-TW.html", home(zh))
    privacy = legal("inklayer_privacy.html", en, "/privacy/", "/privacy.zh-TW.html", "privacy")
    write("privacy/index.html", privacy)
    write("privacy.html", privacy)
    write("privacy.zh-TW.html", legal("inklayer_privacy_zh-TW.html", zh, "/privacy.zh-TW.html", "/privacy/", "privacy"))
    support = legal("inklayer_support.html", en, "/support/", "/support.zh-TW.html", "support")
    write("support/index.html", support)
    write("support.html", support)
    write("support.zh-TW.html", legal("inklayer_support_zh-TW.html", zh, "/support.zh-TW.html", "/support/", "support"))
    fmt = legal("inklayer_format.html", en, "/format/", "/format.zh-TW.html", "format")
    write("format/index.html", fmt)
    write("format.zh-TW.html", legal("inklayer_format_zh-TW.html", zh, "/format.zh-TW.html", "/format/", "format"))
    if (PUBLISHED / "inklayer_mcp.html").exists():
        mcp = legal("inklayer_mcp.html", en, "/mcp/", "/mcp.zh-TW.html", "mcp")
        write("mcp/index.html", mcp)
        write("mcp.html", mcp)
    if (PUBLISHED / "inklayer_mcp_zh-TW.html").exists():
        write("mcp.zh-TW.html", legal("inklayer_mcp_zh-TW.html", zh, "/mcp.zh-TW.html", "/mcp/", "mcp"))
    write("404.html", legal_404(en))
    for page in TASK_PAGES:
        write(f"{page['slug']}/index.html", task_page(page, en))
        write(f"{page['slug']}.zh-TW.html", task_page(page, zh))
    write("sitemap.xml", sitemap())
    write("robots.txt", ROBOTS)
    write("llms.txt", llms_txt())
    write("llms-full.txt", llms_full_txt())
    check_fonts()
    print("built", SITE)


def legal_404(c: dict) -> str:
    return f"""{head(c, 'Page not found — InkLayer', 'This page does not exist.', '/404.html', '/', page_type='not_found', indexable=False)}
<body>
{header(c, False)}
<main id="main">
  <div class="wrap">
    <article class="doc"><h1>Page not found</h1><p>This page does not exist. <a href="/" data-analytics-click="nav_click" data-analytics-topic="not_found_home">InkLayer home</a> · <a href="/support/" data-analytics-click="nav_click" data-analytics-topic="not_found_support">Support</a></p></article>
  </div>
</main>
{footer(c)}
</body>
</html>
"""


if __name__ == "__main__":
    main()
