# Devanagari guard: roman/romanize/has_deva unit + live /api/fight with 'zyada hindi'
import os, sys, re, requests, pytest
sys.path.insert(0, "/app/backend")
import server

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")
DEVA = re.compile(r"[\u0900-\u097F]")


def test_roman_basic():
    assert server.roman("kar रहा है") == "kar raha hai"


def test_roman_no_deva_left():
    out = server.roman("बेटा पहले सरकारी नौकरी कर।")
    assert not DEVA.search(out), out


def test_romanize_fight():
    f = server.Fight(character="Papa", outcome="lose", counter="चुप रहो",
                     rounds=[server.Round(taunt="ये क्या है", smart="ok", savage="सब ठीक")])
    assert server.has_deva(f)
    g = server.romanize(f)
    assert not server.has_deva(g)
    assert g.smart if False else g.rounds[0].smart == "ok"
    print(g.model_dump())


def test_has_deva_false():
    f = server.Fight(character="Papa", outcome="win", counter=None,
                     rounds=[server.Round(taunt="a", smart="b", savage="c")])
    assert not server.has_deva(f)


@pytest.mark.parametrize("i", range(6))
def test_live_fight_roman(i):
    s = requests.post(f"{BASE_URL}/api/session", json={
        "dream": "TEST_shayar", "characters": ["Papa", "Mummy", "Dost"], "savage_level": 3,
        "vibe": "desi drama", "language": "zyada hindi"}, timeout=30)
    assert s.status_code == 200, s.text
    sid = s.json()["session_id"]
    ch = ["Papa", "Mummy", "Dost"][i % 3]
    r = requests.post(f"{BASE_URL}/api/fight", json={"session_id": sid, "character": ch}, timeout=90)
    assert r.status_code == 200, r.text
    assert not DEVA.search(r.text), r.text


# ask_fight retry path with mocked LLM: deva first -> retry with ROMAN_ONLY; deva twice -> romanized
import asyncio, json as _json


class _FakeChat:
    calls = []
    replies = []

    def __init__(self, **kw):
        pass

    def with_model(self, *a):
        return self

    def with_params(self, **k):
        return self

    async def send_message(self, msg):
        _FakeChat.calls.append(msg.text)
        return _FakeChat.replies[len(_FakeChat.calls) - 1]


def _run(monkeypatch, replies):
    _FakeChat.calls, _FakeChat.replies = [], replies
    monkeypatch.setattr(server, "LlmChat", _FakeChat)
    s = server.Settings(dream="TEST_shayar", savage_level=3, vibe="desi drama", language="zyada hindi")
    return asyncio.run(server.ask_fight(s, "Papa", False, 1))


DEVA_REPLY = _json.dumps({"rounds": [{"taunt": "ये क्या कर रहा है", "smart": "kuch nahi", "savage": "सब ठीक है"}]})
ROMAN_REPLY = _json.dumps({"rounds": [{"taunt": "ye kya kar raha hai", "smart": "kuch nahi", "savage": "sab theek"}]})


def test_retry_then_roman(monkeypatch):
    f = _run(monkeypatch, [DEVA_REPLY, ROMAN_REPLY])
    assert len(_FakeChat.calls) == 2
    assert "ROMAN SCRIPT ONLY" in _FakeChat.calls[1]
    assert "ROMAN SCRIPT ONLY" not in _FakeChat.calls[0]
    assert f.rounds[0].taunt == "ye kya kar raha hai"


def test_retry_still_deva_transliterated(monkeypatch):
    f = _run(monkeypatch, [DEVA_REPLY, DEVA_REPLY])
    assert len(_FakeChat.calls) == 2
    assert not server.has_deva(f)
    print("ROMANIZED:", f.model_dump())
