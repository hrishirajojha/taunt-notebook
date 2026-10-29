# Live probe: does the real CHECK_MODEL accept a good fight and reject bad ones?
import sys, asyncio, time
sys.path.insert(0, "/app/backend")
import server
R, F = server.Round, server.Fight

good = F(character="Papa", rounds=[R(taunt="Ye sab toh theek hai, par paisa?", smart="Paisa bhi aayega Papa, pehle naam toh aane do.", savage="Paisa toh aapki naukri mein bhi nahi aaya Papa, phir bhi 30 saal kar li.")])
wrong_voice = F(character="Boss", rounds=[R(taunt="Bro thinks wo singer ban jayega lol.", smart="Sir, gaana meri meeting se better hai.", savage="Sir, aapki awaaz se toh mic bhi darta hai.")])
char_reply = F(character="Papa", rounds=[R(taunt="Shayar banega? Rent kaun bharega?", smart="Beta, pehle naukri dhoondh, phir shayari karna.", savage="Mere ghar mein shayari nahi chalegi, samjha?")])
offtopic = F(character="Mummy", rounds=[R(taunt="Dancer? Sharma aunty ki beti doctor ban gayi.", smart="Mummy, aaj mausam bahut accha hai.", savage="Cricket match kab hai Mummy?")])


async def main():
    for name, f in [("good", good), ("wrong_voice", wrong_voice), ("char_reply", char_reply), ("offtopic", offtopic)]:
        t = time.monotonic()
        print(name, await server.check_fight(f), "%.2fs" % (time.monotonic() - t))

if __name__ == "__main__":
    asyncio.run(main())
