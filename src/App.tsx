import { useEffect, useMemo, useState } from 'react';
import {
  ArrowLeft,
  Box,
  Compass,
  Cpu,
  FilePlus2,
  Languages,
  Layers,
  Package,
  Search,
  Share2,
  Check,
  Sparkles,
  Tag,
} from 'lucide-react';
import {
  parseBG2Template,
  transformBlueprint,
  type BlueprintCatalogItem,
  type ParsedBlueprint,
} from './lib/bg2Parser';
import {
  ensureTexturesForBlockIds,
  getModDisplayName,
  loadBlockTextureManifest,
  type UiLang,
} from './lib/blockRegistry';
import { getUiText } from './lib/i18n';
import {
  readAllCustomMeta,
  resolveBlueprintModpacks,
  resolveBlueprintTags,
  saveCustomMetaForBlueprint,
  type CustomBlueprintMeta,
} from './lib/customMetaStore';
import { renderBlueprintThumbnail } from './lib/thumbnailRenderer';
import { BlueprintViewer3D } from './components/BlueprintViewer3D';
import { MaterialSidebar } from './components/MaterialSidebar';
import { ImportModal } from './components/ImportModal';

interface LoadedEntry {
  meta: BlueprintCatalogItem;
  parsed?: ParsedBlueprint;
  thumbUrl?: string;
}

const UI_LANG_KEY = 'mc-bp-ui-lang';

export function App() {
  const [uiLang, setUiLang] = useState<UiLang>(() => {
    try {
      const saved = localStorage.getItem(UI_LANG_KEY);
      return saved === 'zh_cn' ? 'zh_cn' : 'zh_tw';
    } catch {
      return 'zh_tw';
    }
  });
  const t = getUiText(uiLang);

  useEffect(() => {
    document.title = t.brandName;
  }, [t.brandName]);

  const [entries, setEntries] = useState<LoadedEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [customMetaMap, setCustomMetaMap] = useState<Record<string, CustomBlueprintMeta>>(() =>
    readAllCustomMeta()
  );

  const [selectedId, setSelectedId] = useState<string | null>(() => {
    const hash = window.location.hash;
    const match = hash.match(/blueprint=([^&]+)/);
    return match ? decodeURIComponent(match[1]) : null;
  });
  const [customBlueprint, setCustomBlueprint] = useState<ParsedBlueprint | null>(null);
  const [showImport, setShowImport] = useState(false);

  const [query, setQuery] = useState('');
  const [activeModpack, setActiveModpack] = useState<string>('ALL');
  const [activeTag, setActiveTag] = useState<string>('ALL');
  const [flipZ, setFlipZ] = useState(false);
  const [rotY, setRotY] = useState(0);
  const [linkCopied, setLinkCopied] = useState(false);

  const switchUiLang = (next: UiLang) => {
    setUiLang(next);
    try {
      localStorage.setItem(UI_LANG_KEY, next);
    } catch {
      // ignore
    }
  };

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

  useEffect(() => {
    let cancelled = false;
    async function loadAll() {
      try {
        const res = await fetch('./blueprints/catalog.json');
        const catalog = (await res.json()) as BlueprintCatalogItem[];
        if (cancelled) return;
        setEntries(catalog.map((meta) => ({ meta })));
        await loadBlockTextureManifest();
        if (cancelled) return;
        setLoading(false);

        for (const meta of catalog) {
          try {
            const text = await fetch(`./${meta.file}`).then((r) => r.text());
            const parsed = parseBG2Template(text);
            await ensureTexturesForBlockIds(parsed.palette.map((p) => p.name));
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

  // Resolve merged modpacks & tags (catalog defaults + user custom overrides)
  const resolvedEntries = useMemo(() => {
    return entries.map((e) => {
      const ov = customMetaMap[e.meta.id];
      const modpacks = resolveBlueprintModpacks(e.meta.modpacks, e.meta.modpack, ov);
      const tags = resolveBlueprintTags(e.meta.tags, ov);
      const mods =
        e.parsed && e.parsed.namespaces.length > 0
          ? e.parsed.namespaces.map((ns) => getModDisplayName(ns, uiLang))
          : e.meta.mods;
      return { ...e, modpacks, tags, mods };
    });
  }, [entries, customMetaMap, uiLang]);

  const allModpacks = useMemo(() => {
    const set = new Set<string>();
    for (const e of resolvedEntries) {
      for (const mp of e.modpacks) set.add(mp);
    }
    return Array.from(set);
  }, [resolvedEntries]);

  const allTags = useMemo(() => {
    const set = new Set<string>();
    for (const e of resolvedEntries) {
      for (const tg of e.tags) set.add(tg);
    }
    return Array.from(set);
  }, [resolvedEntries]);

  const filteredEntries = useMemo(() => {
    const q = query.trim().toLowerCase();
    return resolvedEntries.filter(({ meta, modpacks, tags, mods }) => {
      const mpOk = activeModpack === 'ALL' || modpacks.includes(activeModpack);
      if (!mpOk) return false;
      const tagOk = activeTag === 'ALL' || tags.includes(activeTag);
      if (!tagOk) return false;
      if (!q) return true;
      return (
        meta.name.toLowerCase().includes(q) ||
        meta.subtitle.toLowerCase().includes(q) ||
        meta.description.toLowerCase().includes(q) ||
        modpacks.some((m) => m.toLowerCase().includes(q)) ||
        mods.some((m) => m.toLowerCase().includes(q)) ||
        tags.some((tg) => tg.toLowerCase().includes(q))
      );
    });
  }, [resolvedEntries, query, activeModpack, activeTag]);

  const activeEntry = useMemo(
    () => (selectedId ? resolvedEntries.find((e) => e.meta.id === selectedId) : undefined),
    [resolvedEntries, selectedId]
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

  const renderLangToggle = () => (
    <div className="lang-switch" role="group" aria-label="Language">
      <Languages size={14} />
      <button
        type="button"
        className={uiLang === 'zh_tw' ? 'active' : ''}
        onClick={() => switchUiLang('zh_tw')}
      >
        繁體中文
      </button>
      <button
        type="button"
        className={uiLang === 'zh_cn' ? 'active' : ''}
        onClick={() => switchUiLang('zh_cn')}
      >
        简体中文
      </button>
    </div>
  );

  // Detail 3D View
  if (selectedId || customBlueprint) {
    const detailId = customBlueprint ? 'custom-import' : activeEntry?.meta.id ?? selectedId ?? 'bp';
    const title = customBlueprint ? customBlueprint.name : activeEntry?.meta.name ?? t.loadingCatalog;
    const subtitle = customBlueprint ? t.customImportSub : activeEntry?.meta.subtitle ?? '';

    const activeModpacks = customBlueprint
      ? customMetaMap['custom-import']?.modpacks ?? []
      : activeEntry?.modpacks ?? [];
    const activeTags = customBlueprint
      ? customMetaMap['custom-import']?.tags ?? []
      : activeEntry?.tags ?? [];

    const updateModpacks = (next: string[]) => {
      const updated = saveCustomMetaForBlueprint(detailId, {
        modpacks: next,
        tags: activeTags,
      });
      setCustomMetaMap({ ...updated });
    };

    const updateTags = (next: string[]) => {
      const updated = saveCustomMetaForBlueprint(detailId, {
        modpacks: activeModpacks,
        tags: next,
      });
      setCustomMetaMap({ ...updated });
    };

    const resetCustomMeta = !customBlueprint
      ? () => {
          const updated = saveCustomMetaForBlueprint(detailId, null);
          setCustomMetaMap({ ...updated });
        }
      : undefined;

    return (
      <div className="app-shell detail-mode">
        <header className="topbar detail-topbar">
          <div className="topbar-left">
            <button type="button" className="btn-secondary" onClick={closeDetail}>
              <ArrowLeft size={16} />
              <span>{t.backToGallery}</span>
            </button>
            <div className="detail-title-group">
              <h1>{title}</h1>
              {subtitle && <p>{subtitle}</p>}
            </div>
          </div>

          <div className="topbar-right">
            {renderLangToggle()}
            {!customBlueprint && (
              <button type="button" className="btn-secondary" onClick={handleShareLink}>
                {linkCopied ? <Check size={15} /> : <Share2 size={15} />}
                <span>{linkCopied ? t.shareCopied : t.shareLink}</span>
              </button>
            )}
            <button type="button" className="btn-secondary" onClick={() => setShowImport(true)}>
              <FilePlus2 size={15} />
              <span>{t.importOtherBtn}</span>
            </button>
          </div>
        </header>

        <main className="detail-workspace">
          {transformedBlueprint ? (
            <>
              <div className="detail-viewport">
                <BlueprintViewer3D
                  blueprint={transformedBlueprint}
                  uiLang={uiLang}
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
                uiLang={uiLang}
                meta={customBlueprint ? undefined : activeEntry?.meta}
                modpacks={activeModpacks}
                tags={activeTags}
                onUpdateModpacks={updateModpacks}
                onUpdateTags={updateTags}
                onResetCustomMeta={resetCustomMeta}
              />
            </>
          ) : (
            <div className="loading-stage">
              <div className="spinner" />
              <span>{t.loading3d}</span>
            </div>
          )}
        </main>

        {showImport && (
          <ImportModal
            uiLang={uiLang}
            onClose={() => setShowImport(false)}
            onImport={(bp, importedMeta) => {
              setShowImport(false);
              setSelectedId(null);
              setFlipZ(false);
              setRotY(0);
              const updated = saveCustomMetaForBlueprint('custom-import', {
                modpacks: importedMeta.modpacks,
                tags: importedMeta.tags,
              });
              setCustomMetaMap({ ...updated });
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
            <div className="brand-name">{t.brandName}</div>
            <div className="brand-sub">{t.brandSub}</div>
          </div>
        </div>

        <div className="topbar-right">
          {renderLangToggle()}
          <button type="button" className="btn-primary" onClick={() => setShowImport(true)}>
            <FilePlus2 size={16} />
            <span>{t.importBtn}</span>
          </button>
        </div>
      </header>

      <section className="hero-banner">
        <div className="hero-copy">
          <div className="hero-eyebrow">
            <Sparkles size={14} />
            <span>{t.heroEyebrow}</span>
          </div>
          <h1>
            {t.heroTitlePrefix}
            <span className="brass-text">{t.heroTitleAccent}</span>
            {t.heroTitleSuffix}
          </h1>
          <p>{t.heroDesc}</p>
        </div>

        <div className="hero-stats">
          <div className="stat-card">
            <Layers size={18} />
            <div>
              <strong className="mono">{entries.length}</strong>
              <span>{t.statBlueprints}</span>
            </div>
          </div>
          <div className="stat-card">
            <Box size={18} />
            <div>
              <strong className="mono">{totalBlocksInCatalog.toLocaleString()}</strong>
              <span>{t.statBlocks}</span>
            </div>
          </div>
          <div className="stat-card">
            <Package size={18} />
            <div>
              <strong className="mono">{t.modpackCountUnit(allModpacks.length)}</strong>
              <span>{t.statModpacks}</span>
            </div>
          </div>
        </div>
      </section>

      <section className="toolbar-section multi">
        <div className="search-box full-row">
          <Search size={16} />
          <input
            type="text"
            placeholder={t.searchPlaceholder}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>

        {/* Modpack Category Filter */}
        <div className="filter-group">
          <span className="filter-label">
            <Package size={14} /> {t.filterModpackLabel}
          </span>
          <div className="tag-strip">
            <button
              type="button"
              className={`tag-filter modpack-filter ${activeModpack === 'ALL' ? 'active' : ''}`}
              onClick={() => setActiveModpack('ALL')}
            >
              {t.allModpacks}
            </button>
            {allModpacks.map((mp) => (
              <button
                key={mp}
                type="button"
                className={`tag-filter modpack-filter ${activeModpack === mp ? 'active' : ''}`}
                onClick={() => setActiveModpack(mp)}
              >
                {mp}
              </button>
            ))}
          </div>
        </div>

        {/* Building / Mod Tag Filter */}
        <div className="filter-group">
          <span className="filter-label">
            <Tag size={14} /> {t.filterTagLabel}
          </span>
          <div className="tag-strip">
            <button
              type="button"
              className={`tag-filter ${activeTag === 'ALL' ? 'active' : ''}`}
              onClick={() => setActiveTag('ALL')}
            >
              {t.allTags}
            </button>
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
        </div>
      </section>

      <main className="gallery-grid">
        {loading ? (
          <div className="loading-stage">
            <div className="spinner" />
            <span>{t.loadingCatalog}</span>
          </div>
        ) : filteredEntries.length === 0 ? (
          <div className="empty-state">{t.emptyState}</div>
        ) : (
          filteredEntries.map(({ meta, parsed, thumbUrl, modpacks, tags, mods }) => {
            const dims = parsed
              ? `${parsed.sx} × ${parsed.sy} × ${parsed.sz}`
              : `${meta.dimensions.x} × ${meta.dimensions.y} × ${meta.dimensions.z}`;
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
                      <span>{t.renderingThumb}</span>
                    </div>
                  )}
                  {meta.featured && <span className="featured-ribbon">{t.featuredBadge}</span>}
                  <span className="dim-badge mono">{dims}</span>
                </div>

                <div className="card-body">
                  <div className="card-modpack-row">
                    <div className="card-modpack-pills">
                      {modpacks.map((mp) => (
                        <span key={mp} className="modpack-badge">
                          <Package size={11} /> {mp}
                        </span>
                      ))}
                    </div>
                    <span className="mc-ver">
                      <Cpu size={13} /> {meta.mcVersion}
                    </span>
                  </div>

                  <h2>{meta.name}</h2>
                  <p className="card-desc">{meta.description}</p>

                  <div className="card-mods">
                    {mods.map((m) => (
                      <span key={m} className="mod-pill">
                        {m}
                      </span>
                    ))}
                    {tags.map((tg) => (
                      <span key={tg} className="mod-pill subtle">
                        #{tg}
                      </span>
                    ))}
                  </div>

                  <div className="card-footer">
                    <div className="card-count">
                      <strong className="mono">{count.toLocaleString()}</strong>
                      <span>{t.blocksUnit}</span>
                      {parsed && <span className="types-sub">{t.typesCount(parsed.counts.size)}</span>}
                    </div>
                    <span className="enter-cta">{t.enterCta}</span>
                  </div>
                </div>
              </article>
            );
          })
        )}
      </main>

      <footer className="site-footer">
        <span>{t.footerLeft}</span>
        <span>{t.footerRight}</span>
      </footer>

      {showImport && (
        <ImportModal
          uiLang={uiLang}
          onClose={() => setShowImport(false)}
          onImport={(bp, importedMeta) => {
            setShowImport(false);
            setSelectedId(null);
            setFlipZ(false);
            setRotY(0);
            const updated = saveCustomMetaForBlueprint('custom-import', {
              modpacks: importedMeta.modpacks,
              tags: importedMeta.tags,
            });
            setCustomMetaMap({ ...updated });
            ensureTexturesForBlockIds(bp.palette.map((p) => p.name)).then(() => {
              setCustomBlueprint(bp);
            });
          }}
        />
      )}
    </div>
  );
}
export default App;
