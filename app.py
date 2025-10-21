from flask import Flask, render_template, request, redirect, url_for, flash
import os, json, re, hashlib, threading
import feedparser
import requests
from urllib.parse import urlparse
from datetime import datetime
from time import mktime

APP_TITLE = "FocusTube — Custom Paper Feed"

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "devkey-please-change")

DATA_FILE = os.path.join(os.path.dirname(__file__), "channels.json")


# ------------------ Utilities ------------------

def load_channels():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_channels(channels):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(channels, f, ensure_ascii=False, indent=2)


def make_id(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:10]


def extract_channel_id_from_html(html: str):
    """Find channelId (UC...) in YouTube page HTML."""
    m = re.search(r'"channelId"\s*:\s*"(?P<uc>UC[0-9A-Za-z_-]{20,})"', html)
    if m:
        return m.group("uc")
    m = re.search(r'"externalId"\s*:\s*"(?P<uc>UC[0-9A-Za-z_-]{20,})"', html)
    if m:
        return m.group("uc")
    return None


def normalize_to_feed(url: str):
    """Accept any YouTube channel-like URL and convert to RSS feed."""
    url = url.strip()
    parsed = urlparse(url)
    if not parsed.scheme:
        url = "https://" + url
        parsed = urlparse(url)

    # Direct /channel/UC... link
    m = re.search(r"/channel/(UC[0-9A-Za-z_-]{20,})", parsed.path)
    if m:
        uc = m.group(1)
        return f"https://www.youtube.com/feeds/videos.xml?channel_id={uc}", None

    # Legacy /user/Name link
    m = re.search(r"/user/([0-9A-Za-z_-]+)", parsed.path)
    if m:
        uname = m.group(1)
        return f"https://www.youtube.com/feeds/videos.xml?user={uname}", None

    # Handle or custom /c/... -> fetch HTML and extract channelId
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        uc = extract_channel_id_from_html(resp.text)
        if uc:
            feed_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={uc}"
            name_match = re.search(r'<meta property="og:title" content="([^"]+)"', resp.text)
            display_name = name_match.group(1).strip() if name_match else None
            return feed_url, display_name
    except Exception:
        pass

    return None, None


def fetch_feed(feed_url: str, max_items: int = 50):
    """Fetch YouTube RSS feed and return items."""
    d = feedparser.parse(feed_url)
    items = []
    channel_title = d.feed.title if hasattr(d, "feed") and hasattr(d.feed, "title") else "Unknown Channel"
    for e in d.entries[:max_items]:
        dt = datetime.fromtimestamp(mktime(e.published_parsed)) if hasattr(e, "published_parsed") and e.published_parsed else None
        thumb = None
        if hasattr(e, "media_thumbnail"):
            try:
                thumb = e.media_thumbnail[0].get("url")
            except Exception:
                pass
        if not thumb and hasattr(e, "media_content"):
            try:
                thumb = e.media_content[0].get("url")
            except Exception:
                pass
        author = getattr(e, "author", None) or getattr(e, "yt_author", None)
        items.append({
            "title": e.title,
            "link": e.link,
            "published": dt.isoformat() if dt else "",
            "published_ts": int(dt.timestamp()) if dt else 0,
            "author": author or "",
            "thumbnail": thumb or "",
            "channel_title": channel_title
        })
    return channel_title, items


# ------------------ Routes ------------------

@app.route("/")
def index():
    channels = load_channels()
    per_channel = []
    global_items = []

    for ch in channels:
        try:
            ch_title, items = fetch_feed(ch["feed_url"], max_items=20)
        except Exception:
            ch_title, items = ch.get("name", "Unknown"), []
        if not ch.get("name") and ch_title:
            ch["name"] = ch_title
            save_channels(channels)

        per_channel.append({
            "id": ch["id"],
            "name": ch.get("name") or ch_title,
            "url": ch["url"],
            "items": sorted(items, key=lambda x: x["published_ts"], reverse=True)[:10]
        })
        global_items.extend(items)

    global_items = sorted(global_items, key=lambda x: x["published_ts"], reverse=True)[:20]

    return render_template("index.html",
                           app_title=APP_TITLE,
                           channels=per_channel,
                           global_items=global_items)


@app.route("/add-channel", methods=["POST"])
def add_channel():
    url = request.form.get("url", "").strip()
    label = request.form.get("label", "").strip()

    if not url:
        flash("Please paste a YouTube channel link.", "error")
        return redirect(url_for("index"))

    feed_url, detected_name = normalize_to_feed(url)
    if not feed_url:
        flash("Could not determine RSS feed for that URL.", "error")
        return redirect(url_for("index"))

    channels = load_channels()
    if any(ch["feed_url"] == feed_url for ch in channels):
        flash("Channel is already added.", "info")
        return redirect(url_for("index"))

    name = label or detected_name or ""
    ch_id = make_id(feed_url)
    channels.append({"id": ch_id, "name": name, "url": url, "feed_url": feed_url})
    save_channels(channels)
    flash("Channel added successfully.", "success")
    return redirect(url_for("index"))


@app.route("/delete-channel", methods=["POST"])
def delete_channel():
    ch_id = request.form.get("id", "").strip()
    channels = load_channels()
    new_list = [c for c in channels if c["id"] != ch_id]
    if len(new_list) == len(channels):
        flash("Channel not found.", "error")
    else:
        save_channels(new_list)
        flash("Channel removed.", "success")
    return redirect(url_for("index"))


# ------------------ Entry Point ------------------
if __name__ == "__main__":
    import os, threading
    try:
        import webview

        # (Windows) ensure proper taskbar grouping under your app name
        if os.name == "nt":
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("com.focustube.app")
            except Exception:
                pass

        def run_flask():
            app.run(port=5000, debug=False, use_reloader=False)

        threading.Thread(target=run_flask, daemon=True).start()
        webview.create_window(
            "FocusTube",
            "http://127.0.0.1:5000",
            width=1200,
            height=800
        )
        webview.start()

    except ImportError:
        print("PyWebview not installed. Running in browser mode...")
        app.run(host="0.0.0.0", port=5000, debug=False)

