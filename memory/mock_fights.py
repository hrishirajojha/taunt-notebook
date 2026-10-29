import json
R = lambda a, b, c: {"taunt": a, "smart": b, "savage": c}
FIGHTS = {
 "Papa": {"character": "Papa", "outcome": "win", "counter": None, "rounds": [
   R("Shayar? Beta, shayari se ghar chalta hai kya? Bijli ka bill bhi sher sunake bharega?", "Gulzar saab ka bill bhi shayari se hi bharta hai, Papa.", "Bill toh aapki naukri se bhi kabhi time pe nahi bharta, Papa."),
   R("Beta, mehfil mein waah waah milegi, par sabzi waale ko waah dekar aalu nahi milte.", "Aalu brand deals se aayenge, Papa. Waah waah ab monetize hoti hai.", "Aapki tareef bhi kabhi milti, toh mehfil dhoondhni hi na padti."),
   R("Maine apni zindagi EMI mein likh di, aur tu ek ghazal mein meri pension dubo dega?", "Aapki EMI ki kahani hi meri pehli kitaab hai. Royalty aapke naam.", "Papa, aapki zindagi EMI thi. Meri kavita hogi. Fark samjhiye.")]},
 "Mummy": {"character": "Mummy", "outcome": "lose", "counter": "Theek hai, toh aaj se khana bhi shayari se hi bana lena beta.", "rounds": [
   R("Sharma aunty ka beta engineer, aur mera beta shayar? Kitty party mein kya bataun?", "Bolna beta digital brand ban raha hai, aunties khud impress ho jayengi.", "Wahi aunties toh meri reels pe sabse pehle like karti hain."),
   R("Brand? Pehle apna kamra toh saaf kar le, phir duniya ko gyaan dena.", "Kamra creative chaos hai Mummy, Picasso ka bhi aisa hi tha.", "Kamra main saaf kar dunga, aap Sharma aunty se tulna band karo."),
   R("Theek hai, par shaadi ke rishte mein kya likhwaun? Ladka shayari karta hai?", "Likhwana ladka dil se kamata hai, aur dil se likhta bhi hai.", "Likhwa do, ladka itna famous hai ki rishte khud aayenge.")]},
}
