"""Chai Wala Jasoos ep1: frames.json (start pictures), shots.json (clips), plan.json (edit info)."""
import json, os
REPO = "/home/claude/open-generative-ai/episodes/cwj-ep1-3d"
RAW = "https://raw.githubusercontent.com/ahsonali2526-svg/Open-Generative-AI/cwj-ep1-assets"
STYLE = "Still frame from a modern 3D animated family feature film, soft rounded stylized characters with big expressive eyes, smooth subsurface-scattered skin, warm global illumination, cinematic lighting, rich colors, highly detailed."
VERT = "Tall vertical 9:16 composition, main subject in the middle of the frame. Absolutely no text, no words, no lettering, no speech bubbles."
PROPSTYLE = "Still frame from a modern 3D animated feature film, stylized props and set, warm global illumination, cinematic lighting, shallow depth of field, rich colors, highly detailed."
CLIPSTYLE = "One single continuous shot, no cuts. 3D animated feature film animation; the whole clip keeps the exact 3D animated feature film look, stylized rounded characters, smooth skin, soft global illumination, cinematic lighting. No subtitles, no captions, no text or letters on screen."
VOICE = {
 "bashir": "in a deep, warm, amused Pakistani uncle's voice",
 "pappu": "in an excited, high-pitched 11-year-old Pakistani boy's voice",
 "mithu": "in a squeaky, squawking cartoon parrot voice",
 "nusrat": "in a loud, tearful, dramatic Pakistani auntie's voice",
 "karim": "in a nervous, breathless middle-aged Pakistani man's voice",
 "rukhsana": "in a shrill, offended, dramatic Pakistani auntie's voice",
 "bilal": "in a shaky, shy teenage Pakistani boy's voice",
}
KEEP = {
 1: "Keep this exact same character, same face, same hair, same clothes and colours.",
 2: "Keep these exact same characters, same faces, same clothes and colours.",
}
SHOP = "inside a small colourful cloth shop in an old Pakistani bazaar, shelves of bright fabric bolts, hanging dupattas, a long wooden counter"
STALL = "at a small roadside tea stall in an old Pakistani bazaar lane, a steel kettle on a gas stove, glass tea cups, a wooden bench"
# id, ref (None = no ref, else name or a+b lineup), frame scene, clip action, who, roman, urdu, seconds, sound
S = [
 ("o01", "nusrat", f"close-up, a plump auntie in a magenta shalwar kameez opens a small empty red velvet ring box over the wooden counter, shocked face, {SHOP}", "She opens the small red velvet box, sees it is empty, her eyes go wide and she gasps.", None, "", "", 4, "a sharp gasp, bazaar murmur"),
 ("o02", "nusrat", f"medium shot, the auntie stands in the shop doorway facing the busy bazaar, both hands on her cheeks, mouth wide open, shoppers in the background turning to look", "She cries out loudly to the whole bazaar, shoppers turn their heads.", "nusrat", "Haaye! Meri beti ki angoothi chori ho gayi!", "ہائے! میری بیٹی کی انگوٹھی چوری ہو گئی!", 5, "busy bazaar crowd"),
 ("t01", "bashir", f"a tea seller with a big white moustache and orange waistcoat pours tea from a steel kettle held high into a small glass cup in a long golden arc, a green parrot on a wooden perch beside him, {STALL}", "He pours tea in a long, steady golden arc from high up into the small glass without spilling a drop, calm and smiling.", None, "", "", 4, "tea pouring, gentle bazaar ambience"),
 ("t02", "mithu", f"close-up of the green parrot on its wooden perch at the tea stall, wings half open, {STALL}", "The parrot flaps its wings and squawks.", "mithu", "Chor! Chor!", "چور! چور!", 3, "wings flapping"),
 ("t03", "pappu", f"a skinny boy in a red cap has just skidded his bicycle to a stop at the front of the tea stall, out of breath, pointing back down the lane, glass cups rattling, {STALL}", "The boy stays at the front of the tea stall, out of breath, waving one arm, and shouts urgently. The camera stays on him the whole time.", "pappu", "Chacha! Kapre wali dukaan mein chori ho gayi!", "چاچا! کپڑے والی دکان میں چوری ہو گئی!", 5, "bicycle bell, cups rattling"),
 ("t04", "bashir", f"close-up of the tea seller with the big white moustache holding a small glass of tea near his lips, calm knowing smile, {STALL}", "He takes a slow sip of tea, lowers the glass and speaks calmly with a small smile.", "bashir", "Pehle chai... phir sach.", "پہلے چائے... پھر سچ۔", 4, "quiet bazaar"),
 ("s01", "bashir+pappu", f"wide shot, the moustached tea seller and the boy in the red cap with a green parrot on his shoulder walk into the shop, a small crowd at the door, {SHOP}", "The tea seller and the boy step forward inside the shop, looking around curiously. The camera stays inside the shop on these two the whole time.", None, "", "", 4, "shop bell, murmuring crowd"),
 ("s02", "nusrat", f"medium close-up, the auntie in magenta crying at the wooden counter, holding up an empty open red velvet ring box toward the viewer, the box is empty inside, no ring anywhere, {SHOP}", "She sobs and points at the empty velvet tray on the counter.", "nusrat", "Abhi yahin counter pe rakhi thi, Bashir bhai!", "ابھی یہیں کاؤنٹر پہ رکھی تھی، بشیر بھائی!", 5, "sniffling"),
 ("s03", "karim", f"medium shot, the chubby shopkeeper behind the counter wiping sweat off his forehead with a handkerchief, {SHOP}", "He nervously wipes the sweat off his forehead and protests.", "karim", "Meri dukaan mein aaj tak chori nahi hui!", "میری دکان میں آج تک چوری نہیں ہوئی!", 5, "fan whirring"),
 ("s04", "rukhsana", f"medium shot, the aunty in purple clutches her huge brown handbag to her chest, eyes darting sideways suspiciously, {SHOP}", "She hugs her big handbag tighter and glances left and right.", None, "", "", 3, "a nervous hum"),
 ("s05", "bilal", f"full shot, the shy teenage delivery boy with rolled-up shalwar cuffs stacks folded dupattas on a shelf, {SHOP}", "He carefully places a pile of folded dupattas on the shelf and looks back shyly.", None, "", "", 3, "cloth rustling"),
 ("s06", "bholi", f"the small white goat with brown patches and a red ribbon stands between fabric bolts chewing the corner of a pink dupatta, {SHOP}", "The goat chews happily on the pink cloth and blinks innocently.", None, "", "", 3, "a goat bleats"),
 ("c01", "bashir", f"extreme close-up of the tea seller's sharp eyes narrowing under thick white eyebrows above his big white moustache, {SHOP}", "His eyes narrow slowly and look from side to side, thinking.", None, "", "", 3, "a low mysterious hum"),
 ("c02", None, f"{STYLE} Extreme close-up of the torn corner of a pink dupatta lying on a wooden shop counter, loose threads. {VERT}", "Slow push in on the torn pink cloth, a thread moves in a light breeze.", None, "", "", 3, "quiet"),
 ("c03", None, f"{STYLE} Extreme close-up of a huge brown leather handbag lying open on a wooden shop counter, its zip wide open, dark inside. {VERT}", "Slow push in on the open handbag.", None, "", "", 3, "quiet"),
 ("c04", "bholi", f"extreme close-up of the goat's mouth chewing, a tiny shiny gold glint between its teeth, {SHOP}", "The goat chews and a small gold glint sparkles in its mouth.", None, "", "", 3, "chewing"),
 ("c05", "bilal", f"low shot of the teenage delivery boy walking past the counter carrying a bundle of cloth, his rolled-up shalwar cuffs and rubber slippers in the foreground, {SHOP}", "He walks past the camera carrying the cloth; with every step there is a tiny metallic jingle.", None, "", "", 4, "with each footstep a tiny metallic jingle, chhan, chhan"),
 ("c06", "pappu+mithu", f"close-up of the green parrot sitting on the boy's shoulder, the boy in the red cap looking puzzled, {SHOP}", "The parrot bobs its head and squawks, copying a jingling sound.", "mithu", "Chhan! Chhan!", "چھن! چھن!", 3, "quiet shop"),
 ("g01", "pappu", f"the boy in the red cap points dramatically across the shop, eyes wide, {SHOP}", "He points across the shop and shouts excitedly.", "pappu", "Bakri ne kha li! Pakro isay!", "بکری نے کھا لی! پکڑو اسے!", 4, "crowd gasps"),
 ("g02", "bholi", f"action shot, the little goat runs through the shop, rolls of colourful cloth unrolling across the floor, people chasing behind with arms out, {SHOP}", "The goat dashes through the shop, colourful cloth unrolls everywhere, people stumble after it. Fast comedic action.", None, "", "", 5, "chaos, running feet, a goat bleating, crowd shouting"),
 ("g03", "karim", f"the chubby shopkeeper is tangled in a long roll of pink cloth, losing his balance, arms flailing, {SHOP}", "He spins, gets wrapped in the pink cloth and falls on his bottom. Slapstick comedy.", None, "", "", 4, "a comic thud, crowd laughing"),
 ("g04", "bholi", f"the cornered goat in the corner of the shop coughing, a shiny gold toffee wrapper flying out of its mouth, {SHOP}", "The goat coughs and spits out a shiny gold toffee wrapper that flutters down.", None, "", "", 4, "a goat cough, the crowd groans: oh hooo"),
 ("g05", "pappu", f"the boy in the red cap holds up a crumpled shiny gold toffee wrapper, disappointed face, {SHOP}", "He holds up the gold wrapper and looks at it, disappointed.", "pappu", "Yeh toh toffee ka kaghaz hai!", "یہ تو ٹافی کا کاغذ ہے!", 4, "a sad trombone feeling, crowd murmurs"),
 ("r01", "nusrat", f"the auntie in magenta spins around and points accusingly to the side, angry eyebrows, {SHOP}", "She turns sharply and points, accusing.", "nusrat", "Rukhsana! Tumhara bag khula kyun hai?", "رخسانہ! تمہارا بیگ کھلا کیوں ہے؟", 4, "crowd gasps"),
 ("r02", "rukhsana", f"the aunty in purple, outraged, lifting her huge brown handbag high and turning it upside down over the counter, {SHOP}", "She lifts her bag high, deeply offended, and starts tipping it over.", "rukhsana", "Main shareef aurat hoon! Lo, dekh lo!", "میں شریف عورت ہوں! لو، دیکھ لو!", 5, "crowd murmurs"),
 ("r03", None, f"{STYLE} Close-up of a wooden shop counter piled with things tipped out of a handbag: a whole green cabbage, three plastic combs, a TV remote, a steel lunchbox, tissues, keys, no ring. {VERT}", "Things keep tumbling onto the counter, and last of all a whole cabbage rolls out and wobbles.", None, "", "", 4, "things clattering, a heavy thump, the crowd laughs"),
 ("r04", "pappu", f"the boy in the red cap scratching his head, staring at a pile of odd things on the counter, {SHOP}", "He scratches his head, amazed, and says it.", "pappu", "Is mein toh poora bazaar hai!", "اس میں تو پورا بازار ہے!", 4, "crowd laughs"),
 ("p01", "bashir", f"extreme close-up of the tea seller's eyes under thick white eyebrows, a sly smile starting under his big white moustache, {SHOP}", "Everything stops; his eyes slowly turn toward the camera and his moustache lifts in a sly smile.", None, "", "", 4, "a low dramatic drone"),
 ("v01", "bashir+bilal", f"the moustached tea seller hands a small glass of tea to the shy teenage delivery boy with rolled-up shalwar cuffs, {SHOP}", "He hands the glass of tea to the boy with a friendly smile and speaks.", "bashir", "Bilal beta, chai piyo, aur ek chhalaang lagao.", "بلال بیٹا، چائے پیو، اور ایک چھلانگ لگاؤ۔", 5, "quiet"),
 ("v02", "bilal", f"the teenage delivery boy jumps in the air in the middle of the shop, puzzled, a small gold ring falling out of his rolled-up shalwar cuff, {SHOP}", "He jumps up in the air, and a small gold ring drops out of his rolled-up shalwar cuff.", None, "", "", 4, "a jump, then a tiny metallic clink"),
 ("v03", None, f"{STYLE} Extreme close-up of a small gold ring with a red stone spinning on a wooden floor, light sparkling off it. {VERT}", "The gold ring spins on the floor, wobbles and settles, sparkling.", None, "", "", 3, "a ring spinning and clinking on wood"),
 ("v04", "bilal", f"the teenage delivery boy holds both hands on his head, completely shocked, {SHOP}", "He grabs his head in shock and stammers.", "bilal", "Yeh... yeh mere paas kaise aayi?", "یہ... یہ میرے پاس کیسے آئی؟", 4, "crowd gasps"),
 ("v05", "bilal", f"flashback, the teenage delivery boy bends down to pick up fallen dupattas next to the counter while a gold ring rolls off the counter edge toward his rolled-up shalwar cuff, {SHOP}", "He bends to pick up the cloth; above him the gold ring rolls off the counter and drops into his rolled-up cuff without him noticing.", None, "", "", 4, "soft rewind whoosh, a tiny clink"),
 ("v06", "bashir", f"the tea seller with the big white moustache wags one finger wisely, smiling, {SHOP}", "He wags his finger and smiles, wise and amused.", "bashir", "Har chamakti cheez chor nahi hoti.", "ہر چمکتی چیز چور نہیں ہوتی۔", 4, "quiet"),
 ("v07", "nusrat+bilal", f"the auntie in magenta happily hugs the shy teenage delivery boy and gives him a pink box of sweets, {SHOP}", "She hugs the boy warmly and presses the sweet box into his hands, blessing him.", "nusrat", "Jeetay raho, beta!", "جیتے رہو بیٹا!", 4, "crowd laughs and claps"),
 ("x01", "bashir+pappu", f"evening, the moustached tea seller and the boy in the red cap stare at a single peacock feather lying on the counter of the tea stall, long shadows, {STALL}", "Both lean closer, staring at the peacock feather; the evening light dims.", None, "", "", 4, "wind, a distant dog barks"),
 ("x02", None, f"{STYLE} Close-up of a dented steel tea kettle and a single blue-green peacock feather on a wooden tea stall counter at dusk, a long dark human shadow falling across them, dramatic lighting. {VERT}", "Slow push in on the kettle and the feather while the shadow slides across.", None, "", "", 4, "a low ominous drone"),
 ("x03", "mithu", f"the green parrot on its perch at the tea stall at dusk, feathers puffed up in fright, eyes huge, {STALL}", "The parrot puffs up in fright and squawks.", "mithu", "Saaya! Saaya!", "سایہ! سایہ!", 3, "wind"),
 ("x04", "bashir", f"dusk at the tea stall, the moustached tea seller's glass of tea tips over in his hand and spills, a tall dark shadow of a man on the wall behind him, {STALL}", "His glass tips and the tea spills as he turns toward the shadow on the wall.", None, "", "", 4, "a glass clinks, a gust of wind"),
]
frames, shots, plan = [], [], []
for sid, ref, scene, action, who, roman, urdu, secs, sound in S:
    fid = "f-" + sid
    if ref is None:
        frames.append({"id": fid, "prompt": scene.replace(STYLE, PROPSTYLE).replace(VERT, "An empty scene with only objects: no people, no faces, no eyes, no characters, no animals. " + VERT), "spaces": "black-forest-labs/FLUX.1-schnell", "size": "1024x1536", "seed": "12"})
    else:
        n = ref.count("+") + 1
        frames.append({"id": fid, "prompt": f"{KEEP[n]} {STYLE} {scene[0].upper() + scene[1:]}. {VERT}",
                       "image": f"{RAW}/refs3d/{ref.replace('+', '-and-')}.png",
                       "spaces": "black-forest-labs/FLUX.1-Kontext-Dev", "seed": "8" if sid == "s02" else "5"})
    speech = (f'Speaking clearly in Urdu {VOICE[who]}, the line is: "{roman}" Natural lip movement matching the words.' if who else "Nobody speaks.")
    shots.append({"id": sid, "prompt": f"{CLIPSTYLE} {action} {speech} Sound: {sound}. No music.",
                  "seconds": str(secs + (1 if who else 0)), "seed": {"g05": "23", "s02": "23", "v06": "23"}.get(sid, "11"), "size": "1024x1536",
                  "image": f"{RAW}/frames3d/{fid}.jpg", "check": bool(who)})
    plan.append({"id": sid, "who": who, "roman": roman, "urdu": urdu})
os.makedirs(REPO, exist_ok=True)
for name, data in (("frames.json", frames), ("shots.json", shots), ("plan.json", plan)):
    json.dump(data, open(f"{REPO}/{name}", "w"), ensure_ascii=False, indent=1)
print(len(S), "shots,", sum(s[7] + (1 if s[4] else 0) for s in S), "s of clips;", sum(1 for s in S if s[4]), "spoken")
