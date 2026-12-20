import * as THREE from 'three';

export type BlockNameLang = 'zh_cn' | 'zh_tw' | 'id';
export type UiLang = 'zh_tw' | 'zh_cn';

export interface BlockMeta {
  id: string;
  zhName: string;
  zhCnName?: string;
  zhTwName?: string;
  modName: string;
  color: string;
  accent?: string;
  pattern:
    | 'bricks'
    | 'shingles'
    | 'glass'
    | 'girder'
    | 'casing'
    | 'planks'
    | 'pillar'
    | 'stone'
    | 'gravel'
    | 'glow'
    | 'leaves'
    | 'bars'
    | 'bookshelf'
    | 'lantern'
    | 'solid';
  transparent?: boolean;
  opacity?: number;
  emissive?: boolean;
  emissiveIntensity?: number;
  scale?: [number, number, number];
  /** Skip interior face culling when neighboring a solid block because this block isn't a full 1x1x1 cube */
  nonFullBlock?: boolean;
}

const MOD_NAMES_TW: Record<string, string> = {
  minecraft: '原版 Minecraft',
  create: 'Create 機械動力',
  ae2: 'AE2 應用能源 2',
  mekanism: 'Mekanism 通用機械',
  framedblocks: 'FramedBlocks',
  chipped: 'Chipped',
  rechiseled: 'Rechiseled',
  supplementaries: 'Supplementaries',
  immersiveengineering: '沉浸工程 IE',
  draconicevolution: '龍之進化',
  cobblemon: 'Cobblemon 寶可夢',
};

const MOD_NAMES_CN: Record<string, string> = {
  minecraft: '原版 Minecraft',
  create: 'Create 机械动力',
  ae2: 'AE2 应用能源 2',
  mekanism: 'Mekanism 通用机械',
  framedblocks: 'FramedBlocks',
  chipped: 'Chipped',
  rechiseled: 'Rechiseled',
  supplementaries: 'Supplementaries',
  immersiveengineering: '沉浸工程 IE',
  draconicevolution: '龙之进化',
  cobblemon: 'Cobblemon 宝可梦',
};

export function getModDisplayName(namespace: string, uiLang: UiLang = 'zh_tw'): string {
  const table = uiLang === 'zh_cn' ? MOD_NAMES_CN : MOD_NAMES_TW;
  return table[namespace] ?? namespace;
}

const dictCache: Partial<Record<'zh_cn' | 'zh_tw', Record<string, string>>> = {};
const dictPromises: Partial<Record<'zh_cn' | 'zh_tw', Promise<Record<string, string>>>> = {};

export async function loadBlockLangDict(lang: 'zh_cn' | 'zh_tw'): Promise<Record<string, string>> {
  const hit = dictCache[lang];
  if (hit) return hit;
  if (!dictPromises[lang]) {
    dictPromises[lang] = fetch(`./lang/blocks_${lang}.json`)
      .then((res) => (res.ok ? (res.json() as Promise<Record<string, string>>) : {}))
      .then((data) => {
        dictCache[lang] = data;
        return data;
      })
      .catch(() => ({}));
  }
  return dictPromises[lang]!;
}

export function getBlockDisplayName(
  id: string,
  lang: BlockNameLang,
  externalDict?: Record<string, string>
): string {
  if (lang === 'id') return id;
  const known = KNOWN_BLOCKS[id];
  const fromExternal = externalDict?.[id] ?? dictCache[lang]?.[id];
  if (fromExternal) return fromExternal;
  if (lang === 'zh_cn') {
    return known?.zhCnName ?? known?.zhName ?? id.split(':').pop()?.replace(/_/g, ' ') ?? id;
  }
  return known?.zhTwName ?? known?.zhName ?? id.split(':').pop()?.replace(/_/g, ' ') ?? id;
}

const KNOWN_BLOCKS: Record<string, Omit<BlockMeta, 'id' | 'modName'>> = {
  'minecraft:deepslate_bricks': {
    zhName: '深板岩磚',
    zhTwName: '深板岩磚',
    zhCnName: '深板岩砖',
    color: '#343842',
    accent: '#23262e',
    pattern: 'bricks',
  },
  'minecraft:deepslate_tiles': {
    zhName: '深板岩瓦',
    zhTwName: '深板岩瓦',
    zhCnName: '深板岩瓦',
    color: '#2d313b',
    accent: '#1b1e26',
    pattern: 'shingles',
  },
  'minecraft:white_concrete': {
    zhName: '白色混凝土',
    zhTwName: '白色混凝土',
    zhCnName: '白色混凝土',
    color: '#e6e8ec',
    accent: '#cfd3da',
    pattern: 'stone',
  },
  'minecraft:red_concrete': {
    zhName: '紅色混凝土',
    zhTwName: '紅色混凝土',
    zhCnName: '红色混凝土',
    color: '#9e2b25',
    accent: '#761e1a',
    pattern: 'stone',
  },
  'minecraft:yellow_concrete': {
    zhName: '黃色混凝土',
    zhTwName: '黃色混凝土',
    zhCnName: '黄色混凝土',
    color: '#e5b932',
    accent: '#c2941b',
    pattern: 'stone',
  },
  'minecraft:cyan_concrete': {
    zhName: '青色混凝土',
    zhTwName: '青色混凝土',
    zhCnName: '青色混凝土',
    color: '#157788',
    accent: '#0e5663',
    pattern: 'stone',
  },
  'minecraft:red_terracotta': {
    zhName: '紅色陶土',
    zhTwName: '紅色陶土',
    zhCnName: '红色陶瓦',
    color: '#8e3c2e',
    accent: '#6f2b20',
    pattern: 'bricks',
  },
  'minecraft:yellow_terracotta': {
    zhName: '黃色陶土',
    zhTwName: '黃色陶土',
    zhCnName: '黄色陶瓦',
    color: '#ba8524',
    accent: '#936517',
    pattern: 'shingles',
  },
  'minecraft:polished_diorite': {
    zhName: '磨製閃長岩',
    zhTwName: '磨製閃長岩',
    zhCnName: '磨制闪长岩',
    color: '#d9dce0',
    accent: '#b7bcc4',
    pattern: 'stone',
  },
  'minecraft:stripped_dark_oak_log': {
    zhName: '剝皮黑橡木原木',
    zhTwName: '剝皮黑橡木原木',
    zhCnName: '去皮深色橡木原木',
    color: '#46321f',
    accent: '#2e2012',
    pattern: 'pillar',
  },
  'minecraft:glowstone': {
    zhName: '螢光石',
    zhTwName: '螢光石',
    zhCnName: '荧石',
    color: '#f3c862',
    accent: '#fff1b8',
    pattern: 'glow',
    emissive: true,
    emissiveIntensity: 0.85,
  },
  'minecraft:cherry_leaves': {
    zhName: '櫻花樹葉',
    zhTwName: '櫻花樹葉',
    zhCnName: '樱花树叶',
    color: '#f2a7c3',
    accent: '#d97ba0',
    pattern: 'leaves',
    transparent: true,
    opacity: 0.94,
  },
  'minecraft:polished_deepslate': {
    zhName: '拋光深板岩',
    zhTwName: '拋光深板岩',
    zhCnName: '磨制深板岩',
    color: '#3f4450',
    accent: '#2c303a',
    pattern: 'stone',
  },
  'minecraft:bricks': {
    zhName: '紅磚',
    zhTwName: '紅磚',
    zhCnName: '红砖块',
    color: '#9c4e3e',
    accent: '#c7b8ab',
    pattern: 'bricks',
  },
  'minecraft:polished_andesite': {
    zhName: '拋光安山岩',
    zhTwName: '拋光安山岩',
    zhCnName: '磨制安山岩',
    color: '#888c8c',
    accent: '#6f7374',
    pattern: 'stone',
  },
  'minecraft:stone_bricks': {
    zhName: '石磚',
    zhTwName: '石磚',
    zhCnName: '石砖',
    color: '#7c7e7e',
    accent: '#595b5c',
    pattern: 'bricks',
  },
  'minecraft:gravel': {
    zhName: '礫石',
    zhTwName: '礫石',
    zhCnName: '沙砾',
    color: '#7e7874',
    accent: '#5f5956',
    pattern: 'gravel',
  },
  'minecraft:dark_oak_planks': {
    zhName: '黑橡木材',
    zhTwName: '黑橡木材',
    zhCnName: '深色橡木木板',
    color: '#4b3119',
    accent: '#34200e',
    pattern: 'planks',
  },
  'minecraft:spruce_planks': {
    zhName: '杉木材',
    zhTwName: '杉木材',
    zhCnName: '云杉木板',
    color: '#785732',
    accent: '#583d20',
    pattern: 'planks',
  },
  'minecraft:spruce_slab': {
    zhName: '杉木半磚',
    zhTwName: '杉木半磚',
    zhCnName: '云杉木台阶',
    color: '#785732',
    accent: '#583d20',
    pattern: 'planks',
    scale: [1, 0.5, 1],
    nonFullBlock: true,
  },
  'minecraft:spruce_stairs': {
    zhName: '杉木階梯',
    zhTwName: '杉木階梯',
    zhCnName: '云杉木楼梯',
    color: '#72512e',
    accent: '#52381c',
    pattern: 'planks',
    scale: [1, 0.72, 1],
    nonFullBlock: true,
  },
  'minecraft:chain': {
    zhName: '鎖鏈',
    zhTwName: '鎖鏈',
    zhCnName: '锁链',
    color: '#46505e',
    accent: '#262b33',
    pattern: 'bars',
    scale: [0.22, 1, 0.22],
    nonFullBlock: true,
  },
  'minecraft:lantern': {
    zhName: '燈籠',
    zhTwName: '燈籠',
    zhCnName: '灯笼',
    color: '#ffbe55',
    accent: '#303642',
    pattern: 'lantern',
    emissive: true,
    emissiveIntensity: 0.9,
    scale: [0.46, 0.6, 0.46],
    nonFullBlock: true,
  },
  'minecraft:ochre_froglight': {
    zhName: '赭黃蛙光體',
    zhTwName: '赭黃蛙光體',
    zhCnName: '赭黄蛙明灯',
    color: '#f5d276',
    accent: '#fff3c4',
    pattern: 'glow',
    emissive: true,
    emissiveIntensity: 0.85,
  },
  'minecraft:lightning_rod': {
    zhName: '避雷針',
    zhTwName: '避雷針',
    zhCnName: '避雷针',
    color: '#c96f4b',
    accent: '#8c4427',
    pattern: 'solid',
    scale: [0.24, 1, 0.24],
    nonFullBlock: true,
  },
  'minecraft:iron_bars': {
    zhName: '鐵柵欄',
    zhTwName: '鐵柵欄',
    zhCnName: '铁栏杆',
    color: '#7d848d',
    accent: '#363b42',
    pattern: 'bars',
    transparent: true,
    opacity: 0.88,
    scale: [0.9, 1, 0.24],
    nonFullBlock: true,
  },
  'minecraft:bookshelf': {
    zhName: '書櫃',
    zhTwName: '書櫃',
    zhCnName: '书架',
    color: '#8f6c43',
    accent: '#a9483e',
    pattern: 'bookshelf',
  },
  'minecraft:oak_leaves': {
    zhName: '橡木樹葉',
    zhTwName: '橡木樹葉',
    zhCnName: '橡树树叶',
    color: '#4f7f38',
    accent: '#335921',
    pattern: 'leaves',
    transparent: true,
    opacity: 0.92,
  },
  'create:oxidized_copper_shingles': {
    zhName: '氧化的銅磚瓦',
    zhTwName: '氧化的銅磚瓦',
    zhCnName: '氧化的铜砖瓦',
    color: '#4d9b84',
    accent: '#357463',
    pattern: 'shingles',
  },
  'create:copper_shingles': {
    zhName: '銅磚瓦',
    zhTwName: '銅磚瓦',
    zhCnName: '铜砖瓦',
    color: '#c46a45',
    accent: '#91482c',
    pattern: 'shingles',
  },
  'create:metal_girder': {
    zhName: '金屬樑',
    zhTwName: '金屬樑',
    zhCnName: '金属梁',
    color: '#4d5259',
    accent: '#282c32',
    pattern: 'girder',
  },
  'create:framed_glass': {
    zhName: '邊框玻璃',
    zhTwName: '邊框玻璃',
    zhCnName: '边框玻璃',
    color: '#b7dce8',
    accent: '#59636b',
    pattern: 'glass',
    transparent: true,
    opacity: 0.42,
    nonFullBlock: true,
  },
  'create:horizontal_framed_glass': {
    zhName: '水平邊框玻璃',
    zhTwName: '水平邊框玻璃',
    zhCnName: '水平边框玻璃',
    color: '#b7dce8',
    accent: '#59636b',
    pattern: 'glass',
    transparent: true,
    opacity: 0.42,
    nonFullBlock: true,
  },
  'create:tiled_glass': {
    zhName: '十字玻璃窗',
    zhTwName: '十字玻璃窗',
    zhCnName: '十字玻璃',
    color: '#cce9f2',
    accent: '#6b7882',
    pattern: 'glass',
    transparent: true,
    opacity: 0.46,
    nonFullBlock: true,
  },
  'create:cut_limestone_bricks': {
    zhName: '切製石灰岩磚',
    zhTwName: '切製石灰岩磚',
    zhCnName: '切制石灰岩砖块',
    color: '#cfc7b0',
    accent: '#aba289',
    pattern: 'bricks',
  },
  'create:limestone_pillar': {
    zhName: '石灰岩柱',
    zhTwName: '石灰岩柱',
    zhCnName: '石灰岩柱',
    color: '#d8d0ba',
    accent: '#b4ab93',
    pattern: 'pillar',
  },
  'create:brass_casing': {
    zhName: '黃銅機殼',
    zhTwName: '黃銅機殼',
    zhCnName: '黄铜机壳',
    color: '#cfa042',
    accent: '#7d561b',
    pattern: 'casing',
  },
  'create:andesite_casing': {
    zhName: '安山機殼',
    zhTwName: '安山機殼',
    zhCnName: '安山机壳',
    color: '#737673',
    accent: '#4a3d2e',
    pattern: 'casing',
  },
  'create:copper_casing': {
    zhName: '銅機殼',
    zhTwName: '銅機殼',
    zhCnName: '铜机壳',
    color: '#b96543',
    accent: '#6e3823',
    pattern: 'casing',
  },
  'create:cut_ochrum': {
    zhName: '切製赭金石',
    zhTwName: '切製赭金石',
    zhCnName: '切制赭金砂',
    color: '#c99c3e',
    accent: '#997222',
    pattern: 'stone',
  },
  'create:cut_crimsite_bricks': {
    zhName: '切製緋紅岩磚',
    zhTwName: '切製緋紅岩磚',
    zhCnName: '切制绯红岩砖块',
    color: '#8f3f43',
    accent: '#5e2327',
    pattern: 'bricks',
  },
  'create:andesite_scaffolding': {
    zhName: '安山岩鷹架',
    zhTwName: '安山岩鷹架',
    zhCnName: '安山脚手架',
    color: '#828784',
    accent: '#454a47',
    pattern: 'girder',
    transparent: true,
    opacity: 0.85,
    nonFullBlock: true,
  },
};

function hashColor(id: string): string {
  let h = 2166136261;
  for (let i = 0; i < id.length; i++) {
    h ^= id.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  const r = 70 + (h & 0x7f);
  const g = 70 + ((h >> 8) & 0x7f);
  const b = 70 + ((h >> 16) & 0x7f);
  return `#${r.toString(16).padStart(2, '0')}${g.toString(16).padStart(2, '0')}${b.toString(16).padStart(2, '0')}`;
}

export function getBlockMeta(id: string): BlockMeta {
  const [ns, rawName] = id.includes(':') ? id.split(':', 2) : ['minecraft', id];
  const modName = getModDisplayName(ns);
  const known = KNOWN_BLOCKS[id];
  if (known) {
    return { id, modName, ...known };
  }
  const isGlass = rawName.includes('glass') || rawName.includes('ice') || rawName === 'honey_block' || rawName === 'slime_block';
  const isWater = rawName === 'water' || rawName === 'bubble_column';
  const isLight =
    rawName.includes('lamp') ||
    rawName.includes('lantern') ||
    rawName.includes('glow') ||
    rawName === 'lava' ||
    rawName === 'magma_block' ||
    rawName === 'end_rod' ||
    rawName === 'beacon' ||
    rawName === 'shroomlight';
  const isBrick = rawName.includes('brick');
  const isPlank = rawName.includes('plank') || rawName.includes('wood');
  const prettyName = rawName.replace(/_/g, ' ');

  let scale: [number, number, number] | undefined;
  let nonFullBlock = isGlass || isWater || rawName.includes('leaves');
  if (rawName.endsWith('_slab')) {
    scale = [1, 0.5, 1];
    nonFullBlock = true;
  } else if (rawName.endsWith('_stairs')) {
    scale = [1, 0.72, 1];
    nonFullBlock = true;
  } else if (rawName.endsWith('_wall')) {
    scale = [0.62, 1, 0.62];
    nonFullBlock = true;
  } else if (rawName.endsWith('_fence_gate')) {
    scale = [1, 0.85, 0.25];
    nonFullBlock = true;
  } else if (rawName.endsWith('_fence')) {
    scale = [0.32, 1, 0.32];
    nonFullBlock = true;
  } else if (rawName.endsWith('_pane') || rawName.endsWith('_bars') || rawName === 'iron_bars') {
    scale = [0.92, 1, 0.18];
    nonFullBlock = true;
  } else if (rawName.endsWith('_trapdoor')) {
    scale = [1, 0.18, 1];
    nonFullBlock = true;
  } else if (rawName.endsWith('_door')) {
    scale = [1, 1, 0.18];
    nonFullBlock = true;
  } else if (rawName.endsWith('_button') || rawName.endsWith('_pressure_plate')) {
    scale = [0.6, 0.14, 0.6];
    nonFullBlock = true;
  } else if (rawName === 'ladder') {
    scale = [1, 1, 0.12];
    nonFullBlock = true;
  } else if (rawName === 'lever' || rawName === 'torch' || rawName.endsWith('_torch') || rawName === 'end_rod') {
    scale = [0.24, 0.82, 0.24];
    nonFullBlock = true;
  } else if (rawName === 'flower_pot') {
    scale = [0.45, 0.45, 0.45];
    nonFullBlock = true;
  } else if (rawName === 'anvil' || rawName.endsWith('_anvil')) {
    scale = [0.75, 0.95, 0.95];
    nonFullBlock = true;
  } else if (rawName === 'hopper' || rawName === 'cauldron' || rawName.endsWith('_cauldron') || rawName === 'grindstone') {
    scale = [0.88, 0.92, 0.88];
    nonFullBlock = true;
  }

  return {
    id,
    zhName: prettyName,
    modName,
    color: hashColor(id),
    pattern: isGlass ? 'glass' : isLight ? 'glow' : isBrick ? 'bricks' : isPlank ? 'planks' : 'stone',
    transparent: isGlass || isWater,
    opacity: isGlass || isWater ? 0.65 : 1,
    emissive: isLight,
    emissiveIntensity: isLight ? 0.75 : 0,
    scale,
    nonFullBlock,
  };
}

// Real extracted in-game texture manifest & cache
export interface BlockTextureManifestEntry {
  all?: string;
  top?: string;
  bottom?: string;
  side?: string;
  tint?: string;
  cutout?: boolean;
  glass?: boolean;
  emissive?: boolean;
}

const textureManifest: Record<string, BlockTextureManifestEntry> = {};
const realTextureCache = new Map<string, THREE.CanvasTexture>();
const loadedImagesCache = new Map<string, HTMLImageElement>();
let manifestPromise: Promise<void> | null = null;

function buildCanvasTextureFromImage(
  img: HTMLImageElement,
  tint?: string
): THREE.CanvasTexture {
  // Crop animated vertical strips (e.g. lantern.png 16x48) to first square frame
  const size = Math.max(1, Math.min(img.naturalWidth || 16, img.naturalHeight || 16));
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d')!;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(img, 0, 0, size, size, 0, 0, size, size);

  if (tint) {
    const num = Number.parseInt(tint.replace('#', ''), 16);
    const tr = ((num >> 16) & 0xff) / 255;
    const tg = ((num >> 8) & 0xff) / 255;
    const tb = (num & 0xff) / 255;
    const imgData = ctx.getImageData(0, 0, size, size);
    const d = imgData.data;
    for (let i = 0; i < d.length; i += 4) {
      if (d[i + 3] === 0) continue;
      d[i] = Math.round(d[i] * tr);
      d[i + 1] = Math.round(d[i + 1] * tg);
      d[i + 2] = Math.round(d[i + 2] * tb);
    }
    ctx.putImageData(imgData, 0, 0);
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.magFilter = THREE.NearestFilter;
  tex.minFilter = THREE.NearestFilter;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}

export function loadBlockTextureManifest(): Promise<void> {
  if (manifestPromise) return manifestPromise;
  manifestPromise = (async () => {
    try {
      const res = await fetch('./textures/manifest.json');
      if (!res.ok) return;
      const manifest = (await res.json()) as Record<string, BlockTextureManifestEntry>;
      Object.assign(textureManifest, manifest);
    } catch {
      // Safe fallback to procedural textures
    }
  })();
  return manifestPromise;
}

// Back-compat alias (now loads only the lightweight manifest JSON)
export const loadBlockTextures = loadBlockTextureManifest;

/** On-demand loader: fetches only the real PNG textures needed by the given block IDs. */
export async function ensureTexturesForBlockIds(blockIds: Iterable<string>): Promise<void> {
  await loadBlockTextureManifest();

  const filesToLoad = new Set<string>();
  const relevantIds: string[] = [];
  for (const id of blockIds) {
    const entry = textureManifest[id];
    if (!entry) continue;
    relevantIds.push(id);
    for (const face of ['all', 'top', 'bottom', 'side'] as const) {
      const fname = entry[face];
      if (!fname) continue;
      if (!loadedImagesCache.has(fname)) {
        filesToLoad.add(fname);
      }
    }
  }

  if (filesToLoad.size > 0) {
    await Promise.all(
      Array.from(filesToLoad).map(
        (fname) =>
          new Promise<void>((resolve) => {
            const img = new Image();
            img.crossOrigin = 'anonymous';
            img.onload = () => {
              loadedImagesCache.set(fname, img);
              resolve();
            };
            img.onerror = () => resolve();
            img.src = `./textures/blocks/${fname}`;
          })
      )
    );
  }

  for (const id of relevantIds) {
    const entry = textureManifest[id];
    if (!entry) continue;
    for (const face of ['all', 'top', 'bottom', 'side'] as const) {
      const fname = entry[face];
      if (!fname) continue;
      const img = loadedImagesCache.get(fname);
      if (!img) continue;
      const cacheKey = `${fname}|${entry.tint ?? ''}`;
      if (!realTextureCache.has(cacheKey)) {
        realTextureCache.set(cacheKey, buildCanvasTextureFromImage(img, entry.tint));
      }
      realTextureCache.set(`${id}:${face}`, realTextureCache.get(cacheKey)!);
    }
  }
}

function getRealFaceTexture(id: string, face: 'all' | 'top' | 'bottom' | 'side'): THREE.CanvasTexture | undefined {
  return realTextureCache.get(`${id}:${face}`) ?? realTextureCache.get(`${id}:all`);
}

function makeMaterialForTexture(
  meta: BlockMeta,
  tex: THREE.CanvasTexture,
  entry: BlockTextureManifestEntry | undefined,
  emissiveScale: number
): THREE.MeshStandardMaterial {
  const isCutout = Boolean(entry?.cutout);
  const isGlass = Boolean(entry?.glass) || meta.pattern === 'glass';
  const isEmissive = Boolean(meta.emissive || entry?.emissive);
  const baseEmissive = isEmissive ? (meta.emissiveIntensity ?? 0.65) * emissiveScale : 0;

  if (isCutout) {
    return new THREE.MeshStandardMaterial({
      map: tex,
      alphaTest: 0.45,
      transparent: false,
      depthWrite: true,
      side: THREE.DoubleSide,
      roughness: 0.85,
      metalness: 0.04,
      emissive: isEmissive ? new THREE.Color('#ffe6a8') : new THREE.Color(0x000000),
      emissiveMap: isEmissive ? tex : null,
      emissiveIntensity: baseEmissive,
    });
  }

  if (isGlass) {
    const isFramed = meta.id.startsWith('create:');
    return new THREE.MeshStandardMaterial({
      map: tex,
      transparent: true,
      opacity: entry ? (isFramed ? 0.86 : 0.72) : meta.opacity ?? 0.45,
      depthWrite: false,
      side: THREE.DoubleSide,
      roughness: 0.35,
      metalness: 0.08,
    });
  }

  return new THREE.MeshStandardMaterial({
    map: tex,
    transparent: Boolean(!entry && meta.transparent),
    opacity: entry ? 1 : meta.opacity ?? 1,
    roughness: 0.86,
    metalness: meta.id.includes('brass') || meta.id.includes('girder') || meta.id.includes('copper') ? 0.2 : 0.04,
    emissive: isEmissive ? new THREE.Color('#ffe6a8') : new THREE.Color(0x000000),
    emissiveMap: isEmissive && entry ? tex : null,
    emissiveIntensity: baseEmissive,
    depthWrite: !(!entry && meta.transparent),
  });
}

export function createBlockMaterials(
  meta: BlockMeta,
  options?: { emissiveScale?: number }
): THREE.MeshStandardMaterial | THREE.MeshStandardMaterial[] {
  const emissiveScale = options?.emissiveScale ?? 1;
  const entry = textureManifest[meta.id];
  const sideTex = getRealFaceTexture(meta.id, 'side');
  const topTex = getRealFaceTexture(meta.id, 'top');
  const bottomTex = getRealFaceTexture(meta.id, 'bottom');

  if (sideTex && topTex && bottomTex && (topTex !== sideTex || bottomTex !== sideTex)) {
    const mSide = makeMaterialForTexture(meta, sideTex, entry, emissiveScale);
    const mTop = makeMaterialForTexture(meta, topTex, entry, emissiveScale);
    const mBottom = mTop === mSide ? mSide : makeMaterialForTexture(meta, bottomTex, entry, emissiveScale);
    // Three.js BoxGeometry material order: +X, -X, +Y, -Y, +Z, -Z
    return [mSide, mSide, mTop, mBottom, mSide, mSide];
  }

  const singleTex = sideTex ?? getBlockTexture(meta);
  return makeMaterialForTexture(meta, singleTex, entry, emissiveScale);
}

// Procedural 16x16 Minecraft-style pixel art CanvasTexture cache
const textureCache = new Map<string, THREE.CanvasTexture>();

function shadeHex(hex: string, delta: number): string {
  const num = Number.parseInt(hex.replace('#', ''), 16);
  const r = Math.min(255, Math.max(0, ((num >> 16) & 0xff) + delta));
  const g = Math.min(255, Math.max(0, ((num >> 8) & 0xff) + delta));
  const b = Math.min(255, Math.max(0, (num & 0xff) + delta));
  return `rgb(${r},${g},${b})`;
}

export function getBlockTexture(meta: BlockMeta): THREE.CanvasTexture {
  const real = getRealFaceTexture(meta.id, 'side') ?? getRealFaceTexture(meta.id, 'all');
  if (real) return real;
  const cached = textureCache.get(meta.id);
  if (cached) return cached;

  const canvas = document.createElement('canvas');
  canvas.width = 16;
  canvas.height = 16;
  const ctx = canvas.getContext('2d')!;
  const base = meta.color;
  const accent = meta.accent ?? shadeHex(base, -28);

  // Fill base
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, 16, 16);

  // Subtle deterministic pixel noise
  for (let y = 0; y < 16; y++) {
    for (let x = 0; x < 16; x++) {
      const n = ((x * 73856093) ^ (y * 19349663) ^ meta.id.length * 83492791) & 15;
      if (n < 3) {
        ctx.fillStyle = shadeHex(base, 10);
        ctx.fillRect(x, y, 1, 1);
      } else if (n > 13) {
        ctx.fillStyle = shadeHex(base, -10);
        ctx.fillRect(x, y, 1, 1);
      }
    }
  }

  switch (meta.pattern) {
    case 'bricks': {
      ctx.fillStyle = accent;
      ctx.fillRect(0, 3, 16, 1);
      ctx.fillRect(0, 7, 16, 1);
      ctx.fillRect(0, 11, 16, 1);
      ctx.fillRect(0, 15, 16, 1);
      ctx.fillRect(4, 0, 1, 4);
      ctx.fillRect(12, 0, 1, 4);
      ctx.fillRect(0, 4, 1, 4);
      ctx.fillRect(8, 4, 1, 4);
      ctx.fillRect(4, 8, 1, 4);
      ctx.fillRect(12, 8, 1, 4);
      ctx.fillRect(0, 12, 1, 4);
      ctx.fillRect(8, 12, 1, 4);
      break;
    }
    case 'shingles': {
      ctx.fillStyle = accent;
      for (let row = 0; row < 4; row++) {
        const y = row * 4;
        ctx.fillRect(0, y + 3, 16, 1);
        const offset = (row % 2) * 4;
        for (let x = offset; x < 16; x += 8) {
          ctx.fillRect(x, y, 1, 3);
        }
        ctx.fillStyle = shadeHex(base, 18);
        ctx.fillRect(0, y, 16, 1);
        ctx.fillStyle = accent;
      }
      break;
    }
    case 'casing': {
      // Create-style metallic framed casing with inner panel + corner rivets
      ctx.fillStyle = accent;
      ctx.fillRect(0, 0, 16, 2);
      ctx.fillRect(0, 14, 16, 2);
      ctx.fillRect(0, 0, 2, 16);
      ctx.fillRect(14, 0, 2, 16);
      ctx.fillStyle = shadeHex(base, 26);
      ctx.fillRect(2, 2, 12, 1);
      ctx.fillRect(2, 2, 1, 12);
      ctx.fillStyle = shadeHex(accent, -20);
      ctx.fillRect(1, 1, 1, 1);
      ctx.fillRect(14, 1, 1, 1);
      ctx.fillRect(1, 14, 1, 1);
      ctx.fillRect(14, 14, 1, 1);
      break;
    }
    case 'girder': {
      ctx.fillStyle = accent;
      ctx.fillRect(0, 0, 16, 2);
      ctx.fillRect(0, 14, 16, 2);
      ctx.fillRect(0, 0, 2, 16);
      ctx.fillRect(14, 0, 2, 16);
      for (let i = 2; i < 14; i++) {
        ctx.fillRect(i, i, 1, 2);
        ctx.fillRect(15 - i, i, 1, 2);
      }
      break;
    }
    case 'glass': {
      ctx.clearRect(0, 0, 16, 16);
      ctx.fillStyle = 'rgba(190, 232, 245, 0.36)';
      ctx.fillRect(0, 0, 16, 16);
      ctx.fillStyle = accent;
      ctx.fillRect(0, 0, 16, 2);
      ctx.fillRect(0, 14, 16, 2);
      ctx.fillRect(0, 0, 2, 16);
      ctx.fillRect(14, 0, 2, 16);
      // Glint diagonal
      ctx.fillStyle = 'rgba(255, 255, 255, 0.68)';
      ctx.fillRect(4, 3, 2, 1);
      ctx.fillRect(3, 4, 2, 2);
      ctx.fillRect(10, 10, 2, 2);
      break;
    }
    case 'pillar': {
      ctx.fillStyle = accent;
      ctx.fillRect(2, 0, 1, 16);
      ctx.fillRect(6, 0, 1, 16);
      ctx.fillRect(10, 0, 1, 16);
      ctx.fillRect(14, 0, 1, 16);
      ctx.fillStyle = shadeHex(base, 18);
      ctx.fillRect(4, 0, 1, 16);
      ctx.fillRect(12, 0, 1, 16);
      break;
    }
    case 'planks': {
      ctx.fillStyle = accent;
      ctx.fillRect(0, 3, 16, 1);
      ctx.fillRect(0, 7, 16, 1);
      ctx.fillRect(0, 11, 16, 1);
      ctx.fillRect(0, 15, 16, 1);
      ctx.fillRect(5, 0, 1, 4);
      ctx.fillRect(11, 4, 1, 4);
      ctx.fillRect(3, 8, 1, 4);
      ctx.fillRect(13, 12, 1, 4);
      break;
    }
    case 'stone': {
      ctx.fillStyle = accent;
      ctx.strokeStyle = accent;
      ctx.fillRect(0, 0, 16, 1);
      ctx.fillRect(0, 15, 16, 1);
      ctx.fillRect(0, 0, 1, 16);
      ctx.fillRect(15, 0, 1, 16);
      break;
    }
    case 'glow': {
      ctx.fillStyle = accent;
      ctx.fillRect(3, 3, 10, 10);
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(6, 6, 4, 4);
      break;
    }
    case 'lantern': {
      ctx.fillStyle = accent;
      ctx.fillRect(0, 0, 16, 3);
      ctx.fillRect(0, 13, 16, 3);
      ctx.fillRect(0, 0, 2, 16);
      ctx.fillRect(14, 0, 2, 16);
      ctx.fillStyle = '#fff0b3';
      ctx.fillRect(4, 4, 8, 8);
      break;
    }
    case 'bookshelf': {
      ctx.fillStyle = accent;
      ctx.fillRect(2, 2, 3, 5);
      ctx.fillStyle = '#3b6ea5';
      ctx.fillRect(6, 2, 3, 5);
      ctx.fillStyle = '#4e8c52';
      ctx.fillRect(10, 2, 4, 5);
      ctx.fillStyle = '#d4a342';
      ctx.fillRect(2, 9, 4, 5);
      ctx.fillStyle = '#8e4b96';
      ctx.fillRect(7, 9, 3, 5);
      ctx.fillStyle = accent;
      ctx.fillRect(11, 9, 3, 5);
      ctx.fillStyle = '#5c4123';
      ctx.fillRect(0, 7, 16, 2);
      ctx.fillRect(0, 0, 16, 2);
      ctx.fillRect(0, 14, 16, 2);
      break;
    }
    case 'bars': {
      ctx.clearRect(0, 0, 16, 16);
      ctx.fillStyle = base;
      ctx.fillRect(3, 0, 2, 16);
      ctx.fillRect(11, 0, 2, 16);
      ctx.fillRect(0, 4, 16, 2);
      ctx.fillRect(0, 10, 16, 2);
      break;
    }
    case 'leaves': {
      ctx.fillStyle = accent;
      for (let i = 0; i < 36; i++) {
        const lx = (i * 5) % 15;
        const ly = (i * 7) % 15;
        ctx.fillRect(lx, ly, 2, 2);
      }
      break;
    }
    case 'gravel': {
      for (let i = 0; i < 40; i++) {
        const gx = (i * 7 + 3) % 15;
        const gy = (i * 11 + 5) % 15;
        ctx.fillStyle = i % 2 === 0 ? shadeHex(base, 22) : accent;
        ctx.fillRect(gx, gy, 2, 1);
      }
      break;
    }
    default:
      break;
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.magFilter = THREE.NearestFilter;
  tex.minFilter = THREE.NearestFilter;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  textureCache.set(meta.id, tex);
  return tex;
}
