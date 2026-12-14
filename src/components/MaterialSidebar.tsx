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
  Maximize2,
  X,
  Plus,
  Tag,
  RotateCcw,
  ClipboardCopy,
} from 'lucide-react';
import type { BlueprintCatalogItem, ParsedBlueprint } from '../lib/bg2Parser';
import { serializeBG2Template } from '../lib/bg2Parser';
import {
  getBlockDisplayName,
  getBlockMeta,
  getBlockTexture,
  getModDisplayName,
  loadBlockLangDict,
  type BlockNameLang,
  type UiLang,
} from '../lib/blockRegistry';
import { getUiText } from '../lib/i18n';

interface MaterialSidebarProps {
  blueprintId: string;
  blueprint: ParsedBlueprint;
  uiLang: UiLang;
  meta?: BlueprintCatalogItem;
  modpacks: string[];
  tags: string[];
  onUpdateModpacks: (next: string[]) => void;
  onUpdateTags: (next: string[]) => void;
  onResetCustomMeta?: () => void;
}

function BlockSwatch({ blockId, size = 32 }: { blockId: string; size?: number }) {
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
    ctx.clearRect(0, 0, size, size);
    ctx.drawImage(img, 0, 0, size, size);
  }, [blockId, blockMeta, size]);

  return (
    <canvas
      ref={canvasRef}
      width={size}
      height={size}
      className="block-swatch"
      style={{ width: size, height: size }}
    />
  );
}

export function MaterialSidebar({
  blueprintId,
  blueprint,
  uiLang,
  meta,
  modpacks,
  tags,
  onUpdateModpacks,
  onUpdateTags,
  onResetCustomMeta,
}: MaterialSidebarProps) {
  const t = getUiText(uiLang);
  const [activeTab, setActiveTab] = useState<'materials' | 'info'>('materials');
  const [blockLang, setBlockLang] = useState<BlockNameLang>(uiLang === 'zh_cn' ? 'zh_cn' : 'zh_tw');
  const [langDict, setLangDict] = useState<Record<string, string>>({});
  const [search, setSearch] = useState('');
  const [sortBy, setSortBy] = useState<'count' | 'mod'>('count');
  const [copiedCode, setCopiedCode] = useState(false);
  const [copiedRowId, setCopiedRowId] = useState<string | null>(null);
  const [expandedModal, setExpandedModal] = useState(false);

  const [newModpackInput, setNewModpackInput] = useState('');
  const [newTagInput, setNewTagInput] = useState('');

  const storageKey = `mc-bp-checked-${blueprintId}`;
  const [checkedMap, setCheckedMap] = useState<Record<string, boolean>>(() => {
    try {
      const saved = localStorage.getItem(storageKey);
      return saved ? (JSON.parse(saved) as Record<string, boolean>) : {};
    } catch {
      return {};
    }
  });

  // Keep block name language synced when user switches global UI language
  useEffect(() => {
    setBlockLang(uiLang === 'zh_cn' ? 'zh_cn' : 'zh_tw');
  }, [uiLang]);

  // Load full modpack block dictionary for selected language
  useEffect(() => {
    if (blockLang === 'id') return;
    let cancelled = false;
    loadBlockLangDict(blockLang).then((dict) => {
      if (!cancelled) setLangDict(dict);
    });
    return () => {
      cancelled = true;
    };
  }, [blockLang]);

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
        // ignore quota errors
      }
      return next;
    });
  };

  const rows = useMemo(() => {
    const list = Array.from(blueprint.counts.entries()).map(([id, count]) => {
      const bm = getBlockMeta(id);
      const ns = id.includes(':') ? id.split(':', 1)[0] : 'minecraft';
      const displayName = getBlockDisplayName(id, blockLang, langDict);
      const cnName = getBlockDisplayName(id, 'zh_cn');
      const twName = getBlockDisplayName(id, 'zh_tw');
      const modDisplay = getModDisplayName(ns, uiLang);
      return {
        id,
        count,
        meta: bm,
        displayName,
        cnName,
        twName,
        modDisplay,
      };
    });

    const q = search.trim().toLowerCase();
    const filtered = q
      ? list.filter(
          (r) =>
            r.id.toLowerCase().includes(q) ||
            r.displayName.toLowerCase().includes(q) ||
            r.cnName.toLowerCase().includes(q) ||
            r.twName.toLowerCase().includes(q) ||
            r.modDisplay.toLowerCase().includes(q)
        )
      : list;

    filtered.sort((a, b) => {
      if (sortBy === 'mod') {
        const modCmp = a.modDisplay.localeCompare(b.modDisplay, 'zh-Hant');
        if (modCmp !== 0) return modCmp;
      }
      return b.count - a.count;
    });
    return filtered;
  }, [blueprint.counts, blockLang, langDict, uiLang, search, sortBy]);

  const totalTypes = blueprint.counts.size;
  const checkedTypes = Array.from(blueprint.counts.keys()).filter((k) => checkedMap[k]).length;

  const detectedMods = useMemo(() => {
    const fromNs = blueprint.namespaces.map((ns) => getModDisplayName(ns, uiLang));
    if (fromNs.length > 0) return fromNs;
    return meta?.mods ?? [];
  }, [meta, blueprint.namespaces, uiLang]);

  const handleCopyCode = async () => {
    const text = serializeBG2Template(blueprint);
    await navigator.clipboard.writeText(text);
    setCopiedCode(true);
    setTimeout(() => setCopiedCode(false), 2600);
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

  const handleCopyBlockName = async (
    e: React.MouseEvent,
    id: string,
    nameToCopy: string
  ) => {
    e.stopPropagation();
    await navigator.clipboard.writeText(nameToCopy);
    setCopiedRowId(id);
    setTimeout(() => {
      setCopiedRowId((cur) => (cur === id ? null : cur));
    }, 1500);
  };

  const addModpack = () => {
    const v = newModpackInput.trim();
    if (!v) return;
    if (!modpacks.includes(v)) onUpdateModpacks([...modpacks, v]);
    setNewModpackInput('');
  };

  const addTag = () => {
    const v = newTagInput.trim();
    if (!v) return;
    if (!tags.includes(v)) onUpdateTags([...tags, v]);
    setNewTagInput('');
  };

  const renderMaterialControls = (isModal = false) => (
    <>
      <div className="materials-header">
        <div>
          <h3>{isModal ? t.fullscreenTitle : t.materialsHeader}</h3>
          <span className="sub-count">
            {isModal
              ? t.fullscreenSub
              : t.preparedProgress(checkedTypes, totalTypes, totalTypes)}
          </span>
        </div>
        <div className="materials-tools">
          <button
            type="button"
            className="sort-chip"
            onClick={() => setSortBy((s) => (s === 'count' ? 'mod' : 'count'))}
          >
            {sortBy === 'count' ? t.sortByCount : t.sortByMod}
          </button>
          {!isModal ? (
            <button
              type="button"
              className="sort-chip brass-chip"
              onClick={() => setExpandedModal(true)}
              title={t.expandMaterials}
            >
              <Maximize2 size={12} />
              <span>{t.expandMaterials}</span>
            </button>
          ) : (
            <button
              type="button"
              className="btn-secondary icon-only"
              onClick={() => setExpandedModal(false)}
              title={t.close}
            >
              <X size={16} />
            </button>
          )}
        </div>
      </div>

      {/* Block Name Language Toggle (CN / TW / ID) */}
      <div className="block-lang-row">
        <div className="segmented">
          <button
            type="button"
            className={blockLang === 'zh_cn' ? 'active' : ''}
            onClick={() => setBlockLang('zh_cn')}
          >
            {t.blockLangCn}
          </button>
          <button
            type="button"
            className={blockLang === 'zh_tw' ? 'active' : ''}
            onClick={() => setBlockLang('zh_tw')}
          >
            {t.blockLangTw}
          </button>
          <button
            type="button"
            className={blockLang === 'id' ? 'active' : ''}
            onClick={() => setBlockLang('id')}
          >
            {t.blockLangId}
          </button>
        </div>

        <div className="search-input-wrap compact">
          <Search size={14} />
          <input
            type="text"
            placeholder={t.searchBlockPlaceholder}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      <div className="progress-track">
        <div
          className="progress-fill"
          style={{
            width: `${totalTypes > 0 ? Math.round((checkedTypes / totalTypes) * 100) : 0}%`,
          }}
        />
      </div>
    </>
  );

  const renderMaterialRows = (large = false) => (
    <div className={large ? 'materials-grid-large' : 'materials-list'}>
      {rows.map((row) => {
        const stacks = Math.floor(row.count / 64);
        const rem = row.count % 64;
        const isChecked = Boolean(checkedMap[row.id]);
        const isRowCopied = copiedRowId === row.id;

        return (
          <div
            key={row.id}
            role="button"
            tabIndex={0}
            className={`material-row ${large ? 'large' : ''} ${isChecked ? 'checked' : ''}`}
            onClick={() => toggleCheck(row.id)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                toggleCheck(row.id);
              }
            }}
          >
            <span className="check-icon">
              {isChecked ? <CheckSquare size={17} /> : <Square size={17} />}
            </span>
            <BlockSwatch blockId={row.id} size={large ? 36 : 32} />
            <div className="mat-info">
              <div className="mat-title-line">
                <span className="mat-name">{row.displayName}</span>
                <span className="mat-mod">{row.modDisplay}</span>
              </div>
              <span className="mat-id mono">{row.id}</span>
            </div>
            <div className="mat-qty">
              <strong className="mono">{row.count.toLocaleString()}</strong>
              <span className="mono">{t.stacksFmt(stacks, rem)}</span>
            </div>
            <button
              type="button"
              className={`copy-name-btn ${isRowCopied ? 'copied' : ''}`}
              onClick={(e) => handleCopyBlockName(e, row.id, row.displayName)}
              title={`${t.copyName}: ${row.displayName}`}
            >
              {isRowCopied ? <Check size={13} /> : <ClipboardCopy size={13} />}
              <span>{isRowCopied ? t.copiedShort : t.copyName}</span>
            </button>
          </div>
        );
      })}
    </div>
  );

  return (
    <>
      <aside className="sidebar-panel">
        {/* Compact Pinned Top Actions + Tab Switcher */}
        <div className="sidebar-top">
          <div className="action-row">
            <button type="button" className="btn-primary full" onClick={handleCopyCode}>
              {copiedCode ? <Check size={16} /> : <Copy size={16} />}
              <span>{copiedCode ? t.copiedBg2 : t.copyBg2}</span>
            </button>
            <button
              type="button"
              className="btn-secondary icon-only"
              onClick={handleDownload}
              title={t.downloadTxt}
            >
              <Download size={16} />
            </button>
          </div>

          <div className="sidebar-tabs">
            <button
              type="button"
              className={`tab-btn ${activeTab === 'materials' ? 'active' : ''}`}
              onClick={() => setActiveTab('materials')}
            >
              <span>{t.tabMaterials}</span>
              <span className="tab-badge mono">{totalTypes}</span>
            </button>
            <button
              type="button"
              className={`tab-btn ${activeTab === 'info' ? 'active' : ''}`}
              onClick={() => setActiveTab('info')}
            >
              <span>{t.tabInfoTags}</span>
              <span className="tab-badge mono">{modpacks.length + tags.length}</span>
            </button>
          </div>
        </div>

        {/* Tab 1: Full-Height Spacious Material List */}
        {activeTab === 'materials' ? (
          <div className="sidebar-materials">
            {renderMaterialControls(false)}
            {renderMaterialRows(false)}
          </div>
        ) : (
          /* Tab 2: Blueprint Info, Modpacks & Custom Tag Manager */
          <div className="sidebar-info-scroll">
            <div className="meta-grid">
              <div className="meta-item">
                <span className="meta-label">
                  <Package size={13} /> {t.metaModpack}
                </span>
                <strong className="meta-value">
                  {modpacks.length > 0 ? modpacks.join(' · ') : t.customModpackHint}
                </strong>
              </div>
              <div className="meta-item">
                <span className="meta-label">
                  <Cpu size={13} /> {t.metaVersion}
                </span>
                <strong className="meta-value">{meta?.mcVersion ?? '1.21.1'}</strong>
              </div>
              <div className="meta-item">
                <span className="meta-label">
                  <Wrench size={13} /> {t.metaTool}
                </span>
                <strong className="meta-value">{meta?.tool ?? 'Building Gadgets 2'}</strong>
              </div>
              <div className="meta-item">
                <span className="meta-label">
                  <Layers3 size={13} /> {t.metaSizeBlocks}
                </span>
                <strong className="meta-value mono">
                  {blueprint.sx}×{blueprint.sy}×{blueprint.sz} · {blueprint.blockCount.toLocaleString()}
                </strong>
              </div>
            </div>

            <div className="mods-block">
              <span className="mods-title">{t.requiredMods}</span>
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

            {/* Modpack Tag Editor */}
            <div className="tag-editor-box">
              <div className="tag-editor-head">
                <Package size={14} />
                <span>{t.modpackTagsTitle}</span>
              </div>
              <div className="editable-pills">
                {modpacks.map((mp) => (
                  <span key={mp} className="edit-pill modpack">
                    <span>{mp}</span>
                    <button
                      type="button"
                      onClick={() => onUpdateModpacks(modpacks.filter((x) => x !== mp))}
                      aria-label={`Remove ${mp}`}
                    >
                      <X size={12} />
                    </button>
                  </span>
                ))}
              </div>
              <div className="tag-add-row">
                <input
                  type="text"
                  placeholder={t.addModpackPlaceholder}
                  value={newModpackInput}
                  onChange={(e) => setNewModpackInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      addModpack();
                    }
                  }}
                />
                <button type="button" className="btn-secondary small" onClick={addModpack}>
                  <Plus size={14} />
                  <span>{t.addBtn}</span>
                </button>
              </div>
            </div>

            {/* Building Tag Editor */}
            <div className="tag-editor-box">
              <div className="tag-editor-head">
                <Tag size={14} />
                <span>{t.buildingTagsTitle}</span>
              </div>
              <div className="editable-pills">
                {tags.map((tg) => (
                  <span key={tg} className="edit-pill">
                    <span>{tg}</span>
                    <button
                      type="button"
                      onClick={() => onUpdateTags(tags.filter((x) => x !== tg))}
                      aria-label={`Remove ${tg}`}
                    >
                      <X size={12} />
                    </button>
                  </span>
                ))}
              </div>
              <div className="tag-add-row">
                <input
                  type="text"
                  placeholder={t.addTagPlaceholder}
                  value={newTagInput}
                  onChange={(e) => setNewTagInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      addTag();
                    }
                  }}
                />
                <button type="button" className="btn-secondary small" onClick={addTag}>
                  <Plus size={14} />
                  <span>{t.addBtn}</span>
                </button>
              </div>
            </div>

            {onResetCustomMeta && (
              <button type="button" className="btn-secondary small" onClick={onResetCustomMeta}>
                <RotateCcw size={13} />
                <span>{t.resetTagsBtn}</span>
              </button>
            )}
          </div>
        )}
      </aside>

      {/* Full-Screen Spacious Material Table Modal */}
      {expandedModal && (
        <div className="modal-backdrop" onClick={() => setExpandedModal(false)}>
          <div className="modal-card fullscreen-materials" onClick={(e) => e.stopPropagation()}>
            {renderMaterialControls(true)}
            {renderMaterialRows(true)}
          </div>
        </div>
      )}
    </>
  );
}
