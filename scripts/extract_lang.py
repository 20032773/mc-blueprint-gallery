import glob
import json
import os
import zipfile

INST = r'C:\Users\k0983\AppData\Roaming\ATLauncher\instances\AlltheMonsATMons'
ASSETS_DIR = r'C:\Users\k0983\AppData\Roaming\ATLauncher\assets'
OUT_DIR = r'd:\ai agent\MC\public\lang'

os.makedirs(OUT_DIR, exist_ok=True)

cn_blocks: dict[str, str] = {}
tw_blocks: dict[str, str] = {}


def absorb(data: object, target: dict[str, str]) -> None:
    if not isinstance(data, dict):
        return
    for k, v in data.items():
        if isinstance(k, str) and k.startswith('block.') and k.count('.') == 2 and isinstance(v, str):
            _, ns, path = k.split('.', 2)
            target[f'{ns}:{path}'] = v


idx_path = os.path.join(ASSETS_DIR, 'indexes', '17.json')
with open(idx_path, encoding='utf-8') as f:
    idx_objects = json.load(f)['objects']

for key, target in [('minecraft/lang/zh_cn.json', cn_blocks), ('minecraft/lang/zh_tw.json', tw_blocks)]:
    if key in idx_objects:
        h = idx_objects[key]['hash']
        obj_path = os.path.join(ASSETS_DIR, 'objects', h[:2], h)
        if os.path.exists(obj_path):
            with open(obj_path, encoding='utf-8') as f:
                absorb(json.load(f), target)

for jar in sorted(glob.glob(os.path.join(INST, 'mods', '*.jar'))):
    try:
        with zipfile.ZipFile(jar) as z:
            for name in z.namelist():
                if name.endswith('/lang/zh_cn.json'):
                    absorb(json.loads(z.read(name).decode('utf-8', 'ignore')), cn_blocks)
                elif name.endswith('/lang/zh_tw.json'):
                    absorb(json.loads(z.read(name).decode('utf-8', 'ignore')), tw_blocks)
    except Exception:
        pass

for rp in sorted(glob.glob(os.path.join(INST, 'resourcepacks', '*Language*.zip'))):
    with zipfile.ZipFile(rp) as z:
        for name in z.namelist():
            if name.endswith('/lang/zh_cn.json'):
                try:
                    absorb(json.loads(z.read(name).decode('utf-8', 'ignore')), cn_blocks)
                except Exception:
                    pass
            elif name.endswith('/lang/zh_tw.json'):
                try:
                    absorb(json.loads(z.read(name).decode('utf-8', 'ignore')), tw_blocks)
                except Exception:
                    pass

cn_out = os.path.join(OUT_DIR, 'blocks_zh_cn.json')
tw_out = os.path.join(OUT_DIR, 'blocks_zh_tw.json')

with open(cn_out, 'w', encoding='utf-8') as f:
    json.dump(cn_blocks, f, ensure_ascii=False, separators=(',', ':'))

with open(tw_out, 'w', encoding='utf-8') as f:
    json.dump(tw_blocks, f, ensure_ascii=False, separators=(',', ':'))

print(f'Wrote {len(cn_blocks)} zh_cn entries -> {cn_out} ({os.path.getsize(cn_out)} bytes)')
print(f'Wrote {len(tw_blocks)} zh_tw entries -> {tw_out} ({os.path.getsize(tw_out)} bytes)')
