import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- last-listened:start -->", "<!-- last-listened:end -->"
API_ROOT = "https://api.listenbrainz.org/1/user"


def md_escape(s):
    return re.sub(r"([\\`*_{}\[\]<>()#+!|~])", r"\\\1", s)


def track_url(metadata):
    info = metadata.get("additional_info") or {}
    mapping = metadata.get("mbid_mapping") or {}
    candidates = [
        info.get("origin_url"),
        info.get("spotify_id"),
        f"https://musicbrainz.org/recording/{mapping['recording_mbid']}" if mapping.get("recording_mbid") else None,
    ]
    for url in candidates:
        if isinstance(url, str) and url.startswith(("https://", "http://")):
            return url.replace(")", "%29").replace(" ", "%20")
    return ""


def parse_listen(listen, now=False):
    meta = listen.get("track_metadata") or {}
    name = meta.get("track_name")
    artist = meta.get("artist_name")
    if not name or not artist:
        return None
    return {
        "name": name,
        "artist": artist,
        "url": track_url(meta),
        "now": now,
    }


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "rohankumarrrr-profile-readme"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def latest_track(user):
    encoded = urllib.parse.quote(user, safe="")
    playing = fetch_json(f"{API_ROOT}/{encoded}/playing-now")
    now_listens = (playing.get("payload") or {}).get("listens") or []
    if now_listens:
        track = parse_listen(now_listens[0], now=True)
        if track:
            return track

    recent = fetch_json(f"{API_ROOT}/{encoded}/listens?count=1")
    listens = (recent.get("payload") or {}).get("listens") or []
    if not listens:
        return None
    return parse_listen(listens[0], now=False)


def render(track):
    lead = "currently listening to" if track["now"] else "last listened to"
    name = md_escape(track["name"].lower())
    title = f"[{name}]({track['url']})" if track["url"] else name
    return f"{lead}: {title} by {md_escape(track['artist'].lower())}"


def main():
    user = os.environ.get("LISTENBRAINZ_USER", "rohankumarrr")
    try:
        track = latest_track(user)
    except Exception as exc:
        print(f"listenbrainz request failed, README unchanged: {exc}")
        return
    if not track:
        print("no recent tracks, README unchanged")
        return

    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        sys.exit("last-listened markers not found in README.md")
    updated = pattern.sub(lambda _: f"{START}\n{render(track)}\n{END}", text, count=1)
    if updated == text:
        print("unchanged")
        return
    README.write_text(updated, encoding="utf-8")
    print(f"updated: {render(track)}")


if __name__ == "__main__":
    main()
