export interface BlockStateEntry {
  name: string;
  properties?: Record<string, string>;
}

export interface ParsedBlueprint {
  name: string;
  sx: number;
  sy: number;
  sz: number;
  palette: BlockStateEntry[];
  /** Flat index array of length sx * sy * sz in X + Y * sx + Z * (sx * sy) order */
  grid: Uint16Array;
  /** Original Cursor3D statelist order (X fastest, Y middle, Z slowest) coincides with X + Y * sx + Z * (sx * sy)! */
  blockCount: number;
  counts: Map<string, number>;
  namespaces: string[];
}

export interface BlueprintCatalogItem {
  id: string;
  name: string;
  subtitle: string;
  description: string;
  file: string;
  author: string;
  mcVersion: string;
  modpack?: string;
  modpacks?: string[];
  tool: string;
  mods: string[];
  tags: string[];
  dimensions: { x: number; y: number; z: number };
  blockCount: number;
  featured?: boolean;
  notes?: string;
}

// Lightweight recursive-descent SNBT parser tailored for Minecraft NBT / Building Gadgets 2 strings
class SnbtReader {
  private pos = 0;
  constructor(private readonly src: string) {}

  private skipWs(): void {
    while (this.pos < this.src.length && /\s/.test(this.src[this.pos])) {
      this.pos++;
    }
  }

  private peek(): string {
    this.skipWs();
    return this.src[this.pos] ?? '';
  }

  readValue(): unknown {
    const ch = this.peek();
    if (ch === '{') return this.readCompound();
    if (ch === '[') return this.readListOrArray();
    if (ch === '"' || ch === "'") return this.readQuotedString();
    return this.readPrimitiveOrUnquoted();
  }

  private readCompound(): Record<string, unknown> {
    this.skipWs();
    if (this.src[this.pos] !== '{') {
      throw new Error(`Expected '{' at ${this.pos}`);
    }
    this.pos++;
    const obj: Record<string, unknown> = {};
    while (this.pos < this.src.length) {
      if (this.peek() === '}') {
        this.pos++;
        return obj;
      }
      const key =
        this.peek() === '"' || this.peek() === "'"
          ? this.readQuotedString()
          : this.readUnquotedToken();
      if (this.peek() !== ':') {
        throw new Error(`Expected ':' after key "${key}" at ${this.pos}`);
      }
      this.pos++;
      const val = this.readValue();
      obj[key] = val;
      if (this.peek() === ',') {
        this.pos++;
      } else if (this.peek() === '}') {
        this.pos++;
        return obj;
      } else {
        throw new Error(`Expected ',' or '}' at ${this.pos}`);
      }
    }
    throw new Error('Unterminated compound tag');
  }

  private readListOrArray(): unknown[] {
    this.skipWs();
    if (this.src[this.pos] !== '[') {
      throw new Error(`Expected '[' at ${this.pos}`);
    }
    this.pos++;
    this.skipWs();
    // Handle typed arrays: [I;1,2,3], [B;...], [L;...]
    if (
      this.pos + 1 < this.src.length &&
      (this.src[this.pos] === 'I' || this.src[this.pos] === 'B' || this.src[this.pos] === 'L') &&
      this.src[this.pos + 1] === ';'
    ) {
      this.pos += 2;
      const out: number[] = [];
      while (this.pos < this.src.length) {
        if (this.peek() === ']') {
          this.pos++;
          return out;
        }
        const num = this.readFastInt();
        out.push(num);
        if (this.peek() === ',') {
          this.pos++;
        } else if (this.peek() === ']') {
          this.pos++;
          return out;
        } else {
          throw new Error(`Expected ',' or ']' in typed array at ${this.pos}`);
        }
      }
      throw new Error('Unterminated typed array');
    }

    const list: unknown[] = [];
    while (this.pos < this.src.length) {
      if (this.peek() === ']') {
        this.pos++;
        return list;
      }
      list.push(this.readValue());
      if (this.peek() === ',') {
        this.pos++;
      } else if (this.peek() === ']') {
        this.pos++;
        return list;
      } else {
        throw new Error(`Expected ',' or ']' at ${this.pos}`);
      }
    }
    throw new Error('Unterminated list tag');
  }

  private readFastInt(): number {
    this.skipWs();
    const start = this.pos;
    while (this.pos < this.src.length) {
      const c = this.src[this.pos];
      if ((c >= '0' && c <= '9') || c === '-') {
        this.pos++;
      } else {
        break;
      }
    }
    const token = this.src.slice(start, this.pos);
    // Optional trailing suffix like 'L' or 'b'
    if (this.pos < this.src.length && /[bBsSlL]/.test(this.src[this.pos])) {
      this.pos++;
    }
    return Number.parseInt(token, 10);
  }

  private readQuotedString(): string {
    this.skipWs();
    const quote = this.src[this.pos];
    this.pos++;
    let out = '';
    while (this.pos < this.src.length) {
      const ch = this.src[this.pos++];
      if (ch === '\\') {
        if (this.pos < this.src.length) {
          out += this.src[this.pos++];
        }
      } else if (ch === quote) {
        return out;
      } else {
        out += ch;
      }
    }
    throw new Error('Unterminated quoted string');
  }

  private readUnquotedToken(): string {
    this.skipWs();
    const start = this.pos;
    while (this.pos < this.src.length && /[A-Za-z0-9_.+-]/.test(this.src[this.pos])) {
      this.pos++;
    }
    if (this.pos === start) {
      throw new Error(`Unexpected char '${this.src[this.pos]}' at ${this.pos}`);
    }
    return this.src.slice(start, this.pos);
  }

  private readPrimitiveOrUnquoted(): unknown {
    const tok = this.readUnquotedToken();
    if (tok === 'true') return true;
    if (tok === 'false') return false;
    if (/^-?\d+[bBsSlL]?$/.test(tok)) {
      return Number.parseInt(tok.replace(/[bBsSlL]$/, ''), 10);
    }
    if (/^-?\d+(\.\d+)?[fFdD]?$/.test(tok)) {
      return Number.parseFloat(tok.replace(/[fFdD]$/, ''));
    }
    return tok;
  }
}

export function parseBG2Template(rawText: string): ParsedBlueprint {
  const trimmed = rawText.trim();
  const parsedJson = JSON.parse(trimmed) as {
    name?: string;
    statePosArrayList?: string;
    header?: unknown;
    body?: string;
  };

  if (!parsedJson.statePosArrayList) {
    if (parsedJson.header && parsedJson.body) {
      throw new Error(
        '這份檔案是舊版 BG1 壓縮格式（header/body），請先在遊戲內的樣板管理器貼上再 Copy 一次轉成 Building Gadgets 2 格式。'
      );
    }
    throw new Error('找不到 statePosArrayList 欄位，請確認貼入的是有效的 Building Gadgets 2 JSON 樣板。');
  }

  const nbt = new SnbtReader(parsedJson.statePosArrayList).readValue() as {
    blockstatemap?: Array<{ Name?: string; Properties?: Record<string, unknown> }>;
    startpos?: { X?: number; Y?: number; Z?: number };
    endpos?: { X?: number; Y?: number; Z?: number };
    statelist?: number[];
  };

  if (!Array.isArray(nbt.blockstatemap) || !Array.isArray(nbt.statelist)) {
    throw new Error('樣板缺少 blockstatemap 或 statelist 資料。');
  }

  const startX = Number(nbt.startpos?.X ?? 0);
  const startY = Number(nbt.startpos?.Y ?? 0);
  const startZ = Number(nbt.startpos?.Z ?? 0);
  const endX = Number(nbt.endpos?.X ?? 0);
  const endY = Number(nbt.endpos?.Y ?? 0);
  const endZ = Number(nbt.endpos?.Z ?? 0);

  const sx = Math.abs(endX - startX) + 1;
  const sy = Math.abs(endY - startY) + 1;
  const sz = Math.abs(endZ - startZ) + 1;

  const palette: BlockStateEntry[] = nbt.blockstatemap.map((entry) => {
    const props = entry.Properties
      ? Object.fromEntries(
          Object.entries(entry.Properties).map(([k, v]) => [k, String(v)])
        )
      : undefined;
    return {
      name: String(entry.Name ?? 'minecraft:air'),
      ...(props && Object.keys(props).length > 0 ? { properties: props } : {}),
    };
  });

  const total = sx * sy * sz;
  const grid = new Uint16Array(total);
  const counts = new Map<string, number>();
  const nsSet = new Set<string>();
  let blockCount = 0;

  const list = nbt.statelist;
  const len = Math.min(total, list.length);
  for (let i = 0; i < len; i++) {
    const pIdx = list[i] ?? 0;
    grid[i] = pIdx;
    const entry = palette[pIdx];
    if (entry && entry.name !== 'minecraft:air' && entry.name !== 'minecraft:cave_air') {
      blockCount++;
      counts.set(entry.name, (counts.get(entry.name) ?? 0) + 1);
      const ns = entry.name.includes(':') ? entry.name.split(':', 1)[0] : 'minecraft';
      nsSet.add(ns);
    }
  }

  return {
    name: parsedJson.name?.trim() || '未命名建築藍圖',
    sx,
    sy,
    sz,
    palette,
    grid,
    blockCount,
    counts,
    namespaces: Array.from(nsSet),
  };
}

const FLIP_Z_FACING: Record<string, string> = {
  north: 'south',
  south: 'north',
};

const ROT_CW_FACING: Record<string, string> = {
  north: 'east',
  east: 'south',
  south: 'west',
  west: 'north',
};

function remapEntry(
  entry: BlockStateEntry,
  flipZ: boolean,
  rotY: number
): BlockStateEntry {
  if (!entry.properties) return entry;
  const nextProps = { ...entry.properties };
  if (flipZ && nextProps.facing && FLIP_Z_FACING[nextProps.facing]) {
    nextProps.facing = FLIP_Z_FACING[nextProps.facing];
  }
  const steps = ((rotY % 4) + 4) % 4;
  for (let s = 0; s < steps; s++) {
    if (nextProps.facing && ROT_CW_FACING[nextProps.facing]) {
      nextProps.facing = ROT_CW_FACING[nextProps.facing];
    }
    if (nextProps.axis === 'x') {
      nextProps.axis = 'z';
    } else if (nextProps.axis === 'z') {
      nextProps.axis = 'x';
    }
  }
  return { name: entry.name, properties: nextProps };
}

function stateKey(entry: BlockStateEntry): string {
  if (!entry.properties) return entry.name;
  const keys = Object.keys(entry.properties).sort();
  return `${entry.name}|${keys.map((k) => `${k}=${entry.properties![k]}`).join(',')}`;
}

export function transformBlueprint(
  bp: ParsedBlueprint,
  options: { flipZ: boolean; rotY: number }
): ParsedBlueprint {
  const steps = ((options.rotY % 4) + 4) % 4;
  if (!options.flipZ && steps === 0) return bp;

  const nsx = steps % 2 === 1 ? bp.sz : bp.sx;
  const nsy = bp.sy;
  const nsz = steps % 2 === 1 ? bp.sx : bp.sz;

  const newPalette: BlockStateEntry[] = [{ name: 'minecraft:air' }];
  const paletteMap = new Map<string, number>([['minecraft:air', 0]]);
  const newGrid = new Uint16Array(nsx * nsy * nsz);

  for (let z = 0; z < bp.sz; z++) {
    for (let y = 0; y < bp.sy; y++) {
      for (let x = 0; x < bp.sx; x++) {
        const oldIdx = x + y * bp.sx + z * bp.sx * bp.sy;
        const pIdx = bp.grid[oldIdx];
        if (pIdx === 0) continue;
        const entry = bp.palette[pIdx];
        if (!entry || entry.name === 'minecraft:air') continue;

        let nx = x;
        let nz = options.flipZ ? bp.sz - 1 - z : z;

        // Apply 90° Y-axis clockwise steps: (x, z) with bounds (curX, curZ) -> (curZ - 1 - z, x)
        let curW = bp.sx;
        let curD = bp.sz;
        for (let s = 0; s < steps; s++) {
          const rx = curD - 1 - nz;
          const rz = nx;
          nx = rx;
          nz = rz;
          const tmp = curW;
          curW = curD;
          curD = tmp;
        }

        const remapped = remapEntry(entry, options.flipZ, steps);
        const key = stateKey(remapped);
        let nextPIdx = paletteMap.get(key);
        if (nextPIdx === undefined) {
          nextPIdx = newPalette.length;
          paletteMap.set(key, nextPIdx);
          newPalette.push(remapped);
        }
        newGrid[nx + y * nsx + nz * nsx * nsy] = nextPIdx;
      }
    }
  }

  return {
    name: bp.name,
    sx: nsx,
    sy: nsy,
    sz: nsz,
    palette: newPalette,
    grid: newGrid,
    blockCount: bp.blockCount,
    counts: bp.counts,
    namespaces: bp.namespaces,
  };
}

export function serializeBG2Template(bp: ParsedBlueprint): string {
  const bsm = bp.palette
    .map((entry) => {
      if (entry.properties && Object.keys(entry.properties).length > 0) {
        const props = Object.entries(entry.properties)
          .sort(([a], [b]) => a.localeCompare(b))
          .map(([k, v]) => `${k}:"${v}"`)
          .join(',');
        return `{Name:"${entry.name}",Properties:{${props}}}`;
      }
      return `{Name:"${entry.name}"}`;
    })
    .join(',');

  const statelist = Array.from(bp.grid).join(',');
  const snbt = `{blockstatemap:[${bsm}],endpos:{X:${bp.sx - 1},Y:${bp.sy - 1},Z:${bp.sz - 1}},startpos:{X:0,Y:0,Z:0},statelist:[I;${statelist}]}`;

  return JSON.stringify({
    name: bp.name,
    statePosArrayList: snbt,
    requiredItems: {},
  });
}
