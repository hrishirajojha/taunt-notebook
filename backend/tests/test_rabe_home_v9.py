# Iteration 9: v5 redesign - vibe optional (VIBE_FOR), static char webp assets
import os
import sys
from unittest.mock import patch

import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")
if not BASE_URL:
    for line in open("/app/frontend/.env"):
        if line.startswith("REACT_APP_BACKEND_URL="):
            BASE_URL = line.split("=", 1)[1].strip().rstrip("/")

sys.path.insert(0, "/app/backend")
CHARS = ["papa", "mummy", "dost", "chacha", "sharmaji", "didi", "rishtedaar", "ex", "boss", "dadi", "teacher", "insta"]


# Session with only dream
class TestSessionNoVibe:
    def test_session_only_dream(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "TEST_singer"}, timeout=30)
        assert r.status_code == 200, r.text
        d = r.json()
        assert isinstance(d["session_id"], str)
        assert len(d["characters"]) == 3 and len(set(d["characters"])) == 3

    def test_session_invalid_vibe_422(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "TEST_x", "vibe": "bogus"}, timeout=30)
        assert r.status_code == 422

    def test_session_empty_dream_422(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": " "}, timeout=30)
        assert r.status_code == 422

    def test_fight_on_no_vibe_session(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "TEST_singer", "characters": ["Dost"]}, timeout=30)
        sid = r.json()["session_id"]
        f = requests.post(f"{BASE_URL}/api/fight", json={"session_id": sid, "character": "Dost"}, timeout=90)
        assert f.status_code == 200, f.text
        d = f.json()
        assert d["character"] == "Dost" and len(d["rounds"]) in (1, 2)
        assert all(r["taunt"] and r["smart"] and r["savage"] for r in d["rounds"])


# Regenerate with no vibe
class TestRegenerateNoVibe:
    def test_regenerate_minimal(self):
        r = requests.post(f"{BASE_URL}/api/regenerate", json={"dream": "TEST_singer", "character": "Papa", "rounds": 1}, timeout=90)
        assert r.status_code == 200, r.text
        d = r.json()
        assert d["character"] == "Papa" and len(d["rounds"]) == 1 and d["outcome"] == "win"


# Prompt uses VIBE_FOR when vibe is missing
class TestVibeFor:
    def test_vibe_for_covers_all(self):
        import server
        assert set(server.VIBE_FOR) == set(server.CHARACTERS)
        assert all(v in server.VIBE_HINT for v in server.VIBE_FOR.values())

    def test_settings_vibe_optional(self):
        import server
        s = server.Settings(dream="singer")
        assert s.vibe is None


# Static assets
class TestCharAssets:
    @pytest.mark.parametrize("c", CHARS)
    @pytest.mark.parametrize("e", ["taunt", "ko"])
    def test_webp_200(self, c, e):
        r = requests.get(f"{BASE_URL}/chars/{c}_{e}.webp", timeout=30)
        assert r.status_code == 200
        assert r.content[:4] == b"RIFF" and r.content[8:12] == b"WEBP"
