"""Lấy tin từ RSS và tạo trang web tĩnh trong thư mục docs/.
Chỉ dùng thư viện có sẵn của Python, không cần cài thêm gì."""
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).parent
DOCS = ROOT / "docs"
VN_TZ = timezone(timedelta(hours=7))
WEEKDAYS = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]
SUMMARY_MAX = 220


def clean_text(raw):
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def shorten(text, limit=SUMMARY_MAX):
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(",.;:") + "…"


def fetch_feed(source, url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (tin-hang-ngay)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            root = ET.fromstring(resp.read())
    except Exception as err:  # một nguồn lỗi thì bỏ qua, các nguồn khác vẫn chạy
        print(f"[bỏ qua] {source} ({url}): {err}")
        return []
    items = []
    for node in root.iter("item"):
        link = (node.findtext("link") or "").strip()
        title = clean_text(node.findtext("title"))
        if not link.startswith(("http://", "https://")) or not title:
            continue
        try:
            published = parsedate_to_datetime(node.findtext("pubDate"))
        except Exception:
            published = datetime.min.replace(tzinfo=timezone.utc)
        items.append({
            "title": title,
            "link": link,
            "summary": shorten(clean_text(node.findtext("description"))),
            "source": source,
            "published": published,
        })
    items.sort(key=lambda x: x["published"], reverse=True)
    return items


def pick(feeds_items, count):
    """Lấy xen kẽ giữa các nguồn để không bị một báo chiếm hết."""
    chosen, seen = [], set()
    index = 0
    while len(chosen) < count and any(index < len(f) for f in feeds_items):
        for feed in feeds_items:
            if index < len(feed) and len(chosen) < count:
                item = feed[index]
                if item["link"] not in seen:
                    seen.add(item["link"])
                    chosen.append(item)
        index += 1
    return chosen


def esc(text):
    return html.escape(text, quote=True)


def render_topics(topics):
    parts = []
    for topic in topics:
        if not topic["items"]:
            continue
        parts.append(f'<section><h2>{esc(topic["name"])}</h2>')
        for it in topic["items"]:
            summary = f'<p class="sum">{esc(it["summary"])}</p>' if it["summary"] else ""
            parts.append(
                f'<article data-link="{esc(it["link"])}">'
                f'<h3>{esc(it["title"])}</h3>{summary}'
                f'<div class="meta"><span>{esc(it["source"])}</span>'
                f'<a href="{esc(it["link"])}" target="_blank" rel="noopener">Đọc bài gốc</a>'
                f'<label><input type="checkbox" class="read"> Đã đọc</label></div>'
                f'</article>'
            )
        parts.append("</section>")
    return "\n".join(parts) or "<p>Hôm nay chưa lấy được tin. Thử chạy lại sau.</p>"


def render_archive(current_name):
    days = sorted(
        (p.stem for p in DOCS.glob("????-??-??.html")), reverse=True
    )[:14]
    links = []
    for d in days:
        label = datetime.strptime(d, "%Y-%m-%d").strftime("%d/%m")
        cls = ' class="now"' if f"{d}.html" == current_name else ""
        links.append(f'<a{cls} href="{d}.html">{label}</a>')
    return " ".join(links)


def main():
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    count = config.get("items_per_topic", 2)
    topics = []
    for topic in config["topics"]:
        feeds = [fetch_feed(f["source"], f["url"]) for f in topic["feeds"]]
        topics.append({"name": topic["name"], "items": pick(feeds, count)})

    now = datetime.now(VN_TZ)
    date_key = now.strftime("%Y-%m-%d")
    date_label = f'{WEEKDAYS[now.weekday()]}, {now.strftime("%d/%m/%Y")}'
    DOCS.mkdir(exist_ok=True)

    template = (ROOT / "template.html").read_text(encoding="utf-8")
    page_name = f"{date_key}.html"
    # Ghi bài hôm nay trước để mục "ngày trước" có cả hôm nay
    def build(name):
        return (template
                .replace("{{DATE_LABEL}}", esc(date_label))
                .replace("{{DATE_KEY}}", date_key)
                .replace("{{CONTENT}}", render_topics(topics))
                .replace("{{ARCHIVE}}", render_archive(name)))

    (DOCS / page_name).write_text(build(page_name), encoding="utf-8")
    (DOCS / "index.html").write_text(build(page_name), encoding="utf-8")
    total = sum(len(t["items"]) for t in topics)
    print(f"Xong: {total} bài, ngày {date_key}")


if __name__ == "__main__":
    main()
