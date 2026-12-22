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

# Dimensions: 5 wide x 7 tall x 37 long (2-car Create × Light-Tech Panoramic Observation Train)
#   Car 1 (270° Scenic Panorama Lead Car)       : Z = 0..18  (19 blocks)
#   Coupling Air Gap                            : Z = 19     (100% open air for Super Glue)
#   Car 2 (Observation Lounge + Rear Panorama)  : Z = 20..36 (17 blocks)
# Center Y=0 (X=1..3) is 100% open air so pasting over placed Train Bogeys & tracks is collision-free!
SX, SY, SZ = 5, 7, 37
# Leave generous side skirt cutouts around typical 2-car bogey zones
SKIRT_KEEP_Z = {0, 1, 8, 9, 10, 11, 26, 27, 28, 29, 35, 36}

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
# CREATE × LIGHT-TECH PANORAMIC PALETTE (100% verified)
# =========================================================
BRASS = 'create:brass_casing'
RAIL_CASING = 'create:railway_casing'
IND_IRON = 'create:industrial_iron_block'
FRAMED_GLASS = 'create:framed_glass'
H_FRAMED_GLASS = 'create:horizontal_framed_glass'
CONTROLS = 'create:controls'
CYAN_SEAT = 'create:cyan_seat'
BLUE_SEAT = 'create:light_blue_seat'
WHITE_SEAT = 'create:white_seat'
DISPLAY = 'create:display_board'
WHISTLE = 'create:steam_whistle'

WHITE = 'minecraft:white_concrete'
LIGHT_GRAY = 'minecraft:light_gray_concrete'
CYAN = 'minecraft:cyan_concrete'
SLATE = 'minecraft:polished_deepslate'
SLATE_SLAB = 'minecraft:polished_deepslate_slab'
SLATE_STAIRS = 'minecraft:polished_deepslate_stairs'
QUARTZ_SLAB = 'minecraft:quartz_slab'
QUARTZ_STAIRS = 'minecraft:quartz_stairs'
CYAN_GLASS = 'minecraft:cyan_stained_glass'
RED_GLASS = 'minecraft:red_stained_glass'
SEA_LANTERN = 'minecraft:sea_lantern'
GLOWSTONE = 'minecraft:glowstone'
IRON_TRAP = 'minecraft:iron_trapdoor'
END_ROD = 'minecraft:end_rod'
DARK_OAK = 'minecraft:dark_oak_planks'


def add_side_skirt(z):
    """Low aerodynamic side skirts only between bogeys so big steam wheels stay visible."""
    if z not in SKIRT_KEEP_Z:
        return
    b = CYAN if z in (9, 10, 27, 28) else SLATE_SLAB
    p = None if b == CYAN else {'type': 'top'}
    setb(0, 0, z, b, p)
    setb(4, 0, z, b, p)


# =========================================================
# CAR 1: 270° SCENIC PANORAMA LEAD CAR (Z = 0..18)
# =========================================================
# Z = 0: Sleek Lower Bumper + Twin Headlights + Open Glass Nose
setb(0, 1, 0, SLATE_SLAB, {'type': 'top'})
setb(1, 1, 0, SEA_LANTERN)
setb(2, 1, 0, IND_IRON)
setb(3, 1, 0, SEA_LANTERN)
setb(4, 1, 0, SLATE_SLAB, {'type': 'top'})
fill(1, 2, 0, 3, 3, 0, H_FRAMED_GLASS)  # Unobstructed front glass!
setb(0, 2, 0, CYAN_GLASS)
setb(4, 2, 0, CYAN_GLASS)
setb(1, 4, 0, QUARTZ_STAIRS, {'facing': 'south', 'half': 'bottom'})
setb(2, 4, 0, CYAN_GLASS)
setb(3, 4, 0, QUARTZ_STAIRS, {'facing': 'south', 'half': 'bottom'})

# Z = 1: Wraparound Panoramic Dome Frame
setb(0, 1, 1, BRASS)
fill(1, 1, 1, 3, 1, 1, RAIL_CASING)
setb(4, 1, 1, BRASS)
setb(0, 2, 1, H_FRAMED_GLASS)
setb(4, 2, 1, H_FRAMED_GLASS)
setb(0, 3, 1, H_FRAMED_GLASS)
setb(4, 3, 1, H_FRAMED_GLASS)
setb(0, 4, 1, CYAN_GLASS)
setb(4, 4, 1, CYAN_GLASS)
setb(1, 5, 1, QUARTZ_SLAB, {'type': 'bottom'})
setb(2, 5, 1, CYAN_GLASS)
setb(3, 5, 1, QUARTZ_SLAB, {'type': 'bottom'})

# Z = 2..5: Front Scenic Command Cockpit (270° unobstructed view!)
for z in range(2, 6):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 0 else BRASS)
    setb(1, 1, z, DARK_OAK)
    setb(2, 1, z, SEA_LANTERN if z == 4 else RAIL_CASING)
    setb(3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON if z % 2 == 0 else BRASS)

    # Low waist + full-height seamless glass walls
    setb(0, 2, z, CYAN if z == 3 else WHITE)
    setb(4, 2, z, CYAN if z == 3 else WHITE)
    setb(0, 3, z, H_FRAMED_GLASS)
    setb(4, 3, z, H_FRAMED_GLASS)
    setb(0, 4, z, H_FRAMED_GLASS)
    setb(4, 4, z, H_FRAMED_GLASS)

    # Full glass panoramic skylight roof over driver
    setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
    fill(1, 5, z, 3, 5, z, H_FRAMED_GLASS)
    setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})

# Driver Controls, Seat & Low Side Instrument Displays (below eye level!)
setb(2, 2, 2, CONTROLS, {'facing': 'north', 'open': 'false', 'virtual': 'false', 'waterlogged': 'false'})
setb(2, 2, 3, CYAN_SEAT)
setb(1, 2, 2, DISPLAY, {'facing': 'east', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})
setb(3, 2, 2, DISPLAY, {'facing': 'west', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})

# Z = 6..17: Create-Tech Scenic Lounge
for z in range(6, 18):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 0 else BRASS)
    setb(1, 1, z, DARK_OAK)
    setb(2, 1, z, SEA_LANTERN if z in (8, 12) else RAIL_CASING)
    setb(3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON if z % 2 == 0 else BRASS)

    in_door = z in (15, 16)
    is_rib = z in (6, 10, 14)

    if in_door:
        # 2-wide x 3-tall side boarding doors on both sides
        setb(0, 5, z, CYAN)
        setb(4, 5, z, CYAN)
    elif is_rib:
        # Slim Create brass-and-iron structural rib
        setb(0, 2, z, BRASS)
        setb(4, 2, z, BRASS)
        setb(0, 3, z, WHITE)
        setb(4, 3, z, WHITE)
        setb(0, 4, z, BRASS)
        setb(4, 4, z, BRASS)
    else:
        setb(0, 2, z, CYAN if z in (8, 12) else WHITE)
        setb(4, 2, z, CYAN if z in (8, 12) else WHITE)
        setb(0, 3, z, H_FRAMED_GLASS)
        setb(4, 3, z, H_FRAMED_GLASS)
        setb(0, 4, z, FRAMED_GLASS if z in (7, 11, 13) else H_FRAMED_GLASS)
        setb(4, 4, z, FRAMED_GLASS if z in (7, 11, 13) else H_FRAMED_GLASS)

    # Interior scenic seating (6 seats + tables + subtle tech lighting)
    if z in (7, 11):
        setb(1, 2, z, CYAN_SEAT)
        setb(3, 2, z, CYAN_SEAT)
    elif z in (9, 13):
        setb(1, 2, z, WHITE_SEAT)
        setb(3, 2, z, WHITE_SEAT)
    elif z in (8, 12):
        setb(1, 2, z, QUARTZ_SLAB, {'type': 'bottom'})
        setb(3, 2, z, QUARTZ_SLAB, {'type': 'bottom'})

    # Roof with central panoramic skylight + brass/tech accents + whistle
    if not in_door:
        setb(0, 5, z, QUARTZ_SLAB, {'type': 'bottom'})
        setb(4, 5, z, QUARTZ_SLAB, {'type': 'bottom'})
    setb(1, 5, z, BRASS if is_rib else WHITE)
    setb(2, 5, z, H_FRAMED_GLASS if z < 15 else LIGHT_GRAY)
    setb(3, 5, z, BRASS if is_rib else WHITE)

    if z == 10:
        setb(2, 6, z, WHISTLE, {'facing': 'north', 'powered': 'false', 'size': 'medium', 'wall': 'false'})
    elif z in (7, 13):
        setb(2, 6, z, IRON_TRAP, {'facing': 'north', 'half': 'bottom', 'open': 'false', 'powered': 'false', 'waterlogged': 'false'})
    elif z in (6, 14):
        setb(1, 6, z, SLATE_SLAB, {'type': 'bottom'})
        setb(3, 6, z, SLATE_SLAB, {'type': 'bottom'})
    elif z in (8, 12):
        setb(2, 4, z, END_ROD, {'facing': 'down'})

# Z = 18: Car 1 Rear Bulkhead (1x3 center gangway)
fill(0, 1, 18, 4, 1, 18, IND_IRON)
for x in (0, 1, 3, 4):
    fill(x, 2, 18, x, 4, 18, IND_IRON if x in (0, 4) else (BRASS if x in (1, 3) else WHITE))
setb(0, 5, 18, SLATE_SLAB, {'type': 'bottom'})
fill(1, 5, 18, 3, 5, 18, IND_IRON)
setb(4, 5, 18, SLATE_SLAB, {'type': 'bottom'})

# =========================================================
# COUPLING GAP: Z = 19 (100% OPEN AIR FOR SUPER GLUE)
# =========================================================

# =========================================================
# CAR 2: FULL PANORAMA OBSERVATION COACH + REAR CAB (Z = 20..36)
# =========================================================
# Z = 20: Front Bulkhead with 1x3 gangway + overhead route display
fill(0, 1, 20, 4, 1, 20, IND_IRON)
for x in (0, 1, 3, 4):
    fill(x, 2, 20, x, 4, 20, IND_IRON if x in (0, 4) else BRASS)
setb(2, 4, 20, DISPLAY, {'facing': 'south', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})
setb(0, 5, 20, SLATE_SLAB, {'type': 'bottom'})
fill(1, 5, 20, 3, 5, 20, IND_IRON)
setb(4, 5, 20, SLATE_SLAB, {'type': 'bottom'})

# Z = 21..31: Full-Panorama Observation Lounge
for z in range(21, 32):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 0 else BRASS)
    setb(1, 1, z, DARK_OAK)
    setb(2, 1, z, SEA_LANTERN if z in (25, 29) else RAIL_CASING)
    setb(3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON if z % 2 == 0 else BRASS)

    in_door = z in (21, 22)
    is_rib = z in (23, 27, 31)

    if in_door:
        setb(0, 5, z, CYAN)
        setb(4, 5, z, CYAN)
    elif is_rib:
        setb(0, 2, z, BRASS)
        setb(4, 2, z, BRASS)
        setb(0, 3, z, WHITE)
        setb(4, 3, z, WHITE)
        setb(0, 4, z, BRASS)
        setb(4, 4, z, BRASS)
    else:
        setb(0, 2, z, CYAN if z in (25, 29) else WHITE)
        setb(4, 2, z, CYAN if z in (25, 29) else WHITE)
        setb(0, 3, z, H_FRAMED_GLASS)
        setb(4, 3, z, H_FRAMED_GLASS)
        setb(0, 4, z, H_FRAMED_GLASS)
        setb(4, 4, z, H_FRAMED_GLASS)

    # Interior scenic lounge seating
    if z in (24, 28):
        setb(1, 2, z, BLUE_SEAT)
        setb(3, 2, z, BLUE_SEAT)
    elif z in (26, 30):
        setb(1, 2, z, WHITE_SEAT)
        setb(3, 2, z, WHITE_SEAT)
    elif z in (25, 29):
        setb(1, 2, z, QUARTZ_SLAB, {'type': 'bottom'})
        setb(3, 2, z, QUARTZ_SLAB, {'type': 'bottom'})

    # Full glass skylight ceiling across X=1..3
    if not in_door:
        setb(0, 5, z, QUARTZ_SLAB, {'type': 'bottom'})
        setb(4, 5, z, QUARTZ_SLAB, {'type': 'bottom'})
    fill(1, 5, z, 3, 5, z, H_FRAMED_GLASS if z >= 23 else WHITE)

    if z in (23, 27, 31):
        setb(1, 6, z, SLATE_SLAB, {'type': 'bottom'})
        setb(3, 6, z, SLATE_SLAB, {'type': 'bottom'})
    elif z in (25, 29):
        setb(2, 6, z, CYAN_GLASS)
        setb(2, 4, z, END_ROD, {'facing': 'down'})

# Z = 32..36: Rear 270° Panoramic Observation Cab (Bi-Directional!)
for z in range(32, 36):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 0 else BRASS)
    setb(1, 1, z, DARK_OAK)
    setb(2, 1, z, SEA_LANTERN if z == 32 else RAIL_CASING)
    setb(3, 1, z, DARK_OAK)
    setb(4, 1, z, IND_IRON if z % 2 == 0 else BRASS)

    setb(0, 2, z, CYAN if z == 33 else WHITE)
    setb(4, 2, z, CYAN if z == 33 else WHITE)
    setb(0, 3, z, H_FRAMED_GLASS)
    setb(4, 3, z, H_FRAMED_GLASS)
    setb(0, 4, z, H_FRAMED_GLASS if z < 35 else CYAN_GLASS)
    setb(4, 4, z, H_FRAMED_GLASS if z < 35 else CYAN_GLASS)

    setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
    fill(1, 5, z, 3, 5, z, H_FRAMED_GLASS if z < 35 else CYAN_GLASS)
    setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})

setb(2, 2, 34, CONTROLS, {'facing': 'south', 'open': 'false', 'virtual': 'false', 'waterlogged': 'false'})
setb(2, 2, 33, CYAN_SEAT)
setb(1, 2, 34, DISPLAY, {'facing': 'east', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})
setb(3, 2, 34, DISPLAY, {'facing': 'west', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})

# Z = 36: Rear Panoramic Tail + Twin Red Taillights
setb(0, 1, 36, SLATE_SLAB, {'type': 'top'})
setb(1, 1, 36, GLOWSTONE)
setb(2, 1, 36, IND_IRON)
setb(3, 1, 36, GLOWSTONE)
setb(4, 1, 36, SLATE_SLAB, {'type': 'top'})
fill(1, 2, 36, 3, 3, 36, H_FRAMED_GLASS)
setb(0, 2, 36, RED_GLASS)
setb(4, 2, 36, RED_GLASS)
setb(1, 4, 36, QUARTZ_STAIRS, {'facing': 'north', 'half': 'bottom'})
setb(2, 4, 36, CYAN_GLASS)
setb(3, 4, 36, QUARTZ_STAIRS, {'facing': 'north', 'half': 'bottom'})

# =========================================================
# SAFETY & ENGINEERING ASSERTIONS
# =========================================================
bogey_hits = [(x, 0, z, grid[(x, 0, z)][0]) for z in range(SZ) for x in (1, 2, 3) if (x, 0, z) in grid]
assert not bogey_hits, f'Y=0 track/bogey channel obstructed: {bogey_hits[:5]}'

gap_hits = [(x, y, z, grid[(x, y, z)][0]) for y in range(SY) for x in range(SX) if (x, y, 19) in grid]
assert not gap_hits, f'Coupling air gap Z=19 obstructed: {gap_hits[:5]}'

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
    'name': 'Create Panorama Tech Train 2-Car v1',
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
print('Coupling gap (Z=19): CLEAR (2 independent cars)')
print('Texture manifest coverage: 100%')
print('\n=== MATERIAL LIST ===')
for b, c in counts.most_common():
    print(f'  {b:36s}: {c:4d} ({c // 64:2d} stacks + {c % 64:2d})')
