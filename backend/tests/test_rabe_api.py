# Rabe Gaiter API tests: /api/generate, /api/regenerate, validation, no-dash, persistence
import os
import pytest
import requests
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
load_dotenv("/app/backend/.env")
BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
DASHES = ("\u2014", "\u2013")
OUTPUTS = {}


def payload(**kw):
    p = {"dream": "shayar", "characters": ["Papa", "Mummy", "Dost", "Chacha"], "savage_level": 3,
         "language": "hinglish", "vibe": "desi drama"}
    p.update(kw)
    return p


def post(path, body):
    return requests.post(f"{BASE_URL}/api/{path}", json=body, timeout=120)


def no_dash(s):
    return not any(d in s for d in DASHES)


# Health
def test_root():
    r = requests.get(f"{BASE_URL}/api/", timeout=20)
    assert r.status_code == 200 and r.json()["message"] == "rabe gaiter"


# Validation (no LLM)
@pytest.mark.parametrize("body", [
    payload(dream=""), payload(dream="   "),
    payload(characters=["Papa", "Mummy", "Dost", "Chacha", "Ex", "Boss", "Dadi"]),
    payload(characters=["Alien"]), payload(characters=[]), payload(characters=["Papa", "Papa"]),
    payload(savage_level=0), payload(savage_level=6), payload(language="tamil"), payload(vibe="happy"),
])
def test_generate_validation(body):
    assert post("generate", body).status_code == 422


@pytest.mark.parametrize("body", [
    {"dream": "shayar", "character": "Alien", "savage_level": 3, "language": "hinglish", "vibe": "filmy"},
    {"dream": "", "character": "Papa", "savage_level": 3, "language": "hinglish", "vibe": "filmy"},
    {"dream": "shayar", "character": "Papa", "savage_level": 9, "language": "hinglish", "vibe": "filmy"},
])
def test_regenerate_validation(body):
    assert post("regenerate", body).status_code == 422


# Generate (LLM) - order, shape, no dash, persistence, dream specificity
@pytest.mark.parametrize("dream,chars", [
    ("shayar", ["Papa", "Mummy", "Dost", "Chacha"]),
    ("youtuber", ["Sharma Ji", "Insta Commenter", "Dadi", "Boss", "Ex", "Kaam Waali Didi"]),
    ("startup founder", ["Rishtedaar", "Teacher", "Papa"]),
])
def test_generate(dream, chars):
    r = post("generate", payload(dream=dream, characters=chars, savage_level=5, vibe="filmy"))
    assert r.status_code == 200, r.text
    reacts = r.json()["reactions"]
    assert [x["character"] for x in reacts] == chars
    for x in reacts:
        assert x["line"].strip() and x["comeback"].strip()
        assert no_dash(x["line"]) and no_dash(x["comeback"])
    OUTPUTS[dream] = reacts
    print(f"\n== {dream} ==")
    for x in reacts:
        print(f"{x['character']}: {x['line']}  ||  {x['comeback']}")
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    doc = db.generations.find_one({"dream": dream, "type": "generate"}, sort=[("created_at", -1)])
    assert doc and [x["character"] for x in doc["reactions"]] == chars


def test_regenerate():
    r = post("regenerate", {"dream": "gamer", "character": "Sharma Ji", "savage_level": 2,
                            "language": "zyada english", "vibe": "dry sarcasm"})
    assert r.status_code == 200, r.text
    d = r.json()
    print("\nregen:", d)
    assert set(d.keys()) == {"line", "comeback"}
    assert d["line"].strip() and d["comeback"].strip()
    assert no_dash(d["line"]) and no_dash(d["comeback"])
