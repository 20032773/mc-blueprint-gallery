import glob
import json
import os
import re
import zipfile

VANILLA_JAR = r'C:\Users\k0983\AppData\Roaming\ATLauncher\libraries\net\minecraft\client\1.21.1\client-1.21.1.jar'
MODS_DIR = r'C:\Users\k0983\AppData\Roaming\ATLauncher\instances\AlltheMonsATMons\mods'
BLUEPRINTS_DIR = r'd:\ai agent\MC\public\blueprints'
BLOCK_REGISTRY_TS = r'd:\ai agent\MC\src\lib\blockRegistry.ts'
OUT_DIR = r'd:\ai agent\MC\public\textures'
OUT_BLOCKS_DIR = os.path.join(OUT_DIR, 'blocks')

os.makedirs(OUT_BLOCKS_DIR, exist_ok=True)


def open_jars():
    jars = {'minecraft': zipfile.ZipFile(VANILLA_JAR, 'r')}
    mod_patterns = [
        ('create', 'create-*.jar'),
        ('waystones', 'waystones-*.jar'),
        ('friendsandfoes', 'friendsandfoes-*.jar'),
    ]
    for ns, pat in mod_patterns:
        matches = glob.glob(os.path.join(MODS_DIR, pat))
        if matches:
            jars[ns] = zipfile.ZipFile(matches[0], 'r')
    return jars


def collect_target_blocks(jars):
    blocks = set()
    # 1. All blockstates from vanilla & loaded mod jars
    for ns, zf in jars.items():
        prefix = f'assets/{ns}/blockstates/'
        for entry in zf.namelist():
            if entry.startswith(prefix) and entry.endswith('.json'):
                bname = entry[len(prefix):-len('.json')]
                if '/' not in bname:
                    blocks.add(f'{ns}:{bname}')
    # 2. All blocks in published blueprints
    for bp_path in glob.glob(os.path.join(BLUEPRINTS_DIR, '*.txt')):
        with open(bp_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        snbt = data.get('statePosArrayList', '')
        for m in re.finditer(r'Name:"([^"]+)"', snbt):
            if m.group(1) != 'minecraft:air':
                blocks.add(m.group(1))
    # 3. Ensure liquids, overrides & KNOWN_BLOCKS are included
    blocks.update(['minecraft:water', 'minecraft:lava', 'minecraft:bubble_column', 'friendsandfoes:waxed_lightning_rod'])
    with open(BLOCK_REGISTRY_TS, 'r', encoding='utf-8') as f:
        ts_text = f.read()
    for m in re.finditer(r"'(minecraft|create):([a-z0-9_]+)'\s*:\s*\{", ts_text):
        blocks.add(f'{m.group(1)}:{m.group(2)}')
    blocks.discard('minecraft:air')
    blocks.discard('minecraft:cave_air')
    blocks.discard('minecraft:void_air')
    return sorted(blocks)


def find_json(jars, ns, rel_path):
    zf = jars.get(ns)
    if zf is None:
        return None
    try:
        return json.loads(zf.read(f'assets/{ns}/{rel_path}').decode('utf-8'))
    except KeyError:
        return None


def find_png(jars, ns, rel_path):
    zf = jars.get(ns)
    if zf is None:
        return None
    try:
        return zf.read(f'assets/{ns}/textures/{rel_path}.png')
    except KeyError:
        return None


def parse_ns_path(ref, default_ns='minecraft'):
    if ':' in ref:
        return ref.split(':', 1)
    return default_ns, ref


def load_model_textures(jars, model_ref, depth=0):
    if depth > 8:
        return {}
    ns, p = parse_ns_path(model_ref)
    if p.startswith('models/'):
        p = p[len('models/'):]
    data = find_json(jars, ns, f'models/{p}.json')
    if not data:
        return {}
    textures = {}
    parent = data.get('parent')
    if parent:
        textures.update(load_model_textures(jars, parent, depth + 1))
    if isinstance(data.get('textures'), dict):
        textures.update(data['textures'])
    return textures


def resolve_tex_ref(textures, key, depth=0):
    if depth > 6 or key not in textures:
        return None
    val = textures[key]
    if val.startswith('#'):
        return resolve_tex_ref(textures, val[1:], depth + 1)
    return val


def extract_model_ref_from_blockstate(bs):
    if not bs:
        return None
    if 'variants' in bs and bs['variants']:
        for _, v in bs['variants'].items():
            if isinstance(v, list) and v:
                return v[0].get('model')
            if isinstance(v, dict):
                return v.get('model')
    if 'multipart' in bs and bs['multipart']:
        for part in bs['multipart']:
            app = part.get('apply')
            if isinstance(app, dict) and app.get('model'):
                return app['model']
            if isinstance(app, list) and app and app[0].get('model'):
                return app[0]['model']
    return None


OVERRIDES = {
    'minecraft:water': {'all': 'minecraft:block/water_still', 'tint': '#3f76e4', 'glass': True},
    'minecraft:bubble_column': {'all': 'minecraft:block/water_still', 'tint': '#60a5fa', 'glass': True},
    'minecraft:lava': {'all': 'minecraft:block/lava_still', 'emissive': True},
    'minecraft:lantern': {'all': 'minecraft:block/lantern', 'cutout': True, 'emissive': True},
    'minecraft:soul_lantern': {'all': 'minecraft:block/soul_lantern', 'cutout': True, 'emissive': True},
    'minecraft:chain': {'all': 'minecraft:block/chain', 'cutout': True},
    'minecraft:iron_bars': {'all': 'minecraft:block/iron_bars', 'cutout': True},
    'minecraft:oak_leaves': {'all': 'minecraft:block/oak_leaves', 'tint': '#59ae30', 'cutout': True},
    'minecraft:jungle_leaves': {'all': 'minecraft:block/jungle_leaves', 'tint': '#48b518', 'cutout': True},
    'minecraft:acacia_leaves': {'all': 'minecraft:block/acacia_leaves', 'tint': '#59ae30', 'cutout': True},
    'minecraft:dark_oak_leaves': {'all': 'minecraft:block/dark_oak_leaves', 'tint': '#4e9a26', 'cutout': True},
    'minecraft:mangrove_leaves': {'all': 'minecraft:block/mangrove_leaves', 'tint': '#68a832', 'cutout': True},
    'minecraft:spruce_leaves': {'all': 'minecraft:block/spruce_leaves', 'tint': '#619961', 'cutout': True},
    'minecraft:birch_leaves': {'all': 'minecraft:block/birch_leaves', 'tint': '#80a755', 'cutout': True},
    'minecraft:cherry_leaves': {'all': 'minecraft:block/cherry_leaves', 'cutout': True},
    'minecraft:azalea_leaves': {'all': 'minecraft:block/azalea_leaves', 'cutout': True},
    'minecraft:flowering_azalea_leaves': {'all': 'minecraft:block/flowering_azalea_leaves', 'cutout': True},
    'minecraft:bookshelf': {
        'top': 'minecraft:block/oak_planks',
        'bottom': 'minecraft:block/oak_planks',
        'side': 'minecraft:block/bookshelf',
    },
    'minecraft:stripped_dark_oak_log': {
        'top': 'minecraft:block/stripped_dark_oak_log_top',
        'bottom': 'minecraft:block/stripped_dark_oak_log_top',
        'side': 'minecraft:block/stripped_dark_oak_log',
    },
    'minecraft:lightning_rod': {'all': 'minecraft:block/lightning_rod'},
    'friendsandfoes:waxed_lightning_rod': {'all': 'minecraft:block/lightning_rod'},
    'create:framed_glass': {'all': 'create:block/framed_glass', 'glass': True},
    'create:horizontal_framed_glass': {'all': 'create:block/horizontal_framed_glass', 'glass': True},
    'create:tiled_glass': {'all': 'create:block/tiled_glass', 'glass': True},
    'create:andesite_scaffolding': {
        'top': 'create:block/scaffold/andesite_scaffold_top',
        'bottom': 'create:block/scaffold/andesite_scaffold_top',
        'side': 'create:block/scaffold/andesite_scaffold',
        'cutout': True,
    },
    'create:metal_girder': {'all': 'create:block/metal_girder'},
}

GLASS_KEYWORDS = ('glass', 'ice', 'honey_block', 'slime_block')
CUTOUT_SUFFIXES = (
    '_leaves', '_trapdoor', '_door', '_rail', '_torch', '_sapling',
    '_bars', '_grate', '_fern', '_scaffolding', '_vine',
)
CUTOUT_EXACT = (
    'ladder', 'iron_bars', 'chain', 'lantern', 'soul_lantern', 'rail',
    'torch', 'lever', 'flower_pot', 'vine', 'glow_lichen', 'cobweb',
    'spawner', 'scaffolding', 'end_rod', 'short_grass', 'tall_grass',
    'dead_bush', 'azalea', 'lily_pad', 'sugar_cane', 'bamboo',
)
EMISSIVE_EXACT = (
    'lava', 'magma_block', 'glowstone', 'sea_lantern', 'shroomlight',
    'jack_o_lantern', 'lantern', 'soul_lantern', 'redstone_lamp',
    'end_rod', 'beacon', 'torch', 'campfire', 'soul_campfire',
    'respawn_anchor', 'crying_obsidian',
)
FOLIAGE_TINT_EXACT = {
    'vine': '#59ae30',
    'lily_pad': '#208030',
    'sugar_cane': '#79c05a',
    'short_grass': '#79c05a',
    'tall_grass': '#79c05a',
    'fern': '#79c05a',
    'large_fern': '#79c05a',
}


def auto_tag(bid, entry):
    name = bid.split(':', 1)[1]
    if any(k in name for k in GLASS_KEYWORDS) and 'frosted' not in name:
        entry.setdefault('glass', True)
    elif 'frosted_ice' in name:
        entry.setdefault('glass', True)
    if name in CUTOUT_EXACT or name.endswith(CUTOUT_SUFFIXES):
        entry.setdefault('cutout', True)
    if name in EMISSIVE_EXACT or name.endswith(('_froglight', '_torch')):
        entry.setdefault('emissive', True)
    if name in FOLIAGE_TINT_EXACT:
        entry.setdefault('tint', FOLIAGE_TINT_EXACT[name])
    return entry


def main():
    jars = open_jars()
    print('Loaded jars:', sorted(jars.keys()))
    blocks = collect_target_blocks(jars)
    print(f'Target blocks: {len(blocks)}')

    manifest = {}
    saved_pngs = set()
    missing = []

    def export_tex(tex_ref):
        if not tex_ref:
            return None
        ns, rel = parse_ns_path(tex_ref)
        # Skip minecraft:builtin or missing special keys
        if rel.startswith('builtin/'):
            return None
        png_bytes = find_png(jars, ns, rel)
        if png_bytes is None:
            return None
        fname = f'{ns}__{rel.replace("/", "_")}.png'
        out_path = os.path.join(OUT_BLOCKS_DIR, fname)
        if fname not in saved_pngs:
            with open(out_path, 'wb') as out_f:
                out_f.write(png_bytes)
            saved_pngs.add(fname)
        return fname

    for bid in blocks:
        ns, name = parse_ns_path(bid)
        if bid in OVERRIDES:
            ov = OVERRIDES[bid]
            entry = {}
            ok = True
            for face in ('all', 'top', 'bottom', 'side'):
                if face in ov:
                    fname = export_tex(ov[face])
                    if fname:
                        entry[face] = fname
                    else:
                        ok = False
            if ok and entry:
                for flag in ('tint', 'cutout', 'glass', 'emissive'):
                    if flag in ov:
                        entry[flag] = ov[flag]
                manifest[bid] = entry
                continue

        bs = find_json(jars, ns, f'blockstates/{name}.json')
        model_ref = extract_model_ref_from_blockstate(bs)
        if model_ref:
            textures = load_model_textures(jars, model_ref)

            def pick(keys):
                for k in keys:
                    r = resolve_tex_ref(textures, k)
                    if r:
                        return r
                return None

            all_ref = pick([
                'all', 'texture', 'pane', 'wall', 'planks', 'slab', 'wool',
                'log', 'block', 'bars', 'lantern', 'chain', 'cross', 'plant',
                'rail', 'stem', 'inside', 'outside', 'particle',
            ])
            top_ref = pick(['top', 'end', 'up'])
            bottom_ref = pick(['bottom', 'down', 'end', 'top'])
            side_ref = pick(['side', 'front', 'north', 'east'])

            if top_ref or bottom_ref or side_ref:
                t_f = export_tex(top_ref or all_ref or side_ref)
                b_f = export_tex(bottom_ref or top_ref or all_ref or side_ref)
                s_f = export_tex(side_ref or all_ref or top_ref)
                if t_f and b_f and s_f:
                    if t_f == b_f == s_f:
                        manifest[bid] = auto_tag(bid, {'all': t_f})
                    else:
                        manifest[bid] = auto_tag(bid, {'top': t_f, 'bottom': b_f, 'side': s_f})
                    continue

            if all_ref:
                fname = export_tex(all_ref)
                if fname:
                    manifest[bid] = auto_tag(bid, {'all': fname})
                    continue

        # Direct fallbacks
        fname = export_tex(f'{ns}:block/{name}')
        if not fname and name.endswith('_pane'):
            fname = export_tex(f'{ns}:block/{name[:-5]}')
        if not fname and name.endswith('_wall'):
            fname = export_tex(f'{ns}:block/{name[:-5]}')
        if not fname and name.endswith('_stairs'):
            fname = export_tex(f'{ns}:block/{name[:-7]}')
        if not fname and name.endswith('_slab'):
            fname = export_tex(f'{ns}:block/{name[:-5]}')
        if fname:
            manifest[bid] = auto_tag(bid, {'all': fname})
        else:
            missing.append(bid)

    manifest_path = os.path.join(OUT_DIR, 'manifest.json')
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, separators=(',', ':'), sort_keys=True)

    total_bytes = sum(
        os.path.getsize(os.path.join(OUT_BLOCKS_DIR, fn))
        for fn in os.listdir(OUT_BLOCKS_DIR)
        if fn.endswith('.png')
    )
    print(f'Extracted {len(saved_pngs)} unique PNGs ({total_bytes / 1024:.1f} KB total)')
    print(f'Manifest entries: {len(manifest)} / {len(blocks)} (missing {len(missing)})')
    print(f'Manifest size: {os.path.getsize(manifest_path) / 1024:.1f} KB')
    if missing:
        print('Sample missing:', missing[:20])

    # Check coverage of user's full_all_in_one.json
    sample_bp = r'd:\ai agent\minecraft\world_2026-06-14_00-41-50\building_gadgets2\full_all_in_one.json'
    if os.path.exists(sample_bp):
        d = json.load(open(sample_bp, 'r', encoding='utf-8'))
        snbt = d.get('statePosArrayList', '')
        sblocks = sorted({m.group(1) for m in re.finditer(r'Name:"([^"]+)"', snbt) if m.group(1) != 'minecraft:air'})
        smiss = [b for b in sblocks if b not in manifest]
        print(f'full_all_in_one.json coverage: {len(sblocks) - len(smiss)} / {len(sblocks)}')
        if smiss:
            print('  Still missing:', smiss)


if __name__ == '__main__':
    main()
