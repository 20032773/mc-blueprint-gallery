import json
import zipfile
from collections import Counter

CREATE_JAR = r'C:\Users\k0983\AppData\Roaming\ATLauncher\instances\AlltheMonsATMons\mods\create-1.21.1-6.0.10.jar'
with zipfile.ZipFile(CREATE_JAR) as zf:
    CREATE_BLOCKS = {
        n.split('/')[-1].replace('.json', '')
        for n in zf.namelist()
        if n.startswith('assets/create/blockstates/') and n.endswith('.json')
    }

# Dimensions: 53 x 28 x 61 (Chinese Palace Dual-Track Through Station — Survival Friendly)
# Open 7-wide x 9-tall dual train portals on BOTH ends (Z=0..2 and Z=58..60).
SX, SY, SZ = 53, 28, 61
SHED_MID_X = 18
MID_Z = 30

grid = {}


def setb(x, y, z, name, props=None):
    if 0 <= x < SX and 0 <= y < SY and 0 <= z < SZ:
        if name.startswith('create:'):
            bid = name.split(':', 1)[1]
            if bid not in CREATE_BLOCKS:
                raise ValueError(f'Invalid Create block ID: {name}')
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
# EASY-TO-CRAFT CHINESE PALACE (中式宮殿 × Create) PALETTE
# =========================================================
DEEPSLATE = 'minecraft:deepslate_bricks'       # 基礎石基
POL_DEEPSLATE = 'minecraft:polished_deepslate' # 月台深色飾邊
ROOF_ACCENT = 'minecraft:deepslate_tiles'      # 屋簷深色襯邊
STONE_BRICKS = 'minecraft:stone_bricks'        # 外圍石磚台基
MARBLE = 'minecraft:polished_diorite'          # 漢白玉石台基/欄杆
WHITE_WALL = 'minecraft:white_concrete'        # 白牆粉壁
VERMILION = 'minecraft:red_concrete'           # 朱紅宮柱/城門柱
RED_WALL = 'minecraft:red_terracotta'          # 紅牆宮壁
GOLD_TILE = 'minecraft:yellow_terracotta'      # 琉璃金瓦主屋面
GOLD_TRIM = 'minecraft:yellow_concrete'        # 金瓦屋脊/飛簷翹角/導盲線
DOUGONG_CYAN = 'minecraft:cyan_concrete'       # 青綠彩繪斗拱額枋
TIMBER_LOG = 'minecraft:stripped_dark_oak_log' # 深色木構樑架
DARK_OAK = 'minecraft:dark_oak_planks'         # 枕木/櫃檯桌面
SPRUCE_PLANKS = 'minecraft:spruce_planks'      # 天橋地板
SPRUCE_SLAB = 'minecraft:spruce_slab'
SPRUCE_STAIRS = 'minecraft:spruce_stairs'
ANDESITE = 'minecraft:polished_andesite'       # 磨製安山岩月台
GRAVEL = 'minecraft:gravel'                    # 碎石道碴
CHAIN = 'minecraft:chain'
LANTERN = 'minecraft:lantern'
GLOWSTONE = 'minecraft:glowstone'
IRON_BARS = 'minecraft:iron_bars'
BOOKSHELF = 'minecraft:bookshelf'
OAK_LEAVES = 'minecraft:oak_leaves'            # 庭院盆栽綠植

# Easy-to-craft basic Create blocks ONLY
ANDESITE_CASING = 'create:andesite_casing'
GIRDER = 'create:metal_girder'
FRAMED_GLASS = 'create:framed_glass'
H_FRAMED_GLASS = 'create:horizontal_framed_glass'
TILED_GLASS = 'create:tiled_glass'             # 中式花格窗
ANDESITE_SCAFFOLD = 'create:andesite_scaffolding'

# Explicit blockstate property helpers for in-game fidelity
GIRDER_X = {'x': 'true', 'z': 'false', 'top': 'false', 'bottom': 'false'}
GIRDER_Z = {'x': 'false', 'z': 'true', 'top': 'false', 'bottom': 'false'}
HANGING_LANTERN = {'hanging': 'true'}

# =========================================================
# 1. TRAIN SHED FOUNDATION (Y=0) & PLATFORMS (Y=1)
# =========================================================
fill(1, 0, 0, 35, 0, SZ - 1, DEEPSLATE)

# Dual 7-wide Track Beds along entire Z=0..60 (Through-Station)
for z in range(SZ):
    for tx in list(range(10, 17)) + list(range(20, 27)):
        setb(tx, 0, z, GRAVEL)
    if z % 2 == 0:
        for tx in (12, 13, 14, 22, 23, 24):
            setb(tx, 0, z, DARK_OAK)

# Left Platform (X=3..9, Y=1) & Right Platform (X=27..33, Y=1)
for z in range(SZ):
    for x in list(range(3, 10)) + list(range(27, 34)):
        if x in (9, 27):
            setb(x, 1, z, GOLD_TRIM if z % 2 == 0 else POL_DEEPSLATE)
        elif x in (3, 33):
            setb(x, 1, z, MARBLE)
        elif (x + z) % 4 == 0:
            setb(x, 1, z, STONE_BRICKS)
        else:
            setb(x, 1, z, ANDESITE)
    for x in (1, 2):
        setb(x, 0, z, STONE_BRICKS if (x + z) % 2 == 0 else MARBLE)

# Center Divider Island (X=17..19, Y=1, Z=0..60)
for z in range(SZ):
    setb(17, 1, z, POL_DEEPSLATE)
    setb(18, 1, z, ANDESITE_CASING if z % 6 == 2 else MARBLE)
    setb(19, 1, z, POL_DEEPSLATE)

# =========================================================
# 2. TRAIN SHED SIDE WALLS (Vermilion Pillars + White/Red Walls + Dougong Frieze)
# =========================================================
RIB_ZS = [2, 8, 14, 20, 26, 34, 40, 46, 52, 58]

for side_x, outer_x in [(3, 2), (33, 34)]:
    for z in range(2, 59):
        is_rib = (z in RIB_ZS)
        in_opening = (side_x == 33 and 19 <= z <= 41)

        if is_rib:
            fill(side_x, 1, z, side_x, 2, z, MARBLE)
            fill(side_x, 3, z, side_x, 10, z, VERMILION)
            setb(side_x, 11, z, DOUGONG_CYAN)
            setb(side_x, 12, z, GOLD_TRIM)
            setb(side_x, 13, z, ANDESITE_CASING)
            if side_x == 3 or not (17 <= z <= 43):
                fill(outer_x, 1, z, outer_x, 2, z, STONE_BRICKS)
                fill(outer_x, 3, z, outer_x, 9, z, VERMILION)
                setb(outer_x, 10, z, DOUGONG_CYAN)
                setb(outer_x, 11, z, GOLD_TILE)
                setb(outer_x, 12, z, GOLD_TRIM)
        elif in_opening:
            # Grand arched concourse opening between Train Shed & Palace Hall
            if z in (26, 34):
                fill(side_x, 2, z, side_x, 10, z, VERMILION)
                setb(side_x, 11, z, DOUGONG_CYAN)
                setb(side_x, 12, z, GOLD_TRIM)
                setb(side_x, 13, z, ANDESITE_CASING)
            else:
                setb(side_x, 10, z, GIRDER if z in (19, 25, 27, 33, 35, 41) else TILED_GLASS, GIRDER_Z if z in (19, 25, 27, 33, 35, 41) else None)
                setb(side_x, 11, z, DOUGONG_CYAN)
                setb(side_x, 12, z, GOLD_TRIM if z % 2 == 0 else RED_WALL)
                setb(side_x, 13, z, DEEPSLATE)
        else:
            setb(side_x, 1, z, MARBLE)
            setb(side_x, 2, z, STONE_BRICKS)
            setb(side_x, 3, z, RED_WALL)
            if side_x == 3 and 27 <= z <= 33:
                # Left side grand lattice window bay
                if 28 <= z <= 32:
                    for y in range(4, 10):
                        setb(side_x, y, z, TILED_GLASS)
                    setb(side_x, 10, z, FRAMED_GLASS if 29 <= z <= 31 else WHITE_WALL)
                else:
                    fill(side_x, 4, z, side_x, 10, z, WHITE_WALL)
            else:
                rel = (z - 2) % 6
                if rel in (2, 3, 4):
                    for y in range(4, 10):
                        setb(side_x, y, z, TILED_GLASS if rel == 3 else FRAMED_GLASS)
                    setb(side_x, 10, z, WHITE_WALL)
                else:
                    fill(side_x, 4, z, side_x, 10, z, WHITE_WALL)
            setb(side_x, 11, z, DOUGONG_CYAN)
            setb(side_x, 12, z, RED_WALL if z % 2 == 0 else GOLD_TRIM)
            setb(side_x, 13, z, ANDESITE_CASING)

# =========================================================
# 3. DOUBLE-END CEREMONIAL TRAIN PORTALS (Z=0..2 and Z=58..60)
#    Both ends open: 7-wide x 9-tall (Y=1..9) dual tunnels
# =========================================================
for end_z, outer_z in [(2, 0), (58, 60)]:
    mid_z_portal = 1 if end_z == 2 else 59

    # Vertical portal piers framing Track 1 (X=10..16) and Track 2 (X=20..26)
    for px in (3, 9, 17, 19, 27, 33):
        fill(px, 1, end_z, px, 2, end_z, MARBLE)
        fill(px, 3, end_z, px, 10, end_z, VERMILION)
        setb(px, 11, end_z, DOUGONG_CYAN)
        setb(px, 12, end_z, GOLD_TRIM)
    # Center divider pier detail
    fill(18, 2, end_z, 18, 10, end_z, VERMILION)
    setb(18, 11, end_z, DOUGONG_CYAN)
    setb(18, 12, end_z, GOLD_TRIM)

    # Portal lintel above Y=9 (Y=10..13) — keep full 7x9 (Y=1..9) tunnel clear
    for x in range(3, 34):
        if 10 <= x <= 16 or 20 <= x <= 26:
            setb(x, 10, end_z, GIRDER, GIRDER_X)
        else:
            setb(x, 10, end_z, RED_WALL)
        setb(x, 11, end_z, DOUGONG_CYAN)
        setb(x, 12, end_z, GOLD_TRIM if x % 2 == 0 else RED_WALL)
        setb(x, 13, end_z, ANDESITE_CASING)

    # Upturned Chinese Portal Eave Canopy projecting to outer_z
    for z_eave in (mid_z_portal, outer_z):
        for x in range(1, 36):
            if z_eave == mid_z_portal:
                setb(x, 11, z_eave, DOUGONG_CYAN)
                setb(x, 12, z_eave, GOLD_TILE)
            else:
                # Upturned eaves at corners & center
                is_tip = (x <= 3 or x >= 33 or 17 <= x <= 19)
                setb(x, 12 if is_tip else 11, z_eave, GOLD_TRIM if is_tip else GOLD_TILE)
                if x in (1, 35):
                    setb(x, 13, z_eave, GOLD_TRIM)

    # Hanging lanterns at portal entrances (clear of Y=1..9 train envelope)
    for lx in (6, 13, 23, 30):
        if lx in (13, 23):
            setb(lx, 10, mid_z_portal, LANTERN, HANGING_LANTERN)
        else:
            setb(lx, 10, mid_z_portal, CHAIN)
            setb(lx, 9, mid_z_portal, LANTERN, HANGING_LANTERN)

    # Archway gable fill above Y=13 up to roof
    for x in range(4, 33):
        dist = abs(x - SHED_MID_X)
        roof_y = min(22, 13 + int((15 - dist) * 0.62))
        for y in range(14, roof_y):
            if dist <= 4 and y >= 15:
                setb(x, y, end_z, TILED_GLASS if x % 2 == 0 else FRAMED_GLASS)
            elif y % 3 == 0:
                setb(x, y, end_z, VERMILION if x in (8, 12, 18, 24, 28) else WHITE_WALL)
            else:
                setb(x, y, end_z, WHITE_WALL)

# =========================================================
# 4. TRAIN SHED ROOF (Chinese Glazed Gold Tile + Upturned Corner Eaves + Skylight)
# =========================================================
for z in range(1, 60):
    for x in range(1, 36):
        dist = abs(x - SHED_MID_X)
        if dist <= 15:
            # Slight concave Chinese roof curve
            t = (15 - dist) / 15.0
            roof_y = 13 + int(round(9 * (t ** 0.85)))
        else:
            # Projecting outer eaves with upturned ends
            upturn = 1 if (z <= 3 or z >= 57) else 0
            roof_y = 12 + upturn

        is_end_eave = (z <= 2 or z >= 58)
        if dist <= 3 and 5 <= z <= 55:
            # Central Create lattice glass skylight framed by golden cross-ribs
            if z in RIB_ZS:
                setb(x, roof_y, z, GOLD_TRIM)
            else:
                setb(x, roof_y, z, TILED_GLASS)
            if dist == 0 and z % 6 == 0:
                setb(x, roof_y + 1, z, GOLD_TRIM)
        elif is_end_eave:
            setb(x, roof_y, z, GOLD_TRIM if (dist >= 14 or dist == 0) else GOLD_TILE)
        elif dist >= 16:
            setb(x, roof_y, z, GOLD_TRIM if z % 4 == 0 else ROOF_ACCENT)
        else:
            setb(x, roof_y, z, GOLD_TILE)

        # Upturned corner horn finials on the 4 corners of the train shed
        if (x in (1, 35)) and (z in (1, 59)):
            setb(x, roof_y + 1, z, GOLD_TRIM)

# Central Roof Ridge Beam (X=18) & Finials
for z in range(1, 60):
    setb(18, 22, z, GOLD_TRIM if z <= 3 or z >= 57 else GOLD_TILE)
    if z in (1, 59):
        setb(18, 23, z, GOLD_TRIM)

# Interior Rib Trusses & Hanging Palace Lanterns
for z in RIB_ZS:
    for x in range(4, 33):
        dist = abs(x - SHED_MID_X)
        if dist > 3:
            t = (15 - min(15, dist)) / 15.0
            ry = 13 + int(round(9 * (t ** 0.85))) - 1
            setb(x, ry, z, TIMBER_LOG, {'axis': 'x'})
    # Cross tie-beam at Y=13 (connected horizontal metal girder)
    for x in range(4, 33):
        if x in (9, 18, 27):
            setb(x, 13, z, ANDESITE_CASING)
        else:
            setb(x, 13, z, GIRDER, GIRDER_X)
    # Hanging lanterns over platforms
    for lx in (6, 18, 30):
        setb(lx, 12, z, CHAIN)
        setb(lx, 11, z, LANTERN, HANGING_LANTERN)

# =========================================================
# 5. COVERED CHINESE FOOTBRIDGE (Z=27..33, Y=10..15, X=3..33)
#    Clears Y=1..9 for tall Create trains!
# =========================================================
for x in range(4, 33):
    for z in range(28, 33):
        if z in (28, 32):
            if x % 4 == 0:
                setb(x, 10, z, TIMBER_LOG, {'axis': 'x'})
            else:
                setb(x, 10, z, DARK_OAK)
            setb(x, 11, z, IRON_BARS if x % 2 == 0 else VERMILION)
            setb(x, 12, z, TILED_GLASS if x % 2 == 0 else VERMILION)
            setb(x, 13, z, DOUGONG_CYAN)
        else:
            setb(x, 10, z, SPRUCE_PLANKS if (x + z) % 2 == 0 else SPRUCE_SLAB)
        # Mini pitched bridge roof at Y=14..15
        if z in (28, 32):
            setb(x, 14, z, GOLD_TILE)
        elif z in (29, 31):
            setb(x, 14, z, GOLD_TILE)
        elif z == 30:
            setb(x, 15, z, GOLD_TRIM)

# Footbridge Stairs on Left Platform (X=4..7) and Right Platform (X=29..32)
# Descending along Z=27 -> Z=18 (North) and Z=33 -> Z=42 (South)
for step in range(9):
    y_st = 10 - step
    z_n = 27 - step
    z_s = 33 + step
    for sx in (5, 6):
        setb(sx, y_st, z_n, SPRUCE_STAIRS, {'facing': 'south'})
        setb(sx, y_st, z_s, SPRUCE_STAIRS, {'facing': 'north'})
    for sx in (30, 31):
        setb(sx, y_st, z_n, SPRUCE_STAIRS, {'facing': 'south'})
        setb(sx, y_st, z_s, SPRUCE_STAIRS, {'facing': 'north'})

# =========================================================
# 6. GRAND CHINESE PALACE HALL & MARBLE TERRACE (X=34..52, Z=12..48)
# =========================================================
# Marble Terrace Foundation (Y=0..1)
fill(34, 0, 12, 50, 0, 48, STONE_BRICKS)
fill(34, 1, 14, 49, 1, 46, MARBLE)

# Ceremonial Front Steps (X=50..52, Z=24..36)
for step_x, sy in [(50, 1), (51, 0), (52, 0)]:
    for z in range(24, 37):
        setb(step_x, sy, z, MARBLE if step_x == 50 else STONE_BRICKS)

# Marble Balustrade Posts around Terrace
for z in range(14, 47, 2):
    if not (24 <= z <= 36):
        setb(49, 2, z, MARBLE)
        if z % 4 == 0:
            setb(49, 3, z, LANTERN)
for x in range(35, 49, 2):
    setb(x, 2, 14, MARBLE)
    setb(x, 2, 46, MARBLE)

# Palace Hall Floor (Y=1, X=34..48, Z=15..45)
for x in range(34, 49):
    for z in range(15, 46):
        if (x + z) % 4 == 0:
            setb(x, 1, z, POL_DEEPSLATE)
        elif (x + z) % 2 == 0:
            setb(x, 1, z, MARBLE)
        else:
            setb(x, 1, z, ANDESITE)

# Palace Hall Colonnade & Walls (Y=2..10, X=34..47, Z=16..44)
HALL_XS = [34, 38, 42, 47]
HALL_ZS = [16, 20, 24, 28, 32, 36, 40, 44]

# Perimeter walls (Z=16, Z=44, and X=47 front facade with grand triple entrance Z=25..35)
for z in range(16, 45):
    is_col_z = (z in HALL_ZS)
    # Front Facade at X=47
    if is_col_z:
        fill(47, 2, z, 47, 10, z, VERMILION)
    elif 25 <= z <= 35:
        # Grand Triple Imperial Entrance (Z=25..35 open up to Y=7)
        if z in (28, 32):
            fill(47, 2, z, 47, 10, z, VERMILION)
        else:
            setb(47, 8, z, DOUGONG_CYAN)
            setb(47, 9, z, TILED_GLASS if z % 2 == 0 else RED_WALL)
            setb(47, 10, z, GOLD_TRIM)
    else:
        setb(47, 2, z, MARBLE)
        setb(47, 3, z, RED_WALL)
        for y in range(4, 9):
            setb(47, y, z, TILED_GLASS)
        setb(47, 9, z, RED_WALL)
        setb(47, 10, z, DOUGONG_CYAN)

for x in range(34, 48):
    is_col_x = (x in HALL_XS)
    for z_side in (16, 44):
        if is_col_x:
            fill(x, 2, z_side, x, 10, z_side, VERMILION)
        else:
            setb(x, 2, z_side, MARBLE)
            setb(x, 3, z_side, RED_WALL)
            for y in range(4, 9):
                setb(x, y, z_side, TILED_GLASS if x % 2 == 1 else FRAMED_GLASS)
            setb(x, 9, z_side, RED_WALL)
            setb(x, 10, z_side, DOUGONG_CYAN)

# Interior Palace Columns supporting upper roof
for hx in (38, 42):
    for hz in (20, 24, 36, 40):
        fill(hx, 2, hz, hx, 17, hz, VERMILION)

# =========================================================
# 7. DOUBLE-EAVE CHINESE IMPERIAL ROOF (重簷廡殿頂飛簷)
# =========================================================
# Lower Eave (Y=11..13, X=33..50, Z=13..47)
for x in range(33, 51):
    for z in range(13, 48):
        on_outer = (x in (33, 49, 50) or z in (13, 14, 46, 47))
        if on_outer:
            is_corner = (x >= 48 or x <= 34) and (z <= 15 or z >= 45)
            is_tip = (x in (33, 50) and z in (13, 47))
            ry = 12 if is_corner else 11
            if x == 33 and 19 <= z <= 41:
                continue  # Keep connection to train shed open
            setb(x, ry, z, GOLD_TRIM if is_corner else GOLD_TILE)
            if is_tip:
                setb(x, ry + 1, z, GOLD_TRIM)
            if x in (48, 49) and not (z in (13, 47)):
                setb(x, 10, z, DOUGONG_CYAN)

# Upper Story Clerestory Walls (Y=12..17, X=35..46, Z=18..42)
for z in range(18, 43):
    for x in (35, 46):
        if z in (18, 22, 26, 30, 34, 38, 42):
            fill(x, 12, z, x, 17, z, VERMILION)
        else:
            fill(x, 12, z, x, 13, z, RED_WALL)
            fill(x, 14, z, x, 16, z, TILED_GLASS if z % 2 == 0 else FRAMED_GLASS)
            setb(x, 17, z, DOUGONG_CYAN)

for x in range(35, 47):
    for z in (18, 42):
        if x in (35, 38, 42, 46):
            fill(x, 12, z, x, 17, z, VERMILION)
        else:
            fill(x, 12, z, x, 13, z, RED_WALL)
            fill(x, 14, z, x, 16, z, TILED_GLASS if x % 2 == 0 else FRAMED_GLASS)
            setb(x, 17, z, DOUGONG_CYAN)

# Upper Imperial Roof (Y=18..26, X=33..49, Z=15..45)
# Hip-and-gable sloped roof centered at X=41, Z=30
for x in range(33, 50):
    for z in range(15, 46):
        dx = abs(x - 41)
        dz = max(0, abs(z - 30) - 7)  # Flat central ridge from Z=23..37
        d = max(dx, dz)
        is_corner_horn = (dx >= 7 and dz >= 7)
        if d <= 8:
            ry = 18 + (8 - d)
            if is_corner_horn:
                ry += 1
            is_ridge = (dx == 0 and abs(z - 30) <= 7) or (dx == dz and dx >= 4)
            setb(x, ry, z, GOLD_TRIM if (is_ridge or is_corner_horn) else GOLD_TILE)
            if x in (33, 49) and z in (15, 45):
                setb(x, ry + 1, z, GOLD_TRIM)

# Roof Ridge Finial (正脊裝飾)
for z in range(23, 38):
    setb(41, 27, z, GOLD_TRIM if z in (23, 30, 37) else GOLD_TILE)

# =========================================================
# 8. INTERIOR & FORECOURT DETAILS (Ticket Counters, Benches, Lanterns, Planters)
# =========================================================
# Ticket Counters (X=36..37, Z=19..23 and Z=37..41)
for tz_base in (19, 37):
    for z in range(tz_base, tz_base + 5):
        setb(36, 2, z, ANDESITE_CASING if z % 2 == 0 else DARK_OAK)
        setb(37, 2, z, SPRUCE_SLAB)
        setb(35, 2, z, BOOKSHELF if z % 2 == 1 else DARK_OAK)
    setb(37, 3, tz_base, LANTERN)
    setb(37, 3, tz_base + 4, LANTERN)

# Waiting Benches in Palace Hall (X=41..43, Z=21..23 & Z=37..39)
for bz in (21, 22, 38, 39):
    setb(43, 2, bz, SPRUCE_STAIRS, {'facing': 'west'})
    setb(41, 2, bz, SPRUCE_SLAB)

# Palace Hall Hanging Chandeliers
for lx, lz in [(41, 24), (41, 30), (41, 36), (45, 30)]:
    fill(lx, 14, lz, lx, 17, lz, CHAIN)
    setb(lx, 13, lz, GLOWSTONE)
    setb(lx, 12, lz, LANTERN, HANGING_LANTERN)

# Entrance Ceremonial Lanterns & Planters on Forecourt (X=49, Z=23 & Z=37)
for pz in (21, 39):
    fill(49, 2, pz, 49, 2, pz, MARBLE)
    setb(49, 3, pz, OAK_LEAVES)
    setb(49, 4, pz, OAK_LEAVES)

# Platform Benches & Warm Glowstone Floor Lighting
for pz in (10, 22, 38, 50):
    setb(6, 2, pz, SPRUCE_STAIRS, {'facing': 'east'})
    setb(6, 2, pz + 1, SPRUCE_STAIRS, {'facing': 'east'})
    setb(30, 2, pz, SPRUCE_STAIRS, {'facing': 'west'})
    setb(30, 2, pz + 1, SPRUCE_STAIRS, {'facing': 'west'})

for lz in range(6, 56, 6):
    for lx in (5, 8, 28, 31):
        setb(lx, 0, lz, GLOWSTONE)
        setb(lx, 1, lz, FRAMED_GLASS)

# =========================================================
# 9. VERIFY TRACK CLEARANCE (X=10..16 & X=20..26, Y=1..9, Z=0..60)
# =========================================================
obstructions = []
for z in range(SZ):
    for y in range(1, 10):
        for x in list(range(10, 17)) + list(range(20, 27)):
            if (x, y, z) in grid:
                obstructions.append((x, y, z, grid[(x, y, z)][0]))
if obstructions:
    raise RuntimeError(f'Track tunnel obstructed! Sample: {obstructions[:5]}')

# =========================================================
# 10. SERIALIZE TO BUILDING GADGETS 2 (21.1.1) JSON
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
    'name': 'Create Chinese Palace Dual-Track Station v1',
    'statePosArrayList': snbt,
    'requiredItems': {}
}

out_path = r'd:\ai agent\MC\create_chinese_station_bg2.txt'
json_str = json.dumps(template_obj, ensure_ascii=False)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(json_str)

print(f'SAVED: {out_path}')
print(f'Dimensions: {SX} x {SY} x {SZ} (volume {SX * SY * SZ})')
print(f'Non-air blocks: {sum(counts.values())} | Unique blockstates: {len(palette)}')
print(f'JSON length: {len(json_str)} chars')
print('Track tunnel clearance (X=10..16 & 20..26, Y=1..9, Z=0..60): CLEAR (0 obstructions)')
print('\n=== SURVIVAL-FRIENDLY MATERIAL LIST ===')
for b, c in counts.most_common():
    print(f'  {b:34s}: {c:5d} ({c // 64:2d} stacks + {c % 64:2d})')
