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


def collect_target_blocks():
    blocks = set()
    # 1. All blocks in published blueprints
    for bp_path in glob.glob(os.path.join(BLUEPRINTS_DIR, '*.txt')):
        with open(bp_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        snbt = data.get('statePosArrayList', '')
        for m in re.finditer(r'Name:"([^"]+)"', snbt):
            b = m.group(1)
            if b != 'minecraft:air':
                blocks.add(b)
    # 2. All keys in KNOWN_BLOCKS in blockRegistry.ts
    with open(BLOCK_REGISTRY_TS, 'r', encoding='utf-8') as f:
        ts_text = f.read()
    for m in re.finditer(r"'(minecraft|create):([a-z0-9_]+)'\s*:\s*\{", ts_text):
        blocks.add(f'{m.group(1)}:{m.group(2)}')
    return sorted(blocks)


def open_jars():
    jars = {}
    jars['minecraft'] = zipfile.ZipFile(VANILLA_JAR, 'r')
    # Load Create first
    for path in glob.glob(os.path.join(MODS_DIR, 'create-*.jar')):
        jars['create'] = zipfile.ZipFile(path, 'r')
        break
    return jars


def find_json(jars, ns, rel_path):
    zf = jars.get(ns)
    if zf is None:
        return None
    full = f'assets/{ns}/{rel_path}'
    try:
        return json.loads(zf.read(full).decode('utf-8'))
    except KeyError:
        return None


def find_png(jars, ns, rel_path):
    zf = jars.get(ns)
    if zf is None:
        return None
    full = f'assets/{ns}/textures/{rel_path}.png'
    try:
        return zf.read(full)
    except KeyError:
        return None


def parse_ns_path(ref, default_ns='minecraft'):
    if ':' in ref:
        ns, p = ref.split(':', 1)
    else:
        ns, p = default_ns, ref
    return ns, p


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


# Explicit clean overrides for non-cube or multi-face blocks so they look great in Three.js
OVERRIDES = {
    'minecraft:lantern': {'all': 'minecraft:block/lantern', 'cutout': True},
    'minecraft:chain': {'all': 'minecraft:block/chain', 'cutout': True},
    'minecraft:iron_bars': {'all': 'minecraft:block/iron_bars', 'cutout': True},
    'minecraft:oak_leaves': {'all': 'minecraft:block/oak_leaves', 'tint': '#59ae30', 'cutout': True},
    'minecraft:cherry_leaves': {'all': 'minecraft:block/cherry_leaves', 'cutout': True},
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
    'create:framed_glass': {'all': 'create:block/framed_glass', 'glass': True},
    'create:horizontal_framed_glass': {'all': 'create:block/horizontal_framed_glass', 'glass': True},
    'create:tiled_glass': {'all': 'create:block/tiled_glass', 'glass': True},
    'create:andesite_scaffolding': {
        'top': 'create:block/scaffold/andesite_scaffold_top',
        'bottom': 'create:block/scaffold/andesite_scaffold_top',
        'side': 'create:block/scaffold/andesite_scaffold',
        'cutout': True,
    },
    'create:metal_girder': {
        'top': 'create:block/metal_girder',
        'bottom': 'create:block/metal_girder',
        'side': 'create:block/metal_girder',
    },
}


def main():
    jars = open_jars()
    blocks = collect_target_blocks()
    print(f'Target blocks: {len(blocks)}')

    manifest = {}
    saved_pngs = set()
    missing = []

    def export_tex(tex_ref):
        if not tex_ref:
            return None
        ns, rel = parse_ns_path(tex_ref)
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
                for flag in ('tint', 'cutout', 'glass'):
                    if flag in ov:
                        entry[flag] = ov[flag]
                manifest[bid] = entry
                continue

        bs = find_json(jars, ns, f'blockstates/{name}.json')
        model_ref = extract_model_ref_from_blockstate(bs)
        if not model_ref:
            # Fallback direct texture name
            fname = export_tex(f'{ns}:block/{name}')
            if fname:
                manifest[bid] = {'all': fname}
            else:
                missing.append(bid)
            continue

        textures = load_model_textures(jars, model_ref)

        def pick(keys):
            for k in keys:
                r = resolve_tex_ref(textures, k)
                if r:
                    return r
            return None

        all_ref = pick(['all', 'texture', 'planks', 'wall', 'block', 'bars', 'lantern', 'chain', 'cross', 'particle'])
        top_ref = pick(['top', 'end', 'up'])
        bottom_ref = pick(['bottom', 'down', 'end', 'top'])
        side_ref = pick(['side', 'front', 'north', 'east'])

        # Decide whether multi-face or single-face
        if top_ref or bottom_ref or side_ref:
            t_ref = top_ref or all_ref or side_ref
            b_ref = bottom_ref or t_ref
            s_ref = side_ref or all_ref or t_ref
            t_f = export_tex(t_ref)
            b_f = export_tex(b_ref)
            s_f = export_tex(s_ref)
            if t_f and b_f and s_f:
                if t_f == b_f == s_f:
                    manifest[bid] = {'all': t_f}
                else:
                    manifest[bid] = {'top': t_f, 'bottom': b_f, 'side': s_f}
                continue

        if all_ref:
            fname = export_tex(all_ref)
            if fname:
                manifest[bid] = {'all': fname}
                continue

        # Final direct fallback
        fname = export_tex(f'{ns}:block/{name}')
        if fname:
            manifest[bid] = {'all': fname}
        else:
            missing.append(bid)

    manifest_path = os.path.join(OUT_DIR, 'manifest.json')
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)

    print(f'Extracted {len(saved_pngs)} unique PNG textures to {OUT_BLOCKS_DIR}')
    print(f'Manifest entries: {len(manifest)} / {len(blocks)} -> {manifest_path}')
    if missing:
        print('MISSING:', missing)
    else:
        print('ALL TARGET BLOCKS RESOLVED 100%!')


if __name__ == '__main__':
    main()
