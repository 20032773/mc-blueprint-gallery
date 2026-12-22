import json
import zipfile
from collections import Counter

CREATE_JAR = r'C:\Users\k0983\AppData\Roaming\ATLauncher\instances\AlltheMonsATMons\mods\create-1.21.1-6.0.10.jar'
MANIFEST_PATH = r'd:\ai agent\MC\public\textures\manifest.json'

with zipfile.ZipFile(CREATE_JAR) as zf:
    CREATE_BLOCKS = {
        n.split('/')[-1].replace('.json', '')
        for n in zf.namelist()
        if n.startswith('assets/create/blockstates/') and n.endswith('.json')
    }

with open(MANIFEST_PATH, 'r', encoding='utf-8') as f:
    TEXTURE_MANIFEST = json.load(f)

# Dimensions: 5 wide x 6 tall x 38 long (3-car Compact Dark Create × Light-Tech Panoramic Train)
#   Car 1 (Dark 270° Panorama Lead Car)   : Z = 0..11  (12 blocks)
#   Coupling Air Gap 1                    : Z = 12     (100% open air for Super Glue)
#   Car 2 (Dark Scenic Observation Coach) : Z = 13..24 (12 blocks)
#   Coupling Air Gap 2                    : Z = 25     (100% open air for Super Glue)
#   Car 3 (Dark 270° Panorama Rear Car)   : Z = 26..37 (12 blocks)
# Center Y=0 (X=1..3) is 100% open air so pasting over placed Train Bogeys & tracks is collision-free!
SX, SY, SZ = 5, 6, 38
SKIRT_KEEP_Z = {5, 6, 18, 19, 31, 32}

grid = {}


def setb(x, y, z, name, props=None):
    if 0 <= x < SX and 0 <= y < SY and 0 <= z < SZ:
        if name.startswith('create:'):
            bid = name.split(':', 1)[1]
            if bid not in CREATE_BLOCKS:
                raise ValueError(f'Invalid Create block ID: {name}')
        if name != 'minecraft:air' and name not in TEXTURE_MANIFEST:
            raise ValueError(f'Block missing from textures/manifest.json: {name}')
        if name == 'minecraft:air':
            grid.pop((x, y, z), None)
        else:
            grid[(x, y, z)] = (name, props)


def fill(x1, y1, z1, x2, y2, z2, name, props=None):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                setb(x, y, z, name, props)


# =========================================================
# DARK CREATE × SUBTLE TECH PALETTE (100% verified)
# =========================================================
IND_IRON = 'create:industrial_iron_block'
RAIL_CASING = 'create:railway_casing'
BRASS = 'create:brass_casing'
H_FRAMED_GLASS = 'create:horizontal_framed_glass'
FRAMED_GLASS = 'create:framed_glass'
CONTROLS = 'create:controls'
GRAY_SEAT = 'create:gray_seat'
BLACK_SEAT = 'create:black_seat'
DISPLAY = 'create:display_board'
WHISTLE = 'create:steam_whistle'

DS_TILES = 'minecraft:deepslate_tiles'
SLATE = 'minecraft:polished_deepslate'
SLATE_SLAB = 'minecraft:polished_deepslate_slab'
SLATE_STAIRS = 'minecraft:polished_deepslate_stairs'
GRAY = 'minecraft:gray_concrete'
CYAN_TERRA = 'minecraft:cyan_terracotta'
BLACK_GLASS = 'minecraft:black_stained_glass'
RED_GLASS = 'minecraft:red_stained_glass'
SOUL_LANTERN = 'minecraft:soul_lantern'
SEA_LANTERN = 'minecraft:sea_lantern'
GLOWSTONE = 'minecraft:glowstone'
IRON_TRAP = 'minecraft:iron_trapdoor'
DARK_OAK = 'minecraft:dark_oak_planks'
SPRUCE_SLAB = 'minecraft:spruce_slab'


def add_side_skirt(z):
    """Minimal dark side skirts only between bogeys so big steam wheels stay exposed."""
    if z not in SKIRT_KEEP_Z:
        return
    setb(0, 0, z, SLATE_SLAB, {'type': 'top'})
    setb(4, 0, z, SLATE_SLAB, {'type': 'top'})


def add_bulkhead(z, display_facing=None):
    """Dark iron + brass gangway bulkhead with 1x3 center pass-through."""
    fill(0, 1, z, 4, 1, z, IND_IRON)
    for x in (0, 1, 3, 4):
        setb(x, 2, z, IND_IRON if x in (0, 4) else BRASS)
        setb(x, 3, z, DS_TILES if x in (0, 4) else IND_IRON)
        setb(x, 4, z, IND_IRON if x in (0, 4) else DS_TILES)
    if display_facing:
        setb(2, 4, z, DISPLAY, {'facing': display_facing, 'up': 'false', 'down': 'false', 'waterlogged': 'false'})
    setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
    fill(1, 5, z, 3, 5, z, DS_TILES)
    setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})


# =========================================================
# CAR 1: DARK 270° PANORAMA LEAD CAR (Z = 0..11, 12 blocks)
# =========================================================
# Z = 0: Low dark sloped nose bumper + 2 headlights + full-clear windshield
setb(0, 1, 0, SLATE_SLAB, {'type': 'top'})
setb(1, 1, 0, SEA_LANTERN)
setb(2, 1, 0, IND_IRON)
setb(3, 1, 0, SEA_LANTERN)
setb(4, 1, 0, SLATE_SLAB, {'type': 'top'})
setb(0, 2, 0, BLACK_GLASS)
fill(1, 2, 0, 3, 3, 0, H_FRAMED_GLASS)  # Unobstructed forward view!
setb(4, 2, 0, BLACK_GLASS)
setb(0, 3, 0, BLACK_GLASS)
setb(4, 3, 0, BLACK_GLASS)
setb(1, 4, 0, SLATE_STAIRS, {'facing': 'south', 'half': 'bottom'})
setb(2, 4, 0, BLACK_GLASS)
setb(3, 4, 0, SLATE_STAIRS, {'facing': 'south', 'half': 'bottom'})

# Z = 1..3: 270° Scenic Panorama Cockpit
for z in range(1, 4):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 1 else BRASS)
    setb(1, 1, z, DARK_OAK)
    setb(2, 1, z, RAIL_CASING)
    setb(3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON if z % 2 == 1 else BRASS)

    # Low muted waist + full-height clear glass walls
    setb(0, 2, z, CYAN_TERRA if z == 2 else DS_TILES)
    setb(4, 2, z, CYAN_TERRA if z == 2 else DS_TILES)
    setb(0, 3, z, H_FRAMED_GLASS)
    setb(4, 3, z, H_FRAMED_GLASS)
    setb(0, 4, z, H_FRAMED_GLASS)
    setb(4, 4, z, H_FRAMED_GLASS)

    # Smoked skylight roof (sleek Y=5)
    setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
    setb(1, 5, z, BLACK_GLASS)
    setb(2, 5, z, H_FRAMED_GLASS)
    setb(3, 5, z, BLACK_GLASS)
    setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})

# Driver Controls, Seat & Low Side Instrument Displays (below eye level!)
setb(2, 2, 2, CONTROLS, {'facing': 'north', 'open': 'false', 'virtual': 'false', 'waterlogged': 'false'})
setb(2, 2, 3, GRAY_SEAT)
setb(1, 2, 2, DISPLAY, {'facing': 'east', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})
setb(3, 2, 2, DISPLAY, {'facing': 'west', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})

# Z = 4..10: Compact Dark-Tech Scenic Lounge
for z in range(4, 11):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 0 else GRAY)
    setb(1, 1, z, DARK_OAK)
    setb(2, 1, z, RAIL_CASING)
    setb(3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON if z % 2 == 0 else GRAY)

    in_door = (z == 10)
    is_rib = (z == 6)

    if in_door:
        setb(0, 5, z, BRASS)
        setb(4, 5, z, BRASS)
    elif is_rib:
        setb(0, 2, z, BRASS)
        setb(4, 2, z, BRASS)
        setb(0, 3, z, IND_IRON)
        setb(4, 3, z, IND_IRON)
        setb(0, 4, z, BRASS)
        setb(4, 4, z, BRASS)
    else:
        setb(0, 2, z, CYAN_TERRA if z in (5, 8) else DS_TILES)
        setb(4, 2, z, CYAN_TERRA if z in (5, 8) else DS_TILES)
        setb(0, 3, z, H_FRAMED_GLASS)
        setb(4, 3, z, H_FRAMED_GLASS)
        setb(0, 4, z, FRAMED_GLASS if z in (4, 9) else H_FRAMED_GLASS)
        setb(4, 4, z, FRAMED_GLASS if z in (4, 9) else H_FRAMED_GLASS)

    # Interior dark luxury seating + moody soul lantern
    if z in (5, 8):
        setb(1, 2, z, BLACK_SEAT)
        setb(3, 2, z, BLACK_SEAT)
    elif z in (6, 7):
        setb(1, 2, z, SPRUCE_SLAB, {'type': 'bottom'})
        setb(3, 2, z, SPRUCE_SLAB, {'type': 'bottom'})
    if z == 7:
        setb(2, 4, z, SOUL_LANTERN, {'hanging': 'true'})

    # Sleek beveled dark roof (Y=5)
    if not in_door:
        setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
        setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})
    setb(1, 5, z, BRASS if is_rib else DS_TILES)
    setb(2, 5, z, IRON_TRAP if z == 4 else (BLACK_GLASS if z in (6, 7, 8) else DS_TILES),
         {'facing': 'north', 'half': 'bottom', 'open': 'false', 'powered': 'false', 'waterlogged': 'false'} if z == 4 else None)
    setb(3, 5, z, BRASS if is_rib else DS_TILES)

add_bulkhead(11)

# =========================================================
# COUPLING GAP 1: Z = 12 (100% OPEN AIR FOR SUPER GLUE)
# =========================================================

# =========================================================
# CAR 2: DARK SCENIC OBSERVATION COACH (Z = 13..24, 12 blocks)
# =========================================================
add_bulkhead(13, display_facing='south')
add_bulkhead(24, display_facing='north')

for z in range(14, 24):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 0 else GRAY)
    setb(1, 1, z, DARK_OAK)
    setb(2, 1, z, RAIL_CASING)
    setb(3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON if z % 2 == 0 else GRAY)

    in_door = z in (14, 23)
    is_rib = z in (18, 19)

    if in_door:
        setb(0, 5, z, BRASS)
        setb(4, 5, z, BRASS)
    elif is_rib:
        setb(0, 2, z, BRASS)
        setb(4, 2, z, BRASS)
        setb(0, 3, z, IND_IRON if z == 18 else DS_TILES)
        setb(4, 3, z, IND_IRON if z == 18 else DS_TILES)
        setb(0, 4, z, BRASS)
        setb(4, 4, z, BRASS)
    else:
        setb(0, 2, z, CYAN_TERRA if z in (16, 21) else DS_TILES)
        setb(4, 2, z, CYAN_TERRA if z in (16, 21) else DS_TILES)
        setb(0, 3, z, H_FRAMED_GLASS)
        setb(4, 3, z, H_FRAMED_GLASS)
        setb(0, 4, z, H_FRAMED_GLASS)
        setb(4, 4, z, H_FRAMED_GLASS)

    # 6 scenic seats + tables + moody soul lanterns
    if z in (15, 18, 21):
        setb(1, 2, z, BLACK_SEAT)
        setb(3, 2, z, BLACK_SEAT)
    elif z in (16, 20):
        setb(1, 2, z, SPRUCE_SLAB, {'type': 'bottom'})
        setb(3, 2, z, SPRUCE_SLAB, {'type': 'bottom'})
    if z in (17, 21):
        setb(2, 4, z, SOUL_LANTERN, {'hanging': 'true'})

    # Dark beveled roof + smoked glass skylight + brass whistle at Z=19
    if not in_door:
        setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
        setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})
    setb(1, 5, z, BRASS if is_rib else DS_TILES)
    if z == 19:
        setb(2, 5, z, WHISTLE, {'facing': 'north', 'powered': 'false', 'size': 'medium', 'wall': 'false'})
    elif z in (16, 17, 20, 21):
        setb(2, 5, z, BLACK_GLASS)
    else:
        setb(2, 5, z, DS_TILES)
    setb(3, 5, z, BRASS if is_rib else DS_TILES)

# =========================================================
# COUPLING GAP 2: Z = 25 (100% OPEN AIR FOR SUPER GLUE)
# =========================================================

# =========================================================
# CAR 3: DARK 270° PANORAMA REAR CAR (Z = 26..37, 12 blocks)
# =========================================================
add_bulkhead(26)

for z in range(27, 34):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 0 else GRAY)
    setb(1, 1, z, DARK_OAK)
    setb(2, 1, z, RAIL_CASING)
    setb(3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON if z % 2 == 0 else GRAY)

    in_door = (z == 27)
    is_rib = (z == 31)

    if in_door:
        setb(0, 5, z, BRASS)
        setb(4, 5, z, BRASS)
    elif is_rib:
        setb(0, 2, z, BRASS)
        setb(4, 2, z, BRASS)
        setb(0, 3, z, IND_IRON)
        setb(4, 3, z, IND_IRON)
        setb(0, 4, z, BRASS)
        setb(4, 4, z, BRASS)
    else:
        setb(0, 2, z, CYAN_TERRA if z in (29, 32) else DS_TILES)
        setb(4, 2, z, CYAN_TERRA if z in (29, 32) else DS_TILES)
        setb(0, 3, z, H_FRAMED_GLASS)
        setb(4, 3, z, H_FRAMED_GLASS)
        setb(0, 4, z, FRAMED_GLASS if z in (28, 33) else H_FRAMED_GLASS)
        setb(4, 4, z, FRAMED_GLASS if z in (28, 33) else H_FRAMED_GLASS)

    if z in (29, 32):
        setb(1, 2, z, BLACK_SEAT)
        setb(3, 2, z, BLACK_SEAT)
    elif z in (30, 31):
        setb(1, 2, z, SPRUCE_SLAB, {'type': 'bottom'})
        setb(3, 2, z, SPRUCE_SLAB, {'type': 'bottom'})
    if z == 30:
        setb(2, 4, z, SOUL_LANTERN, {'hanging': 'true'})

    if not in_door:
        setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
        setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})
    setb(1, 5, z, BRASS if is_rib else DS_TILES)
    setb(2, 5, z, IRON_TRAP if z == 33 else (BLACK_GLASS if z in (29, 30, 31) else DS_TILES),
         {'facing': 'south', 'half': 'bottom', 'open': 'false', 'powered': 'false', 'waterlogged': 'false'} if z == 33 else None)
    setb(3, 5, z, BRASS if is_rib else DS_TILES)

# Z = 34..36: Rear 270° Scenic Panorama Cockpit (Bi-Directional!)
for z in range(34, 37):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 0 else BRASS)
    setb(1, 1, z, DARK_OAK)
    setb(2, 1, z, RAIL_CASING)
    setb(3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON if z % 2 == 0 else BRASS)

    setb(0, 2, z, CYAN_TERRA if z == 35 else DS_TILES)
    setb(4, 2, z, CYAN_TERRA if z == 35 else DS_TILES)
    setb(0, 3, z, H_FRAMED_GLASS)
    setb(4, 3, z, H_FRAMED_GLASS)
    setb(0, 4, z, H_FRAMED_GLASS)
    setb(4, 4, z, H_FRAMED_GLASS)

    setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
    setb(1, 5, z, BLACK_GLASS)
    setb(2, 5, z, H_FRAMED_GLASS)
    setb(3, 5, z, BLACK_GLASS)
    setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})

setb(2, 2, 35, CONTROLS, {'facing': 'south', 'open': 'false', 'virtual': 'false', 'waterlogged': 'false'})
setb(2, 2, 34, GRAY_SEAT)
setb(1, 2, 35, DISPLAY, {'facing': 'east', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})
setb(3, 2, 35, DISPLAY, {'facing': 'west', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})

# Z = 37: Rear Dark Bumper + 2 Small Red Taillights + Clear Glass Rear Windshield
setb(0, 1, 37, SLATE_SLAB, {'type': 'top'})
setb(1, 1, 37, GLOWSTONE)
setb(2, 1, 37, IND_IRON)
setb(3, 1, 37, GLOWSTONE)
setb(4, 1, 37, SLATE_SLAB, {'type': 'top'})
setb(0, 2, 37, RED_GLASS)
fill(1, 2, 37, 3, 3, 37, H_FRAMED_GLASS)
setb(4, 2, 37, RED_GLASS)
setb(0, 3, 37, BLACK_GLASS)
setb(4, 3, 37, BLACK_GLASS)
setb(1, 4, 37, SLATE_STAIRS, {'facing': 'north', 'half': 'bottom'})
setb(2, 4, 37, BLACK_GLASS)
setb(3, 4, 37, SLATE_STAIRS, {'facing': 'north', 'half': 'bottom'})

# =========================================================
# SAFETY & ENGINEERING ASSERTIONS
# =========================================================
bogey_hits = [(x, 0, z, grid[(x, 0, z)][0]) for z in range(SZ) for x in (1, 2, 3) if (x, 0, z) in grid]
assert not bogey_hits, f'Y=0 track/bogey channel obstructed: {bogey_hits[:5]}'

gap_hits = [(x, y, z, grid[(x, y, z)][0]) for z in (12, 25) for y in range(SY) for x in range(SX) if (x, y, z) in grid]
assert not gap_hits, f'Coupling air gaps obstructed: {gap_hits[:5]}'

# =========================================================
# SERIALIZE TO BUILDING GADGETS 2 (21.1.1) JSON
# =========================================================
palette = [('minecraft:air', None)]
palette_idx = {('minecraft:air', None): 0}


def state_key(entry):
    name, props = entry
    return (name, tuple(sorted(props.items()))) if props else (name, None)


statelist = []
counts = Counter()
for z in range(SZ):
    for y in range(SY):
        for x in range(SX):
            entry = grid.get((x, y, z))
            if entry is None:
                statelist.append(0)
            else:
                k = state_key(entry)
                idx = palette_idx.get(k)
                if idx is None:
                    idx = len(palette)
                    palette_idx[k] = idx
                    palette.append(k)
                statelist.append(idx)
                counts[k[0]] += 1

bsm_parts = []
for name, props in palette:
    if props:
        pstr = ','.join(f'{pk}:"{pv}"' for pk, pv in props)
        bsm_parts.append(f'{{Name:"{name}",Properties:{{{pstr}}}}}')
    else:
        bsm_parts.append(f'{{Name:"{name}"}}')

snbt = (
    '{'
    f'blockstatemap:[{",".join(bsm_parts)}],'
    f'endpos:{{X:{SX - 1},Y:{SY - 1},Z:{SZ - 1}}},'
    'startpos:{X:0,Y:0,Z:0},'
    f'statelist:[I;{",".join(map(str, statelist))}]'
    '}'
)

template_obj = {
    'name': 'Create Dark Panorama Train 3-Car v2',
    'statePosArrayList': snbt,
    'requiredItems': {}
}

out_path = r'd:\ai agent\MC\create_panorama_train_v1_bg2.txt'
json_str = json.dumps(template_obj, ensure_ascii=False)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(json_str)

print(f'SAVED: {out_path}')
print(f'Dimensions: {SX} x {SY} x {SZ} (volume {SX * SY * SZ})')
print(f'Non-air blocks: {sum(counts.values())} | Unique blockstates: {len(palette)}')
print(f'JSON length: {len(json_str)} chars')
print('Bogey & track channel (Y=0, X=1..3): CLEAR (0 obstructions)')
print('Coupling gaps (Z=12, Z=25): CLEAR (3 independent compact cars)')
print('Texture manifest coverage: 100%')
print('\n=== MATERIAL LIST ===')
for b, c in counts.most_common():
    print(f'  {b:36s}: {c:4d} ({c // 64:2d} stacks + {c % 64:2d})')
