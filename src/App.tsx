import { useEffect, useMemo, useState } from 'react';
import {
  ArrowLeft,
  Box,
  Compass,
  Cpu,
  FilePlus2,
  Layers,
  Package,
  Search,
  Share2,
  Check,
  Sparkles,
} from 'lucide-react';
import {
  parseBG2Template,
  transformBlueprint,
  type BlueprintCatalogItem,
  type ParsedBlueprint,
} from './lib/bg2Parser';
import { renderBlueprintThumbnail } from './lib/thumbnailRenderer';
import { BlueprintViewer3D } from './components/BlueprintViewer3D';
import { MaterialSidebar } from './components/MaterialSidebar';
import { ImportModal } from './components/ImportModal';

interface LoadedEntry {
  meta: BlueprintCatalogItem;
  parsed?: ParsedBlueprint;
  thumbUrl?: string;
}

export function App() {
  const [entries, setEntries] = useState<LoadedEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedId, setSelectedId] = useState<string | null>(() => {
    const hash = window.location.hash;
    const match = hash.match(/blueprint=([^&]+)/);
    return match ? decodeURIComponent(match[1]) : null;
  });
  const [customBlueprint, setCustomBlueprint] = useState<ParsedBlueprint | null>(null);
  const [showImport, setShowImport] = useState(false);

  const [query, setQuery] = useState('');
  const [activeTag, setActiveTag] = useState<string>('全部');
  const [flipZ, setFlipZ] = useState(false);
  const [rotY, setRotY] = useState(0);
  const [linkCopied, setLinkCopied] = useState(false);

  // Sync URL hash for shareable links
  useEffect(() => {
    const onHashChange = () => {
      const match = window.location.hash.match(/blueprint=([^&]+)/);
      if (match) {
        setCustomBlueprint(null);
        setSelectedId(decodeURIComponent(match[1]));
      } else {
        setSelectedId(null);
      }
    };
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  // Load catalog and render 3D isometric thumbnails
  useEffect(() => {
    let cancelled = false;
    async function loadAll() {
      try {
        const res = await fetch('./blueprints/catalog.json');
        const catalog = (await res.json()) as BlueprintCatalogItem[];
        if (cancelled) return;
        setEntries(catalog.map((meta) => ({ meta })));
        setLoading(false);

        for (const meta of catalog) {
          try {
            const text = await fetch(`./${meta.file}`).then((r) => r.text());
            const parsed = parseBG2Template(text);
            const thumbUrl = renderBlueprintThumbnail(meta.id, parsed);
            if (cancelled) return;
            setEntries((prev) =>
              prev.map((e) => (e.meta.id === meta.id ? { ...e, parsed, thumbUrl } : e))
            );
          } catch (err) {
            console.error('Failed to load blueprint', meta.id, err);
          }
        }
      } catch (err) {
        console.error('Failed to load catalog', err);
        setLoading(false);
      }
    }
    loadAll();
    return () => {
      cancelled = true;
    };
  }, []);

  const allTags = useMemo(() => {
    const set = new Set<string>(['全部']);
    for (const e of entries) {
      for (const t of e.meta.tags) set.add(t);
    }
    return Array.from(set);
  }, [entries]);

  const filteredEntries = useMemo(() => {
    const q = query.trim().toLowerCase();
    return entries.filter(({ meta }) => {
      const tagOk = activeTag === '全部' || meta.tags.includes(activeTag);
      if (!tagOk) return false;
      if (!q) return true;
      return (
        meta.name.toLowerCase().includes(q) ||
        meta.subtitle.toLowerCase().includes(q) ||
        meta.description.toLowerCase().includes(q) ||
        meta.modpack.toLowerCase().includes(q) ||
        meta.mods.some((m) => m.toLowerCase().includes(q)) ||
        meta.tags.some((t) => t.toLowerCase().includes(q))
      );
    });
  }, [entries, query, activeTag]);

  const activeEntry = useMemo(
    () => (selectedId ? entries.find((e) => e.meta.id === selectedId) : undefined),
    [entries, selectedId]
  );

  const rawBlueprint = customBlueprint ?? activeEntry?.parsed ?? null;

  const transformedBlueprint = useMemo(() => {
    if (!rawBlueprint) return null;
    return transformBlueprint(rawBlueprint, { flipZ, rotY });
  }, [rawBlueprint, flipZ, rotY]);

  const openBlueprint = (id: string) => {
    setCustomBlueprint(null);
    setFlipZ(false);
    setRotY(0);
    setSelectedId(id);
    window.location.hash = `blueprint=${encodeURIComponent(id)}`;
  };

  const closeDetail = () => {
    setCustomBlueprint(null);
    setSelectedId(null);
    setFlipZ(false);
    setRotY(0);
    history.replaceState(null, '', window.location.pathname + window.location.search);
  };

  const handleShareLink = async () => {
    await navigator.clipboard.writeText(window.location.href);
    setLinkCopied(true);
    setTimeout(() => setLinkCopied(false), 2000);
  };

  const totalBlocksInCatalog = useMemo(
    () => entries.reduce((sum, e) => sum + (e.parsed?.blockCount ?? e.meta.blockCount), 0),
    [entries]
  );

  // Detail 3D View
  if (selectedId || customBlueprint) {
    const title = customBlueprint ? customBlueprint.name : activeEntry?.meta.name ?? '載入中...';
    const subtitle = customBlueprint
      ? '自訂匯入的 Building Gadgets 2 樣板'
      : activeEntry?.meta.subtitle ?? '';
    const detailId = customBlueprint ? 'custom-import' : activeEntry?.meta.id ?? selectedId ?? 'bp';

    return (
      <div className="app-shell detail-mode">
        <header className="topbar detail-topbar">
          <div className="topbar-left">
            <button type="button" className="btn-secondary" onClick={closeDetail}>
              <ArrowLeft size={16} />
              <span>返回藍圖總覽</span>
            </button>
            <div className="detail-title-group">
              <h1>{title}</h1>
              {subtitle && <p>{subtitle}</p>}
            </div>
          </div>

          <div className="topbar-right">
            {!customBlueprint && (
              <button type="button" className="btn-secondary" onClick={handleShareLink}>
                {linkCopied ? <Check size={15} /> : <Share2 size={15} />}
                <span>{linkCopied ? '已複製分享連結' : '分享連結'}</span>
              </button>
            )}
            <button type="button" className="btn-secondary" onClick={() => setShowImport(true)}>
              <FilePlus2 size={15} />
              <span>匯入其他 BG2</span>
            </button>
          </div>
        </header>

        <main className="detail-workspace">
          {transformedBlueprint ? (
            <>
              <div className="detail-viewport">
                <BlueprintViewer3D
                  blueprint={transformedBlueprint}
                  flipZ={flipZ}
                  rotY={rotY}
                  onToggleFlipZ={() => setFlipZ((v) => !v)}
                  onRotateCW={() => setRotY((r) => (r + 1) % 4)}
                  onResetTransform={() => {
                    setFlipZ(false);
                    setRotY(0);
                  }}
                />
              </div>
              <MaterialSidebar
                blueprintId={detailId}
                blueprint={transformedBlueprint}
                meta={customBlueprint ? undefined : activeEntry?.meta}
              />
            </>
          ) : (
            <div className="loading-stage">
              <div className="spinner" />
              <span>正在建構 3D 方塊模型與材質貼圖...</span>
            </div>
          )}
        </main>

        {showImport && (
          <ImportModal
            onClose={() => setShowImport(false)}
            onImport={(bp) => {
              setShowImport(false);
              setSelectedId(null);
              setFlipZ(false);
              setRotY(0);
              setCustomBlueprint(bp);
            }}
          />
        )}
      </div>
    );
  }

  // Homepage Gallery View
  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-badge">
            <Compass size={20} />
          </div>
          <div>
            <div className="brand-name">MC 藍圖工坊 · Blueprint Atlas</div>
            <div className="brand-sub">Building Gadgets 2 · 3D 互動預覽 × 材料清單 × 模組整合</div>
          </div>
        </div>

        <button type="button" className="btn-primary" onClick={() => setShowImport(true)}>
          <FilePlus2 size={16} />
          <span>貼上 / 匯入 BG2 代碼</span>
        </button>
      </header>

      <section className="hero-banner">
        <div className="hero-copy">
          <div className="hero-eyebrow">
            <Sparkles size={14} />
            <span>公開伺服器建築樣板庫 · All the Mons (ATMons) / Create 機械動力</span>
          </div>
          <h1>
            先在網頁 <span className="brass-text">3D 拆層預覽</span>，
            <br />
            再一鍵複製進遊戲開蓋。
          </h1>
          <p>
            每一份藍圖都標註了<strong>適用模組包、所需模組、長寬高尺寸與完整方塊材料清單</strong>
            ；點進任意作品即可 360° 旋轉縮放、Y 軸分層查看內部構造、切換日夜燈光或鏡像旋轉後直接匯出代碼。
          </p>
        </div>

        <div className="hero-stats">
          <div className="stat-card">
            <Layers size={18} />
            <div>
              <strong className="mono">{entries.length}</strong>
              <span>收錄建築藍圖</span>
            </div>
          </div>
          <div className="stat-card">
            <Box size={18} />
            <div>
              <strong className="mono">{totalBlocksInCatalog.toLocaleString()}</strong>
              <span>總設計方塊數</span>
            </div>
          </div>
          <div className="stat-card">
            <Package size={18} />
            <div>
              <strong>ATMons 2.1.0</strong>
              <span>主力適用模組包</span>
            </div>
          </div>
        </div>
      </section>

      <section className="toolbar-section">
        <div className="search-box">
          <Search size={16} />
          <input
            type="text"
            placeholder="搜尋藍圖名稱、模組（如 Create）、模組包或標籤..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>

        <div className="tag-strip">
          {allTags.map((tag) => (
            <button
              key={tag}
              type="button"
              className={`tag-filter ${activeTag === tag ? 'active' : ''}`}
              onClick={() => setActiveTag(tag)}
            >
              {tag}
            </button>
          ))}
        </div>
      </section>

      <main className="gallery-grid">
        {loading ? (
          <div className="loading-stage">
            <div className="spinner" />
            <span>載入藍圖目錄中...</span>
          </div>
        ) : filteredEntries.length === 0 ? (
          <div className="empty-state">找不到符合條件的藍圖，試試清除搜尋關鍵字或切換分類標籤。</div>
        ) : (
          filteredEntries.map(({ meta, parsed, thumbUrl }) => {
            const dims = parsed ? `${parsed.sx} × ${parsed.sy} × ${parsed.sz}` : `${meta.dimensions.x} × ${meta.dimensions.y} × ${meta.dimensions.z}`;
            const count = parsed?.blockCount ?? meta.blockCount;
            return (
              <article
                key={meta.id}
                className={`bp-card ${meta.featured ? 'featured' : ''}`}
                onClick={() => openBlueprint(meta.id)}
              >
                <div className="card-preview">
                  {thumbUrl ? (
                    <img src={thumbUrl} alt={meta.name} />
                  ) : (
                    <div className="thumb-placeholder">
                      <div className="spinner" />
                      <span>渲染 3D 預覽圖...</span>
                    </div>
                  )}
                  {meta.featured && <span className="featured-ribbon">推薦最新版</span>}
                  <span className="dim-badge mono">{dims}</span>
                </div>

                <div className="card-body">
                  <div className="card-modpack">
                    <span>
                      <Package size={13} /> {meta.modpack}
                    </span>
                    <span className="mc-ver">
                      <Cpu size={13} /> {meta.mcVersion}
                    </span>
                  </div>

                  <h2>{meta.name}</h2>
                  <p className="card-desc">{meta.description}</p>

                  <div className="card-mods">
                    {meta.mods.map((m) => (
                      <span key={m} className="mod-pill">
                        {m}
                      </span>
                    ))}
                    <span className="mod-pill subtle">{meta.tool}</span>
                  </div>

                  <div className="card-footer">
                    <div className="card-count">
                      <strong className="mono">{count.toLocaleString()}</strong>
                      <span>顆方塊</span>
                      {parsed && <span className="types-sub">· {parsed.counts.size} 種材料</span>}
                    </div>
                    <span className="enter-cta">進入 3D 檢視 →</span>
                  </div>
                </div>
              </article>
            );
          })
        )}
      </main>

      <footer className="site-footer">
        <span>MC 藍圖工坊 · 支援 Building Gadgets 2 (Minecraft 1.21.1 NeoForge)</span>
        <span>點擊任意卡片可檢視完整材料清單、分層切片並複製代碼</span>
      </footer>

      {showImport && (
        <ImportModal
          onClose={() => setShowImport(false)}
          onImport={(bp) => {
            setShowImport(false);
            setSelectedId(null);
            setFlipZ(false);
            setRotY(0);
            setCustomBlueprint(bp);
          }}
        />
      )}
    </div>
  );
}
export default App;
