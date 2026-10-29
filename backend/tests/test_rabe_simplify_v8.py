# Iteration 8: simplified home - backend defaults (3 random chars, savage 3, hinglish) and deterministic QC rule
import asyncio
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


# Session defaults
class TestSession:
    def test_session_defaults_3_random(self):
        mixes = set()
        for _ in range(4):
            r = requests.post(f"{BASE_URL}/api/session", json={"dream": "TEST_singer", "vibe": "desi drama"}, timeout=30)
            assert r.status_code == 200, r.text
            d = r.json()
            assert isinstance(d["session_id"], str)
            assert len(d["characters"]) == 3 and len(set(d["characters"])) == 3
            mixes.add(tuple(sorted(d["characters"])))
        assert len(mixes) >= 2

    def test_session_explicit_chars(self):
        chars = ["Papa", "Mummy", "Boss"]
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "TEST_x", "vibe": "desi drama", "characters": chars}, timeout=30)
        assert r.status_code == 200 and r.json()["characters"] == chars

    def test_session_empty_dream_422(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "  ", "vibe": "desi drama"}, timeout=30)
        assert r.status_code == 422

    def test_session_bad_char_422(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "x", "vibe": "desi drama", "characters": ["Nobody"]}, timeout=30)
        assert r.status_code == 422

    def test_session_persisted_defaults(self):
        r = requests.post(f"{BASE_URL}/api/session", json={"dream": "TEST_db", "vibe": "desi drama"}, timeout=30)
        sid = r.json()["session_id"]
        from pymongo import MongoClient
        from dotenv import dotenv_values
        env = dotenv_values("/app/backend/.env")
        doc = MongoClient(env["MONGO_URL"])[env["DB_NAME"]].sessions.find_one({"id": sid})
        assert doc["savage_level"] == 3 and doc["language"] == "hinglish"


# Regenerate with minimal body (live LLM)
class TestRegenerate:
    def test_regenerate_minimal(self):
        r = requests.post(f"{BASE_URL}/api/regenerate", json={"dream": "TEST_singer", "vibe": "desi drama", "character": "Boss", "rounds": 1}, timeout=90)
        assert r.status_code == 200, r.text
        d = r.json()
        assert d["character"] == "Boss" and len(d["rounds"]) == 1
        assert "bro thinks" not in d["rounds"][0]["taunt"].lower()

    def test_regenerate_extra_fields_ignored(self):
        # FightSlide sends {...settings} which includes "characters"
        r = requests.post(f"{BASE_URL}/api/regenerate", json={"dream": "TEST_singer", "vibe": "desi drama", "characters": ["Papa", "Boss", "Dadi"], "character": "Papa", "outcome": "win", "rounds": 1}, timeout=90)
        assert r.status_code == 200, r.text


# Unit: deterministic QC rule
class TestCheckFightUnit:
    def _fight(self, char, taunt):
        import server
        return server.Fight(character=char, rounds=[server.Round(taunt=taunt, smart="sir aap", savage="sir appraisal")], outcome="win") if "outcome" in server.Fight.model_fields else server.Fight(character=char, rounds=[server.Round(taunt=taunt, smart="sir aap", savage="sir appraisal")])

    def test_boss_bro_thinks_fails_no_llm(self):
        import server
        f = self._fight("Boss", "Bro thinks wo singer ban jayega lol")
        with patch.object(server, "LlmChat", side_effect=AssertionError("LLM called")) as m:
            ok, why = asyncio.get_event_loop().run_until_complete(server.check_fight(f)) if False else asyncio.run(server.check_fight(f))
            assert m.call_count == 0
        assert ok is False and "bro thinks" in why

    def test_insta_bro_thinks_goes_to_llm(self):
        import server
        f = self._fight("Insta Commenter", "bro thinks he is arijit")

        class Fake:
            def __init__(self, *a, **k): pass
            def with_model(self, *a): return self
            def with_params(self, **k): return self
            async def send_message(self, m): return '{"rounds":[{"voice":true,"smart":true,"savage":true}],"problem":""}'
        with patch.object(server, "LlmChat", Fake):
            ok, _ = asyncio.run(server.check_fight(f))
        assert ok is True

    def test_strict_true(self):
        import server
        f = self._fight("Papa", "beta naukri kar")

        class Fake:
            def __init__(self, *a, **k): pass
            def with_model(self, *a): return self
            def with_params(self, **k): return self
            async def send_message(self, m): return '{"rounds":[{"voice":"true","smart":true}],"problem":"x"}'
        with patch.object(server, "LlmChat", Fake):
            ok, _ = asyncio.run(server.check_fight(f))
        assert ok is False

    def test_check_prompt_has_voices(self):
        import server
        assert "Character voices" in server.CHECK_PROMPT and "Insta Commenter" in server.CHECK_PROMPT
