# Iteration 4: parse_json duplicate-key split (unit) + live 2-round /api/fight PARSE_FAIL rate
import os
import sys
import json
import concurrent.futures as cf
import pytest
import requests

sys.path.insert(0, "/app/backend")
import server as S  # noqa: E402

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")
R1 = '"taunt":"t1","smart":"s1","savage":"v1"'
R2 = '"taunt":"t2","smart":"s2","savage":"v2"'


# Unit: merged round object split into separate rounds
class TestParseUnit:
    def test_merged_round_split(self):
        d = S.parse_json('{"character":"Papa","rounds":[{' + R1 + ',' + R2 + '}]}')
        assert [r["taunt"] for r in d["rounds"]] == ["t1", "t2"]
        f = S.to_fight(d, "Papa", False, 2)
        assert f.rounds[1].savage == "v2"

    def test_normal_two_rounds(self):
        d = S.parse_json('```json\n{"character":"Papa","rounds":[{' + R1 + '},{' + R2 + '}]}\n```')
        assert len(d["rounds"]) == 2 and d["rounds"][0]["smart"] == "s1"

    def test_one_round_and_counter(self):
        d = S.parse_json('{"character":"Mummy","rounds":[{' + R1 + '}],"counter":"c"}')
        f = S.to_fight(d, "Mummy", True, 1)
        assert f.counter == "c" and len(f.rounds) == 1

    def test_merged_plus_separate(self):
        d = S.parse_json('{"rounds":[{' + R1 + ',' + R2 + '},{"taunt":"t3","smart":"s3","savage":"v3"}]}')
        assert [r["taunt"] for r in d["rounds"]] == ["t1", "t2", "t3"]

    def test_no_internal_key_leak(self):
        d = S.parse_json('{"rounds":[{' + R1 + ',' + R2 + '}]}')
        assert all("__rounds" not in r for r in d["rounds"])
        assert "__rounds" not in d

    def test_prompt_mentions_separate(self):
        s = S.Settings(dream="shayar", savage_level=3, vibe="meme", language="hinglish")
        assert "exactly 2 separate objects" in S.build_prompt(s, "Papa", False, 2)


# Live: 10 x rounds=2 fights
def test_live_ten_two_round_fights():
    body = {"dream": "TEST_shayar", "savage_level": 3, "vibe": "desi drama", "language": "hinglish",
            "characters": ["Papa", "Mummy", "Dost", "Chacha"]}
    sids = [requests.post(f"{BASE_URL}/api/session", json=body, timeout=30).json()["session_id"] for _ in range(3)]
    jobs = [(sids[i % 3], body["characters"][i % 4]) for i in range(10)]

    def one(j):
        r = requests.post(f"{BASE_URL}/api/fight", json={"session_id": j[0], "character": j[1], "rounds": 2}, timeout=60)
        return r.status_code, r.json()

    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, jobs))
    ok = [d for c, d in res if c == 200]
    print("statuses:", [c for c, _ in res])
    for d in ok:
        assert len(d["rounds"]) == 2
    assert len(ok) == 10, json.dumps(res)[:500]
