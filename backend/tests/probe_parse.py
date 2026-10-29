# Probe: why gpt-5.4-mini replies fail to parse (run: cd /app/backend && python tests/probe_parse.py)
import asyncio, sys, uuid
sys.path.insert(0, "/app/backend")
import server as S


async def one(c, n):
    s = S.Settings(dream="shayar", savage_level=3, vibe="desi drama", language="hinglish")
    chat = S.LlmChat(api_key=S.LLM_KEY, session_id=str(uuid.uuid4()), system_message=S.SYSTEM_PROMPT).with_model(*S.MODEL).with_params(max_tokens=700)
    reply = await chat.send_message(S.UserMessage(text=S.build_prompt(s, c, False, n))) or ""
    try:
        S.to_fight(S.parse_json(reply), c, False, n)
        return "OK", None
    except Exception as e:
        return "FAIL", f"{type(e).__name__}: {e} | len={len(reply)} | {reply!r}"


async def main():
    res = await asyncio.gather(*[one(c, 2) for c in ["Papa", "Mummy", "Dost", "Chacha"] * 4])
    print(sum(r[0] == "OK" for r in res), "/", len(res))
    for r in res:
        if r[1]:
            print(r[1][:900])

asyncio.run(main())
