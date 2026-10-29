# Iteration 7: reply quality (live /api/regenerate), check_fight unit, roman() danda/mappings
import os, sys, re, json, asyncio, requests, pytest
sys.path.insert(0, "/app/backend")
import server

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
DEVA = re.compile(r"[\u0900-\u097F]")
DASH = re.compile(r"[\u2014\u2013]")
OUT = "/app/test_reports/pytest/live_fights_v7.jsonl"


# roman(): danda -> '.', sh/ch/n mappings
def test_roman_danda_and_mappings():
    out = server.roman("बेटा पहले सरकारी नौकरी कर। शायरी चलती नहीं")
    print(out)
    assert "|" not in out
    assert not DEVA.search(out)
    assert "shayari" in out
    assert "nahin" in out or "nahi" in out


# check_fight: mocked LLM
class _Chat:
    reply = None
    exc = None

    def __init__(self, **kw):
        pass

    def with_model(self, *a):
        return self

    def with_params(self, **k):
        return self

    async def send_message(self, m):
        if _Chat.exc:
            raise _Chat.exc
        return _Chat.reply


def _fight():
    return server.Fight(character="Boss", rounds=[server.Round(taunt="t", smart="s", savage="v")])


def test_check_fight_false_field(monkeypatch):
    monkeypatch.setattr(server, "LlmChat", _Chat)
    _Chat.exc = None
    _Chat.reply = json.dumps({"rounds": [{"voice": True, "smart": False, "savage": True}], "problem": "smart sounds like boss"})
    ok, why = asyncio.run(server.check_fight(_fight()))
    assert ok is False and "boss" in why


def test_check_fight_all_true(monkeypatch):
    monkeypatch.setattr(server, "LlmChat", _Chat)
    _Chat.exc = None
    _Chat.reply = json.dumps({"rounds": [{"voice": True, "smart": True, "savage": True}], "problem": ""})
    assert asyncio.run(server.check_fight(_fight()))[0] is True


def test_check_fight_exception(monkeypatch):
    monkeypatch.setattr(server, "LlmChat", _Chat)
    _Chat.exc = RuntimeError("boom")
    assert asyncio.run(server.check_fight(_fight())) == (True, "")
    _Chat.exc = None


def test_check_fight_timeout(monkeypatch):
    class Slow(_Chat):
        async def send_message(self, m):
            await asyncio.sleep(20)
    monkeypatch.setattr(server, "LlmChat", Slow)
    monkeypatch.setattr(server, "CHECK_TIMEOUT", 0.2)
    assert asyncio.run(server.check_fight(_fight()))[0] is True


# ask_fight: QC fail -> regenerate once with note
def test_ask_fight_regen_on_fail(monkeypatch):
    calls = []

    async def gen(s, c, lose, n, fresh=False, note=""):
        calls.append(note)
        return _fight()

    async def chk(f):
        return (len(calls) > 1, "bad voice")
    monkeypatch.setattr(server, "gen_fight", gen)
    monkeypatch.setattr(server, "check_fight", chk)
    asyncio.run(server.ask_fight(None, "Boss", False, 1))
    assert len(calls) == 2 and "bad voice" in calls[1]


CASES = [
    ("Boss", "singer", "sarcasm", 2, "win"),
    ("Insta Commenter", "influencer", "sarcasm", 1, "win"),
    ("Papa", "shayar", "desi drama", 2, "win"),
    ("Mummy", "stand-up comedian", "meme", 1, "win"),
    ("Dost", "gamer", "trash talk", 2, "lose"),
    ("Teacher", "dancer", "sarcasm", 1, "win"),
    ("Boss", "travel vlogger", "meme", 1, "win"),
    ("Papa", "startup founder", "sarcasm", 2, "lose"),
]


@pytest.mark.parametrize("ch,dream,vibe,n,outcome", CASES)
def test_live_regenerate(ch, dream, vibe, n, outcome):
    r = requests.post(f"{BASE_URL}/api/regenerate", json={
        "dream": dream, "character": ch, "savage_level": 4, "vibe": vibe,
        "language": "hinglish", "rounds": n, "outcome": outcome}, timeout=100)
    assert r.status_code == 200, r.text
    d = r.json()
    with open(OUT, "a") as fh:
        fh.write(json.dumps({"case": [ch, dream, vibe, n, outcome], "resp": d, "secs": r.elapsed.total_seconds()}) + "\n")
    assert d["character"] == ch and len(d["rounds"]) == n
    assert (d["counter"] is not None) == (outcome == "lose")
    txt = json.dumps(d, ensure_ascii=False)
    assert not DEVA.search(txt) and not DASH.search(txt)
    if ch != "Insta Commenter":
        assert "bro thinks" not in txt.lower()
