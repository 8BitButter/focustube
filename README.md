# 🪶 FocusTube
### A distraction-free YouTube feed for focused learners and creators

FocusTube is a local desktop app that lets you **follow specific YouTube channels** and view their latest videos in a clean, paper-like interface — no algorithmic noise, no endless scrolling.

Built with **Flask**, **PyWebview**, and a touch of paper-texture CSS magic.

---

## ✨ Features

- 🧩 **Custom Channel Feed** — Add any YouTube channel via link (`@handle`, `/channel/UC...`, `/user/...`, `/c/...`).
- 🗂️ **Sidebar Channel Management** — Add or remove channels easily from a collapsible sidebar.
- 📰 **Paper-like UI** — Darkened off-white background, ink-style borders, subtle texture.
- 🕮 **Tabs for Each Channel** — View 10 most recent videos per channel.
- 🌍 **Global Feed** — Aggregates the latest 20 uploads across all your channels.
- 🖥️ **Native Desktop App** — Runs locally using PyWebview — no browser, no distractions.
- 🔒 **Privacy-First** — No API keys, no Google login, no telemetry. All data stays local.
- 💾 **Persistent Channels** — Channel list saved locally (`channels.json` or AppData path).
- 🪄 **One-click EXE build** — Self-contained executable via PyInstaller.

---

## 🖼️ Screenshot

*(Add your screenshot here once the app is running — e.g., `static/screenshot.png`)*

---

## ⚙️ Installation

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/<yourusername>/focustube.git
cd focustube
```

### 2️⃣ Create a Virtual Environment
```bash
python -m venv .venv
.venv\Scripts\activate   # (Windows)
# or
source .venv/bin/activate  # (macOS/Linux)
```

### 3️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Run Locally
```bash
python app.py
```

FocusTube will open in a native window (via PyWebview).
Alternatively, open it manually in a browser at `http://127.0.0.1:5000`.

### 🧱 Build a Standalone App (Windows EXE)
```bash
pyinstaller --noconfirm --onefile --windowed ^
  --icon focustube.ico ^
  --add-data "templates;templates" ^
  --add-data "static;static" ^
  app.py
```

**Output:**
`dist/FocusTube.exe` — fully self-contained desktop app.

### 🗂️ File Structure
```
focustube/
│
├── app.py                # Main Flask + PyWebview app
├── focustube.ico         # App icon (used for .exe and window)
├── channels.json         # Saved channel data (auto-created)
├── requirements.txt      # Dependencies
│
├── templates/
│   ├── base.html         # Main layout (with sidebar + tabs)
│   └── index.html        # Feed and channel view
│
└── static/
    ├── style.css         # Paper aesthetic
    ├── favicon.ico       # Optional browser tab icon
    └── (textures, images)
```

### 📺 How to Use

1. Launch FocusTube.
2. Click **☰** (top-left) to open the sidebar.
3. Paste any YouTube channel link (e.g. `https://www.youtube.com/@veritasium`).
4. Optionally name it.
5. Click **Add Channel**.
6. Switch between your **All Videos** tab and individual channel tabs.
7. Click a video thumbnail to open it in YouTube.

### 🧩 Technology Stack

- **Flask** — backend + feed parsing
- **Feedparser** — fetches YouTube RSS feeds
- **Requests** — resolves channel URLs
- **PyWebview** — local app window wrapper
- **HTML / CSS** — “paper notebook” aesthetic
- **PyInstaller** — builds the self-contained .exe

### 🔐 Privacy

FocusTube does not use the YouTube API.
All video data comes from YouTube’s public RSS feeds and is stored only on your device.

- No telemetry
- No cookies
- No data sharing

Your `channels.json` list lives entirely on your system.

### 🧠 Inspiration

Modern YouTube UI is engineered for infinite scrolling and algorithmic hooks.
FocusTube re-imagines the experience for intentional learning and creation — you decide what to watch, nothing else.