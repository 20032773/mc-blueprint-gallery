import { useState } from 'react';
import { FileUp, X, Sparkles } from 'lucide-react';
import { parseBG2Template, type ParsedBlueprint } from '../lib/bg2Parser';

interface ImportModalProps {
  onClose: () => void;
  onImport: (bp: ParsedBlueprint) => void;
}

export function ImportModal({ onClose, onImport }: ImportModalProps) {
  const [text, setText] = useState('');
  const [error, setError] = useState<string | null>(null);

  const handleLoad = (raw: string) => {
    try {
      const parsed = parseBG2Template(raw);
      setError(null);
      onImport(parsed);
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
            <h2>匯入 Building Gadgets 2 樣板</h2>
            <p>貼上樣板管理器 Copy 出來的 JSON 字串，或上傳 .txt 藍圖檔，立即進行 3D 預覽與材料統計</p>
          </div>
          <button type="button" className="btn-secondary icon-only" onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        <label className="upload-dropzone">
          <FileUp size={18} />
          <span>選擇本機 .txt / .json 樣板檔案</span>
          <input type="file" accept=".txt,.json" onChange={handleFileChange} hidden />
        </label>

        <textarea
          className="import-textarea mono"
          placeholder='{"name":"My Build","statePosArrayList":"{blockstatemap:[...],...}"}'
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={7}
        />

        {error && <div className="error-banner">{error}</div>}

        <div className="modal-actions">
          <button type="button" className="btn-secondary" onClick={onClose}>
            取消
          </button>
          <button
            type="button"
            className="btn-primary"
            disabled={!text.trim()}
            onClick={() => handleLoad(text)}
          >
            <Sparkles size={16} />
            <span>解析並開啟 3D 預覽</span>
          </button>
        </div>
      </div>
    </div>
  );
}
