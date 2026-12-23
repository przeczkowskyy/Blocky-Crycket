# -*- coding: utf-8 -*-
"""Opisy arkuszy VFX: Las i Bagno (czyta je arkusze.py)."""
A = {}

# ------------------------------------------------------------------------------------------------ LAS
A["las_trunk_slam"] = dict(
    aktor="lesny_troll", um="ogluszajace_uderzenie", zdj="views_01", kto="a forest troll with a wooden club",
    bierz="the bark texture made of flat brown slabs and the small red mushrooms with white dots", nazwa="TRUNK SLAM",
    opis="a giant tree trunk slams down like a rubber stamp and prints its tree rings on the ground.",
    e=["The giant falling trunk: a short, very thick log tilted down towards the lower left, dark bark slabs on its side, its big round cut end with thick cream and orange tree rings facing the viewer.",
       "The stamped print standing on the ground: a wide low ring of broken bark slabs leaning outwards like an open crown, and inside it a flat disc of thick cream and orange tree rings, nothing standing in the EMPTY MIDDLE.",
       "The swing trail: one thick curved arc made of overlapping bark slabs with a glowing orange inner edge, wide at the left end and thin at the right end.",
       "The gathering: a round wooden club head with four big bark chips and three autumn leaves circling around it on a curved path.",
       "The moment of impact: a ring of big chunky wood splinters flying outwards and upwards, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three thick wood splinters, two bark plates, two acorns, two small red mushrooms with white dots, one round slice of a branch with tree rings.",
       "STUN status object: a crooked bird nest of thick twigs worn like a hat, with three speckled cream eggs wobbling in it and one feather above.",
       "The mark left on the ground: a big flat tree-ring print, cream and orange circles, with a few wide cracks and small tufts of moss at its edge."],
    barwy="honey orange wood, cream tree rings, chocolate brown bark, deep plum edges and shadows, small red mushroom accents")
A["las_root_grip"] = dict(
    aktor="straznik_lasu", um="uscisk_korzeni", zdj="views_02", kto="a stone forest guardian with wooden arms and an emerald crystal in its chest",
    bierz="the reddish brown wood of its arms and legs and the glowing emerald crystal", nazwa="ROOT GRIP",
    opis="giant roots burst out of the ground, close around the enemy like the fingers of a wooden hand and hold it.",
    e=["The open root hand: five thick twisted roots rising from the ground in a circle, curved like the fingers of an open hand, pointed tips bending outwards, EMPTY MIDDLE.",
       "The closed root hand: the same five thick roots bent inwards, their tips meeting high above around one big faceted emerald crystal, wide gaps between the roots, EMPTY MIDDLE.",
       "The root travelling through the ground: a row of three raised earth mounds getting bigger towards the left, a thick root loop sticking out of the middle one, its tip coming out at the front.",
       "The gathering: a big emerald crystal with four short curling roots and four small leaves flying towards it.",
       "The moment the ground breaks: six thick slabs of brown earth with grass on top, tilted outwards around a round hole, root tips just coming out at the edges, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three clods of earth, three short pieces of twisted root, three leaves, three emerald shards.",
       "STUN status object: a loose ring braided from two thick roots, like a wreath, with one big pink flower and two green leaves on its front.",
       "The mark left on the ground: flat roots spreading out from the centre in all directions like branches, with moss patches and five small pink flowers between them."],
    barwy="reddish brown roots with lighter orange facets, bright emerald crystal, pink flowers, fresh green leaves, deep plum shadows")

# ------------------------------------------------------------------------------------------------ BAGNO
A["bagno_belly_flop"] = dict(
    aktor="rechotek", um="uderzenie_z_gory", zdj="views_03", kto="a wide flat green frog",
    bierz="its webbed feet and its wide flat body shape", nazwa="BELLY FLOP",
    opis="the frog jumps high and lands flat on its belly, a huge splash of swamp water flies up around the enemy.",
    e=["The giant splash: a ring of eight thick curved tongues of turquoise water bending outwards, a round white foam ball on every tip, EMPTY MIDDLE.",
       "The rolling ring wave: a low, wide, round wave of turquoise water with a white foam edge, three green lily pads and one pink water lily riding on it, EMPTY MIDDLE.",
       "The jump trail: a high curved arc of big water drops getting smaller, with two lily pads flying behind, falling towards the lower left.",
       "The gathering croak: a big round cream-yellow air balloon like a frog throat, with three thick curved sound arcs on each side.",
       "The moment of impact: a wide flat pancake of water squashed on the ground, thick low tongues of water shooting out sideways to the left and right, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four chunky water drops, two green lily pads with a notch, one pink water lily, two foam bubbles, one cattail.",
       "The funny leftover after the hit: one big wet lily pad lying askew like a hat, with a pink water lily on top and three thick water drops hanging from its edge.",
       "The mark left on the ground: a flat turquoise puddle in the shape of a frog lying flat with four webbed feet spread out, a white foam rim, no face."],
    barwy="bright turquoise and aqua water, white foam, lime green lily pads, pink flowers, deep teal and plum shadows")
A["bagno_bubble_shield"] = dict(
    aktor="bulgotnik", um="bariera", zdj="views_04", kto="a swamp hermit with a round bubble head and a crooked staff",
    bierz="the smooth mint green bubbles on its back and the hook of its staff", nazwa="BUBBLE SHIELD",
    opis="the monster blows a giant soap bubble around itself and hits bounce off it.",
    e=["The giant soap bubble: one big round bubble built from large curved facets, pale mint and aqua, with pink and lilac shiny patches, a thick bright rim and two big white highlights, the middle clear and see-through.",
       "The same big bubble with six smaller shiny bubbles circling around it on a tilted path.",
       "The gathering: ten small and medium bubbles rising in a spiral, small at the bottom, bigger at the top.",
       "The blowing moment: a crooked wooden wand with a round hoop at the end, a stretched soap film coming out of the hoop and swelling into a big oval bubble.",
       "The part that stays around the monster: a low ring of eight medium shiny bubbles, like a collar, EMPTY MIDDLE.",
       "The bubble pops: six big curved pieces of the bubble shell flying outwards and small round drops between them, EMPTY MIDDLE.",
       "The bubble takes a hit: a big bubble pushed in on its left side, with three thick wobbling ripple rings around the dent.",
       "The mark left on the ground: a round wet ring of white foam bubbles of different sizes, EMPTY MIDDLE."],
    barwy="pale mint, aqua, soft pink and lilac shine, white highlights, deep teal outlines and shadows")
A["bagno_will_o_wisps"] = dict(
    aktor="bulgotnik", um="chmura_zarodnikow", zdj="views_04", kto="a swamp hermit with a crooked staff and a glowing lamp",
    bierz="the glowing yellow lamp at the end of its crooked staff", nazwa="WILL-O'-WISPS",
    opis="three ghostly swamp lights fly out of the lamp, dance around the enemy and poison it.",
    e=["The dance of the lights: three big teardrop-shaped ghost flames of different sizes circling around an EMPTY MIDDLE, each with a curled tip and a short tail pointing the same way.",
       "One ghost flame up close: a fat teardrop flame with a curled tip, a pale yellow core and two simple dark oval eyes, nothing else on it.",
       "One ghost flame in flight towards the lower left, followed by a long wavy tail of five smaller and smaller flame drops.",
       "The release: an old lamp with a crooked wooden handle and a small open door, three small ghost flames bursting out of the door.",
       "The moment of impact: a low ring of ghost fire, eight thick flame tongues curling inwards, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four small flame drops, three glowing yellow-green bubbles, two reed stalks, one small lamp glass.",
       "POISON status object: one small drooping yellow-green ghost flame with two dark oval eyes, thick drops of poison falling from it, two bubbles beside it.",
       "The mark left on the ground: a flat dark teal puddle with seven tiny ghost flames standing in a circle around it like candles."],
    barwy="glowing aqua and teal flames, pale yellow cores, yellow-green poison accents, deep indigo edges and shadows",
    nie="No characters, no mouths, no text, no letters, no numbers, no arrow symbols, no frames, no grid lines, no realistic smoke or fog, no blurry glow, no spiky star shapes, no skulls.")
A["bagno_log_chomp"] = dict(
    aktor="klodoklap", um="miazdzacy_cios", zdj="views_05", kto="a crocodile made of a hollow log",
    bierz="its log body with square tree rings at the end and its big ivory teeth", nazwa="LOG CHOMP",
    opis="giant jaws made of a split hollow log snap shut on the enemy and bite a piece out of its armour.",
    e=["The giant open jaws, side view: two long halves of a split log opened wide like a crocodile mouth, tree rings on the front ends, a row of big ivory peg teeth on each half, a wide EMPTY MIDDLE between them.",
       "The same jaws just closing from above and below: the upper half high above, the lower half flat on the ground, ivory teeth almost meeting, wide gaps between the teeth, EMPTY MIDDLE.",
       "The lunge trail: a thick low arc of dark swamp water with bark slabs and three bubbles in it, wide at the left end, thin at the right end.",
       "The gathering: two curved rows of big ivory teeth rising out of the ground, facing each other like an open trap, EMPTY MIDDLE.",
       "The moment of the bite: wood splinters and four big ivory teeth flying outwards in a ring, two thick curved snap lines above and below, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three ivory teeth, three wood splinters, two bark plates, one small red-orange mushroom, one moss tuft.",
       "BROKEN ARMOUR status object: a round metal shield with a huge bite taken out of its upper right side, tooth marks along the bite, one ivory tooth stuck in it.",
       "The mark left on the ground: two curved rows of deep tooth holes facing each other like a bite print, with cracks between them."],
    barwy="dark chocolate bark, honey coloured cut wood, ivory teeth, steel grey shield, red-orange mushroom accent, deep teal and plum shadows")
A["bagno_chimney_smoke"] = dict(
    aktor="ropucha_z_chatka", um="chmura_zarodnikow", zdj="views_06", kto="a toad carrying a wooden hut with a stone chimney",
    bierz="the stone chimney with its round smoke puffs", nazwa="CHIMNEY SMOKE",
    opis="a fat snake of soot shoots out of the chimney, winds around the enemy and chokes it.",
    e=["The giant smoke snake: a thick rope of big round soot puffs winding upwards in a spiral around an EMPTY MIDDLE, two full turns, thick at the bottom and thin at the top, glowing orange embers between the puffs.",
       "One giant smoke ring: a fat round ring made of soot puffs, tilted, with glowing orange embers on its inner side, EMPTY MIDDLE.",
       "The flying smoke: a big round dark puff with a glowing orange core, flying towards the lower left, followed by a wavy tail of six smaller and smaller puffs.",
       "The release: a short square stone chimney with a burst of four soot puffs and six sparks shooting out of the top, its flat stone lid flying up.",
       "The moment of impact: soot puffs bursting outwards low above the ground in a ring, orange embers flying up, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three lumps of coal with glowing orange cracks, two small soot puffs, four sparks, one chimney brick.",
       "POISON status object: a small crooked black iron cauldron, tilted, thick yellow-green brew running over its rim in fat drops, two bubbles above it.",
       "The mark left on the ground: a flat round soot stain with a ring of coal lumps and glowing orange embers around it."],
    barwy="slate violet smoke with pale lilac highlights, glowing orange embers, yellow-green brew accents, dark iron, deep plum shadows")
A["bagno_house_drop"] = dict(
    aktor="ropucha_z_chatka", um="uderzenie_z_gory", zdj="views_06", kto="a toad carrying a wooden hut with a stone chimney",
    bierz="the wooden plank hut with its steep shingle roof, glowing yellow window and stone chimney", nazwa="HOUSE DROP",
    opis="the whole hut falls on the enemy, its four walls fall open like a cardboard box and the roof bounces off.",
    e=["The falling hut: the small wooden plank hut tilted to the lower left, seen a little from below, steep dark shingle roof, one glowing yellow window, stone chimney, two shingles coming loose.",
       "The hut fallen open: four plank walls lying flat on the ground, pointing outwards like an unfolded box, one with a door, one with a yellow window, the roof hanging high above in the air, EMPTY MIDDLE.",
       "The fall trail: a column of falling shingles and planks, dense at the bottom and thinner towards the top.",
       "The gathering: the shingle roof jumping up from the walls, three round smoke puffs coming out of the chimney.",
       "The moment of impact: planks and shingles flying outwards in a ring with low round dust puffs between them, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three planks, three shingles, one small window with four glowing yellow panes, one plank door, two chimney bricks.",
       "The funny leftover after the hit: a small crooked shingle roof worn like a hat, with a tiny stone chimney and one round smoke puff.",
       "The mark left on the ground: a square print of a house floor with wide cracks and three broken planks lying on it."],
    barwy="warm orange-brown planks, dark reddish shingles, glowing yellow windows, grey-violet stone, deep plum and teal shadows")
A["bagno_mud_wave"] = dict(
    aktor="straznik_topieli", um="ogluszajace_uderzenie", zdj="views_07", kto="a tall swamp guardian made of dark planks and reeds",
    bierz="the cattails on its back and its dark wet wood", nazwa="MUD WAVE",
    opis="the guardian hits the ground and a wall of thick mud with reeds rises and crashes over the enemy.",
    e=["The giant mud wave, side view: a tall thick wall of mud curling over at the top like a surf wave towards the left, big glossy facets, three cattails and one broken plank sticking out of its back.",
       "The same mud wave from the front: a horseshoe-shaped wall of mud, high at the back and low at both ends, wrapped around an EMPTY MIDDLE.",
       "The mud rolling along the ground: a long low ridge of mud with a rounded head at the left end and four mud bubbles on its back.",
       "The gathering: a ring of seven mud bubbles of different sizes growing out of the ground, two of them just popping, EMPTY MIDDLE.",
       "The moment of impact: four thick columns of mud shooting up in a circle, round blobs at their tops, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four mud blobs, two cattails, two reed leaves, one broken plank, one old boot covered in mud.",
       "STUN status object: a lopsided blob of mud like a melted cap, two cattails sticking out of it like antennae, three mud bubbles floating above.",
       "The mark left on the ground: a round mud puddle with three thick ripple rings and reed leaves at its edge."],
    barwy="warm chocolate and caramel mud with glossy light highlights, olive green reeds, brown cattails, pale yellow accents, deep teal and plum shadows")
