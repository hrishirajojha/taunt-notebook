# Rabe Gaiter v4 API tests: 1-or-2-round fights, gpt-5.4-mini speed, overrides, regenerate lose, error shape
import os
import time
import pytest
import requests
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
DASHES = ("\u2014", "\u2013")
CHARS4 = ["Papa", "Mummy", "Dost", "Chacha"]


def settings(**kw):
    p = {"dream": "TEST_shayar", "savage_level": 3, "language": "hinglish", "vibe": "desi drama"}
    p.update(kw)
    return p


def post(path, body, timeout=60):
    return requests.post(f"{BASE_URL}/api/{path}", json=body, timeout=timeout)


def check_fight(f, character, n=None, outcome=None):
    assert f["character"] == character
    assert len(f["rounds"]) in (1, 2)
    if n:
        assert len(f["rounds"]) == n
    for r in f["rounds"]:
        assert set(r.keys()) == {"taunt", "smart", "savage"}
        for k in ("taunt", "smart", "savage"):
            assert isinstance(r[k], str) and r[k].strip()
            assert not any(d in r[k] for d in DASHES), f"dash in {k}: {r[k]}"
    if outcome:
        assert f["outcome"] == outcome
    if f["outcome"] == "lose":
        assert f["counter"] and f["counter"] != "None" and not any(d in f["counter"] for d in DASHES)
    else:
        assert f["counter"] is None


def new_session(chars=CHARS4, **kw):
    r = post("session", {**settings(**kw), "characters": chars})
    assert r.status_code == 200, r.text
    return r.json()["session_id"]


# Health
def test_root():
    r = requests.get(f"{BASE_URL}/api/", timeout=15)
    assert r.status_code == 200 and r.json()["message"] == "rabe gaiter"


# Session validation
class TestSession:
    def test_session_ok(self):
        r = post("session", {**settings(), "characters": CHARS4})
        assert r.status_code == 200
        d = r.json()
        assert isinstance(d["session_id"], str) and d["characters"] == CHARS4

    @pytest.mark.parametrize("bad", [
        {"dream": "   "}, {"dream": "x" * 41}, {"savage_level": 6}, {"vibe": "nope"}, {"language": "tamil"},
    ])
    def test_session_invalid_settings(self, bad):
        assert post("session", {**settings(**bad), "characters": ["Papa"]}).status_code == 422

    @pytest.mark.parametrize("chars", [[], ["Papa", "Papa"], ["Nobody"], ["Papa", "Mummy", "Dost", "Chacha", "Dadi"]])
    def test_session_invalid_chars(self, chars):
        assert post("session", {**settings(), "characters": chars}).status_code == 422


# Fight: parallel speed and 1/2 rounds
class TestFight:
    def test_parallel_four_characters(self):
        sid = new_session()

        def one(c):
            t0 = time.monotonic()
            r = post("fight", {"session_id": sid, "character": c})
            return c, r, time.monotonic() - t0

        with ThreadPoolExecutor(4) as ex:
            res = list(ex.map(one, CHARS4))
        for c, r, dt in res:
            print(f"{c}: {r.status_code} {dt:.2f}s rounds={len(r.json().get('rounds', [])) if r.ok else '-'}")
            assert r.status_code == 200, r.text
            check_fight(r.json(), c)
            assert dt < 6, f"{c} took {dt:.2f}s"

    def test_session_rounds_stable(self):
        sid = new_session(["Papa"])
        a = post("fight", {"session_id": sid, "character": "Papa"}).json()
        b = post("fight", {"session_id": sid, "character": "Papa"}).json()
        assert len(a["rounds"]) == len(b["rounds"])

    @pytest.mark.parametrize("n", [1, 2])
    def test_rounds_override(self, n):
        sid = new_session(["Dadi"])
        r = post("fight", {"session_id": sid, "character": "Dadi", "rounds": n})
        assert r.status_code == 200, r.text
        check_fight(r.json(), "Dadi", n=n)

    def test_rounds_override_invalid(self):
        sid = new_session(["Dadi"])
        assert post("fight", {"session_id": sid, "character": "Dadi", "rounds": 3}).status_code == 422

    def test_unknown_session_404(self):
        r = post("fight", {"session_id": "nope", "character": "Papa"})
        assert r.status_code == 404

    def test_char_not_in_session_404(self):
        sid = new_session(["Papa"])
        assert post("fight", {"session_id": sid, "character": "Boss"}).status_code == 404


# Regenerate
class TestRegenerate:
    def test_regenerate_lose_one_round(self):
        r = post("regenerate", {**settings(), "character": "Mummy", "outcome": "lose", "rounds": 1})
        assert r.status_code == 200, r.text
        check_fight(r.json(), "Mummy", n=1, outcome="lose")

    def test_regenerate_win_two_rounds(self):
        r = post("regenerate", {**settings(language="zyada english", vibe="meme"), "character": "Boss", "outcome": "win", "rounds": 2})
        assert r.status_code == 200, r.text
        check_fight(r.json(), "Boss", n=2, outcome="win")

    def test_regenerate_rounds_3_rejected(self):
        assert post("regenerate", {**settings(), "character": "Boss", "rounds": 3}).status_code == 422
