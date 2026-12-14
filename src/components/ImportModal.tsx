import { useState } from 'react';
import { FileUp, X, Sparkles } from 'lucide-react';
import { parseBG2Template, type ParsedBlueprint } from '../lib/bg2Parser';
import type { UiLang } from '../lib/blockRegistry';
import { getUiText } from '../lib/i18n';

interface ImportModalProps {
  uiLang: UiLang;
  onClose: () => void;
  onImport: (bp: ParsedBlueprint, customMeta: { modpacks: string[]; tags: string[] }) => void;
}

function splitTags(raw: string): string[] {
  return raw
    .split(/[,，、\n]/)
    .map((s) => s.trim())
    .filter(Boolean);
}

export function ImportModal({ uiLang, onClose, onImport }: ImportModalProps) {
  const t = getUiText(uiLang);
  const [text, setText] = useState('');
  const [modpacksInput, setModpacksInput] = useState('');
  const [tagsInput, setTagsInput] = useState('');
  const [error, setError] = useState<string | null>(null);

  const handleLoad = (raw: string) => {
    try {
      const parsed = parseBG2Template(raw);
      setError(null);
      onImport(parsed, {
        modpacks: splitTags(modpacksInput),
        tags: splitTags(tagsInput),
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : '無法解析樣板 JSON 格式');
    }
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const content = await file.text();
    setText(content);
    handleLoad(content);
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div className="modal-head">
          <div>
            <h2>{t.importTitle}</h2>
            <p>{t.importDesc}</p>
          </div>
          <button type="button" className="btn-secondary icon-only" onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        <label className="upload-dropzone">
          <FileUp size={18} />
          <span>{t.chooseFile}</span>
          <input type="file" accept=".txt,.json" onChange={handleFileChange} hidden />
        </label>

        <textarea
          className="import-textarea mono"
          placeholder='{"name":"My Build","statePosArrayList":"{blockstatemap:[...],...}"}'
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={6}
        />

        <div className="import-meta-row">
          <label className="import-field">
            <span>{t.importModpacksLabel}</span>
            <input
              type="text"
              placeholder="ATM10, All the Mons, Create..."
              value={modpacksInput}
              onChange={(e) => setModpacksInput(e.target.value)}
            />
          </label>
          <label className="import-field">
            <span>{t.importTagsLabel}</span>
            <input
              type="text"
              placeholder="基地, 工廠, 紅石..."
              value={tagsInput}
              onChange={(e) => setTagsInput(e.target.value)}
            />
          </label>
        </div>

        {error && <div className="error-banner">{error}</div>}

        <div className="modal-actions">
          <button type="button" className="btn-secondary" onClick={onClose}>
            {t.cancel}
          </button>
          <button
            type="button"
            className="btn-primary"
            disabled={!text.trim()}
            onClick={() => handleLoad(text)}
          >
            <Sparkles size={16} />
            <span>{t.parseBtn}</span>
          </button>
        </div>
      </div>
    </div>
  );
}
