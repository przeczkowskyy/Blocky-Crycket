# -*- coding: utf-8 -*-
"""Opisy arkuszy VFX: umiejętności gracza (czyta je arkusze.py). Gracz stoi po lewej, więc pociski lecą w prawo. Element 7 widać na
potworze (potwory mają różne kształty), a przy umiejętnościach na siebie na kocie. „dla” = klasa kota do polecenia."""
A = {}
NIE = "No characters, no faces, no eyes, no text, no letters, no numbers, no arrow symbols, no frames, no grid lines, no realistic smoke or fog, no blurry glow, no spiky star shapes, no skulls."

# ------------------------------------------------------------------------------------------------ WOJOWNIK
A["gracz_mighty_slash"] = dict(
    aktor="wojownik", um="ciecie", dla="warrior", nazwa="MIGHTY SLASH",
    opis="a giant golden crescent flies out of the weapon and cuts everything on its way in half.",
    e=["The giant crescent: a huge thick crescent of golden light flying to the right, bright white-yellow cutting edge on its right side, orange body, dark red back edge.",
       "The double cut: two thick golden crescents crossing each other like open scissors, white where they meet.",
       "The swing trail: one thick curved band made of four steps of colour from white through yellow and orange to dark red, wide at the right end and thin at the left end.",
       "The gathering: a big wedge-shaped sword tip made of golden light, six chunky square golden sparks flying into it.",
       "The moment of impact: one long diagonal cut mark, white in the middle and golden at the edges, chunky golden wedges flying away from both of its sides.",
       "Debris set, small separate pieces spread apart: four golden wedges, three square sparks, two stone chips, two small golden crescents.",
       "The funny leftover after the hit: a round boulder cut cleanly in two halves, the cut surface glowing golden, the upper half just sliding down.",
       "The mark left on the ground: one long straight deep cut with glowing golden edges, tilted ground slabs on both sides of it."],
    barwy="bright gold, white-yellow edges, deep orange, wine-red shadows")
A["gracz_crushing_blow"] = dict(
    aktor="wojownik", um="miazdzacy_cios", dla="warrior", nazwa="CRUSHING BLOW",
    opis="the hit is as heavy as a falling anvil, it squashes the enemy's armour like a tin can.",
    e=["The giant falling anvil: a huge dark blue iron anvil, tilted to the lower right, its lower edge glowing orange hot.",
       "The armour flying apart: four big curved steel armour plates moving away to the left, right, top and bottom, orange hot broken edges, EMPTY MIDDLE.",
       "The swing trail: one very thick heavy arc like a bent iron bar, dark blue at the left end and glowing orange hot at the right end.",
       "The gathering: a square iron block glowing orange, three thick curved heat bands around it.",
       "The moment of impact: thick ground slabs tilted outwards in a ring, glowing orange cracks between them, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three curved steel plates, two round rivets, two hexagonal iron nuts, three stone chips, two orange sparks.",
       "BROKEN ARMOUR status object: a steel breastplate crumpled like a crushed tin can, three hexagonal iron nuts circling above it.",
       "The mark left on the ground: a deep anvil-shaped print in cracked ground with a glowing orange edge."],
    barwy="dark blue iron, steel grey, glowing orange, a little gold, deep plum shadows")
A["gracz_stone_skin"] = dict(
    aktor="wojownik", um="kamienna_skora", dla="warrior", nazwa="STONE SKIN",
    opis="rough rocks break out of the ground, fly around the hero and stick together into armour.",
    e=["The giant stone armour: a breastplate and two round shoulder pads put together from rough rocks, glowing golden cracks between the rocks, empty inside, nobody wearing it.",
       "The orbit: eight rough rocks of different sizes floating in a tilted ring, EMPTY MIDDLE.",
       "The gathering: three rough rocks breaking out of the ground one after another, clods of earth and grass falling off them.",
       "The locking moment: two rough rocks hitting each other, one thick jagged golden line glowing in the gap between them.",
       "The part that stays around the hero: a belt of six rough rocks with golden cracks floating in a low ring, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: five stone chips, two clods of earth, one tuft of grass, two golden sparks.",
       "The armour takes a hit: one big rough rock with a fresh chip on its right side, three thick golden arcs bouncing off it to the right.",
       "The mark left on the ground: a flat ring of rough paving stones with glowing golden gaps between them, EMPTY MIDDLE."],
    barwy="warm brown-grey rock with light facets, glowing gold cracks, small grass green accent, plum shadows")
A["gracz_wild_claws"] = dict(
    aktor="wojownik", um="dzikie_pazury", dla="warrior", nazwa="WILD CLAWS",
    opis="two giant glowing cat paws scratch the enemy from both sides.",
    e=["The giant scratch: four thick parallel curved red slashes like claw marks, bright white along their middle, running from the upper left to the lower right.",
       "The two paws: two giant chunky cat paws made of red light with long white claws, one coming from the left and one from the right, a wide EMPTY MIDDLE between them.",
       "The swing trail: three thick red bands twisted together, wide at the right end and thin at the left end.",
       "The gathering: a big round cat paw pad print made of red light, four white claws just coming out of its toes.",
       "The moment of impact: two sets of three red slashes crossing each other like a net, chunky red wedges flying outwards.",
       "Debris set, small separate pieces spread apart: four red wedges, three white claw tips, two tufts of brown fur, two red drops.",
       "BLEEDING status object: three short red claw marks side by side with white edges, one thick red drop falling from the lower end of each.",
       "The mark left on the ground: two sets of four deep claw furrows meeting in the middle, glowing red edges."],
    barwy="crimson, hot red-orange, clean white claws, dark wine-red shadows")
A["gracz_shield_bash"] = dict(
    aktor="wojownik", um="cios_tarcza", dla="warrior", nazwa="SHIELD BASH",
    opis="a giant shield of light with a cat paw on it rams the enemy and leaves a big bump.",
    e=["The giant shield: a huge knight's shield turned to the right, royal blue field, thick golden rim, a big golden cat paw print in its middle.",
       "The shield wall: five blue and golden shields standing close together in a half ring, open at the front, EMPTY MIDDLE.",
       "The dash trail: three shield outlines one behind another, each one smaller and thinner towards the left, golden and blue.",
       "The gathering: a blue shield pulled back, two thick curved golden bands behind it, five square golden sparks flying towards it.",
       "The moment of impact: chunky golden and blue wedges flying outwards that together make the outline of a big shield, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three golden wedges, three blue shield pieces, two round golden rivets, two stone chips.",
       "STUN status object: a tall round pink cartoon bump with a small sticking plaster on it, three small blue shields circling around it.",
       "The mark left on the ground: a flat shield-shaped print pressed into cracked ground, two long skid marks in front of it."],
    barwy="royal blue, polished gold, white edges, a small pink accent, indigo shadows")
A["gracz_sky_blade"] = dict(
    aktor="wojownik", um="ostrze_niebios", dla="warrior", nazwa="SKY BLADE",
    opis="the clouds open and a giant winged sword falls from the sky.",
    e=["The giant sword: a huge broad sword of pale blue crystal pointing straight down, a golden guard shaped like two spread wings, a round golden pommel.",
       "The circle of swords: six smaller pale blue swords with golden guards standing in a circle with their tips in the ground, EMPTY MIDDLE.",
       "The fall trail: four thick vertical bars of light, white, sky blue and gold, of different lengths, a few golden feathers between them.",
       "The gathering: a ring of chunky white clouds with a glowing golden hole in the middle, the tip of a blue sword just coming out of the hole.",
       "The moment of impact: tall sky blue wedges of light standing up in a ring, golden feathers flying outwards between them, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three golden feathers, three pale blue crystal pieces, two small white clouds, two golden beads.",
       "BROKEN ARMOUR status object: a round steel shield cut cleanly in two halves, a bright blue glowing line along the cut.",
       "The mark left on the ground: a straight deep slot glowing blue with four broken slabs around it and two golden wing shapes at its sides."],
    barwy="sky blue, white, polished gold, soft violet shadows")
A["gracz_sun_hammer"] = dict(
    aktor="wojownik", um="mlot_swiatla", dla="warrior", nazwa="SUN HAMMER",
    opis="glowing bricks join into a giant hammer that hits the enemy into the ground like a nail.",
    e=["The giant hammer: a huge two-handed hammer tilted to the right, a square head built of glowing golden bricks with white-hot faces, a thick handle wrapped in red cloth.",
       "The hit from above: eight thick golden slabs lifted up around the middle like slices of a cake, white-hot inner edges, EMPTY MIDDLE.",
       "The swing trail: one huge arc made of separate square bricks of light, white and big at the right end, orange and small at the left end.",
       "The gathering: a hammer head being put together, a square block of golden bricks with four more bricks flying towards it.",
       "The moment of impact: golden bricks bouncing upwards and outwards in a ring, small orange flames under them, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four golden bricks, two big iron nails, three orange sparks, one piece of red cloth.",
       "STUN status object: three small golden hammers circling around in a ring, each with a short thick curved motion band behind it.",
       "The mark left on the ground: a deep square hammer print with glowing golden edges, the flat round head of a big iron nail in its middle."],
    barwy="bright gold, white-hot yellow, hot orange, strong red cloth, wine-red shadows")

# ------------------------------------------------------------------------------------------------ ZWIADOWCA
A["gracz_overhead_smash"] = dict(
    aktor="zwiadowca", um="uderzenie_z_gory", dla="scout", nazwa="OVERHEAD SMASH",
    opis="the wind throws the hero high up and the hero falls on the enemy like a blue comet.",
    e=["The giant comet: a huge rounded blue comet falling to the lower right, white front edge, a thick tail made of three ribbons, white, blue and violet.",
       "The wind lift: two thick curved ramps of wind twisting upwards around each other like a double spiral slide, EMPTY MIDDLE.",
       "The jump trail: a high arc of rounded blue blocks, small at the left end and bigger and bigger towards the lower right end.",
       "The gathering: three flat round wind discs squeezed on top of each other, two short thick curls of wind on the sides.",
       "The moment of impact: five thick blue wedges with white edges opening outwards low on the ground like a blooming flower, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four blue wedges, three small curls of wind, two green leaves, two stone chips.",
       "The funny leftover after the hit: a small blue umbrella turned inside out by the wind, one short curl of wind beside it.",
       "The mark left on the ground: a round dent with three curved scratches running out of it in a swirl, light blue edges."],
    barwy="electric blue, sky blue, white, violet, indigo shadows")
A["gracz_poison_arrow"] = dict(
    aktor="zwiadowca", um="zatruta_strzala", dla="scout", nazwa="POISON ARROW",
    opis="an arrow with a glass flask of poison on its tip breaks on the enemy, green poison bubbles up.",
    e=["The giant arrow flying to the right: a thick wooden arrow with a round green glass flask full of bubbling bright green poison in place of the arrowhead, big purple feathers.",
       "The big poison bubble: one huge round bright green bubble with a simple cute cartoon skull shape inside it, four small bubbles around it.",
       "The shot in flight: a wooden arrow with two lines of green drops twisting around it, purple feathers.",
       "The release: a thick green ring of poison bursting open to the right, six drops flying out of it.",
       "The moment of impact: pieces of green glass and thick green poison drops flying outwards in a ring, small purple puffs between them, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: two pieces of green glass, one brown cork, three green drops, three green bubbles, one purple feather.",
       "POISON status object: a big tilted toy thermometer with a round bulb, bright green liquid risen to the top, two green bubbles above it.",
       "The mark left on the ground: a flat bright green puddle with five round bubbles, the broken wooden arrow lying in it."],
    barwy="acid lime green, dark green glass, purple feathers, warm wood, deep indigo shadows",
    nie="No characters, no text, no letters, no numbers, no arrow symbols, no frames, no grid lines, no realistic smoke or fog, no blurry glow, no spiky star shapes.")
A["gracz_focus"] = dict(
    aktor="zwiadowca", um="skupienie", dla="scout", nazwa="FOCUS",
    opis="a golden cat eye opens, a big sight closes around the target, the next hit cannot miss.",
    e=["The giant sight: a big thick golden ring with four thick bars pointing inwards, a small red diamond in the centre, EMPTY MIDDLE around the diamond.",
       "The golden cat eye: one giant almond-shaped golden gem with a narrow vertical dark slit in its middle, thick bright rim.",
       "The gathering: eight small golden diamonds flying in from the left and from the right along two thin curved lines.",
       "The locking moment: four thick golden corner brackets closing around a small red diamond.",
       "The part that stays around the hero: two thin golden rings crossed at different angles, one small red diamond on each ring, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four golden diamonds, three short golden bars, two red diamonds, three round golden sparks.",
       "FOCUS status object: a shiny red apple with one golden dart stuck exactly in its middle, two green leaves.",
       "The mark left on the ground: a flat golden circle with four long marks like a compass, EMPTY MIDDLE."],
    barwy="polished gold, warm amber, white, strong red accents, indigo shadows",
    nie="No characters, no faces, no realistic eyes, no text, no letters, no numbers, no arrow symbols, no frames, no grid lines, no realistic smoke or fog, no blurry glow, no spiky star shapes, no skulls.")
A["gracz_shadow_step"] = dict(
    aktor="zwiadowca", um="krok_cienia", dla="scout", nazwa="SHADOW STEP",
    opis="the cat melts into its own shadow, jumps out behind the enemy and cuts its armour straps.",
    e=["The giant shadow blade: a huge curved dagger made of dark violet shadow with a bright magenta cutting edge, pointing to the right.",
       "The shadow hole: a flat oval hole of dark violet shadow on the ground, eight thick curled tongues of shadow rising around its edge, magenta rim, EMPTY MIDDLE.",
       "The step trail: four dark violet cat paw prints in a row, bigger and bigger towards the right, a small curl of shadow rising from each one.",
       "The gathering: a round swirl of dark violet shadow on the ground with only the tip of a curled cat tail sticking out of it.",
       "The moment of impact: one long thin diagonal magenta cut with thick violet ribbons of shadow curling away from both of its sides.",
       "Debris set, small separate pieces spread apart: three curls of shadow, three magenta wedges, two steel buckles, one piece of leather strap.",
       "BROKEN ARMOUR status object: two cut leather straps with steel buckles hanging loose, one steel plate falling off below them.",
       "The mark left on the ground: a flat dark violet shadow in the shape of a cat with a long curled tail, thin magenta edge."],
    barwy="deep violet, almost black violet, bright magenta edges, lilac highlights, brown leather, indigo shadows")
A["gracz_snare_trap"] = dict(
    aktor="zwiadowca", um="sidla", dla="scout", nazwa="SNARE TRAP",
    opis="a steel trap snaps shut, a rope net closes over the enemy and a heavy ball holds it in place.",
    e=["The giant trap: a big round steel trap lying open on the ground, short rounded teeth around its edge, a golden spring in the centre, a short chain at its side.",
       "The net: a big orange rope net with wide meshes pulled together at the top by a thick knot, standing like a bell around the EMPTY MIDDLE.",
       "The throw: the closed steel trap flying to the right in an arc, an orange rope waving behind it.",
       "The gathering: a thick golden coil spring squeezed between two round steel plates.",
       "The moment the trap shuts: two toothed steel half rings standing up like a closed gate, three thick white snap lines on each side, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three chain links, two pieces of orange rope, one golden spring, two rounded steel teeth, one wooden peg.",
       "SLOW status object: a heavy round black iron ball with a short thick chain and an open steel ankle ring.",
       "The mark left on the ground: a flat loop of orange rope like a lasso, held by four wooden pegs, EMPTY MIDDLE."],
    barwy="steel blue-grey, golden spring, bright orange rope, warm wood, black iron, plum shadows")
A["gracz_shadow_dance"] = dict(
    aktor="zwiadowca", um="taniec_cieni", dla="scout", nazwa="SHADOW DANCE",
    opis="the cat splits into three shadows that dance around the enemy and cut from every side.",
    e=["The dance: three flat dark violet cat-shaped shadows without faces jumping one after another in a circle, thin magenta edges, long tails, EMPTY MIDDLE.",
       "The ball of cuts: nine long thin curved magenta slashes together making the shape of a big round cage, EMPTY MIDDLE.",
       "One shadow leaping: a flat dark violet cat-shaped shadow without a face stretched long in a jump to the right, a ribbon-like tail behind it.",
       "The gathering: one dark violet puddle of shadow with three pairs of pointed cat ears just coming out of it.",
       "The finale: thick violet ribbons bursting outwards like an open hand fan all around, magenta wedges between them, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three magenta wedges, three curls of shadow, two small golden cat bells, two pieces of violet ribbon.",
       "BLEEDING status object: a crimson ribbon wound twice around in a loose ring like a bandage with one loose end, three thick red drops falling from it.",
       "The mark left on the ground: a ring of ten dark violet cat paw prints running in a circle, EMPTY MIDDLE."],
    barwy="deep violet, almost black violet, bright magenta, lilac, crimson and small golden accents, indigo shadows")
A["gracz_arrow_storm"] = dict(
    aktor="zwiadowca", um="ulewa_strzal", dla="scout", nazwa="ARROW STORM",
    opis="a whole flock of arrows falls from the sky and turns the ground into a forest of arrows.",
    e=["The giant flock: ten thick wooden arrows with colourful feathers falling together to the lower right in the shape of a wedge, like a flock of birds.",
       "The arrow forest: ten arrows stuck in the ground at different angles in a circle, big teal, yellow and red feathers up in the air, EMPTY MIDDLE.",
       "One falling arrow up close: a thick wooden arrow pointing to the lower right, a green glowing arrowhead, big teal feathers, a green ribbon trail.",
       "The release: seven arrows starting upwards from one point like an open fan.",
       "The opening in the sky: a wide flat ring of lime green light seen from below, many arrow tips poking out of it downwards.",
       "Debris set, small separate pieces spread apart: two broken arrows, three feathers in teal, yellow and red, two green arrowheads, two green drops.",
       "POISON and SLOW status object: a big round red pincushion like a tomato with four small arrows stuck in it, two green drops falling below it.",
       "The mark left on the ground: a flat round lime green pool with nine small round holes arranged in rings."],
    barwy="warm wood, teal, sunny yellow and red feathers, lime green, deep violet shadows")

# ------------------------------------------------------------------------------------------------ MAG
A["gracz_fireball"] = dict(
    aktor="mag", um="kula_ognia", dla="mage", nazwa="FIREBALL",
    opis="a huge ball of fire flies at the enemy and bursts into puffs of flame.",
    e=["The giant fireball: a huge round ball of fire flying to the right, cream-yellow core, bright orange body, four thick curled flame tongues trailing to the left.",
       "The explosion: a big thick ring of round puffs like a cauliflower, cream and yellow inside, orange and red outside, plum-coloured smoke puffs at the edge, EMPTY MIDDLE.",
       "The shot in flight: a smaller fireball with two curled flame tongues and three plum smoke puffs behind it, flying to the right.",
       "The gathering: three thick comma-shaped flames circling around a small glowing ball.",
       "The moment of impact: eight thick flame tongues opening outwards from a low ring like the petals of a flower, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four small flames, three lumps of charcoal with glowing cracks, two plum smoke puffs, three orange sparks.",
       "BURNING status object: a toasted marshmallow on a wooden stick with a small bright flame on top of it.",
       "The mark left on the ground: a flat round dark scorched spot with a glowing orange wavy edge and four tiny flames on it."],
    barwy="cream yellow, bright orange, strong red, plum smoke, wine-red shadows")
A["gracz_ice_bolt"] = dict(
    aktor="mag", um="lodowy_pocisk", dla="mage", nazwa="ICE BOLT",
    opis="a giant ice drill bores into the enemy, ice crystals grow out of the ground and freeze its feet.",
    e=["The giant ice drill: a huge pointed ice crystal twisted like a drill, flying to the right, clear cyan with thick white edges.",
       "The ice flower: seven tall six-sided ice crystals growing out of the ground in a circle, leaning outwards like petals, EMPTY MIDDLE.",
       "The shot in flight: a smaller twisted ice crystal flying to the right, a ribbon of pale blue frost and four small ice cubes behind it.",
       "The gathering: a small ice crystal in the middle of two thin tilted ice rings, five small snow cubes flying into it.",
       "The moment of impact: big flat triangular plates of ice with white edges flying outwards in a ring, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four pieces of cyan ice, three small ice cubes, two snowballs, one chunky six-sided snow crystal.",
       "SLOW status object: a pair of big heavy boots made of clear cyan ice with a little snow on top.",
       "The mark left on the ground: a flat round sheet of ice with a pattern of six thick blunt arms like a snow crystal."],
    barwy="clear cyan, ice blue, white, a touch of violet, indigo shadows")
A["gracz_barrier"] = dict(
    aktor="mag", um="bariera", dla="mage", nazwa="BARRIER",
    opis="hexagonal tiles of light fly up and join into a honeycomb dome around the hero.",
    e=["The giant dome: a big half-round dome built of large hexagonal tiles of clear blue light with bright white edges, see-through, one tile missing at the front.",
       "The tiles in the air: eight big hexagonal blue tiles floating in a circle with gaps between them, EMPTY MIDDLE.",
       "The gathering: six hexagonal tiles rising from the ground one above another like a spiral staircase.",
       "The locking moment: three hexagonal tiles joining like a honeycomb, bright white lines where they touch.",
       "The part that stays around the hero: a thin blue ring lying flat in the air with four small hexagonal tiles standing on it, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three broken pieces of hexagonal tiles, two small whole hexagons, three small cubes of light.",
       "The dome takes a hit: seven hexagonal tiles like a piece of honeycomb, the middle one pushed in and cracked, one thick white ring around it.",
       "The mark left on the ground: a flat honeycomb floor of thick glowing blue outlines, EMPTY MIDDLE."],
    barwy="azure and sky blue, bright white edges, small violet accents, indigo shadows")
A["gracz_dark_curse"] = dict(
    aktor="mag", um="klatwa", dla="mage", nazwa="DARK CURSE",
    opis="a cursed magic mirror breaks over the enemy, green fire burns in every piece.",
    e=["The giant cursed mirror: a big oval mirror in a thick curly dark violet frame, a wide crack across the glass, bright green fire burning behind the glass.",
       "The mirror pieces: seven big silver-violet mirror pieces floating in a circle, a small green flame reflected in each one, EMPTY MIDDLE.",
       "The curse in flight: one bright green flame with a dark violet core flying to the right, three small mirror pieces behind it.",
       "The gathering: an empty curly dark violet mirror frame, three comma-shaped green flames flying into it.",
       "The moment of impact: big mirror pieces bursting outwards in a ring with thick green flames between them, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four mirror pieces, two curly pieces of violet frame, two small green flames, two violet drops.",
       "POISON and BURNING status object: one pointed mirror piece standing upright with a small bright green flame on its top, two violet drops falling from its lower tip.",
       "The mark left on the ground: a flat round broken mirror, green light glowing in all of its cracks, dark violet edge."],
    barwy="dark violet, silver-lilac mirror glass, bright poison green fire, almost black violet, indigo shadows")
A["gracz_chain_lightning"] = dict(
    aktor="mag", um="lancuch_blyskawic", dla="mage", nazwa="CHAIN LIGHTNING",
    opis="a lightning bolt jumps between electric balls around the enemy and makes its hair stand up.",
    e=["The giant bolt: a huge chunky zigzag lightning bolt striking from the upper left to the lower right, white core, bright yellow body, violet edge.",
       "The chain: three glowing electric balls standing in a triangle, joined by thick yellow zigzag bolts, EMPTY MIDDLE.",
       "The shot in flight: one round electric ball flying to the right, three short thick zigzag bolts behind it.",
       "The gathering: a copper coil tower with a round golden ball on top, two thick zigzag bolts jumping from the ball.",
       "The moment of impact: eight thick yellow zigzag bolts running outwards along the ground from a low ring, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: four short yellow zigzag pieces, two copper rings, one light bulb, three round violet sparks.",
       "STUN status object: a big round fluffy violet hairdo standing up from electricity like a dandelion ball, three small yellow zigzags around it, no face.",
       "The mark left on the ground: flat branching zigzag lines running out from the centre, glowing yellow with violet edges."],
    barwy="electric yellow, white, vivid violet, copper orange, indigo shadows")
A["gracz_black_hole"] = dict(
    aktor="mag", um="czarna_dziura", dla="mage", nazwa="BLACK HOLE",
    opis="a black hole opens above the enemy, pulls in everything around and bursts.",
    e=["The giant black hole: a huge almost black violet ball with a wide thick tilted glowing ring around it like a planet, the ring orange inside and magenta outside.",
       "The whirl: three thick glowing spiral arms, orange and magenta, turning around an EMPTY MIDDLE.",
       "The shot in flight: a small almost black ball with a thin orange ring flying to the right, four stones pulled along behind it.",
       "The pull: a small almost black ball in the middle, six things flying into it from all sides and stretched towards it: two stones, a wooden plank, a tuft of grass, an old boot and a bucket.",
       "The burst: one thick glowing orange and magenta ring exploding outwards with dark violet wedges around it, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: three tiny round planets in different colours, three dark stones with glowing cracks, two curved pieces of the orange ring.",
       "BURNING status object: a small round dark planet with glowing orange cracks, a small flame on its top and a thin tilted ring around it.",
       "The mark left on the ground: a flat round almost black violet hole with one glowing orange spiral around its edge."],
    barwy="almost black violet, hot magenta, glowing orange, lilac highlights, indigo shadows")
A["gracz_falling_star"] = dict(
    aktor="mag", um="spadajaca_gwiazda", dla="mage", nazwa="FALLING STAR",
    opis="a giant friendly star falls from the sky, leaves a star-shaped crater and makes the enemy slow as a snail.",
    e=["The giant star: a huge chunky golden five-pointed star with rounded corners, like a Christmas tree decoration, falling to the lower right, a wide ribbon tail of three stripes, pink, violet and sky blue.",
       "The star crown: five chunky golden star corners standing in a ring like a king's crown, sky blue facets on the inside, EMPTY MIDDLE.",
       "The shot in flight: one small chunky star flying in a high arc to the right, five smaller rounded stars in pink, yellow and blue behind it.",
       "The gathering: seven small round stars joined with thin light lines like a star constellation in the shape of a cat paw print.",
       "The moment of impact: one big star-shaped frame with rounded corners spreading outwards, striped pink, yellow and blue, EMPTY MIDDLE.",
       "Debris set, small separate pieces spread apart: five small chunky rounded stars in yellow, pink and blue, two pastel crystals, one small crescent moon.",
       "SLOW status object: a big round snail shell with pastel pink, yellow and blue stripes, two small rounded stars circling around it, no snail.",
       "The mark left on the ground: a flat star-shaped crater with rounded corners and a glowing golden edge."],
    barwy="golden yellow, candy pink, sky blue, violet, white, indigo shadows",
    nie="No characters, no faces, no eyes, no text, no letters, no numbers, no arrow symbols, no frames, no grid lines, no realistic smoke or fog, no blurry glow, no thin spiky star shapes, no skulls.")
