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

# Dimensions: 5 wide x 7 tall x 53 long (3-car bi-directional Sci-Fi Maglev Express)
#   Car 1 (Front Bullet Cab + Fusion Core): Z = 0..17  (bogeys at Z=4, 14)
#   Coupling Air Gap 1                    : Z = 18     (100% open air for Super Glue)
#   Car 2 (Panoramic Business Lounge)     : Z = 19..34 (bogeys at Z=22, 31)
#   Coupling Air Gap 2                    : Z = 35     (100% open air for Super Glue)
#   Car 3 (Cargo Vault + Rear Control Cab): Z = 36..52 (bogeys at Z=39, 48)
# Center Y=0 (X=1..3) is 100% open air so pasting over placed Train Bogeys & tracks is collision-free!
SX, SY, SZ = 5, 7, 53
BOGEY_ZS = {4, 14, 22, 31, 39, 48}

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
# MODERN SCI-FI MAGLEV PALETTE (100% verified in JAR + manifest)
# =========================================================
WHITE = 'minecraft:white_concrete'
LIGHT_GRAY = 'minecraft:light_gray_concrete'
GRAY = 'minecraft:gray_concrete'
CYAN = 'minecraft:cyan_concrete'
RED = 'minecraft:red_concrete'
SLATE = 'minecraft:polished_deepslate'
SLATE_SLAB = 'minecraft:polished_deepslate_slab'
SLATE_STAIRS = 'minecraft:polished_deepslate_stairs'
QUARTZ_SLAB = 'minecraft:quartz_slab'
QUARTZ_STAIRS = 'minecraft:quartz_stairs'
BLACK_GLASS = 'minecraft:black_stained_glass'
CYAN_GLASS = 'minecraft:cyan_stained_glass'
BLUE_GLASS = 'minecraft:light_blue_stained_glass'
RED_GLASS = 'minecraft:red_stained_glass'
SEA_LANTERN = 'minecraft:sea_lantern'
GLOWSTONE = 'minecraft:glowstone'
IRON_TRAP = 'minecraft:iron_trapdoor'
END_ROD = 'minecraft:end_rod'

# Create functional & industrial blocks
IND_IRON = 'create:industrial_iron_block'
RAIL_CASING = 'create:railway_casing'
FRAMED_GLASS = 'create:framed_glass'
H_FRAMED_GLASS = 'create:horizontal_framed_glass'
CONTROLS = 'create:controls'
CYAN_SEAT = 'create:cyan_seat'
BLUE_SEAT = 'create:light_blue_seat'
WHITE_SEAT = 'create:white_seat'
DISPLAY = 'create:display_board'
ITEM_VAULT = 'create:item_vault'
PSI = 'create:portable_storage_interface'


def add_side_skirt(z):
    """Sleek aerodynamic maglev side skirts at Y=0, X=0 and X=4 (leaves bogey cutouts)."""
    if z in BOGEY_ZS or (z - 1) in BOGEY_ZS or (z + 1) in BOGEY_ZS:
        return
    if z % 4 == 0:
        setb(0, 0, z, CYAN)
        setb(4, 0, z, CYAN)
    else:
        setb(0, 0, z, SLATE_SLAB, {'type': 'top'})
        setb(4, 0, z, SLATE_SLAB, {'type': 'top'})


# =========================================================
# CAR 1: STREAMLINED BULLET CAB + FUSION CORE (Z = 0..17)
# =========================================================
# Z = 0: Tapered nose tip (X=1..3, Y=1..2)
setb(1, 1, 0, SLATE_SLAB, {'type': 'top'})
setb(2, 1, 0, SLATE)
setb(3, 1, 0, SLATE_SLAB, {'type': 'top'})
setb(1, 2, 0, CYAN_GLASS)
setb(2, 2, 0, WHITE)
setb(3, 2, 0, CYAN_GLASS)

# Z = 1: Widening aero nose + dual headlights
setb(0, 1, 1, SLATE_SLAB, {'type': 'top'})
fill(1, 1, 1, 3, 1, 1, SLATE)
setb(4, 1, 1, SLATE_SLAB, {'type': 'top'})
setb(0, 2, 1, SLATE_STAIRS, {'facing': 'east', 'half': 'bottom'})
setb(1, 2, 1, SEA_LANTERN)
setb(2, 2, 1, WHITE)
setb(3, 2, 1, SEA_LANTERN)
setb(4, 2, 1, SLATE_STAIRS, {'facing': 'west', 'half': 'bottom'})
setb(1, 3, 1, QUARTZ_STAIRS, {'facing': 'south', 'half': 'bottom'})
setb(2, 3, 1, WHITE)
setb(3, 3, 1, QUARTZ_STAIRS, {'facing': 'south', 'half': 'bottom'})

# Z = 2: Nose hood widening with glowing visor
setb(0, 1, 2, GRAY)
fill(1, 1, 2, 3, 1, 2, IND_IRON)
setb(4, 1, 2, GRAY)
setb(0, 2, 2, CYAN)
fill(1, 2, 2, 3, 2, 2, WHITE)
setb(4, 2, 2, CYAN)
setb(0, 3, 2, QUARTZ_STAIRS, {'facing': 'east', 'half': 'bottom'})
fill(1, 3, 2, 3, 3, 2, BLACK_GLASS)
setb(4, 3, 2, QUARTZ_STAIRS, {'facing': 'west', 'half': 'bottom'})

# Z = 3: Sculpted canopy transition
setb(0, 1, 3, GRAY)
fill(1, 1, 3, 3, 1, 3, IND_IRON)
setb(4, 1, 3, GRAY)
setb(0, 2, 3, CYAN)
setb(1, 2, 3, WHITE)
setb(2, 2, 3, SLATE)
setb(3, 2, 3, WHITE)
setb(4, 2, 3, CYAN)
setb(0, 3, 3, BLACK_GLASS)
fill(1, 3, 3, 3, 3, 3, BLACK_GLASS)
setb(4, 3, 3, BLACK_GLASS)
setb(1, 4, 3, QUARTZ_STAIRS, {'facing': 'south', 'half': 'bottom'})
setb(2, 4, 3, BLACK_GLASS)
setb(3, 4, 3, QUARTZ_STAIRS, {'facing': 'south', 'half': 'bottom'})

# Z = 4: Windshield brow & front cockpit frame
setb(0, 1, 4, GRAY)
fill(1, 1, 4, 3, 1, 4, IND_IRON)
setb(4, 1, 4, GRAY)
setb(0, 2, 4, CYAN)
setb(4, 2, 4, CYAN)
setb(0, 3, 4, BLACK_GLASS)
setb(4, 3, 4, BLACK_GLASS)
setb(0, 4, 4, WHITE)
fill(1, 4, 4, 3, 4, 4, BLACK_GLASS)
setb(4, 4, 4, WHITE)
setb(1, 5, 4, QUARTZ_SLAB, {'type': 'bottom'})
setb(2, 5, 4, WHITE)
setb(3, 5, 4, QUARTZ_SLAB, {'type': 'bottom'})

# Z = 5..8: Command Cockpit
for z in range(5, 9):
    add_side_skirt(z)
    setb(0, 1, z, GRAY if z % 2 == 0 else IND_IRON)
    setb(1, 1, z, SLATE)
    setb(2, 1, z, SEA_LANTERN if z == 7 else IND_IRON)
    setb(3, 1, z, SLATE)
    setb(4, 1, z, GRAY if z % 2 == 0 else IND_IRON)

    # Side hull & panoramic cockpit glass
    setb(0, 2, z, CYAN if z <= 6 else WHITE)
    setb(4, 2, z, CYAN if z <= 6 else WHITE)
    glass_t = BLACK_GLASS if z == 5 else (FRAMED_GLASS if z in (6, 7) else WHITE)
    setb(0, 3, z, glass_t)
    setb(4, 3, z, glass_t)
    setb(0, 4, z, CYAN_GLASS if z in (6, 7) else WHITE)
    setb(4, 4, z, CYAN_GLASS if z in (6, 7) else WHITE)

    # Cockpit roof
    setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
    setb(1, 5, z, WHITE)
    setb(2, 5, z, SEA_LANTERN if z == 7 else LIGHT_GRAY)
    setb(3, 5, z, WHITE)
    setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})

# Driver Controls & Side Instrument Display Boards
setb(2, 2, 6, CONTROLS, {'facing': 'north', 'open': 'false', 'virtual': 'false', 'waterlogged': 'false'})
setb(2, 2, 7, CYAN_SEAT)
setb(1, 2, 6, DISPLAY, {'facing': 'east', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})
setb(3, 2, 6, DISPLAY, {'facing': 'west', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})

# Z = 9..16: Fusion Power Core Room
for z in range(9, 17):
    add_side_skirt(z)
    setb(0, 1, z, GRAY if z % 2 == 0 else IND_IRON)
    setb(1, 1, z, SLATE)
    setb(2, 1, z, RAIL_CASING if 10 <= z <= 15 else IND_IRON)
    setb(3, 1, z, SLATE)
    setb(4, 1, z, GRAY if z % 2 == 0 else IND_IRON)

    is_rib = (z in (9, 12, 13, 16))
    if is_rib:
        setb(0, 2, z, IND_IRON if z in (9, 16) else WHITE)
        setb(4, 2, z, IND_IRON if z in (9, 16) else WHITE)
        setb(0, 3, z, WHITE)
        setb(4, 3, z, WHITE)
        setb(0, 4, z, CYAN)
        setb(4, 4, z, CYAN)
    else:
        setb(0, 2, z, CYAN)
        setb(4, 2, z, CYAN)
        setb(0, 3, z, FRAMED_GLASS)
        setb(4, 3, z, FRAMED_GLASS)
        setb(0, 4, z, CYAN_GLASS)
        setb(4, 4, z, CYAN_GLASS)

    # Interior glowing fusion energy core
    if z in (11, 14):
        setb(2, 2, z, SEA_LANTERN)
        setb(2, 3, z, SEA_LANTERN)
        setb(2, 4, z, CYAN_GLASS)
    elif z in (10, 15):
        setb(2, 2, z, CYAN_GLASS)
        setb(2, 3, z, END_ROD, {'facing': 'up'})
        setb(2, 4, z, CYAN_GLASS)
    elif z in (12, 13):
        setb(2, 2, z, RAIL_CASING)
        setb(2, 3, z, SEA_LANTERN)
        setb(2, 4, z, IND_IRON)

    # Roof & sci-fi aero spine
    setb(0, 5, z, QUARTZ_SLAB, {'type': 'bottom'})
    setb(1, 5, z, WHITE)
    setb(2, 5, z, SEA_LANTERN if z in (11, 14) else LIGHT_GRAY)
    setb(3, 5, z, WHITE)
    setb(4, 5, z, QUARTZ_SLAB, {'type': 'bottom'})

    if z in (9, 10, 15, 16):
        setb(2, 6, z, IRON_TRAP, {'facing': 'north', 'half': 'bottom', 'open': 'false', 'powered': 'false', 'waterlogged': 'false'})
    elif z in (12, 13):
        setb(1, 6, z, SLATE_SLAB, {'type': 'bottom'})
        setb(2, 6, z, IND_IRON)
        setb(3, 6, z, SLATE_SLAB, {'type': 'bottom'})
    elif z == 11:
        setb(2, 6, z, END_ROD, {'facing': 'north'})
    elif z == 14:
        setb(2, 6, z, END_ROD, {'facing': 'south'})

# Z = 17: Car 1 Rear Bulkhead (1x3 center gangway at X=2, Y=2..4)
add_side_skirt(17)
fill(0, 1, 17, 4, 1, 17, IND_IRON)
for x in (0, 1, 3, 4):
    fill(x, 2, 17, x, 4, 17, IND_IRON if x in (0, 4) else WHITE)
setb(0, 5, 17, SLATE_SLAB, {'type': 'bottom'})
fill(1, 5, 17, 3, 5, 17, GRAY)
setb(4, 5, 17, SLATE_SLAB, {'type': 'bottom'})

# =========================================================
# COUPLING GAP 1: Z = 18 (100% OPEN AIR FOR SUPER GLUE)
# =========================================================

# =========================================================
# CAR 2: PANORAMIC BUSINESS LOUNGE (Z = 19..34)
# =========================================================
for z in (19, 34):
    # End Bulkheads with 1x3 gangway
    fill(0, 1, z, 4, 1, z, IND_IRON)
    for x in (0, 1, 3, 4):
        fill(x, 2, z, x, 4, z, IND_IRON if x in (0, 4) else WHITE)
    setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
    fill(1, 5, z, 3, 5, z, GRAY)
    setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})
    # Route display board above doorway facing interior
    disp_face = 'south' if z == 19 else 'north'
    setb(2, 4, z, DISPLAY, {'facing': disp_face, 'up': 'false', 'down': 'false', 'waterlogged': 'false'})

for z in range(20, 34):
    add_side_skirt(z)
    # Floor (Y=1)
    setb(0, 1, z, GRAY if z % 2 == 0 else IND_IRON)
    setb(1, 1, z, SLATE)
    setb(2, 1, z, SEA_LANTERN if z in (22, 26, 30) else LIGHT_GRAY)
    setb(3, 1, z, SLATE)
    setb(4, 1, z, GRAY if z % 2 == 0 else IND_IRON)

    in_door = z in (20, 21, 32, 33)
    if in_door:
        # Wide 2x3 open side boarding doors on both X=0 and X=4
        setb(0, 5, z, CYAN)
        setb(4, 5, z, CYAN)
    else:
        # Panoramic Lounge walls & seating
        is_pillar = z in (22, 27, 31)
        setb(0, 2, z, CYAN if z in (24, 29) else WHITE)
        setb(4, 2, z, CYAN if z in (24, 29) else WHITE)
        if is_pillar:
            setb(0, 3, z, WHITE)
            setb(4, 3, z, WHITE)
            setb(0, 4, z, WHITE)
            setb(4, 4, z, WHITE)
        else:
            setb(0, 3, z, FRAMED_GLASS)
            setb(4, 3, z, FRAMED_GLASS)
            setb(0, 4, z, BLUE_GLASS)
            setb(4, 4, z, BLUE_GLASS)

    # Interior futuristic seating (8 seats + 4 side tables)
    if z in (23, 28):
        setb(1, 2, z, BLUE_SEAT)
        setb(3, 2, z, BLUE_SEAT)
    elif z in (25, 30):
        setb(1, 2, z, WHITE_SEAT)
        setb(3, 2, z, WHITE_SEAT)
    elif z in (24, 29):
        setb(1, 2, z, QUARTZ_SLAB, {'type': 'bottom'})
        setb(3, 2, z, QUARTZ_SLAB, {'type': 'bottom'})

    # Skylight roof (Y=5..6)
    if not in_door:
        setb(0, 5, z, QUARTZ_SLAB, {'type': 'bottom'})
        setb(4, 5, z, QUARTZ_SLAB, {'type': 'bottom'})
    setb(1, 5, z, WHITE)
    setb(2, 5, z, H_FRAMED_GLASS if (23 <= z <= 30) else LIGHT_GRAY)
    setb(3, 5, z, WHITE)

    if z in (22, 26, 27, 31):
        setb(1, 6, z, SLATE_SLAB, {'type': 'bottom'})
        setb(3, 6, z, SLATE_SLAB, {'type': 'bottom'})
    elif z in (24, 29):
        setb(2, 6, z, BLUE_GLASS)

# =========================================================
# COUPLING GAP 2: Z = 35 (100% OPEN AIR FOR SUPER GLUE)
# =========================================================

# =========================================================
# CAR 3: AUTOMATED CARGO VAULT + REAR CAB (Z = 36..52)
# =========================================================
# Z = 36: Front bulkhead
fill(0, 1, 36, 4, 1, 36, IND_IRON)
for x in (0, 1, 3, 4):
    fill(x, 2, 36, x, 4, 36, IND_IRON if x in (0, 4) else WHITE)
setb(0, 5, 36, SLATE_SLAB, {'type': 'bottom'})
fill(1, 5, 36, 3, 5, 36, GRAY)
setb(4, 5, 36, SLATE_SLAB, {'type': 'bottom'})

# Z = 37..44: Armored Cargo Vault Bay
for z in range(37, 45):
    add_side_skirt(z)
    setb(0, 1, z, IND_IRON if z % 2 == 0 else GRAY)
    fill(1, 1, z, 3, 1, z, RAIL_CASING if 38 <= z <= 42 else IND_IRON)
    setb(4, 1, z, IND_IRON if z % 2 == 0 else GRAY)

    if z == 40:
        # Dual outward-facing Portable Storage Interfaces for automated station loading!
        setb(0, 2, z, PSI, {'facing': 'west'})
        setb(4, 2, z, PSI, {'facing': 'east'})
        setb(0, 3, z, CYAN)
        setb(4, 3, z, CYAN)
        setb(0, 4, z, WHITE)
        setb(4, 4, z, WHITE)
    elif 38 <= z <= 42:
        setb(0, 2, z, GRAY)
        setb(4, 2, z, GRAY)
        setb(0, 3, z, IND_IRON if z in (38, 42) else WHITE)
        setb(4, 3, z, IND_IRON if z in (38, 42) else WHITE)
        setb(0, 4, z, FRAMED_GLASS if z in (39, 41) else CYAN)
        setb(4, 4, z, FRAMED_GLASS if z in (39, 41) else CYAN)
    else:
        setb(0, 2, z, WHITE)
        setb(4, 2, z, WHITE)
        setb(0, 3, z, CYAN if z == 44 else WHITE)
        setb(4, 3, z, CYAN if z == 44 else WHITE)
        setb(0, 4, z, FRAMED_GLASS if z == 44 else WHITE)
        setb(4, 4, z, FRAMED_GLASS if z == 44 else WHITE)

    # Interior 3x2x5 Create Item Vault storage array
    if 38 <= z <= 42:
        fill(1, 2, z, 3, 3, z, ITEM_VAULT, {'axis': 'z', 'large': 'false'})

    # Roof (Y=5..6)
    setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
    setb(1, 5, z, WHITE)
    setb(2, 5, z, SEA_LANTERN if z in (39, 42) else LIGHT_GRAY)
    setb(3, 5, z, WHITE)
    setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})
    if z in (38, 40, 42):
        setb(2, 6, z, IRON_TRAP, {'facing': 'south', 'half': 'bottom', 'open': 'false', 'powered': 'false', 'waterlogged': 'false'})

# Z = 45..48: Rear Bi-Directional Command Cab
for z in range(45, 49):
    add_side_skirt(z)
    setb(0, 1, z, GRAY if z % 2 == 0 else IND_IRON)
    setb(1, 1, z, SLATE)
    setb(2, 1, z, SEA_LANTERN if z == 45 else IND_IRON)
    setb(3, 1, z, SLATE)
    setb(4, 1, z, GRAY if z % 2 == 0 else IND_IRON)

    setb(0, 2, z, WHITE if z == 45 else CYAN)
    setb(4, 2, z, WHITE if z == 45 else CYAN)
    setb(0, 3, z, FRAMED_GLASS if z in (45, 46) else BLACK_GLASS)
    setb(4, 3, z, FRAMED_GLASS if z in (45, 46) else BLACK_GLASS)
    setb(0, 4, z, CYAN_GLASS if z in (45, 46) else WHITE)
    setb(4, 4, z, CYAN_GLASS if z in (45, 46) else WHITE)

    setb(0, 5, z, SLATE_SLAB, {'type': 'bottom'})
    setb(1, 5, z, WHITE if z < 48 else QUARTZ_SLAB, None if z < 48 else {'type': 'bottom'})
    setb(2, 5, z, LIGHT_GRAY if z < 48 else WHITE)
    setb(3, 5, z, WHITE if z < 48 else QUARTZ_SLAB, None if z < 48 else {'type': 'bottom'})
    setb(4, 5, z, SLATE_SLAB, {'type': 'bottom'})

setb(2, 2, 46, CONTROLS, {'facing': 'south', 'open': 'false', 'virtual': 'false', 'waterlogged': 'false'})
setb(2, 2, 45, CYAN_SEAT)
setb(1, 2, 46, DISPLAY, {'facing': 'east', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})
setb(3, 2, 46, DISPLAY, {'facing': 'west', 'up': 'false', 'down': 'false', 'waterlogged': 'false'})

# Z = 49..52: Streamlined Aero Tail with Glowing Red Taillights
# Z = 49
setb(0, 1, 49, GRAY)
fill(1, 1, 49, 3, 1, 49, IND_IRON)
setb(4, 1, 49, GRAY)
setb(0, 2, 49, CYAN)
setb(1, 2, 49, WHITE)
setb(2, 2, 49, SLATE)
setb(3, 2, 49, WHITE)
setb(4, 2, 49, CYAN)
fill(0, 3, 49, 4, 3, 49, BLACK_GLASS)
setb(1, 4, 49, QUARTZ_STAIRS, {'facing': 'north', 'half': 'bottom'})
setb(2, 4, 49, BLACK_GLASS)
setb(3, 4, 49, QUARTZ_STAIRS, {'facing': 'north', 'half': 'bottom'})

# Z = 50
setb(0, 1, 50, GRAY)
fill(1, 1, 50, 3, 1, 50, IND_IRON)
setb(4, 1, 50, GRAY)
setb(0, 2, 50, RED)
fill(1, 2, 50, 3, 2, 50, WHITE)
setb(4, 2, 50, RED)
setb(0, 3, 50, QUARTZ_STAIRS, {'facing': 'east', 'half': 'bottom'})
fill(1, 3, 50, 3, 3, 50, BLACK_GLASS)
setb(4, 3, 50, QUARTZ_STAIRS, {'facing': 'west', 'half': 'bottom'})

# Z = 51 (Red Taillights)
setb(0, 1, 51, SLATE_SLAB, {'type': 'top'})
fill(1, 1, 51, 3, 1, 51, SLATE)
setb(4, 1, 51, SLATE_SLAB, {'type': 'top'})
setb(0, 2, 51, SLATE_STAIRS, {'facing': 'east', 'half': 'bottom'})
setb(1, 2, 51, GLOWSTONE)
setb(2, 2, 51, RED)
setb(3, 2, 51, GLOWSTONE)
setb(4, 2, 51, SLATE_STAIRS, {'facing': 'west', 'half': 'bottom'})
setb(1, 3, 51, QUARTZ_STAIRS, {'facing': 'north', 'half': 'bottom'})
setb(2, 3, 51, WHITE)
setb(3, 3, 51, QUARTZ_STAIRS, {'facing': 'north', 'half': 'bottom'})

# Z = 52 (Tail Tip)
setb(1, 1, 52, SLATE_SLAB, {'type': 'top'})
setb(2, 1, 52, SLATE)
setb(3, 1, 52, SLATE_SLAB, {'type': 'top'})
setb(1, 2, 52, RED_GLASS)
setb(2, 2, 52, WHITE)
setb(3, 2, 52, RED_GLASS)

# =========================================================
# SAFETY & ENGINEERING ASSERTIONS
# =========================================================
# 1. Center Y=0 (X=1..3) must be 100% open air for tracks & Train Bogeys
bogey_hits = [(x, 0, z, grid[(x, 0, z)][0]) for z in range(SZ) for x in (1, 2, 3) if (x, 0, z) in grid]
assert not bogey_hits, f'Y=0 track/bogey channel obstructed: {bogey_hits[:5]}'

# 2. Coupling gaps Z=18 and Z=35 must be 100% open air for independent Super Glue
gap_hits = [(x, y, z, grid[(x, y, z)][0]) for z in (18, 35) for y in range(SY) for x in range(SX) if (x, y, z) in grid]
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
    'name': 'Create Sci-Fi Maglev Express 5W v1',
    'statePosArrayList': snbt,
    'requiredItems': {}
}

out_path = r'd:\ai agent\MC\create_scifi_train_v1_bg2.txt'
json_str = json.dumps(template_obj, ensure_ascii=False)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(json_str)

print(f'SAVED: {out_path}')
print(f'Dimensions: {SX} x {SY} x {SZ} (volume {SX * SY * SZ})')
print(f'Non-air blocks: {sum(counts.values())} | Unique blockstates: {len(palette)}')
print(f'JSON length: {len(json_str)} chars')
print('Bogey & track channel (Y=0, X=1..3): CLEAR (0 obstructions)')
print('Coupling gaps (Z=18, Z=35): CLEAR (3 independent cars)')
print('Texture manifest coverage: 100%')
print('\n=== MATERIAL LIST ===')
for b, c in counts.most_common():
    print(f'  {b:36s}: {c:4d} ({c // 64:2d} stacks + {c % 64:2d})')
