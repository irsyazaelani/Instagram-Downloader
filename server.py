#!/usr/bin/env python3
"""
ZaeLabs Instagram Downloader Engine (Python / Flask) — Vercel & Local Ready
Multi-strategy resolver:
  1. Instagram Embed Captioned endpoint (fast, supports Reels, Photos, Carousels)
  2. yt-dlp fallback (reliable for Reels & video posts)
"""

import html as html_lib
import json
import re
import uuid
from pathlib import Path
from urllib.parse import urlparse

import requests
from flask import Flask, jsonify, request, send_from_directory, Response, abort

try:
    import yt_dlp
    HAS_YTDLP = True
except ImportError:
    HAS_YTDLP = False

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/129.0.0.0 Safari/537.36"
)


def extract_shortcode(url: str):
    """Extract Instagram shortcode and type from /p/, /reel/, /reels/, or /tv/ URLs."""
    m = re.search(r"instagram\.com/(?:[^/]+/)?(p|reel|reels|tv)/([A-Za-z0-9_-]+)", url)
    if not m:
        return None, None
    kind = "reel" if m.group(1) in ("reel", "reels") else m.group(1)
    return kind, m.group(2)


def is_valid_instagram_url(url: str) -> bool:
    if not url:
        return False
    try:
        parsed = urlparse(url.strip())
        if parsed.scheme not in ("http", "https"):
            return False
        host = (parsed.netloc or "").lower()
        return "instagram.com" in host or "instagr.am" in host
    except Exception:
        return False


def parse_gql_media(media: dict, original_url: str, shortcode: str) -> dict:
    """Normalize Instagram GraphQL shortcode_media object."""
    owner = media.get("owner") or {}
    caption_edges = (media.get("edge_media_to_caption") or {}).get("edges") or []
    caption = caption_edges[0]["node"]["text"] if caption_edges else ""
    likes = (media.get("edge_media_preview_like") or {}).get("count") or 0

    slides = []
    qualities = []

    sidecar = (media.get("edge_sidecar_to_children") or {}).get("edges") or []
    if sidecar:
        for idx, edge in enumerate(sidecar, start=1):
            node = edge.get("node") or {}
            is_vid = bool(node.get("is_video") and node.get("video_url"))
            media_url = node.get("video_url") if is_vid else (node.get("display_url") or "")
            thumb = node.get("display_url") or media_url
            if media_url:
                slides.append({
                    "index": idx,
                    "type": "video" if is_vid else "photo",
                    "url": media_url,
                    "thumb": thumb,
                    "ext": "mp4" if is_vid else "jpg",
                })
                qualities.append({
                    "id": f"slide_{idx}",
                    "label": f"Slide {idx} ({'MP4' if is_vid else 'JPG'})",
                    "type": "video" if is_vid else "photo",
                    "ext": "mp4" if is_vid else "jpg",
                    "url": media_url,
                })
    else:
        is_vid = bool(media.get("is_video") and media.get("video_url"))
        if is_vid:
            qualities.append({
                "id": "hd_video",
                "label": "HD Video (MP4)",
                "type": "video",
                "ext": "mp4",
                "url": media["video_url"],
            })
        if media.get("display_url"):
            qualities.append({
                "id": "hd_photo",
                "label": "Cover / Photo (JPG)" if is_vid else "Original Photo (JPG)",
                "type": "photo",
                "ext": "jpg",
                "url": media["display_url"],
            })

    preview_video = media.get("video_url") or ""
    if not preview_video and slides:
        first_vid = next((s["url"] for s in slides if s["type"] == "video"), "")
        preview_video = first_vid

    media_type = "Carousel" if len(slides) > 1 else ("Reel / Video" if preview_video else "Photo")

    return {
        "engine": "zaecore",
        "id": shortcode or str(media.get("id") or uuid.uuid4().hex[:10]),
        "url": original_url,
        "media_type": media_type,
        "caption": caption or "Instagram Post",
        "cover": media.get("display_url") or (slides[0]["thumb"] if slides else ""),
        "preview_video": preview_video,
        "slides": slides,
        "creator": {
            "name": owner.get("full_name") or owner.get("username") or "Instagram Creator",
            "handle": f"@{owner.get('username', 'instagram')}",
            "avatar": owner.get("profile_pic_url") or "",
        },
        "stats": {
            "type": media_type,
            "likes": likes,
            "items": len(slides) if slides else 1,
        },
        "qualities": qualities,
    }


def fetch_via_embed(url: str) -> dict:
    """Strategy 1: Fetch Instagram public embed/captioned page."""
    kind, shortcode = extract_shortcode(url)
    if not shortcode:
        raise RuntimeError("Format link Instagram tidak dikenali. Gunakan link /p/ atau /reel/.")

    embed_url = f"https://www.instagram.com/{kind}/{shortcode}/embed/captioned/"
    resp = requests.get(
        embed_url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        },
        timeout=15,
    )
    resp.raise_for_status()
    text = resp.text

    # Try extracting embedded JSON payload (gql_data / shortcode_media)
    gql_match = re.search(r'"gql_data"\s*:\s*(\{.*?\})\s*,\s*"has_public_story"', text, re.S)
    if gql_match:
        try:
            gql = json.loads(gql_match.group(1))
            media = gql.get("shortcode_media") or {}
            if media:
                res = parse_gql_media(media, url, shortcode)
                if res["qualities"]:
                    return res
        except Exception:
            pass

    # Fallback regex extraction from embed HTML
    video_m = re.search(r'"video_url"\s*:\s*"([^"]+)"', text)
    img_m = re.search(r'class="EmbeddedMediaImage"[^>]+src="([^"]+)"', text)
    if not img_m:
        img_m = re.search(r'"display_url"\s*:\s*"([^"]+)"', text)

    video_url = video_m.group(1).encode("utf-8").decode("unicode_escape") if video_m else ""
    img_url = html_lib.unescape(img_m.group(1)) if img_m else ""
    if "\\u" in img_url:
        img_url = img_url.encode("utf-8").decode("unicode_escape")

    user_m = re.search(r'class="UsernameText"[^>]*>([^<]+)<', text)
    username = html_lib.unescape(user_m.group(1).strip()) if user_m else "instagram"

    cap_m = re.search(r'class="Caption"[^>]*>(.*?)</div>', text, re.S)
    caption = ""
    if cap_m:
        caption = re.sub(r"<[^>]+>", " ", cap_m.group(1))
        caption = re.sub(r"\s+", " ", html_lib.unescape(caption)).strip()

    qualities = []
    if video_url:
        qualities.append({"id": "hd_video", "label": "HD Video (MP4)", "type": "video", "ext": "mp4", "url": video_url})
    if img_url:
        qualities.append({"id": "hd_photo", "label": "Cover / Photo (JPG)" if video_url else "Original Photo (JPG)", "type": "photo", "ext": "jpg", "url": img_url})

    if not qualities:
        raise RuntimeError("Postingan ini mungkin private atau dibatasi oleh Instagram.")

    media_type = "Reel / Video" if video_url else "Photo"
    return {
        "engine": "zaecore",
        "id": shortcode,
        "url": url,
        "media_type": media_type,
        "caption": caption or "Instagram Post",
        "cover": img_url,
        "preview_video": video_url,
        "slides": [],
        "creator": {
            "name": username,
            "handle": f"@{username}",
            "avatar": "",
        },
        "stats": {
            "type": media_type,
            "likes": 0,
            "items": 1,
        },
        "qualities": qualities,
    }


def fetch_via_ytdlp(url: str) -> dict:
    """Strategy 2: Fallback via yt-dlp for Reels & video posts."""
    if not HAS_YTDLP:
        raise RuntimeError("yt-dlp tidak tersedia.")

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
        "http_headers": {"User-Agent": USER_AGENT},
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    video_url = info.get("url") or ""
    if not video_url and info.get("formats"):
        mp4s = [f for f in info["formats"] if f.get("ext") == "mp4" and f.get("url")]
        if mp4s:
            video_url = mp4s[-1]["url"]

    thumb = info.get("thumbnail") or ""
    qualities = []
    if video_url:
        qualities.append({"id": "hd_video", "label": "HD Video (MP4)", "type": "video", "ext": "mp4", "url": video_url})
    if thumb:
        qualities.append({"id": "hd_photo", "label": "Cover Image (JPG)", "type": "photo", "ext": "jpg", "url": thumb})

    if not qualities:
        raise RuntimeError("Tidak ditemukan media yang bisa diunduh.")

    return {
        "engine": "zaecore-dlp",
        "id": str(info.get("id") or uuid.uuid4().hex[:10]),
        "url": url,
        "media_type": "Reel / Video" if video_url else "Photo",
        "caption": info.get("description") or info.get("title") or "Instagram Post",
        "cover": thumb,
        "preview_video": video_url,
        "slides": [],
        "creator": {
            "name": info.get("uploader") or info.get("channel") or "Instagram Creator",
            "handle": f"@{info.get('uploader_id') or info.get('uploader') or 'instagram'}",
            "avatar": "",
        },
        "stats": {
            "type": "Reel / Video" if video_url else "Photo",
            "likes": info.get("like_count") or 0,
            "items": 1,
        },
        "qualities": qualities,
    }


@app.route("/")
def serve_index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify({
        "ok": True,
        "engine": "ZaeCore Engine v2.4",
        "ytdlp": HAS_YTDLP,
    })


@app.route("/api/inspect", methods=["POST"])
def api_inspect():
    body = request.get_json(silent=True) or {}
    url = (body.get("url") or "").strip()
    if not is_valid_instagram_url(url):
        return jsonify({"ok": False, "error": "Paste link Instagram yang valid (instagram.com/reel/... atau /p/...)."}), 400

    embed_err = None
    try:
        return jsonify({"ok": True, "data": fetch_via_embed(url)})
    except Exception as e:
        embed_err = str(e)

    if HAS_YTDLP:
        try:
            return jsonify({"ok": True, "data": fetch_via_ytdlp(url)})
        except Exception as e2:
            return jsonify({"ok": False, "error": f"{embed_err} ({e2})"}), 502

    return jsonify({"ok": False, "error": embed_err or "Gagal mengambil media Instagram. Pastikan akun tidak private."}), 502


@app.route("/api/proxy", methods=["GET"])
def api_proxy():
    """Proxy ringan untuk thumbnail/foto agar tidak kena blokir CORS."""
    target = (request.args.get("url") or "").strip()
    if not target or not target.startswith(("http://", "https://")):
        abort(400)
    try:
        upstream = requests.get(
            target,
            headers={"User-Agent": USER_AGENT, "Referer": "https://www.instagram.com/"},
            timeout=15,
        )
        return Response(
            upstream.content,
            status=upstream.status_code,
            content_type=upstream.headers.get("Content-Type", "image/jpeg"),
        )
    except Exception:
        abort(502)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
