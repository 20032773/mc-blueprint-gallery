import { useEffect, useMemo, useRef, useState } from 'react';
import {
  Check,
  Copy,
  Download,
  Package,
  Search,
  Layers3,
  Wrench,
  Cpu,
  CheckSquare,
  Square,
  Info,
} from 'lucide-react';
import type { BlueprintCatalogItem, ParsedBlueprint } from '../lib/bg2Parser';
import { serializeBG2Template } from '../lib/bg2Parser';
import { getBlockMeta, getBlockTexture, getModDisplayName } from '../lib/blockRegistry';

interface MaterialSidebarProps {
  blueprintId: string;
  blueprint: ParsedBlueprint;
  meta?: BlueprintCatalogItem;
}

function BlockSwatch({ blockId }: { blockId: string }) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const blockMeta = getBlockMeta(blockId);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const tex = getBlockTexture(blockMeta);
    const img = tex.image as HTMLCanvasElement | undefined;
    if (!img) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, 28, 28);
    ctx.drawImage(img, 0, 0, 28, 28);
  }, [blockId, blockMeta]);

  return <canvas ref={canvasRef} width={28} height={28} className="block-swatch" />;
}

export function MaterialSidebar({ blueprintId, blueprint, meta }: MaterialSidebarProps) {
  const [search, setSearch] = useState('');
  const [sortBy, setSortBy] = useState<'count' | 'mod'>('count');
  const [copied, setCopied] = useState(false);
  const storageKey = `mc-bp-checked-${blueprintId}`;

  const [checkedMap, setCheckedMap] = useState<Record<string, boolean>>(() => {
    try {
      const saved = localStorage.getItem(storageKey);
      return saved ? (JSON.parse(saved) as Record<string, boolean>) : {};
    } catch {
      return {};
    }
  });

  useEffect(() => {
    try {
      const saved = localStorage.getItem(storageKey);
      setCheckedMap(saved ? (JSON.parse(saved) as Record<string, boolean>) : {});
    } catch {
      setCheckedMap({});
    }
  }, [storageKey]);

  const toggleCheck = (blockId: string) => {
    setCheckedMap((prev) => {
      const next = { ...prev, [blockId]: !prev[blockId] };
      try {
        localStorage.setItem(storageKey, JSON.stringify(next));
      } catch {
        // ignore storage quota errors
      }
      return next;
    });
  };

  const rows = useMemo(() => {
    const list = Array.from(blueprint.counts.entries()).map(([id, count]) => {
      const bm = getBlockMeta(id);
      return { id, count, meta: bm };
    });

    const q = search.trim().toLowerCase();
    const filtered = q
      ? list.filter(
          (r) =>
            r.id.toLowerCase().includes(q) ||
            r.meta.zhName.toLowerCase().includes(q) ||
            r.meta.modName.toLowerCase().includes(q)
        )
      : list;

    filtered.sort((a, b) => {
      if (sortBy === 'mod') {
        const modCmp = a.meta.modName.localeCompare(b.meta.modName, 'zh-Hant');
        if (modCmp !== 0) return modCmp;
      }
      return b.count - a.count;
    });
    return filtered;
  }, [blueprint.counts, search, sortBy]);

  const totalTypes = blueprint.counts.size;
  const checkedTypes = Array.from(blueprint.counts.keys()).filter((k) => checkedMap[k]).length;

  const detectedMods = useMemo(() => {
    if (meta?.mods && meta.mods.length > 0) {
      return meta.mods;
    }
    return blueprint.namespaces.map((ns) => getModDisplayName(ns));
  }, [meta, blueprint.namespaces]);

  const handleCopyCode = async () => {
    const text = serializeBG2Template(blueprint);
    await navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2600);
  };

  const handleDownload = () => {
    const text = serializeBG2Template(blueprint);
    const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${blueprintId}-bg2.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <aside className="sidebar-panel">
      {/* Header Actions */}
      <div className="sidebar-section">
        <div className="action-row">
          <button type="button" className="btn-primary full" onClick={handleCopyCode}>
            {copied ? <Check size={16} /> : <Copy size={16} />}
            <span>{copied ? '已複製！去遊戲樣板管理器按 Paste' : '一鍵複製 BG2 樣板代碼'}</span>
          </button>
          <button type="button" className="btn-secondary icon-only" onClick={handleDownload} title="下載 .txt">
            <Download size={16} />
          </button>
        </div>

        {/* Metadata Specs Grid */}
        <div className="meta-grid">
          <div className="meta-item">
            <span className="meta-label">
              <Package size={13} /> 適用模組包
            </span>
            <strong className="meta-value">{meta?.modpack ?? '自訂匯入藍圖'}</strong>
          </div>
          <div className="meta-item">
            <span className="meta-label">
              <Cpu size={13} /> 遊戲版本
            </span>
            <strong className="meta-value">{meta?.mcVersion ?? '1.21.1'}</strong>
          </div>
          <div className="meta-item">
            <span className="meta-label">
              <Wrench size={13} /> 建造工具
            </span>
            <strong className="meta-value">{meta?.tool ?? 'Building Gadgets 2'}</strong>
          </div>
          <div className="meta-item">
            <span className="meta-label">
              <Layers3 size={13} /> 尺寸 / 總方塊
            </span>
            <strong className="meta-value mono">
              {blueprint.sx}×{blueprint.sy}×{blueprint.sz} · {blueprint.blockCount.toLocaleString()}
            </strong>
          </div>
        </div>

        {/* Required Mods Tags */}
        <div className="mods-block">
          <span className="mods-title">所需模組（自動解析）</span>
          <div className="mods-pills">
            {detectedMods.map((m) => (
              <span key={m} className="mod-pill">
                {m}
              </span>
            ))}
          </div>
        </div>

        {meta?.notes && (
          <div className="note-callout">
            <Info size={14} />
            <p>{meta.notes}</p>
          </div>
        )}
      </div>

      {/* Material Checklist */}
      <div className="sidebar-materials">
        <div className="materials-header">
          <div>
            <h3>材料需求清單</h3>
            <span className="sub-count">
              共 {totalTypes} 種方塊 · 已備齊 {checkedTypes}/{totalTypes}
            </span>
          </div>
          <button
            type="button"
            className="sort-chip"
            onClick={() => setSortBy((s) => (s === 'count' ? 'mod' : 'count'))}
          >
            {sortBy === 'count' ? '依數量排序' : '依模組分類'}
          </button>
        </div>

        <div className="progress-track">
          <div
            className="progress-fill"
            style={{ width: `${totalTypes > 0 ? Math.round((checkedTypes / totalTypes) * 100) : 0}%` }}
          />
        </div>

        <div className="search-input-wrap">
          <Search size={14} />
          <input
            type="text"
            placeholder="搜尋方塊名稱、ID 或模組..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <div className="materials-list">
          {rows.map((row) => {
            const stacks = Math.floor(row.count / 64);
            const rem = row.count % 64;
            const isChecked = Boolean(checkedMap[row.id]);
            return (
              <button
                key={row.id}
                type="button"
                className={`material-row ${isChecked ? 'checked' : ''}`}
                onClick={() => toggleCheck(row.id)}
              >
                <span className="check-icon">
                  {isChecked ? <CheckSquare size={16} /> : <Square size={16} />}
                </span>
                <BlockSwatch blockId={row.id} />
                <div className="mat-info">
                  <div className="mat-title-line">
                    <span className="mat-name">{row.meta.zhName}</span>
                    <span className="mat-mod">{row.meta.modName}</span>
                  </div>
                  <span className="mat-id mono">{row.id}</span>
                </div>
                <div className="mat-qty">
                  <strong className="mono">{row.count.toLocaleString()}</strong>
                  <span className="mono">
                    {stacks > 0 ? `${stacks} 組 + ${rem}` : `${rem} 顆`}
                  </span>
                </div>
              </button>
            );
          })}
        </div>
      </div>
    </aside>
  );
}
