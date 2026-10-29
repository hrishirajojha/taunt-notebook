# Rabe Gaiter v2 API tests: /api/generate, /api/regenerate (likes, most_savage, validation, no-dash)
import os
import re
import pytest
import requests
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
DASHES = ("\u2014", "\u2013")
OUT = {}


def likes(s):
    m = re.match(r"^\s*([\d.]+)\s*([kKmM]?)", s)
    assert m, f"bad likes {s}"
    return float(m.group(1)) * {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1)


def payload(**kw):
    p = {"dream": "shayar", "characters": ["Papa", "Mummy", "Dost", "Chacha"], "savage_level": 3,
         "language": "hinglish", "vibe": "desi drama"}
    p.update(kw)
    return p


def post(path, body):
    return requests.post(f"{BASE_URL}/api/{path}", json=body, timeout=150)


def test_root():
    r = requests.get(f"{BASE_URL}/api/", timeout=20)
    assert r.status_code == 200 and r.json()["message"] == "rabe gaiter"


# Validation
@pytest.mark.parametrize("body", [
    payload(dream=""), payload(dream="   "), payload(dream="x" * 41),
    payload(characters=["Papa", "Mummy", "Dost", "Chacha", "Ex", "Boss", "Dadi"]),
    payload(characters=["Alien"]), payload(characters=[]), payload(characters=["Papa", "Papa"]),
    payload(savage_level=0), payload(savage_level=6), payload(language="tamil"), payload(vibe="filmy"),
])
def test_generate_validation(body):
    assert post("generate", body).status_code == 422


@pytest.mark.parametrize("body", [
    {"dream": "shayar", "character": "Alien", "savage_level": 3, "language": "hinglish", "vibe": "meme"},
    {"dream": "shayar", "character": "Papa", "savage_level": 3, "language": "hinglish", "vibe": "filmy"},
    {"dream": "", "character": "Papa", "savage_level": 3, "language": "hinglish", "vibe": "meme"},
])
def test_regenerate_validation(body):
    assert post("regenerate", body).status_code == 422


def check_reaction(x):
    assert x["line"].strip() and x["comeback"].strip()
    for k in ("line", "comeback", "taunt_likes", "comeback_likes"):
        assert not any(d in x[k] for d in DASHES), f"dash in {k}: {x[k]}"
    assert likes(x["comeback_likes"]) >= likes(x["taunt_likes"]) * 5, (x["taunt_likes"], x["comeback_likes"])


@pytest.mark.parametrize("dream,chars,vibe,lang", [
    ("shayar", ["Papa", "Mummy", "Dost", "Chacha"], "desi drama", "hinglish"),
    ("youtuber", ["Sharma Ji", "Insta Commenter", "Dadi", "Kaam Waali Didi"], "sarcasm", "zyada english"),
    ("startup founder", ["Rishtedaar", "Teacher", "Papa", "Boss", "Ex", "Chacha"], "trash talk", "zyada hindi"),
])
def test_generate(dream, chars, vibe, lang):
    r = post("generate", payload(dream=dream, characters=chars, vibe=vibe, language=lang, savage_level=4))
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["most_savage"] in chars
    assert [x["character"] for x in d["reactions"]] == chars
    for x in d["reactions"]:
        check_reaction(x)
    OUT[dream] = d
    print(f"\n== {dream} (most savage {d['most_savage']}) ==")
    for x in d["reactions"]:
        print(f"{x['character']}: {x['line']} [{x['taunt_likes']}] || {x['comeback']} [{x['comeback_likes']}]")


def test_regenerate():
    r = post("regenerate", {"dream": "gamer", "character": "Sharma Ji", "savage_level": 2,
                            "language": "zyada english", "vibe": "meme"})
    assert r.status_code == 200, r.text
    d = r.json()
    print("\nregen:", d)
    assert d["character"] == "Sharma Ji"
    check_reaction(d)
