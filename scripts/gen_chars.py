import asyncio
import base64
import os
import sys
from io import BytesIO

from dotenv import load_dotenv
from PIL import Image
from emergentintegrations.llm.chat import ImageContent, LlmChat, UserMessage

load_dotenv("/app/backend/.env")
KEY = os.environ["EMERGENT_LLM_KEY"]
RAW = "/app/scripts/raw"
REF = "/tmp/ref"
MODEL = "gemini-3-pro-image-preview"

STYLE = (
    "The attached first image is the exact STYLE REFERENCE: a flat vector cartoon of a laughing Indian aunty. "
    "Draw in EXACTLY the same style: the same simple round face shape, the same thick uniform black outlines, "
    "flat solid colours only, absolutely no shading, no gradients, no wrinkles, no texture, no highlights. "
    "Same peach skin tone, same simple eyes/eyebrows, same big smile with white teeth, same proportions and framing: "
    "a half-body bust (head, shoulders, one hand visible), cut off at the bottom by a straight thick black horizontal ground line. "
    "Plain solid flat yellow background (#FEC704) filling the entire image edge to edge. "
    "No halo, no circle, no shake lines, no text, no speech bubble, no props floating around. Character centred, filling about 85% of the height."
)

CHARS = {
    "papa": ("dad", "Papa: Indian dad in his 50s, short black hair, thick black handlebar moustache, light blue half-sleeve shirt, arms crossed, one eyebrow raised, smug mocking grin."),
    "dost": ("friend", "Dost: Indian guy around 22, curly black hair, teal t-shirt, laughing loudly with mouth open and pointing a finger at the viewer."),
    "chacha": ("uncle", "Chacha: Indian uncle in his 60s, bald on top with grey hair at the sides, round yellow-rimmed glasses, grey moustache, orange kurta, wagging one finger with a know-it-all grin."),
    "sharmaji": (None, "Sharma Ji: neat Indian man in his 40s, side-parted oiled black hair, thin black rectangular glasses, white formal shirt with a navy tie, holding up a small gold trophy, proud smug smile."),
    "didi": (None, "Kaam Waali Didi: Indian woman in her 30s, black hair in a long plait, small red bindi, simple green cotton saree, a broom resting on her shoulder, cheeky side-eye grin."),
    "ex": (None, "Ex: Indian young woman around 24, open wavy black hair, sunglasses pushed up on her head, lilac jacket, holding a phone, smirking with one eyebrow raised."),
    "boss": (None, "Boss: Indian man in his 40s, receding black hairline, navy blazer with a red tie, holding a white coffee mug, smirking condescendingly."),
    "dadi": (None, "Dadi: Indian grandmother in her 70s, white hair in a small bun, round black glasses, white saree with a thin magenta border, laughing with one hand near her mouth."),
    "teacher": (None, "Teacher: Indian woman in her 40s, black hair in a bun, black cat-eye glasses, maroon cardigan over a saree, holding a wooden ruler, laughing teasingly."),
    "insta": (None, "Insta Commenter: Indian teen around 18, messy black hair, purple hoodie, headphones around the neck, holding a phone, cackling with eyes squeezed shut."),
}

KO = (
    "Edit this exact image. Keep the character, pose, clothes, colours, thick black outlines, flat style, ground line and the flat yellow background exactly identical. "
    "Change ONLY the face to a knocked-out look: both eyes become simple black spiral swirl (dizzy) eyes, and the mouth becomes a wide open dazed oval mouth. "
    "No other changes, no stars, no text, no shading."
)


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


async def ask(text, refs, out):
    if os.path.exists(out):
        return
    for attempt in range(3):
        try:
            chat = LlmChat(api_key=KEY, session_id=f"gen-{os.path.basename(out)}-{attempt}", system_message="You are an illustrator.")
            chat.with_model("gemini", MODEL).with_params(modalities=["image", "text"])
            _, images = await chat.send_message_multimodal_response(UserMessage(text=text, file_contents=[ImageContent(b64(r)) for r in refs]))
            if images:
                Image.open(BytesIO(base64.b64decode(images[0]["data"]))).convert("RGB").save(out)
                print("ok", out, flush=True)
                return
        except Exception as e:
            print("err", out, str(e)[:200], flush=True)
    print("FAILED", out, flush=True)


async def main(stage):
    os.makedirs(RAW, exist_ok=True)
    sem = asyncio.Semaphore(4)

    async def run(*a):
        async with sem:
            await ask(*a)

    jobs = []
    if stage == "rish":
        desc = ("Rishtedaar, the nosy 'shaadi wali aunty', Indian woman in her 50s. KEY SILHOUETTE: big, short, puffy curly permed bob hair (round, voluminous, NO bun). "
                "Big round black glasses pushed slightly down her nose, one eyebrow raised, a nosy smug smirk, a small black mole on one cheek. "
                "Wearing an EMERALD GREEN salwar kameez suit with a mustard yellow dupatta over one shoulder (no pink anywhere, no saree). "
                "Chunky gold necklace and big gold jhumka earrings. Holding an open box of round orange laddoos in one hand and a smartphone in the other hand, as if about to forward something to the family group.")
        jobs.append(run(f"{STYLE}\n\nCharacter to draw: {desc}", [f"{REF}/style_rish.png"], f"{RAW}/rish2_taunt.png"))
    elif stage == "rishko":
        jobs.append(run(KO.replace("No other changes, no stars", "Also tilt her glasses askew on her face, and show 3-4 laddoos flying up out of the box. No other changes, no stars"), [f"{RAW}/rish2_taunt.png"], f"{RAW}/rish2_ko.png"))
    elif stage == "rishko2":
        jobs.append(run("Edit this exact image and keep everything identical, except: her round glasses must sit clearly askew, tilted about 20 degrees and slipping down to one side of her face. Keep the spiral eyes, open mouth, flying laddoos, flat style and yellow background.", [f"{RAW}/rish2_ko.png"], f"{RAW}/rish3_ko.png"))
    elif stage == "taunt":
        for cid, (face, desc) in CHARS.items():
            refs = [f"{REF}/style_rish.png"] + ([f"{REF}/face_ref_{face}.png"] if face else [])
            extra = " The second attached image shows this character's face: keep that exact face design." if face else ""
            jobs.append(run(f"{STYLE}{extra}\n\nCharacter to draw: {desc}", refs, f"{RAW}/{cid}_taunt.png"))
    else:
        for cid in list(CHARS) + ["mummy", "rishtedaar"]:
            jobs.append(run(KO, [f"{RAW}/{cid}_taunt.png"], f"{RAW}/{cid}_ko.png"))
    await asyncio.gather(*jobs)


asyncio.run(main(sys.argv[1]))
