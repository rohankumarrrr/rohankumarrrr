import json
import os
import re
import sys
import urllib.request
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- last-listened:start -->", "<!-- last-listened:end -->"
DEFAULT_API_URL = "https://www.rohan-is.me/api/last-listened"

PROFANE_STEMS = re.compile("fuck|shit|bitch|whore|cocksuck|asshole|dickhead|faggot|jizz|twat")
PROFANE_WORDS = set(
    "ass asses dumbass jackass badass smartass kickass fatass asshat asswipe cunt cunts cunty dick dicks cock cocks nigger niggers nigga niggas niggaz fag fags slut sluts slutty wank wanks wanker wankers wanking pussy pussies piss pissed pissing tits titty titties cum bastard bastards bollocks retard retards retarded spic spics kike kikes chink chinks coon coons gook gooks tranny trannies".split(" ")
)
LATIN_WORD = re.compile("[a-zÀ-ɏ]+", re.I)


def is_profane(word):
    lower = word.lower()
    return bool(PROFANE_STEMS.search(lower)) or lower in PROFANE_WORDS


def censor(text):
    return LATIN_WORD.sub(lambda m: m[0][0] + "*" * (len(m[0]) - 1) if is_profane(m[0]) else m[0], text)


def md_escape(s):
    return re.sub(r"([\\`*_{}\[\]<>()#+!|~])", r"\\\1", s)


def safe_url(value):
    if isinstance(value, str) and value.startswith(("https://", "http://")):
        return value.replace(")", "%29").replace(" ", "%20")
    return ""


def parse_track(payload):
    if not isinstance(payload, dict):
        return None
    name = payload.get("name")
    artist = payload.get("artist")
    if not isinstance(name, str) or not name.strip():
        return None
    if not isinstance(artist, str) or not artist.strip():
        return None
    return {
        "name": name.strip(),
        "artist": artist.strip(),
        "url": safe_url(payload.get("url")),
        "now": bool(payload.get("nowPlaying")),
    }


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "rohankumarrrr-profile-readme"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def latest_track(api_url):
    return parse_track(fetch_json(api_url))


def render(track):
    lead = "currently listening to" if track["now"] else "last listened to"
    name = md_escape(censor(track["name"]).lower())
    title = f"[{name}]({track['url']})" if track["url"] else name
    return f"{lead}: {title} by {md_escape(censor(track['artist']).lower())}"


def main():
    api_url = os.environ.get("LAST_LISTENED_URL", DEFAULT_API_URL)
    try:
        track = latest_track(api_url)
    except Exception as exc:
        sys.exit(f"last-listened request failed, README unchanged: {exc}")
    if not track:
        sys.exit("last-listened returned no track, README unchanged")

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
