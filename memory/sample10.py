import asyncio, json, time, httpx
API = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0] + '/api'
CASES = [
    ("Boss", "singer", "sarcasm", 2), ("Papa", "shayar", "desi drama", 2), ("Chacha", "startup founder", "meme", 1),
    ("Mummy", "youtuber", "desi drama", 2), ("Dost", "gamer", "trash talk", 1), ("Sharma Ji", "filmmaker", "sarcasm", 2),
    ("Insta Commenter", "influencer", "meme", 2), ("Dadi", "stand-up comedian", "desi drama", 1), ("Teacher", "artist", "sarcasm", 2),
    ("Rishtedaar", "singer", "meme", 1),
]


async def one(cl, c, dream, vibe, n):
    t0 = time.monotonic()
    r = await cl.post(f"{API}/regenerate", json={"dream": dream, "character": c, "savage_level": 3, "vibe": vibe, "language": "hinglish", "rounds": n, "outcome": "win"})
    return c, dream, vibe, round(time.monotonic() - t0, 1), r.status_code, r.json()


async def main():
    async with httpx.AsyncClient(timeout=90) as cl:
        res = await asyncio.gather(*[one(cl, *x) for x in CASES])
    out = []
    for c, dream, vibe, t, st, body in res:
        out.append(f"### {c} | dream: {dream} | vibe: {vibe} | {t}s | HTTP {st}")
        for i, r in enumerate(body.get("rounds", [])):
            out.append(f"R{i+1} Taunt: {r['taunt']}\n   Smart: {r['smart']}\n   Savage: {r['savage']}")
    open('/app/memory/sample_fights.md', 'w').write("\n".join(out))
    print("\n".join(out))

asyncio.run(main())
