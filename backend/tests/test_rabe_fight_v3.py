# Rabe Gaiter v3 API tests: /api/session, /api/fight, /api/regenerate, /api/generate (3-round fights)
import os
import pytest
import requests
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
DASHES = ("\u2014", "\u2013")


def settings(**kw):
    p = {"dream": "shayar", "savage_level": 3, "language": "hinglish", "vibe": "desi drama"}
    p.update(kw)
    return p


def post(path, body, timeout=150):
    return requests.post(f"{BASE_URL}/api/{path}", json=body, timeout=timeout)


def check_fight(f, character, outcome=None):
    assert f["character"] == character
    assert len(f["rounds"]) == 3
    for r in f["rounds"]:
        assert set(r.keys()) == {"taunt", "smart", "savage"}
        for k in ("taunt", "smart", "savage"):
            assert isinstance(r[k], str) and r[k].strip()
            assert not any(d in r[k] for d in DASHES), f"dash in {k}: {r[k]}"
    assert f["outcome"] in ("win", "lose")
    if outcome:
        assert f["outcome"] == outcome
    if f["outcome"] == "lose":
        assert f["counter"] and not any(d in f["counter"] for d in DASHES)
    else:
        assert f["counter"] is None
    assert not any("like" in k for k in f.keys())


# Session
class TestSession:
    def test_session_ok(self):
        r = post("session", {**settings(), "characters": ["Papa", "Mummy", "Dost", "Chacha"]})
        assert r.status_code == 200
        d = r.json()
        assert isinstance(d["session_id"], str) and len(d["session_id"]) > 10
        assert d["characters"] == ["Papa", "Mummy", "Dost", "Chacha"]

    @pytest.mark.parametrize("chars", [["Papa", "Mummy", "Dost", "Chacha", "Ex"], [], ["Alien"], ["Papa", "Papa"]])
    def test_session_bad_chars(self, chars):
        assert post("session", {**settings(), "characters": chars}).status_code == 422

    @pytest.mark.parametrize("kw", [{"dream": ""}, {"dream": "   "}, {"dream": "x" * 41}, {"savage_level": 0},
                                    {"savage_level": 6}, {"vibe": "filmy"}, {"language": "tamil"}])
    def test_session_bad_settings(self, kw):
        assert post("session", {**settings(**kw), "characters": ["Papa"]}).status_code == 422


# Fight
class TestFight:
    def test_fight_unknown_session(self):
        r = post("fight", {"session_id": "nope-123", "character": "Papa"})
        assert r.status_code == 404

    def test_fight_char_not_in_session(self):
        sid = post("session", {**settings(), "characters": ["Papa"]}).json()["session_id"]
        assert post("fight", {"session_id": sid, "character": "Mummy"}).status_code == 404

    def test_fight_parallel(self):
        chars = ["Papa", "Mummy", "Dost"]
        sid = post("session", {**settings(dream="youtuber", vibe="sarcasm"), "characters": chars}).json()["session_id"]
        with ThreadPoolExecutor(3) as ex:
            res = list(ex.map(lambda c: post("fight", {"session_id": sid, "character": c}), chars))
        for c, r in zip(chars, res):
            assert r.status_code == 200, r.text
            check_fight(r.json(), c)
        print("\n", [(r.json()["character"], r.json()["outcome"]) for r in res])


# Regenerate
class TestRegenerate:
    def test_regen_win(self):
        r = post("regenerate", {**settings(dream="gamer", vibe="trash talk"), "character": "Dost", "outcome": "win"})
        assert r.status_code == 200, r.text
        check_fight(r.json(), "Dost", "win")

    def test_regen_lose(self):
        r = post("regenerate", {**settings(dream="singer", savage_level=5), "character": "Mummy", "outcome": "lose"})
        assert r.status_code == 200, r.text
        check_fight(r.json(), "Mummy", "lose")
        print("\ncounter:", r.json()["counter"])

    def test_regen_validation(self):
        assert post("regenerate", {**settings(), "character": "Alien"}).status_code == 422
        assert post("regenerate", {**settings(), "character": "Papa", "outcome": "draw"}).status_code == 422


# Generate (parallel)
class TestGenerate:
    def test_generate(self):
        chars = ["Papa", "Chacha"]
        r = post("generate", {**settings(dream="filmmaker", language="zyada english"), "characters": chars})
        assert r.status_code == 200, r.text
        d = r.json()
        assert d["most_savage"] in chars
        assert sorted(f["character"] for f in d["fights"]) == sorted(chars)
        for f in d["fights"]:
            check_fight(f, f["character"])

    def test_generate_five_chars(self):
        r = post("generate", {**settings(), "characters": ["Papa", "Mummy", "Dost", "Chacha", "Ex"]})
        assert r.status_code == 422
