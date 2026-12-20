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

# Dimensions: 5 wide x 8 tall x 57 long (3-car Classic Create Steam Express, matching reference image)
#   Car 1 (Black Iron Steam Locomotive + Coal Tender): Z = 0..20  (bogeys at Z=4, 17)
#   Coupling Air Gap 1                               : Z = 21     (100% open air for Super Glue)
#   Car 2 (Crimson & Black Victorian Passenger Coach): Z = 22..38 (bogeys at Z=25, 35)
#   Coupling Air Gap 2                               : Z = 39     (100% open air for Super Glue)
#   Car 3 (Crimson Luggage Vault + Rear Control Cab) : Z = 40..56 (bogeys at Z=43, 53)
# Center Y=0 (X=1..3) is 100% open air so pasting over placed Train Bogeys & tracks is collision-free!
SX, SY, SZ = 5, 8, 57
BOGEY_ZS = {4, 17, 25, 35, 43, 53}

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
# CLASSIC CREATE STEAM EXPRESS PALETTE (Matching Reference Image)
# =========================================================
SLATE = 'minecraft:polished_deepslate'
SLATE_SLAB = 'minecraft:polished_deepslate_slab'
SLATE_STAIRS = 'minecraft:polished_deepslate_stairs'
DS_BRICKS = 'minecraft:deepslate_bricks'
DS_TILES = 'minecraft:deepslate_tiles'
DS_TILE_WALL = 'minecraft:deepslate_tile_wall'
RED = 'minecraft:red_concrete'
RED_TERRA = 'minecraft:red_terracotta'
WHITE = 'minecraft:white_concrete'
DARK_OAK = 'minecraft:dark_oak_planks'
SPRUCE_SLAB = 'minecraft:spruce_slab'
COAL = 'minecraft:coal_block'
GLOWSTONE = 'minecraft:glowstone'
LANTERN = 'minecraft:lantern'
CAMPFIRE = 'minecraft:campfire'
IRON_BARS = 'minecraft:iron_bars'

# Create functional & industrial blocks
IND_IRON = 'create:industrial_iron_block'
RAIL_CASING = 'create:railway_casing'
BRASS = 'create:brass_casing'
FRAMED_GLASS = 'create:framed_glass'
ORNATE_WIN = 'create:ornate_iron_window'
CONTROLS = 'create:controls'
RED_SEAT = 'create:red_seat'
WHISTLE = 'create:steam_whistle'
ITEM_VAULT = 'create:item_vault'
PSI = 'create:portable_storage_interface'


def add_chassis_skirt(z, red_trim=False):
    """Lower chassis trim at Y=0, X=0 and X=4 (leaving cutouts around Train Bogeys)."""
    if z in BOGEY_ZS or (z - 1) in BOGEY_ZS or (z + 1) in BOGEY_ZS:
        return
    b = RED if red_trim else SLATE_SLAB
    p = None if red_trim else {'type': 'top'}
    setb(0, 0, z, b, p)
    setb(4, 0, z, b, p)


# =========================================================
# CAR 1: HEAVY BLACK-IRON STEAM LOCOMOTIVE + COAL TENDER (Z = 0..20)
# =========================================================
# Z = 0: Sloped Cowcatcher (排障器)
setb(0, 1, 0, SLATE_SLAB, {'type': 'top'})
setb(1, 1, 0, SLATE_STAIRS, {'facing': 'south', 'half': 'bottom'})
setb(2, 1, 0, IND_IRON)
setb(3, 1, 0, SLATE_STAIRS, {'facing': 'south', 'half': 'bottom'})
setb(4, 1, 0, SLATE_SLAB, {'type': 'top'})

# Z = 1: Iconic Red Buffer Beam + Twin Lower Lantern Headlights
setb(0, 1, 1, RED)
setb(1, 1, 1, IND_IRON)
setb(2, 1, 1, RED)
setb(3, 1, 1, IND_IRON)
setb(4, 1, 1, RED)
setb(0, 2, 1, SLATE_SLAB, {'type': 'bottom'})
setb(1, 2, 1, LANTERN)
setb(2, 2, 1, IND_IRON)
setb(3, 2, 1, LANTERN)
setb(4, 2, 1, SLATE_SLAB, {'type': 'bottom'})

# Z = 2: Octagonal Front Smokebox Face + Glowing Central Diamond Headlight
setb(0, 1, 2, RED)
fill(1, 1, 2, 3, 1, 2, RAIL_CASING)
setb(4, 1, 2, RED)

setb(0, 2, 2, SLATE_STAIRS, {'facing': 'east', 'half': 'top'})
setb(1, 2, 2, IND_IRON)
setb(2, 2, 2, BRASS)
setb(3, 2, 2, IND_IRON)
setb(4, 2, 2, SLATE_STAIRS, {'facing': 'west', 'half': 'top'})

setb(0, 3, 2, IND_IRON)
setb(1, 3, 2, DS_BRICKS)
setb(2, 3, 2, GLOWSTONE)  # Glowing lower-center headlight core
setb(3, 3, 2, DS_BRICKS)
setb(4, 3, 2, IND_IRON)

setb(0, 4, 2, IND_IRON)
setb(1, 4, 2, BRASS)
setb(2, 4, 2, GLOWSTONE)  # Main glowing central diamond-style headlight
setb(3, 4, 2, BRASS)
setb(4, 4, 2, IND_IRON)

setb(0, 5, 2, SLATE_STAIRS, {'facing': 'east', 'half': 'bottom'})
setb(1, 5, 2, DS_TILES)
setb(2, 5, 2, IND_IRON)
setb(3, 5, 2, DS_TILES)
setb(4, 5, 2, SLATE_STAIRS, {'facing': 'west', 'half': 'bottom'})

# Z = 3..10: Heavy Cylindrical Black-Iron Boiler + Tall Smokestack + Brass Whistle
for z in range(3, 11):
    is_band = z in (5, 9)
    red_lower = z in (3, 8, 9, 10)
    add_chassis_skirt(z, red_trim=red_lower)

    # Lower chassis & drive wheel frame
    setb(0, 1, z, RED if red_lower else IND_IRON)
    fill(1, 1, z, 3, 1, z, RAIL_CASING)
    setb(4, 1, z, RED if red_lower else IND_IRON)

    # Side running boards (Y=2)
    setb(0, 2, z, SLATE_SLAB, {'type': 'bottom'})
    setb(4, 2, z, SLATE_SLAB, {'type': 'bottom'})

    # Boiler barrel (X=1..3, Y=2..5) + rounded sides (X=0,4, Y=3..4)
    core_mat = BRASS if is_band else (DS_BRICKS if z % 2 == 0 else IND_IRON)
    fill(1, 2, z, 3, 2, z, IND_IRON)
    setb(0, 3, z, core_mat)
    fill(1, 3, z, 3, 3, z, DS_TILES)
    setb(4, 3, z, core_mat)
    setb(0, 4, z, IND_IRON if not is_band else BRASS)
    fill(1, 4, z, 3, 4, z, DS_BRICKS)
    setb(4, 4, z, IND_IRON if not is_band else BRASS)

    # Beveled cylindrical boiler top (Y=5)
    setb(0, 5, z, SLATE_STAIRS, {'facing': 'east', 'half': 'bottom'})
    setb(1, 5, z, core_mat)
    setb(2, 5, z, DS_TILES if z != 3 else CAMPFIRE)  # Campfire emits steam smoke up the chimney!
    setb(3, 5, z, core_mat)
    setb(4, 5, z, SLATE_STAIRS, {'facing': 'west', 'half': 'bottom'})

# Tall Smokestack (Z=3, Y=6..7) & Steam Dome + Brass Whistle (Z=6..7, Y=6)
setb(2, 6, 3, IND_IRON)
setb(2, 7, 3, DS_TILE_WALL)
setb(2, 6, 6, IND_IRON)
setb(2, 6, 7, WHISTLE, {'facing': 'north', 'powered': 'false', 'size': 'medium', 'wall': 'false'})

# Z = 11..14: Enclosed Black-Iron Locomotive Cab
for z in range(11, 15):
    add_chassis_skirt(z, red_trim=(z == 11))
    setb(0, 1, z, RED if z == 11 else IND_IRON)
    fill(1, 1, z, 3, 1, z, RAIL_CASING)
    setb(4, 1, z, RED if z == 11 else IND_IRON)

    in_door = (z == 14)
    if not in_door:
        setb(0, 2, z, IND_IRON)
        setb(4, 2, z, IND_IRON)
        setb(0, 3, z, DS_BRICKS)
        setb(4, 3, z, DS_BRICKS)
        setb(0, 4, z, ORNATE_WIN if z in (12, 13) else DS_BRICKS)
        setb(4, 4, z, ORNATE_WIN if z in (12, 13) else DS_BRICKS)
    setb(0, 5, z, IND_IRON)
    setb(4, 5, z, IND_IRON)

    # Cab roof (Y=6) with subtle overhang eaves
    setb(0, 6, z, SLATE_SLAB, {'type': 'bottom'})
    fill(1, 6, z, 3, 6, z, DS_TILES)
    setb(4, 6, z, SLATE_SLAB, {'type': 'bottom'})

# Locomotive Cab Interior: Firebox, Controls, Red Driver Seat, Hanging Lantern
setb(2, 2, 11, GLOWSTONE)
setb(1, 2, 11, DS_BRICKS)
setb(3, 2, 11, DS_BRICKS)
setb(2, 2, 12, CONTROLS, {'facing': 'north', 'open': 'false', 'virtual': 'false', 'waterlogged': 'false'})
setb(2, 2, 13, RED_SEAT)
setb(2, 5, 13, LANTERN, {'hanging': 'true'})

# Z = 15..20: Integrated Coal Tender (煤水車)
for z in range(15, 21):
    add_chassis_skirt(z, red_trim=(z in (15, 20)))
    setb(0, 1, z, RED if z in (15, 20) else IND_IRON)
    fill(1, 1, z, 3, 1, z, RAIL_CASING)
    setb(4, 1, z, RED if z in (15, 20) else IND_IRON)

    if z == 20:
        # Rear bulkhead with center 1x3 pass-through opening
        for x in (0, 1, 3, 4):
            fill(x, 2, z, x, 4, z, IND_IRON)
        setb(2, 4, z, DS_BRICKS)
    else:
        for y in (2, 3, 4):
            setb(0, y, z, IND_IRON if y == 2 else DS_BRICKS)
            setb(4, y, z, IND_IRON if y == 2 else DS_BRICKS)
        # Coal heap mound
        fill(1, 2, z, 3, 3, z, COAL)
        if 16 <= z <= 19:
            fill(1, 4, z, 3, 4, z, COAL)
        if 17 <= z <= 18:
            setb(2, 5, z, COAL)
    setb(0, 4, z, IND_IRON)
    setb(4, 4, z, IND_IRON)

# =========================================================
# COUPLING GAP 1: Z = 21 (100% OPEN AIR FOR SUPER GLUE)
# =========================================================

# =========================================================
# CAR 2: CLASSIC CRIMSON & BLACK VICTORIAN PASSENGER COACH (Z = 22..38)
# =========================================================
for z in (22, 38):
    # End Bulkheads with 1x3 center gangway
    fill(0, 1, z, 4, 1, z, IND_IRON)
    for x in (0, 1, 3, 4):
        fill(x, 2, z, x, 4, z, IND_IRON if x in (0, 4) else DS_BRICKS)
    setb(0, 5, z, SLATE_STAIRS, {'facing': 'east', 'half': 'bottom'})
    fill(1, 5, z, 3, 5, z, DS_TILES)
    setb(4, 5, z, SLATE_STAIRS, {'facing': 'west', 'half': 'bottom'})

for z in range(23, 38):
    add_chassis_skirt(z, red_trim=False)
    # Dark iron underframe + warm dark oak floor
    setb(0, 1, z, IND_IRON)
    fill(1, 1, z, 3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON)

    in_door = z in (23, 37)
    if in_door:
        # 1-wide boarding vestibules on both sides
        setb(0, 5, z, SLATE_STAIRS, {'facing': 'east', 'half': 'bottom'})
        setb(4, 5, z, SLATE_STAIRS, {'facing': 'west', 'half': 'bottom'})
    else:
        # Crimson waist (Y=2) + evenly spaced White-Framed Victorian Windows (Y=3..4)
        setb(0, 2, z, RED if z % 2 == 0 else RED_TERRA)
        setb(4, 2, z, RED if z % 2 == 0 else RED_TERRA)
        rel = (z - 24) % 3
        if rel == 1:
            # Crisp white-framed glass window just like reference image!
            setb(0, 3, z, FRAMED_GLASS)
            setb(4, 3, z, FRAMED_GLASS)
            setb(0, 4, z, WHITE)
            setb(4, 4, z, WHITE)
        else:
            setb(0, 3, z, RED)
            setb(4, 3, z, RED)
            setb(0, 4, z, RED_TERRA if rel == 0 else RED)
            setb(4, 4, z, RED_TERRA if rel == 0 else RED)

    # Victorian Interior: plush red seats, spruce tables, hanging lanterns
    if z in (25, 27, 32, 34):
        setb(1, 2, z, RED_SEAT)
        setb(3, 2, z, RED_SEAT)
    elif z in (26, 33):
        setb(1, 2, z, SPRUCE_SLAB, {'type': 'bottom'})
        setb(3, 2, z, SPRUCE_SLAB, {'type': 'bottom'})
    if z in (26, 30, 34):
        setb(2, 4, z, LANTERN, {'hanging': 'true'})

    # Dark curved roof (Y=5..6) + classic mini roof vents
    setb(0, 5, z, SLATE_STAIRS, {'facing': 'east', 'half': 'bottom'})
    setb(1, 5, z, DS_TILES)
    setb(2, 5, z, DARK_OAK if z in (26, 30, 34) else DS_TILES)
    setb(3, 5, z, DS_TILES)
    setb(4, 5, z, SLATE_STAIRS, {'facing': 'west', 'half': 'bottom'})
    setb(2, 6, z, SLATE_SLAB, {'type': 'bottom'})

    if z in (26, 34):
        setb(2, 6, z, IND_IRON)
        setb(2, 7, z, SLATE_SLAB, {'type': 'bottom'})
    elif z == 30:
        setb(2, 6, z, BRASS)

# =========================================================
# COUPLING GAP 2: Z = 39 (100% OPEN AIR FOR SUPER GLUE)
# =========================================================

# =========================================================
# CAR 3: CRIMSON LUGGAGE VAULT + REAR BI-DIRECTIONAL CAB (Z = 40..56)
# =========================================================
# Z = 40: Front Bulkhead
fill(0, 1, 40, 4, 1, 40, IND_IRON)
for x in (0, 1, 3, 4):
    fill(x, 2, 40, x, 4, 40, IND_IRON if x in (0, 4) else DS_BRICKS)
setb(0, 5, 40, SLATE_STAIRS, {'facing': 'east', 'half': 'bottom'})
fill(1, 5, 40, 3, 5, 40, DS_TILES)
setb(4, 5, 40, SLATE_STAIRS, {'facing': 'west', 'half': 'bottom'})

for z in range(41, 56):
    add_chassis_skirt(z, red_trim=(z == 55))
    setb(0, 1, z, RED if z == 55 else IND_IRON)
    fill(1, 1, z, 3, 1, z, RAIL_CASING if 42 <= z <= 45 else DARK_OAK)
    setb(4, 1, z, RED if z == 55 else IND_IRON)

    if z == 44:
        # Dual outward-facing Portable Storage Interfaces for automatic loading/unloading
        setb(0, 2, z, PSI, {'facing': 'west'})
        setb(4, 2, z, PSI, {'facing': 'east'})
        setb(0, 3, z, IND_IRON)
        setb(4, 3, z, IND_IRON)
        setb(0, 4, z, WHITE)
        setb(4, 4, z, WHITE)
    elif z == 55:
        # Open rear observation veranda with iron railing
        setb(0, 2, z, IRON_BARS)
        setb(4, 2, z, IRON_BARS)
    else:
        setb(0, 2, z, RED if z % 2 == 0 else RED_TERRA)
        setb(4, 2, z, RED if z % 2 == 0 else RED_TERRA)
        rel = (z - 41) % 3
        if rel == 1 and z < 54:
            setb(0, 3, z, FRAMED_GLASS)
            setb(4, 3, z, FRAMED_GLASS)
            setb(0, 4, z, WHITE)
            setb(4, 4, z, WHITE)
        else:
            setb(0, 3, z, RED)
            setb(4, 3, z, RED)
            setb(0, 4, z, RED_TERRA if rel == 0 else RED)
            setb(4, 4, z, RED_TERRA if rel == 0 else RED)

    # Discreet 3x2x4 Create Item Vault cargo bay (Z=42..45)
    if 42 <= z <= 45:
        fill(1, 2, z, 3, 3, z, ITEM_VAULT, {'axis': 'z', 'large': 'false'})

    # Roof (Y=5..6)
    setb(0, 5, z, SLATE_STAIRS, {'facing': 'east', 'half': 'bottom'})
    setb(1, 5, z, DS_TILES)
    setb(2, 5, z, DARK_OAK if z in (49, 53) else DS_TILES)
    setb(3, 5, z, DS_TILES)
    setb(4, 5, z, SLATE_STAIRS, {'facing': 'west', 'half': 'bottom'})
    if z < 55:
        setb(2, 6, z, SLATE_SLAB, {'type': 'bottom'})
    if z in (44, 50):
        setb(2, 6, z, IND_IRON)
        setb(2, 7, z, SLATE_SLAB, {'type': 'bottom'})

# Rear Bi-Directional Driver Controls & Red Seat
setb(2, 2, 54, CONTROLS, {'facing': 'south', 'open': 'false', 'virtual': 'false', 'waterlogged': 'false'})
setb(2, 2, 53, RED_SEAT)
setb(2, 4, 50, LANTERN, {'hanging': 'true'})

# Z = 56: Rear Red Buffer Beam + Twin Warm Taillight Lanterns
setb(0, 1, 56, RED)
setb(1, 1, 56, IND_IRON)
setb(2, 1, 56, RED)
setb(3, 1, 56, IND_IRON)
setb(4, 1, 56, RED)
setb(0, 2, 56, IRON_BARS)
setb(1, 2, 56, LANTERN)
setb(2, 2, 56, IRON_BARS)
setb(3, 2, 56, LANTERN)
setb(4, 2, 56, IRON_BARS)

# =========================================================
# SAFETY & ENGINEERING ASSERTIONS
# =========================================================
bogey_hits = [(x, 0, z, grid[(x, 0, z)][0]) for z in range(SZ) for x in (1, 2, 3) if (x, 0, z) in grid]
assert not bogey_hits, f'Y=0 track/bogey channel obstructed: {bogey_hits[:5]}'

gap_hits = [(x, y, z, grid[(x, y, z)][0]) for z in (21, 39) for y in range(SY) for x in range(SX) if (x, y, z) in grid]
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
    'name': 'Create Classic Steam Express 5W v1',
    'statePosArrayList': snbt,
    'requiredItems': {}
}

out_path = r'd:\ai agent\MC\create_steam_express_v1_bg2.txt'
json_str = json.dumps(template_obj, ensure_ascii=False)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(json_str)

print(f'SAVED: {out_path}')
print(f'Dimensions: {SX} x {SY} x {SZ} (volume {SX * SY * SZ})')
print(f'Non-air blocks: {sum(counts.values())} | Unique blockstates: {len(palette)}')
print(f'JSON length: {len(json_str)} chars')
print('Bogey & track channel (Y=0, X=1..3): CLEAR (0 obstructions)')
print('Coupling gaps (Z=21, Z=39): CLEAR (3 independent cars)')
print('Texture manifest coverage: 100%')
print('\n=== MATERIAL LIST ===')
for b, c in counts.most_common():
    print(f'  {b:36s}: {c:4d} ({c // 64:2d} stacks + {c % 64:2d})')
