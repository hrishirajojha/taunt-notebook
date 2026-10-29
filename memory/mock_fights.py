R = lambda a, b, c: {"taunt": a, "smart": b, "savage": c}
FIGHTS = {
 "Papa": {"character": "Papa", "outcome": "win", "counter": None, "rounds": [
   R("Ye sab toh theek hai, par paisa? Shayari se ghar ka EMI bharega kya?", "Paisa bhi aayega, pehle naam toh aane do.", "EMI aapki naukri se bhi kabhi time pe nahi bharti, Papa."),
   R("Naam se ghar nahi chalta beta, pehle sarkari naukri ka form bhar.", "Form bhar diya, startup ka naam sarkari naukri rakha.", "Aapka form bhi 1998 se pending hai, Papa.")]},
 "Mummy": {"character": "Mummy", "outcome": "lose", "counter": "Theek hai, toh aaj se khana bhi shayari se hi bana lena beta.", "rounds": [
   R("Sharma aunty ka beta engineer, aur mera beta shayar? Kitty party mein kya bataun?", "Bolna beta digital brand ban raha hai, aunties khud impress ho jayengi.", "Wahi aunties toh meri reels pe sabse pehle like karti hain.")]},
}
