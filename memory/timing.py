import asyncio, json, time, httpx
API = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0] + '/api'
CH = ["Papa", "Mummy", "Dost", "Chacha"]


async def one(dream, cl):
    t0 = time.monotonic()
    s = (await cl.post(f"{API}/session", json={"dream": dream, "characters": CH, "savage_level": 3, "vibe": "desi drama", "language": "hinglish"})).json()
    done = {}

    async def f(c):
        r = await cl.post(f"{API}/fight", json={"session_id": s["session_id"], "character": c})
        done[c] = (r.status_code, round(time.monotonic() - t0, 2), len(r.json().get("rounds", [])) if r.status_code == 200 else r.text[:80])
    await asyncio.gather(*[f(c) for c in CH])
    first = min(v[1] for v in done.values() if v[0] == 200) if any(v[0] == 200 for v in done.values()) else None
    print(dream, "first_fight_s=", first, json.dumps(done))


async def main():
    async with httpx.AsyncClient(timeout=40) as cl:
        for d in ["shayar", "youtuber", "startup founder", "singer", "gamer"]:
            await one(d, cl)

asyncio.run(main())
