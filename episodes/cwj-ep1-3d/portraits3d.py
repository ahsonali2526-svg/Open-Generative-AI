import json
STYLE = "Character render from a modern 3D animated family feature film, soft rounded stylized proportions, big expressive eyes, smooth subsurface-scattered skin, detailed fabric, warm soft cinematic studio lighting, rich colors, highly detailed."
END = "Full body, standing, facing the viewer, centered, plain soft warm light grey studio background with a gentle floor shadow, single character only. Absolutely no text, no names, no words, no lettering anywhere in the picture."
P = {
 "ref-bashir": "A 3D animated film character: a cheerful Pakistani tea seller in his mid fifties, round friendly clean-shaven face with NO beard, only a very big bushy white handlebar moustache on the upper lip, thick white eyebrows, sharp twinkling dark eyes, short grey hair, a bright orange sleeveless waistcoat worn over a cream shalwar kameez, brown sandals, holding a dented steel tea kettle in one hand.",
 "ref-pappu": "A 3D animated film character: a skinny 11-year-old Pakistani boy with a big gap-toothed grin, an oversized red baseball cap turned slightly sideways, a green t-shirt with one yellow stripe, blue knee-length shorts, scuffed white sneakers, a plaster on one knee.",
 "ref-mithu": "A 3D animated film character: a cartoon parrot with bright green feathers, a curved red beak, a thin black and pink ring around its neck, big round expressive eyes, perched on a small wooden stick.",
 "ref-nusrat": "A 3D animated film character: a plump Pakistani auntie in her late forties, a bright magenta loose shalwar kameez (long tunic over loose trousers, not a saree) with gold embroidery, a magenta dupatta over her head, many gold bangles, worried eyebrows, teary eyes.",
 "ref-karim": "A 3D animated film character: a chubby Pakistani cloth shop owner in his fifties, bald on top with black hair on the sides, a thin black moustache, a white kurta, a yellow measuring tape hanging around his neck, a pen behind his ear, sweaty nervous face.",
 "ref-rukhsana": "A 3D animated film character: a dramatic gossipy Pakistani neighbour aunty in her fifties, a purple shalwar kameez, a purple dupatta, big black sunglasses pushed up on her head, red lipstick, clutching a huge oversized brown leather handbag.",
 "ref-bilal": "A 3D animated film character: a skinny shy 17-year-old Pakistani delivery boy, messy black hair under a faded blue cap, a light grey shalwar kameez, the bottoms of his shalwar rolled up to mid-calf in thick cuffs, rubber slippers, a friendly innocent face.",
 "ref-bholi": "A 3D animated film character: a small cartoon goat, white with brown patches, floppy ears, big mischievous eyes, a red ribbon tied around its neck, standing on four legs.",
}
items = [{"id": k, "prompt": f"{STYLE} {v} {END}", "spaces": "black-forest-labs/FLUX.1-schnell", "size": "1024x1536", "seed": "7"} for k, v in P.items()]
json.dump(items, open("/home/claude/open-generative-ai/episodes/cwj-ep1-3d/portraits.json", "w"), ensure_ascii=False, indent=1)
print(len(items))
