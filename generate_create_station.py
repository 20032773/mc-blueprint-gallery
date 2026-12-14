import json, math, zipfile
from collections import Counter

CREATE_JAR = r'C:\Users\k0983\AppData\Roaming\ATLauncher\instances\AlltheMonsATMons\mods\create-1.21.1-6.0.10.jar'
with zipfile.ZipFile(CREATE_JAR) as zf:
    CREATE_BLOCKS = {
        n.split('/')[-1].replace('.json', '')
        for n in zf.namelist()
        if n.startswith('assets/create/blockstates/') and n.endswith('.json')
    }

# Dimensions: 53 x 27 x 61 (Japanese-Style Create Grand Terminus — Survival Friendly Palette)
# After Z-mirror at Section 8B:
#   Facing Main City Gate (+X side) from outside looking in:
#     Left side  (Z=52..60): Enclosed Japanese Terminus Headwall + Departure Board + Buffer Stops
#     Right side (Z=0..2)  : Open 7-wide x 9-tall Dual Train Portal
SX, SY, SZ = 53, 27, 61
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
# EASY-TO-CRAFT JAPANESE (和風 × Create) PALETTE
# =========================================================
DEEPSLATE = 'minecraft:deepslate_bricks'       # 石垣底座 (Stonecutter 1:1 from cobbled deepslate)
POL_DEEPSLATE = 'minecraft:polished_deepslate' # 屋脊與深色飾邊
ROOF_TILE = 'minecraft:deepslate_tiles'        # 日式黑瓦 (Kawara roof tiles)
WHITE_WALL = 'minecraft:white_concrete'        # 日式漆喰白牆 (Shikkui plaster)
VERMILION = 'minecraft:red_concrete'           # 朱紅鳥居/城門梁柱點綴
SAFETY_LINE = 'minecraft:yellow_concrete'      # JR 日式月台黃色導盲線
TIMBER_LOG = 'minecraft:stripped_dark_oak_log' # 深色木構立柱
DARK_OAK = 'minecraft:dark_oak_planks'         # 深色橡木橫樑/桌面
SPRUCE_PLANKS = 'minecraft:spruce_planks'      # 雲杉地板/天橋
SPRUCE_SLAB = 'minecraft:spruce_slab'
SPRUCE_STAIRS = 'minecraft:spruce_stairs'
ANDESITE = 'minecraft:polished_andesite'       # 磨製安山岩月台
STONE_BRICKS = 'minecraft:stone_bricks'        # 外側步道石磚
GRAVEL = 'minecraft:gravel'                    # 碎石道碴
CHAIN = 'minecraft:chain'
LANTERN = 'minecraft:lantern'
GLOWSTONE = 'minecraft:glowstone'              # 螢光石照明（取代蛙光燈）
IRON_BARS = 'minecraft:iron_bars'
BOOKSHELF = 'minecraft:bookshelf'
SAKURA_LEAVES = 'minecraft:cherry_leaves'      # 櫻花樹葉盆栽

# Easy-to-craft basic Create blocks ONLY (no brass/copper/ochrum/crimsite/limestone!)
ANDESITE_CASING = 'create:andesite_casing'
GIRDER = 'create:metal_girder'
FRAMED_GLASS = 'create:framed_glass'           # 障子格窗質感
H_FRAMED_GLASS = 'create:horizontal_framed_glass'
TILED_GLASS = 'create:tiled_glass'
ANDESITE_SCAFFOLD = 'create:andesite_scaffolding'

# =========================================================
# 1. TRAIN SHED FOUNDATION (Y=0) & PLATFORMS (Y=1)
# =========================================================
fill(1, 0, 0, 35, 0, SZ - 1, DEEPSLATE)

for z in range(7, SZ):
    for tx in list(range(10, 17)) + list(range(20, 27)):
        setb(tx, 0, z, GRAVEL)
    if z % 2 == 0:
        for tx in (12, 13, 14, 22, 23, 24):
            setb(tx, 0, z, DARK_OAK)

# Left Platform (X=3..9, Y=1) & Right Platform (X=27..33, Y=1)
for z in range(2, SZ):
    for x in list(range(3, 10)) + list(range(27, 34)):
        if x in (9, 27) and z >= 7:
            setb(x, 1, z, SAFETY_LINE if z % 2 == 0 else POL_DEEPSLATE)
        elif (x + z) % 4 == 0:
            setb(x, 1, z, STONE_BRICKS)
        else:
            setb(x, 1, z, ANDESITE)
    for x in (1, 2):
        setb(x, 0, z, STONE_BRICKS if (x + z) % 2 == 0 else POL_DEEPSLATE)

# Terminus End Connecting Concourse Walkway (Z=3..6, X=3..33, Y=1)
for z in range(3, 7):
    for x in range(3, 34):
        if z == 6 and (10 <= x <= 16 or 20 <= x <= 26):
            setb(x, 1, z, SAFETY_LINE if x % 2 == 0 else POL_DEEPSLATE)
        elif (x + z) % 2 == 0:
            setb(x, 1, z, STONE_BRICKS)
        else:
            setb(x, 1, z, ANDESITE)

# Center Divider Island (X=17..19, Y=1, Z=7..60)
for z in range(7, SZ):
    setb(17, 1, z, POL_DEEPSLATE)
    setb(18, 1, z, ANDESITE_CASING if z % 6 == 2 else DEEPSLATE)
    setb(19, 1, z, POL_DEEPSLATE)

# =========================================================
# 2. TRAIN SHED SIDE WALLS (Japanese Shikkui White Walls + Dark Timber)
# =========================================================
RIB_ZS = [2, 8, 14, 20, 26, 34, 40, 46, 52, 58]

for side_x, outer_x in [(3, 2), (33, 34)]:
    for z in range(2, 59):
        is_rib = (z in RIB_ZS)
        in_opening = (side_x == 33 and 21 <= z <= 39)

        if is_rib:
            fill(side_x, 1, z, side_x, 3, z, DEEPSLATE)
            fill(side_x, 4, z, side_x, 11, z, TIMBER_LOG, {'axis': 'y'})
            setb(side_x, 12, z, VERMILION)
            setb(side_x, 13, z, ANDESITE_CASING)
            if side_x == 3 or not (16 <= z <= 44):
                fill(outer_x, 1, z, outer_x, 2, z, DEEPSLATE)
                fill(outer_x, 3, z, outer_x, 10, z, TIMBER_LOG, {'axis': 'y'})
                setb(outer_x, 11, z, DARK_OAK)
                setb(outer_x, 12, z, ROOF_TILE)
        elif in_opening:
            if z in (26, 34):
                fill(side_x, 2, z, side_x, 11, z, TIMBER_LOG, {'axis': 'y'})
                setb(side_x, 12, z, VERMILION)
                setb(side_x, 13, z, ANDESITE_CASING)
            else:
                setb(side_x, 10, z, GIRDER if z in (21, 25, 27, 33, 35, 39) else FRAMED_GLASS)
                setb(side_x, 11, z, FRAMED_GLASS)
                setb(side_x, 12, z, VERMILION if z % 2 == 0 else DARK_OAK)
                setb(side_x, 13, z, DEEPSLATE)
        else:
            setb(side_x, 1, z, DEEPSLATE)
            setb(side_x, 2, z, DEEPSLATE)
            setb(side_x, 3, z, DARK_OAK)
            if side_x == 3 and 27 <= z <= 33:
                if 28 <= z <= 32:
                    for y in range(4, 10):
                        setb(side_x, y, z, FRAMED_GLASS)
                    setb(side_x, 10, z, FRAMED_GLASS if 29 <= z <= 31 else WHITE_WALL)
                    setb(side_x, 11, z, FRAMED_GLASS if z == 30 else WHITE_WALL)
                else:
                    fill(side_x, 4, z, side_x, 11, z, WHITE_WALL)
            else:
                rel = (z - 2) % 6
                if rel in (2, 3, 4):
                    for y in range(4, 10):
                        setb(side_x, y, z, FRAMED_GLASS)
                    setb(side_x, 10, z, FRAMED_GLASS if rel == 3 else WHITE_WALL)
                    setb(side_x, 11, z, WHITE_WALL)
                else:
                    fill(side_x, 4, z, side_x, 11, z, WHITE_WALL)
            setb(side_x, 12, z, DARK_OAK if z % 2 == 0 else VERMILION)
            setb(side_x, 13, z, DEEPSLATE)

# =========================================================
# 3. SOARING KAWARA BARREL VAULT ROOF (Deepslate Tiles + Skylight)
# =========================================================
arch_profile = {}
for x in range(3, 34):
    dx = (x - SHED_MID_X) / 15.0
    val = max(0.0, 1.0 - dx * dx)
    arch_profile[x] = 13 + int(round(8.0 * math.sqrt(val)))

for z in range(1, 60):
    is_rib = (z in RIB_ZS)
    is_end = (z in (1, 2, 58, 59))
    for x in range(3, 34):
        y = arch_profile[x]
        if is_end:
            setb(x, y, z, DEEPSLATE if z in (1, 59) else POL_DEEPSLATE)
            if y - 1 >= 13:
                setb(x, y - 1, z, GIRDER)
        elif is_rib:
            setb(x, y, z, POL_DEEPSLATE if abs(x - SHED_MID_X) >= 5 else TILED_GLASS)
            setb(x, y - 1, z, DARK_OAK if x in (SHED_MID_X, 9, 27) else GIRDER)
        else:
            if 14 <= x <= 22:
                setb(x, y, z, TILED_GLASS if z % 2 == 0 else H_FRAMED_GLASS)
            elif abs(x - SHED_MID_X) in (5, 11):
                setb(x, y, z, POL_DEEPSLATE)
            else:
                setb(x, y, z, ROOF_TILE)

        if x < SHED_MID_X:
            ny = arch_profile[x + 1]
            for gy in range(y + 1, ny):
                setb(x, gy, z, GIRDER if (is_rib or is_end) else ROOF_TILE)
        elif x > SHED_MID_X:
            ny = arch_profile[x - 1]
            for gy in range(y + 1, ny):
                setb(x, gy, z, GIRDER if (is_rib or is_end) else ROOF_TILE)

# =========================================================
# 4A. TERMINUS GRAND HEADWALL & BUFFER STOPS (Z=0..8 before mirror)
# =========================================================
for x in range(3, 34):
    top_y = arch_profile[x] - 1
    for y in range(1, top_y + 1):
        if x in (3, 9, 10, 17, 19, 26, 27, 33):
            if y <= 3:
                setb(x, y, 2, DEEPSLATE)
            elif y in (10, 11):
                setb(x, y, 2, VERMILION)
            else:
                setb(x, y, 2, TIMBER_LOG, {'axis': 'y'})
        elif y <= 3:
            setb(x, y, 2, DEEPSLATE if y <= 2 else DARK_OAK)
        elif y == 11:
            setb(x, y, 2, GIRDER if x % 2 == 0 else VERMILION)
        elif y < 11:
            if 11 <= x <= 25:
                if y in (4, 10) or x in (11, 25):
                    setb(x, y, 2, DARK_OAK)
                else:
                    setb(x, y, 2, POL_DEEPSLATE)
            else:
                if (5 <= x <= 7 or 29 <= x <= 31) and 5 <= y <= 9:
                    setb(x, y, 2, FRAMED_GLASS)
                else:
                    setb(x, y, 2, WHITE_WALL)
        else:
            dist2 = (x - SHED_MID_X) ** 2 + (y - 15) ** 2
            if dist2 <= 1:
                setb(x, y, 2, GLOWSTONE)
            elif dist2 <= 9:
                setb(x, y, 2, VERMILION if dist2 >= 5 else TILED_GLASS)
            elif x == SHED_MID_X or y == 15:
                setb(x, y, 2, GIRDER)
            else:
                setb(x, y, 2, FRAMED_GLASS)

for bx in (3, 9, 17, 19, 27, 33):
    fill(bx, 1, 1, bx, 3, 1, DEEPSLATE)
    fill(bx, 4, 1, bx, 11, 1, TIMBER_LOG, {'axis': 'y'})
    setb(bx, 12, 1, VERMILION)
    setb(bx, 13, 1, ROOF_TILE)

for lx in (10, 26):
    setb(lx, 6, 1, VERMILION)
    setb(lx, 5, 1, LANTERN, {'hanging': 'true', 'waterlogged': 'false'})

for x in range(11, 26):
    setb(x, 3, 3, SPRUCE_SLAB, {'type': 'top', 'waterlogged': 'false'})
    if x in (11, 18, 25):
        setb(x, 2, 3, ANDESITE_CASING)

# Sakura planters & wooden benches at terminus concourse
for px in (4, 8, 28, 32):
    setb(px, 2, 3, DARK_OAK)
    setb(px, 3, 3, SAKURA_LEAVES, {'distance': '1', 'persistent': 'true', 'waterlogged': 'false'})
    setb(px, 4, 3, SAKURA_LEAVES, {'distance': '1', 'persistent': 'true', 'waterlogged': 'false'})
for bx in (5, 6, 7, 29, 30, 31):
    setb(bx, 2, 3, SPRUCE_STAIRS, {'facing': 'north', 'half': 'bottom', 'shape': 'straight', 'waterlogged': 'false'})

# Twin Buffer Stops at Z=7..8
for track_cx in (13, 23):
    for dx in (-2, -1, 0, 1, 2):
        bx = track_cx + dx
        setb(bx, 1, 7, DEEPSLATE if abs(dx) == 2 else GIRDER)
        setb(bx, 2, 7, GIRDER if abs(dx) <= 1 else ANDESITE_CASING)
        if abs(dx) <= 1:
            setb(bx, 1, 8, POL_DEEPSLATE)
            setb(bx, 2, 8, SAFETY_LINE if dx == 0 else VERMILION)
        else:
            setb(bx, 1, 8, ANDESITE_CASING)
            setb(bx, 2, 8, DARK_OAK)
    setb(track_cx, 3, 7, LANTERN, {'hanging': 'false', 'waterlogged': 'false'})
    for dx in (-2, -1, 0, 1, 2):
        setb(track_cx + dx, 2, 6, IRON_BARS if abs(dx) <= 1 else GIRDER)

# =========================================================
# 4B. OPEN GRAND TRAIN PORTAL AT OPPOSITE END (Z=58 before mirror)
# =========================================================
for x in list(range(3, 10)) + list(range(27, 34)):
    top_y = arch_profile[x] - 1
    for y in range(2, top_y + 1):
        if x in (3, 9, 27, 33):
            setb(x, y, 58, TIMBER_LOG, {'axis': 'y'} if y <= 11 else None)
            if y > 11:
                setb(x, y, 58, VERMILION)
        elif 4 <= y <= 10 and x in (5, 6, 7, 29, 30, 31):
            setb(x, y, 58, FRAMED_GLASS)
        elif y <= 3:
            setb(x, y, 58, DEEPSLATE)
        else:
            setb(x, y, 58, WHITE_WALL)

fill(17, 2, 58, 19, 3, 58, DEEPSLATE)
fill(18, 4, 58, 18, 10, 58, TIMBER_LOG, {'axis': 'y'})
for px in (17, 18, 19):
    setb(px, 11, 58, VERMILION)

for x in range(10, 27):
    setb(x, 11, 58, GIRDER if x not in (17, 18, 19) else VERMILION)
    for y in range(12, arch_profile[x] - 1):
        if x == SHED_MID_X or y == 16:
            setb(x, y, 58, GIRDER)
        elif (x - SHED_MID_X) ** 2 + (y - 16) ** 2 <= 6:
            setb(x, y, 58, GLOWSTONE if (x == SHED_MID_X and y == 16) else VERMILION)
        else:
            setb(x, y, 58, FRAMED_GLASS)

# =========================================================
# 5. CENTRAL JAPANESE PAGODA CUPOLA ON ROOF (X=14..22, Z=26..34, Y=20..26)
# =========================================================
for x in range(15, 22):
    for z in range(27, 34):
        setb(x, 21, z, 'minecraft:air')

for y in range(20, 25):
    for x in range(14, 23):
        for z in range(26, 35):
            on_x = x in (14, 22)
            on_z = z in (26, 34)
            if on_x and on_z:
                setb(x, y, z, VERMILION if y in (20, 24) else TIMBER_LOG, {'axis': 'y'} if y not in (20, 24) else None)
            elif on_x or on_z:
                if 21 <= y <= 23 and (16 <= x <= 20 or 28 <= z <= 32):
                    if y == 22 and (x == SHED_MID_X or z == MID_Z):
                        setb(x, y, z, GLOWSTONE)
                    else:
                        setb(x, y, z, FRAMED_GLASS)
                else:
                    setb(x, y, z, DARK_OAK if y == 24 else WHITE_WALL)

# Flared Japanese eaves on cupola
fill(13, 25, 25, 23, 25, 35, ROOF_TILE)
fill(14, 25, 26, 22, 25, 34, POL_DEEPSLATE)
fill(16, 26, 28, 20, 26, 32, ROOF_TILE)
setb(SHED_MID_X, 26, MID_Z, GLOWSTONE)

# =========================================================
# 6. OVERHEAD PEDESTRIAN SKYBRIDGE (Z=29..31, Y=10 -> 9-BLOCK TRAIN CLEARANCE)
# =========================================================
for x in range(9, 28):
    for z in (29, 30, 31):
        setb(x, 10, z, GIRDER if z in (29, 31) else SPRUCE_PLANKS)
    setb(x, 11, 29, IRON_BARS)
    setb(x, 11, 31, IRON_BARS)

for px in (9, 18, 27):
    for pz in (29, 31):
        fill(px, 2, pz, px, 9, pz, GIRDER)
        setb(px, 2, pz, ANDESITE_CASING)
        setb(px, 9, pz, VERMILION)

for step in range(9):
    sy = 10 - step
    sz = 28 - step
    for sx in (6, 7, 29, 30):
        setb(sx, sy, sz, SPRUCE_STAIRS, {'facing': 'south', 'half': 'bottom', 'shape': 'straight', 'waterlogged': 'false'})
        if sy - 1 >= 2:
            setb(sx, sy - 1, sz, ANDESITE_SCAFFOLD if step % 2 == 0 else SPRUCE_PLANKS)
for sx in (6, 7, 29, 30):
    for lz in (29, 30, 31):
        setb(sx, 10, lz, SPRUCE_PLANKS)
    setb(sx, 11, 31, IRON_BARS)

# =========================================================
# 7. JAPANESE CONCOURSE HALL + TICKET COUNTER + TWIN-TOWER GATE (X=34..52, Z=16..44)
# =========================================================
fill(34, 0, 16, 52, 0, 44, DEEPSLATE)
for x in range(34, 51):
    for z in range(17, 44):
        if x in (34, 49) or z in (17, 43):
            setb(x, 1, z, POL_DEEPSLATE)
        elif (x + z) % 2 == 0:
            setb(x, 1, z, STONE_BRICKS)
        else:
            setb(x, 1, z, ANDESITE)

for z in range(25, 36):
    setb(50, 1, z, STONE_BRICKS)
    setb(51, 1, z, STONE_BRICKS)
    setb(52, 0, z, STONE_BRICKS)

for wz in (17, 43):
    for x in range(34, 50):
        if x in (34, 39, 44, 49):
            fill(x, 1, wz, x, 3, wz, DEEPSLATE)
            fill(x, 4, wz, x, 11, wz, TIMBER_LOG, {'axis': 'y'})
            setb(x, 12, wz, VERMILION)
        else:
            setb(x, 1, wz, DEEPSLATE)
            setb(x, 2, wz, DEEPSLATE)
            setb(x, 3, wz, DARK_OAK)
            if x in (36, 37, 41, 42, 46, 47):
                for y in range(4, 10):
                    setb(x, y, wz, FRAMED_GLASS)
                setb(x, 10, wz, WHITE_WALL)
                setb(x, 11, wz, WHITE_WALL)
            else:
                fill(x, 4, wz, x, 11, wz, WHITE_WALL)
            setb(x, 12, wz, DARK_OAK)

for x in range(34, 50):
    for z in range(17, 44):
        dz = abs(z - MID_Z)
        ry = min(17, 13 + max(0, (13 - dz) // 2))
        if x in (34, 39, 44, 49):
            setb(x, ry, z, POL_DEEPSLATE)
            setb(x, ry - 1, z, GIRDER)
        elif 27 <= z <= 33 and 36 <= x <= 47:
            setb(x, ry, z, TILED_GLASS if x % 2 == 0 else FRAMED_GLASS)
        else:
            setb(x, ry, z, ROOF_TILE if dz > 6 else POL_DEEPSLATE)

# Twin Japanese Castle-Gate Towers (Shiro-style white walls, dark timber & flared kawara eaves)
for tz1, tz2 in [(16, 23), (37, 44)]:
    t_mid_z = (tz1 + tz2) // 2
    for y in range(1, 20):
        for x in range(46, 52):
            for z in range(tz1, tz2 + 1):
                on_x = x in (46, 51)
                on_z = z in (tz1, tz2)
                if on_x and on_z:
                    if y <= 4:
                        setb(x, y, z, DEEPSLATE)
                    elif y in (10, 15, 19):
                        setb(x, y, z, VERMILION)
                    else:
                        setb(x, y, z, TIMBER_LOG, {'axis': 'y'})
                elif on_x or on_z:
                    is_win_pos = (48 <= x <= 49) or (tz1 + 2 <= z <= tz2 - 2)
                    if is_win_pos and ((6 <= y <= 9) or (13 <= y <= 16)):
                        setb(x, y, z, FRAMED_GLASS)
                    elif y <= 3:
                        setb(x, y, z, DEEPSLATE)
                    elif y in (10, 18):
                        setb(x, y, z, DARK_OAK)
                    else:
                        setb(x, y, z, WHITE_WALL)
    for x in range(46, 52):
        for z in range(tz1, tz2 + 1):
            if x in (46, 51) or z in (tz1, tz2):
                setb(x, 20, z, POL_DEEPSLATE if (x + z) % 2 == 0 else VERMILION)
            else:
                setb(x, 19, z, POL_DEEPSLATE)
    # Flared Japanese turret roof eaves!
    fill(45, 20, tz1 - 1, 52, 20, tz2 + 1, ROOF_TILE)
    fill(46, 20, tz1, 51, 20, tz2, POL_DEEPSLATE)
    fill(47, 21, tz1 + 1, 50, 21, tz2 - 1, ROOF_TILE)
    fill(48, 22, tz1 + 2, 49, 22, tz2 - 2, ROOF_TILE)
    fill(48, 23, tz1 + 2, 49, 23, tz2 - 2, POL_DEEPSLATE)
    setb(48, 24, t_mid_z, GLOWSTONE)

# Grand Japanese City-Gate Central Archway (Vermilion Torii-inspired gate beams + shikkui upper wall)
for z in range(24, 37):
    dz = abs(z - MID_Z)
    arch_top = 6 + int(round(math.sqrt(max(0.0, 25.0 - dz * dz))))
    for x in (49, 50, 51):
        if z in (24, 36):
            fill(x, 1, z, x, 16, z, DEEPSLATE if x == 51 else TIMBER_LOG, {'axis': 'y'} if x != 51 else None)
            setb(x, 11, z, VERMILION)
        else:
            for y in range(arch_top + 1, 18):
                if y == arch_top + 1:
                    setb(x, y, z, VERMILION if x == 51 else GIRDER)
                elif y == 17:
                    if x == 51 and z % 2 == 0:
                        setb(x, y, z, POL_DEEPSLATE)
                    elif x in (49, 50):
                        setb(x, y, z, ROOF_TILE)
                elif x == 51 and 12 <= y <= 15 and 28 <= z <= 32:
                    if y in (13, 14) and z == MID_Z:
                        setb(x, y, z, GLOWSTONE)
                    elif y in (12, 15) or z in (28, 32):
                        setb(x, y, z, VERMILION)
                    else:
                        setb(x, y, z, FRAMED_GLASS)
                else:
                    setb(x, y, z, WHITE_WALL if y <= 14 else DEEPSLATE)
    if z in (27, 30, 33):
        setb(50, arch_top, z, LANTERN, {'hanging': 'true', 'waterlogged': 'false'})

# Japanese Wooden Ticket Counter (Dark Oak + Spruce + Iron Bars)
for z in range(25, 36):
    setb(43, 2, z, ANDESITE_CASING if z in (25, 28, 32, 35) else DARK_OAK)
    setb(43, 3, z, SPRUCE_SLAB, {'type': 'bottom', 'waterlogged': 'false'})
    if z in (25, 28, 32, 35):
        fill(43, 3, z, 43, 5, z, TIMBER_LOG, {'axis': 'y'})
        setb(43, 6, z, VERMILION)
    else:
        if z not in (27, 30, 33):
            setb(43, 4, z, IRON_BARS)
        setb(43, 5, z, IRON_BARS)
        setb(43, 6, z, DARK_OAK)

for sz in (25, 35):
    for x in range(39, 43):
        setb(x, 2, sz, DARK_OAK)
        setb(x, 3, sz, SPRUCE_SLAB, {'type': 'bottom', 'waterlogged': 'false'})
        setb(x, 6, sz, DARK_OAK)
    fill(39, 2, sz, 39, 5, sz, TIMBER_LOG, {'axis': 'y'})
    setb(39, 6, sz, VERMILION)

for x in range(39, 44):
    for z in range(25, 36):
        setb(x, 7, z, ROOF_TILE if (x in (39, 43) or z in (25, 35)) else DARK_OAK)
for z in (27, 28, 32, 33):
    setb(39, 2, z, BOOKSHELF)
    setb(39, 3, z, BOOKSHELF)
for z in (26, 30, 34):
    setb(42, 6, z, LANTERN, {'hanging': 'true', 'waterlogged': 'false'})

# Indoor Sakura planters & waiting benches
for wz, face in [(19, 'north'), (41, 'south')]:
    for bx in (37, 38, 39, 43, 44, 45):
        setb(bx, 2, wz, SPRUCE_STAIRS, {'facing': face, 'half': 'bottom', 'shape': 'straight', 'waterlogged': 'false'})
    for px in (35, 47):
        setb(px, 2, wz, DARK_OAK)
        setb(px, 3, wz, SAKURA_LEAVES, {'distance': '1', 'persistent': 'true', 'waterlogged': 'false'})
        setb(px, 4, wz, SAKURA_LEAVES, {'distance': '1', 'persistent': 'true', 'waterlogged': 'false'})

for cx in (37, 45):
    for cz in (22, 30, 38):
        for cy in range(11, 16):
            setb(cx, cy, cz, CHAIN, {'axis': 'y', 'waterlogged': 'false'})
        setb(cx, 10, cz, LANTERN, {'hanging': 'true', 'waterlogged': 'false'})

for fx in (36, 41, 46):
    for fz in (20, 30, 40):
        setb(fx, 0, fz, GLOWSTONE)
        setb(fx, 1, fz, FRAMED_GLASS)

# =========================================================
# 8. TRAIN SHED INTERIOR LIGHTING & PLATFORM BENCHES
# =========================================================
for rz in RIB_ZS[1:-1]:
    for cx in (6, 18, 30):
        top_y = arch_profile[cx] - 2
        bottom_y = 13 if cx == 18 else 11
        for cy in range(bottom_y + 1, top_y + 1):
            setb(cx, cy, rz, CHAIN, {'axis': 'y', 'waterlogged': 'false'})
        setb(cx, bottom_y, rz, LANTERN, {'hanging': 'true', 'waterlogged': 'false'})

for lz in (14, 24, 36, 44, 52):
    setb(18, 2, lz, ANDESITE_CASING)
    setb(18, 3, lz, GIRDER)
    setb(18, 4, lz, GIRDER)
    setb(18, 5, lz, VERMILION)
    setb(18, 6, lz, LANTERN, {'hanging': 'false', 'waterlogged': 'false'})

for bz in (14, 42, 50, 55):
    for zoff in (-1, 0, 1):
        setb(5, 2, bz + zoff, SPRUCE_STAIRS, {'facing': 'west', 'half': 'bottom', 'shape': 'straight', 'waterlogged': 'false'})
        setb(31, 2, bz + zoff, SPRUCE_STAIRS, {'facing': 'east', 'half': 'bottom', 'shape': 'straight', 'waterlogged': 'false'})

for lz in range(10, 58, 6):
    for lx in (5, 8, 28, 31):
        setb(lx, 0, lz, GLOWSTONE)
        setb(lx, 1, lz, FRAMED_GLASS)

# =========================================================
# 8B. MIRROR ALONG Z (Left of Gate = Closed Terminus, Right of Gate = Open Portal)
# =========================================================
FLIP_FACING = {'north': 'south', 'south': 'north'}
mirrored_grid = {}
for (gx, gy, gz), (gname, gprops) in grid.items():
    if gprops and gprops.get('facing') in FLIP_FACING:
        new_props = dict(gprops)
        new_props['facing'] = FLIP_FACING[new_props['facing']]
    else:
        new_props = gprops
    mirrored_grid[(gx, gy, SZ - 1 - gz)] = (gname, new_props)
grid = mirrored_grid

# =========================================================
# 9. SERIALIZE TO BUILDING GADGETS 2 (21.1.1) JSON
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
    f'endpos:{{X:{SX-1},Y:{SY-1},Z:{SZ-1}}},'
    'startpos:{X:0,Y:0,Z:0},'
    f'statelist:[I;{",".join(map(str, statelist))}]'
    '}'
)

template_obj = {
    'name': 'Create Japanese Grand Terminus v3',
    'statePosArrayList': snbt,
    'requiredItems': {}
}

out_path = r'd:\ai agent\MC\create_grand_station_v3_bg2.txt'
json_str = json.dumps(template_obj, ensure_ascii=False)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(json_str)

print(f'SAVED: {out_path}')
print(f'Dimensions: {SX} x {SY} x {SZ} (volume {SX*SY*SZ})')
print(f'Non-air blocks: {sum(counts.values())} | Unique blockstates: {len(palette)}')
print(f'JSON length: {len(json_str)} chars')
print('\n=== SURVIVAL-FRIENDLY MATERIAL LIST ===')
for b, c in counts.most_common():
    print(f'  {b:34s}: {c:5d} ({c//64:2d} stacks + {c%64:2d})')
