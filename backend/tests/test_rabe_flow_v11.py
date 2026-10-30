import os
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
DASH = ("\u2014", "\u2013")


def _check_fight(f, character, n=None):
    assert f["character"] == character
    assert f["outcome"] in ("win", "lose")
    assert len(f["rounds"]) in (1, 2)
    if n:
        assert len(f["rounds"]) == n
    for r in f["rounds"]:
        for k in ("taunt", "smart", "savage"):
            assert isinstance(r[k], str) and r[k].strip()
            assert not any(d in r[k] for d in DASH)
    if f["outcome"] == "lose":
        assert f["counter"]


# Session + fight API
class TestSessionFight:
    def test_root(self):
        r = requests.get(f"{BASE_URL}/api/")
        assert r.status_code == 200 and r.json()["message"] == "rabe gaiter"

    def test_session_and_fight(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "TEST_shayar", "characters": ["Mummy", "Papa", "Dost"]}, timeout=30)
        assert r.status_code == 200
        sid = r.json()["session_id"]
        assert r.json()["characters"] == ["Mummy", "Papa", "Dost"]
        f = requests.post(f"{BASE_URL}/api/fight", json={"session_id": sid, "character": "Mummy"}, timeout=90)
        assert f.status_code == 200, f.text
        _check_fight(f.json(), "Mummy")

    def test_fight_rounds_override(self):
        sid = requests.post(f"{BASE_URL}/api/session", json={"dream": "TEST_singer", "characters": ["Papa"]}, timeout=30).json()["session_id"]
        f = requests.post(f"{BASE_URL}/api/fight", json={"session_id": sid, "character": "Papa", "rounds": 1}, timeout=90)
        assert f.status_code == 200, f.text
        _check_fight(f.json(), "Papa", 1)

    def test_fight_bad_session(self):
        r = requests.post(f"{BASE_URL}/api/fight", json={"session_id": "nope", "character": "Mummy"}, timeout=30)
        assert r.status_code == 404

    def test_session_empty_dream(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "   "}, timeout=30)
        assert r.status_code == 422

    def test_session_unknown_char(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "x", "characters": ["Nobody"]}, timeout=30)
        assert r.status_code == 422


# Regenerate API (used by REMATCH / dubara)
class TestRegenerate:
    def test_regenerate_win_2(self):
        r = requests.post(f"{BASE_URL}/api/regenerate", json={"dream": "TEST_filmmaker", "character": "Dost", "outcome": "win", "rounds": 2}, timeout=90)
        assert r.status_code == 200, r.text
        f = r.json()
        _check_fight(f, "Dost", 2)
        assert f["outcome"] == "win"

    def test_regenerate_lose_1(self):
        r = requests.post(f"{BASE_URL}/api/regenerate", json={"dream": "TEST_writer", "character": "Mummy", "outcome": "lose", "rounds": 1}, timeout=90)
        assert r.status_code == 200, r.text
        f = r.json()
        _check_fight(f, "Mummy", 1)
        assert f["outcome"] == "lose" and f["counter"]

    def test_regenerate_bad_rounds(self):
        r = requests.post(f"{BASE_URL}/api/regenerate", json={"dream": "x", "character": "Mummy", "rounds": 3}, timeout=30)
        assert r.status_code == 422
