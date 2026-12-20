"""Copy for the task pages: one page per search intent, in English and
Traditional Chinese.

People rarely search for "InkLayer". They search for what they want to do:
"handwriting notes online", "annotate PDF free", "EPUB reader vertical
Chinese", "note app for Windows". Each page answers one of those searches,
links to the Web App, and claims only what the App Store and Web versions do
(see the home page copy in build.py and InkLayer's docs/web.md).

Paths follow the site's pattern: `/<slug>/` in English and
`/<slug>.zh-TW.html` in Traditional Chinese.
"""

TASK_PAGES = [
    {
        "slug": "online-notebook",
        "img": "mac-canvas", "device": "window",
        "en": {
            "title": "Free Online Handwriting Notebook — No Sign-up | InkLayer",
            "description": "Write, handwrite and annotate PDFs in your browser. InkLayer opens instantly with no account, keeps your notes on your device and syncs with your own Google Drive.",
            "kicker": "Online notebook",
            "h1": "A handwriting notebook that opens in your browser.",
            "lede": "Open InkLayer in Chrome, Edge, Firefox or Safari and start writing. There is no account to create and nothing to install.",
            "alt": "InkLayer in a browser: a canvas with notes, a PDF page and handwriting",
            "points_h2": "What you can do in the browser",
            "points": [
                ("pencil", "Handwrite and type", "Write with a stylus, a mouse or a touch screen. Type Markdown notes with links, tags and math."),
                ("pdf", "Mark up PDFs", "Import a PDF and write on it. Your ink lives on its own layer, so the original file stays unchanged."),
                ("canvas", "Lay out ideas", "Put notes, PDF pages, images and flowcharts on an infinite canvas, then present it as slides."),
                ("sync", "Sync with Google Drive", "Sign in with Google to keep a copy in your own Drive and open it in InkLayer on iPhone, iPad and Mac."),
                ("install", "Install it as an app", "Edge and Chrome offer to install InkLayer. It then opens in its own window from the Start menu or Dock."),
                ("export", "Export anything", "Export searchable PDFs, PowerPoint (.pptx) decks, images or Markdown. Your notes are never locked in."),
            ],
            "why_h2": "Why a browser notebook?",
            "why": [
                "Most note apps ask for an account first. InkLayer does not. Your library lives in your browser until you choose to sync it.",
                "It runs on computers that have no InkLayer app yet, such as Windows PCs and Chromebooks. The same library opens on an iPad later.",
            ],
            "faq": [
                ("Is it free?", "Yes. Typing, reading, PDF import, canvases, export and Google Drive sync are free. Handwriting is free in up to 3 documents. InkLayer Lifetime removes that limit."),
                ("Do I need an account?", "No. You can write right away. A Google account is only needed if you want to sync with Google Drive."),
                ("Where are my notes stored?", "In your browser's storage on this device. InkLayer asks the browser to keep it. To be safe, sync with Google Drive or export a backup."),
                ("Does it work offline?", "Yes. After the first visit, InkLayer caches itself and opens without a connection."),
            ],
        },
        "zh": {
            "title": "免費線上手寫筆記，免註冊、打開瀏覽器就能寫 | InkLayer",
            "description": "在瀏覽器裡打字、手寫、在 PDF 上畫重點。InkLayer 不需要帳號，筆記存在你的裝置上，也能同步到你自己的 Google 雲端硬碟。",
            "kicker": "線上筆記本",
            "h1": "打開瀏覽器，就是一本手寫筆記本。",
            "lede": "用 Chrome、Edge、Firefox 或 Safari 開啟 InkLayer 就能開始寫。不用註冊，也不用安裝。",
            "alt": "瀏覽器中的 InkLayer：放著筆記、PDF 頁面與手寫的畫布",
            "points_h2": "在瀏覽器裡可以做什麼",
            "points": [
                ("pencil", "手寫與打字", "用觸控筆、滑鼠或觸控螢幕手寫。用 Markdown 打字，支援連結、標籤與數學公式。"),
                ("pdf", "在 PDF 上標註", "匯入 PDF 直接書寫。筆跡在獨立圖層上，原檔一字不改。"),
                ("canvas", "在畫布上整理想法", "把筆記、PDF 頁面、圖片與流程圖放在無限畫布上，再直接變成簡報。"),
                ("sync", "同步 Google 雲端硬碟", "登入 Google 後，筆記庫會存一份在你自己的雲端硬碟，在 iPhone、iPad、Mac 上也打得開。"),
                ("install", "安裝成 App", "Edge 與 Chrome 可以把 InkLayer 安裝成 App，之後從開始功能表或 Dock 直接開啟。"),
                ("export", "隨時匯出", "匯出可搜尋的 PDF、PowerPoint (.pptx)、圖片或 Markdown。你的筆記不會被鎖住。"),
            ],
            "why_h2": "為什麼要用網頁版筆記？",
            "why": [
                "大多數筆記 App 一開始就要你註冊。InkLayer 不用。在你選擇同步之前，筆記庫只存在你的瀏覽器裡。",
                "沒有 InkLayer App 的電腦也能用，例如 Windows 電腦與 Chromebook。之後在 iPad 上也能打開同一個筆記庫。",
            ],
            "faq": [
                ("要付費嗎？", "不用。打字、閱讀、匯入 PDF、畫布、匯出與 Google 雲端硬碟同步都免費。手寫可以在 3 份文件中免費使用，購買 InkLayer 終身版即可解除限制。"),
                ("需要帳號嗎？", "不需要，打開就能寫。只有想同步到 Google 雲端硬碟時，才需要 Google 帳號。"),
                ("筆記存在哪裡？", "存在這台裝置的瀏覽器儲存空間。InkLayer 會請瀏覽器保留它。保險起見，建議同步到 Google 雲端硬碟或匯出備份。"),
                ("離線可以用嗎？", "可以。第一次開啟後，InkLayer 會快取起來，沒有網路也能開啟。"),
            ],
        },
    },
    {
        "slug": "pdf-annotator",
        "img": "ipad-pdf", "device": "tablet",
        "en": {
            "title": "Annotate PDFs Online, Free — Original Untouched | InkLayer",
            "description": "Highlight, handwrite and add notes on any PDF in your browser. InkLayer keeps your ink on a separate layer, so the original PDF never changes. No sign-up.",
            "kicker": "PDF annotation",
            "h1": "Write on any PDF. The original stays untouched.",
            "lede": "Mark up lecture slides, papers and contracts in your browser or on iPad. Your ink lives beside the file, not inside it.",
            "alt": "InkLayer: a PDF with handwriting, highlights and drawings",
            "points_h2": "PDF tools that stay out of your way",
            "points": [
                ("pencil", "Pens and highlighters", "Write with pressure-sensitive pens, highlighters and shapes. A full lasso moves, resizes and recolors ink."),
                ("layers", "Layers, not edits", "The PDF, typed text, handwriting and images stay separate. Hide, fade or lock each layer."),
                ("note", "Margin notes", "Add a note beside a passage, or lasso a passage into a Markdown note with its page number."),
                ("form", "Fill PDF forms", "Fill in form fields while the original stays clean."),
                ("export", "Export with or without ink", "Export a searchable PDF that includes your handwriting, or a clean copy without it."),
                ("search", "Searchable handwriting", "On iPhone, iPad and Mac, on-device recognition makes your handwriting searchable."),
            ],
            "why_h2": "Why keep the original file?",
            "why": [
                "Many PDF editors write your marks into the file. One wrong save and the clean copy is gone.",
                "InkLayer stores your ink in a small file next to the PDF. You can always print the original, or share it with your notes on top.",
            ],
            "faq": [
                ("Is it free?", "Yes. Importing, reading, typing and exporting are free. Handwriting is free in up to 3 documents; InkLayer Lifetime removes the limit."),
                ("Is my PDF uploaded anywhere?", "No. The PDF stays on your device. It only goes to your own Google Drive or WebDAV server if you set up sync."),
                ("Can I use it with Apple Pencil?", "Yes. The iPad app supports Apple Pencil pressure and palm rejection. In a browser, any stylus or mouse works."),
                ("Can I translate or quote a passage?", "Yes. Select text to translate it, or lasso a passage into a note that keeps its page number."),
            ],
        },
        "zh": {
            "title": "免費線上 PDF 註記：手寫、劃重點，原檔不變 | InkLayer",
            "description": "在瀏覽器或 iPad 上為 PDF 手寫、劃重點、加筆記。InkLayer 把筆跡放在獨立圖層，原始 PDF 永遠不會被改動。免註冊。",
            "kicker": "PDF 註記",
            "h1": "在任何 PDF 上書寫，原檔一字不改。",
            "lede": "在瀏覽器或 iPad 上標註講義、論文與合約。筆跡存在檔案旁邊，而不是寫進檔案裡。",
            "alt": "InkLayer：有手寫、螢光筆與圖畫的 PDF",
            "points_h2": "好用、但不礙事的 PDF 工具",
            "points": [
                ("pencil", "筆與螢光筆", "感壓原子筆、螢光筆與形狀。完整套索可以移動、縮放與換色。"),
                ("layers", "用圖層，不改原檔", "PDF、打字、手寫與圖片各自分開。每一層都能隱藏、調透明度或鎖定。"),
                ("note", "頁邊筆記", "在段落旁加上筆記，或圈住一段文字，連同頁碼擷取進 Markdown 筆記。"),
                ("form", "填寫 PDF 表單", "直接填寫表單欄位，原檔保持乾淨。"),
                ("export", "匯出時自由選擇", "匯出帶有手寫的可搜尋 PDF，或不含筆跡的乾淨版本。"),
                ("search", "手寫也能搜尋", "在 iPhone、iPad 與 Mac 上，裝置端辨識讓手寫內容也搜尋得到。"),
            ],
            "why_h2": "為什麼要保留原檔？",
            "why": [
                "很多 PDF 編輯器會把標註直接寫進檔案。存錯一次，乾淨的版本就沒了。",
                "InkLayer 把筆跡存在 PDF 旁邊的小檔案裡。你隨時可以列印原檔，或連同筆記一起分享。",
            ],
            "faq": [
                ("要付費嗎？", "不用。匯入、閱讀、打字與匯出都免費。手寫可以在 3 份文件中免費使用，InkLayer 終身版可解除限制。"),
                ("PDF 會被上傳嗎？", "不會。PDF 留在你的裝置上。只有你設定同步時，才會傳到你自己的 Google 雲端硬碟或 WebDAV 伺服器。"),
                ("可以用 Apple Pencil 嗎？", "可以。iPad App 支援 Apple Pencil 感壓與防誤觸。在瀏覽器中，觸控筆或滑鼠都能寫。"),
                ("可以翻譯或引用一段文字嗎？", "可以。選取文字就能翻譯，或圈住一段文字擷取進筆記，並保留頁碼。"),
            ],
        },
    },
    {
        "slug": "epub-reader",
        "img": "ipad-library", "device": "tablet",
        "en": {
            "title": "EPUB Reader with Handwriting & Vertical Chinese | InkLayer",
            "description": "Read EPUB books across or down the page, write and highlight beside reflowed text, and listen aloud. Free EPUB reader for iPhone, iPad, Mac and the Web.",
            "kicker": "EPUB reader",
            "h1": "Read EPUB books, and write in the margins.",
            "lede": "InkLayer reads EPUBs across or down the page. Your handwriting follows the text, even when you change the font size.",
            "alt": "InkLayer: a library of books and documents",
            "points_h2": "Built for people who read with a pen",
            "points": [
                ("pencil", "Ink that follows the text", "Write and highlight beside a sentence. When the text reflows, your ink stays with it."),
                ("vertical", "Vertical Chinese", "Read Chinese books down the page in Song or Kai typefaces, or across if you prefer."),
                ("variants", "Taiwan and Hong Kong forms", "Display books in Taiwan or Hong Kong character forms, and convert notes from Simplified to Traditional."),
                ("audio", "Read aloud", "Listen to a book read aloud while you follow along."),
                ("note", "Excerpts into notes", "Lasso a passage into a Markdown note. It keeps a link back to where it came from."),
                ("library", "A big library", "Organize thousands of books into folders, next to your PDFs and notes."),
            ],
            "why_h2": "Why another EPUB reader?",
            "why": [
                "Most EPUB readers let you highlight, but not write. Most note apps let you write, but only on fixed pages.",
                "InkLayer does both. Your handwriting is anchored to the words, so it survives a font change.",
            ],
            "faq": [
                ("Is it free?", "Yes. Reading, highlighting with text tools and read-aloud are free. Handwriting is free in up to 3 documents; InkLayer Lifetime removes the limit."),
                ("Does it support DRM-protected books?", "No. InkLayer opens DRM-free EPUB files, such as books you bought DRM-free or public-domain titles."),
                ("Can I read vertical Chinese?", "Yes. Books can be shown down the page or across, in Song or Kai typefaces."),
                ("Does it work in a browser?", "Yes. The Web App opens EPUBs too, and Google Drive sync brings the same library to iPhone, iPad and Mac."),
            ],
        },
        "zh": {
            "title": "可手寫筆記的 EPUB 閱讀器，支援中文直排 | InkLayer",
            "description": "直排或橫排閱讀 EPUB 電子書，在字旁手寫、劃重點，字級重排時筆跡跟著文字走，還能語音朗讀。支援 iPhone、iPad、Mac 與網頁版。",
            "kicker": "EPUB 閱讀器",
            "h1": "讀 EPUB 電子書，也能在書頁旁寫字。",
            "lede": "InkLayer 可以直排或橫排閱讀 EPUB。調整字級時，你的手寫仍跟著原來的句子。",
            "alt": "InkLayer：書籍與文件組成的書庫",
            "points_h2": "為拿筆讀書的人設計",
            "points": [
                ("pencil", "筆跡跟著文字走", "在句子旁手寫與劃重點。文字重排時，筆跡會跟著移動。"),
                ("vertical", "中文直排", "用明體或楷體直排閱讀中文書，也可以切換成橫排。"),
                ("variants", "台灣與香港字形", "書籍可切換台灣或香港繁體字形，筆記也能一鍵從簡體轉成繁體。"),
                ("audio", "語音朗讀", "一邊聽朗讀，一邊跟著讀。"),
                ("note", "摘錄進筆記", "圈住一段文字，擷取進 Markdown 筆記，並保留回到原處的連結。"),
                ("library", "大型書庫", "把上千本書分資料夾整理，和 PDF、筆記放在一起。"),
            ],
            "why_h2": "為什麼需要另一個 EPUB 閱讀器？",
            "why": [
                "大部分 EPUB 閱讀器只能劃線，不能手寫。大部分筆記 App 能手寫，卻只能寫在固定頁面上。",
                "InkLayer 兩者都做得到。手寫會固定在文字上，所以換了字級也不會跑掉。",
            ],
            "faq": [
                ("要付費嗎？", "不用。閱讀、文字劃線與朗讀都免費。手寫可以在 3 份文件中免費使用，InkLayer 終身版可解除限制。"),
                ("可以開有 DRM 的書嗎？", "不行。InkLayer 開啟沒有 DRM 的 EPUB 檔，例如無 DRM 購買的書或公版書。"),
                ("可以直排閱讀中文嗎？", "可以。書籍可以直排或橫排顯示，字體有明體與楷體。"),
                ("瀏覽器裡能用嗎？", "可以。網頁版也能開 EPUB，透過 Google 雲端硬碟同步，在 iPhone、iPad、Mac 上打開同一個書庫。"),
            ],
        },
    },
    {
        "slug": "windows",
        "img": "mac-note", "device": "window",
        "en": {
            "title": "Handwriting Notes for Windows & Chromebook, Free | InkLayer",
            "description": "Use InkLayer on a Windows PC or Chromebook. Handwrite, annotate PDFs and type Markdown notes in Edge or Chrome, install it as an app, and sync with iPad through Google Drive.",
            "kicker": "Windows & Chromebook",
            "h1": "Your iPad notes, on a Windows PC.",
            "lede": "InkLayer runs in Edge and Chrome on Windows and ChromeOS. Install it from the address bar and it opens like any other app.",
            "alt": "InkLayer on a computer: a Markdown note with handwriting",
            "points_h2": "How it works on a PC",
            "points": [
                ("install", "Install from the browser", "Open inklayer.app/app in Edge or Chrome, then choose Install in the address bar."),
                ("pencil", "Write with a pen", "Use a Surface Pen or any stylus, a touch screen or a mouse."),
                ("sync", "Same library as your iPad", "Sign in with Google to sync the library through your own Google Drive."),
                ("pdf", "PDFs and books", "Annotate PDFs and read EPUBs with the same tools as on iPad and Mac."),
                ("offline", "Works offline", "After the first visit, InkLayer opens without a connection."),
                ("export", "Export anywhere", "Export PDFs, PowerPoint (.pptx) decks, images or Markdown to any folder."),
            ],
            "why_h2": "Why not a separate Windows app?",
            "why": [
                "The Web App is the same InkLayer as on iPad and Mac. New features arrive on Windows the day they ship.",
                "There is nothing to install or update by hand, and no account to create.",
            ],
            "faq": [
                ("Is there a Windows app in the Microsoft Store?", "Not yet. On Windows, install the Web App from Edge or Chrome. It opens in its own window from the Start menu."),
                ("Can I sync with InkLayer on iPad?", "Yes. Sign in with Google on both devices and choose the same library in Settings › Sync."),
                ("Is it free?", "Yes. Typing, reading, PDFs, canvases, export and sync are free. Handwriting is free in up to 3 documents; InkLayer Lifetime removes the limit."),
                ("Does WebDAV sync work in the browser?", "Only with servers that allow browser access (CORS). Google Drive sync works in every supported browser."),
            ],
        },
        "zh": {
            "title": "Windows 與 Chromebook 也能用的手寫筆記 App，免費、免安裝 | InkLayer",
            "description": "在 Windows 電腦或 Chromebook 上使用 InkLayer：用 Edge 或 Chrome 手寫、標註 PDF、寫 Markdown 筆記，可安裝成 App，並透過 Google 雲端硬碟與 iPad 同步。",
            "kicker": "Windows 與 Chromebook",
            "h1": "iPad 上的筆記，在 Windows 電腦上繼續寫。",
            "lede": "InkLayer 可以在 Windows 與 ChromeOS 的 Edge、Chrome 上執行。從網址列安裝後，就像一般 App 一樣開啟。",
            "alt": "電腦上的 InkLayer：有手寫的 Markdown 筆記",
            "points_h2": "在電腦上怎麼用",
            "points": [
                ("install", "從瀏覽器安裝", "用 Edge 或 Chrome 開啟 inklayer.app/app，再點網址列的「安裝」。"),
                ("pencil", "用筆書寫", "Surface Pen 或任何觸控筆、觸控螢幕、滑鼠都能寫。"),
                ("sync", "和 iPad 同一個筆記庫", "登入 Google，透過你自己的 Google 雲端硬碟同步筆記庫。"),
                ("pdf", "PDF 與電子書", "用和 iPad、Mac 相同的工具標註 PDF、閱讀 EPUB。"),
                ("offline", "離線也能用", "第一次開啟後，沒有網路也能開啟 InkLayer。"),
                ("export", "匯出到任何地方", "匯出 PDF、PowerPoint (.pptx)、圖片或 Markdown 到任何資料夾。"),
            ],
            "why_h2": "為什麼不是另一個 Windows App？",
            "why": [
                "網頁版就是 iPad 與 Mac 上的同一個 InkLayer。新功能一推出，Windows 上同一天就能用。",
                "不用手動安裝或更新，也不用註冊帳號。",
            ],
            "faq": [
                ("Microsoft Store 有 Windows App 嗎？", "目前還沒有。在 Windows 上，請用 Edge 或 Chrome 安裝網頁版，之後可從開始功能表開啟。"),
                ("可以和 iPad 上的 InkLayer 同步嗎？", "可以。兩台裝置都登入 Google，並在「設定 › 同步」選擇同一個筆記庫。"),
                ("要付費嗎？", "不用。打字、閱讀、PDF、畫布、匯出與同步都免費。手寫可以在 3 份文件中免費使用，InkLayer 終身版可解除限制。"),
                ("瀏覽器裡可以用 WebDAV 同步嗎？", "只限允許瀏覽器存取（CORS）的伺服器。Google 雲端硬碟同步在所有支援的瀏覽器都能用。"),
            ],
        },
    },
]

# Labels shared by every task page.
TASK_UI = {
    "en": {
        "faq_h2": "Questions",
        "related_h2": "More ways to use InkLayer",
        "closing_h2": "Start writing now.",
        "closing_p": "Open the Web App, or get InkLayer for iPhone, iPad and Mac. No account needed.",
        "home": "Home",
        "sources": "Sources",
    },
    "zh": {
        "faq_h2": "常見問題",
        "related_h2": "InkLayer 的其他用法",
        "closing_h2": "現在就開始寫。",
        "closing_p": "開啟網頁版，或下載 iPhone、iPad 與 Mac 版。不需要帳號。",
        "home": "首頁",
        "sources": "資料來源",
    },
}

# --- Comparison pages ----------------------------------------------------------
# Facts about other apps come from their own pricing and help pages, checked on
# the date in "checked". Recheck them before each site release; prices change.

GOODNOTES_SOURCES = [
    ("goodnotes.com/pricing", "https://goodnotes.com/pricing"),
    ("goodnotes.com/for-ai-assistants", "https://www.goodnotes.com/for-ai-assistants"),
]
NOTABILITY_SOURCES = [
    ("Notability Subscription FAQ", "https://support.gingerlabs.com/hc/en-us/articles/4409501940122-Notability-Subscription-FAQ"),
    ("9to5Google, 3 Aug 2026", "https://9to5google.com/2026/08/03/notability-app-android-release/"),
]

COMPARE_PAGES = [
    {
        "slug": "goodnotes-alternative",
        "img": "ipad-pdf", "device": "tablet",
        "checked": "2026-12-20",
        "sources": GOODNOTES_SOURCES,
        "en": {
            "title": "Goodnotes Alternative: Your Own Files, Pay Once | InkLayer",
            "description": "Comparing InkLayer and Goodnotes: free plans, pricing, platforms, sync and file formats. InkLayer keeps notes as ordinary files and offers a one-time Lifetime purchase.",
            "kicker": "Goodnotes alternative",
            "h1": "Looking for a Goodnotes alternative?",
            "lede": "Goodnotes is a great app. InkLayer is for people who want their notes as ordinary files, sync through their own storage, and a one-time price.",
            "alt": "InkLayer on iPad: a PDF with handwriting, highlights and drawings",
            "compare_h2": "InkLayer and Goodnotes at a glance",
            "cols": ["InkLayer", "Goodnotes"],
            "rows": [
                ("Free plan", "Typing, reading, sync and export are unlimited. Handwriting in up to 3 documents.", "Up to 3 files in total. Exports carry a watermark."),
                ("Paid plans", "Lifetime: pay once (NT$590 in Taiwan). InkLayer Plus is optional (NT$90 / month).", "Essential $11.99 / year. Pro $35.99 / year. A one-time Special Edition on Apple in some regions."),
                ("Platforms", "iPhone, iPad, Mac and any modern browser.", "iPhone, iPad, Mac, Android, Windows and the web."),
                ("Where notes live", "A normal folder of Markdown, PDFs and small sidecar files.", "Goodnotes notebooks, with PDF export."),
                ("Sync", "iCloud Drive, your own Google Drive or your own WebDAV server.", "iCloud and Goodnotes Cloud."),
            ],
            "points_h2": "What InkLayer does differently",
            "points": [
                ("folder", "Files you own", "A library is a folder. Other apps can open it, and it stays readable without InkLayer."),
                ("account", "No account", "Start writing without signing up. Sign in only if you want Google Drive sync."),
                ("layers", "Layers", "PDF, text, handwriting and images stay on separate layers you can hide, fade or lock."),
                ("book", "EPUB books", "Read EPUBs across or down the page, and write beside text that reflows."),
                ("vertical", "Vertical Chinese", "Write notes, cards and PDF text boxes down the page."),
                ("present", "Canvas to slides", "Turn a canvas into a slide deck, with .pptx import and export."),
            ],
            "fair_h2": "When Goodnotes may suit you better",
            "fair": [
                "You need a native app on Android or Windows. InkLayer runs there only in the browser today.",
                "You collaborate on the same notebook in real time, or rely on built-in AI study tools.",
            ],
            "faq": [
                ("Can I move my Goodnotes notebooks to InkLayer?", "Yes, as PDFs. Export each notebook from Goodnotes as a PDF, then import it into InkLayer. Your existing ink comes along in the PDF, and new ink goes on its own layer."),
                ("Is InkLayer free?", "Yes. Everything except unlimited handwriting is free. Handwriting is free in up to 3 documents, and InkLayer Lifetime removes the limit with one payment."),
                ("Does InkLayer work with Apple Pencil?", "Yes, with pressure, palm rejection and a precision eraser."),
                ("Can I try it without installing anything?", "Yes. Open inklayer.app/app in a browser. There is no account to create."),
            ],
            "disclaimer": "Goodnotes is a trademark of its owner. InkLayer is not affiliated with Goodnotes. Details about Goodnotes come from its own pages, checked on {checked}, and may have changed since.",
        },
        "zh": {
            "title": "GoodNotes 替代方案：不用帳號、檔案自己保管、一次買斷 | InkLayer",
            "description": "比較 InkLayer 與 Goodnotes 的免費方案、價格、平台、同步與檔案格式。InkLayer 把筆記存成一般檔案，並提供一次買斷的終身版。",
            "kicker": "Goodnotes 替代方案",
            "h1": "在找 Goodnotes 的替代方案嗎？",
            "lede": "Goodnotes 是很好的 App。InkLayer 適合想把筆記存成一般檔案、用自己的雲端同步、而且只想付一次錢的人。",
            "alt": "iPad 上的 InkLayer：有手寫、螢光筆與圖畫的 PDF",
            "compare_h2": "InkLayer 與 Goodnotes 一覽",
            "cols": ["InkLayer", "Goodnotes"],
            "rows": [
                ("免費方案", "打字、閱讀、同步與匯出都不限。手寫可用於 3 份文件。", "總共最多 3 個檔案。匯出會有浮水印。"),
                ("付費方案", "終身版：一次買斷（台灣 NT$590）。InkLayer Plus 可選購（每月 NT$90）。", "Essential 每年 US$11.99，Pro 每年 US$35.99。部分地區的 Apple 平台有一次買斷的 Special Edition。"),
                ("平台", "iPhone、iPad、Mac 與任何新版瀏覽器。", "iPhone、iPad、Mac、Android、Windows 與網頁版。"),
                ("筆記存在哪裡", "一般資料夾，裡面是 Markdown、PDF 與小型附屬檔。", "Goodnotes 筆記本，可匯出成 PDF。"),
                ("同步", "iCloud 雲碟、你自己的 Google 雲端硬碟或 WebDAV 伺服器。", "iCloud 與 Goodnotes Cloud。"),
            ],
            "points_h2": "InkLayer 有什麼不一樣",
            "points": [
                ("folder", "檔案屬於你", "筆記庫就是一個資料夾。其他 App 打得開，不開 InkLayer 也讀得到。"),
                ("account", "不需要帳號", "不用註冊就能寫。只有想同步 Google 雲端硬碟時才需要登入。"),
                ("layers", "圖層", "PDF、文字、手寫與圖片分在不同圖層，可以隱藏、調透明度或鎖定。"),
                ("book", "EPUB 電子書", "直排或橫排閱讀 EPUB，在會重排的文字旁手寫。"),
                ("vertical", "中文直排", "筆記、卡片與 PDF 文字框都能直著寫。"),
                ("present", "畫布變簡報", "把畫布直接變成投影片，支援匯入與匯出 .pptx。"),
            ],
            "fair_h2": "什麼情況下 Goodnotes 可能更適合你",
            "fair": [
                "你需要 Android 或 Windows 的原生 App。InkLayer 目前在這些平台只有網頁版。",
                "你需要多人即時共編同一本筆記，或常用內建的 AI 讀書工具。",
            ],
            "faq": [
                ("Goodnotes 的筆記可以搬到 InkLayer 嗎？", "可以，透過 PDF。先在 Goodnotes 把每本筆記匯出成 PDF，再匯入 InkLayer。原有筆跡會保留在 PDF 裡，新的筆跡會在獨立圖層上。"),
                ("InkLayer 免費嗎？", "免費。除了無限手寫以外都免費。手寫可以在 3 份文件中免費使用，購買一次終身版即可解除限制。"),
                ("InkLayer 支援 Apple Pencil 嗎？", "支援，包含感壓、防誤觸與精準橡皮擦。"),
                ("可以不安裝就試用嗎？", "可以。用瀏覽器開啟 inklayer.app/app，不需要註冊帳號。"),
            ],
            "disclaimer": "Goodnotes 是其所有者的商標。InkLayer 與 Goodnotes 沒有關聯。關於 Goodnotes 的資訊來自其官方頁面，查證日期為 {checked}，之後可能已有變動。",
        },
    },
    {
        "slug": "notability-alternative",
        "img": "mac-note", "device": "window",
        "checked": "2026-12-20",
        "sources": NOTABILITY_SOURCES,
        "en": {
            "title": "Notability Alternative: Free Typing, Pay Once for Ink | InkLayer",
            "description": "Comparing InkLayer and Notability: free plans, pricing, platforms, sync and file formats. InkLayer keeps notes as ordinary files and works in any browser.",
            "kicker": "Notability alternative",
            "h1": "Looking for a Notability alternative?",
            "lede": "Notability is known for audio notes. InkLayer records too, and adds layers, Markdown, EPUB books and files you keep in your own folder.",
            "alt": "InkLayer on a Mac: a Markdown note with handwriting",
            "compare_h2": "InkLayer and Notability at a glance",
            "cols": ["InkLayer", "Notability"],
            "rows": [
                ("Free plan", "Typing, reading, sync and export are unlimited. Handwriting in up to 3 documents.", "5 starter notes and a monthly editing allowance."),
                ("Paid plans", "Lifetime: pay once (NT$590 in Taiwan). InkLayer Plus is optional (NT$90 / month).", "Subscriptions: Lite, Plus and Pro."),
                ("Platforms", "iPhone, iPad, Mac and any modern browser.", "iPhone, iPad, Mac, Android and the web."),
                ("Where notes live", "A normal folder of Markdown, PDFs and small sidecar files.", "Notability notes, with PDF export."),
                ("Sync", "iCloud Drive, your own Google Drive or your own WebDAV server.", "Notability Cloud, with third-party backup on paid plans."),
            ],
            "points_h2": "What InkLayer does differently",
            "points": [
                ("mic", "Recordings with ink", "Record while you write and replay ink stroke by stroke. Transcripts are made on your device."),
                ("folder", "Files you own", "A library is a folder. Other apps can open it, and it stays readable without InkLayer."),
                ("layers", "Layers", "PDF, text, handwriting and images stay on separate layers you can hide, fade or lock."),
                ("note", "Markdown and links", "Write Markdown with [[links]], backlinks, tags and math."),
                ("book", "EPUB books", "Read EPUBs across or down the page, and write beside text that reflows."),
                ("web", "Any browser", "Open inklayer.app/app on any computer, with no account."),
            ],
            "fair_h2": "When Notability may suit you better",
            "fair": [
                "You want a native Android app. InkLayer runs on Android only in the browser today.",
                "You rely on AI summaries, flashcards or chatting with your notes.",
            ],
            "faq": [
                ("Can I move my Notability notes to InkLayer?", "Yes, as PDFs. Export each note from Notability as a PDF, then import it into InkLayer. Your existing ink comes along in the PDF, and new ink goes on its own layer."),
                ("Does InkLayer record audio?", "Yes. It records while you write, even with the screen locked on iPhone and iPad, and replays your ink with the audio."),
                ("Is InkLayer free?", "Yes. Everything except unlimited handwriting is free. Handwriting is free in up to 3 documents, and InkLayer Lifetime removes the limit with one payment."),
                ("Can I try it without installing anything?", "Yes. Open inklayer.app/app in a browser. There is no account to create."),
            ],
            "disclaimer": "Notability is a trademark of its owner. InkLayer is not affiliated with Notability. Details about Notability come from its own pages and news coverage, checked on {checked}, and may have changed since.",
        },
        "zh": {
            "title": "Notability 替代方案：打字免費不限、手寫一次買斷 | InkLayer",
            "description": "比較 InkLayer 與 Notability 的免費方案、價格、平台、同步與檔案格式。InkLayer 把筆記存成一般檔案，任何瀏覽器都能用。",
            "kicker": "Notability 替代方案",
            "h1": "在找 Notability 的替代方案嗎？",
            "lede": "Notability 以錄音筆記聞名。InkLayer 也能錄音，還多了圖層、Markdown、EPUB 電子書，以及存在你自己資料夾裡的檔案。",
            "alt": "Mac 上的 InkLayer：有手寫的 Markdown 筆記",
            "compare_h2": "InkLayer 與 Notability 一覽",
            "cols": ["InkLayer", "Notability"],
            "rows": [
                ("免費方案", "打字、閱讀、同步與匯出都不限。手寫可用於 3 份文件。", "5 份入門筆記，加上每月的編輯額度。"),
                ("付費方案", "終身版：一次買斷（台灣 NT$590）。InkLayer Plus 可選購（每月 NT$90）。", "訂閱制：Lite、Plus 與 Pro。"),
                ("平台", "iPhone、iPad、Mac 與任何新版瀏覽器。", "iPhone、iPad、Mac、Android 與網頁版。"),
                ("筆記存在哪裡", "一般資料夾，裡面是 Markdown、PDF 與小型附屬檔。", "Notability 筆記，可匯出成 PDF。"),
                ("同步", "iCloud 雲碟、你自己的 Google 雲端硬碟或 WebDAV 伺服器。", "Notability Cloud，付費方案可備份到第三方服務。"),
            ],
            "points_h2": "InkLayer 有什麼不一樣",
            "points": [
                ("mic", "錄音與筆跡同步", "邊寫邊錄，播放時筆跡一筆一筆重現。逐字稿在裝置上產生。"),
                ("folder", "檔案屬於你", "筆記庫就是一個資料夾。其他 App 打得開，不開 InkLayer 也讀得到。"),
                ("layers", "圖層", "PDF、文字、手寫與圖片分在不同圖層，可以隱藏、調透明度或鎖定。"),
                ("note", "Markdown 與連結", "用 Markdown 寫筆記，支援 [[連結]]、反向連結、標籤與數學公式。"),
                ("book", "EPUB 電子書", "直排或橫排閱讀 EPUB，在會重排的文字旁手寫。"),
                ("web", "任何瀏覽器", "在任何電腦開啟 inklayer.app/app，不需要帳號。"),
            ],
            "fair_h2": "什麼情況下 Notability 可能更適合你",
            "fair": [
                "你需要 Android 原生 App。InkLayer 目前在 Android 上只有網頁版。",
                "你常用 AI 摘要、單字卡，或和筆記對話的功能。",
            ],
            "faq": [
                ("Notability 的筆記可以搬到 InkLayer 嗎？", "可以，透過 PDF。先在 Notability 把每份筆記匯出成 PDF，再匯入 InkLayer。原有筆跡會保留在 PDF 裡，新的筆跡會在獨立圖層上。"),
                ("InkLayer 可以錄音嗎？", "可以。邊寫邊錄，在 iPhone 與 iPad 上鎖定螢幕也不中斷，播放時筆跡會跟著聲音重現。"),
                ("InkLayer 免費嗎？", "免費。除了無限手寫以外都免費。手寫可以在 3 份文件中免費使用，購買一次終身版即可解除限制。"),
                ("可以不安裝就試用嗎？", "可以。用瀏覽器開啟 inklayer.app/app，不需要註冊帳號。"),
            ],
            "disclaimer": "Notability 是其所有者的商標。InkLayer 與 Notability 沒有關聯。關於 Notability 的資訊來自其官方頁面與新聞報導，查證日期為 {checked}，之後可能已有變動。",
        },
    },
]

TASK_PAGES += COMPARE_PAGES
