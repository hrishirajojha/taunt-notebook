# Iteration 12 playwright flow (run via browser_automation tool): mocked /api/fight with long-text 1R win, 2R win, 2R loss; share PNGs; prev-chip; preload
import json, base64
OUT = "/app/frontend/public/share-samples"
state = {"chars": [], "regen": 0, "fonts404": [], "imgs": []}
L = lambda s: (s + " " + "yeh sab sun sun ke mera dimaag kharab ho gaya hai beta, ab toh sudhar ja zara")[:100]

def mk(i):
    r = lambda k: {"taunt": L(f"R{k} taunt: Beta itna bada sapna dekhoge toh neend kaise aayegi"),
                   "smart": L(f"R{k} smart: Neend toh aapki baaton se pehle hi udd gayi thi"),
                   "savage": L(f"R{k} savage: Aap apna sapna dekho, mera main khud dekh lunga")}
    if i == 0:
        return {"rounds": [r(1)], "outcome": "win", "counter": None}
    if i == 1:
        return {"rounds": [r(1), r(2)], "outcome": "win", "counter": None}
    return {"rounds": [r(1), r(2)], "outcome": "lose", "counter": L("COUNTER: Beta pehle naukri dhoondh, phir sapne dekh, warna sapne mein hi naukri milegi")}

async def on_session(route):
    resp = await route.fetch()
    data = await resp.json()
    state["chars"] = data["characters"]
    await route.fulfill(response=resp, json=data)

async def on_fight(route):
    body = json.loads(route.request.post_data)
    i = state["chars"].index(body["character"])
    d = mk(i); d["character"] = body["character"]
    await route.fulfill(status=200, content_type="application/json", body=json.dumps(d))

def on_resp(r):
    if r.status >= 400:
        state["fonts404"].append(f"{r.status} {r.url}")
