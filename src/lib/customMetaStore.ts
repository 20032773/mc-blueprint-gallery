export interface CustomBlueprintMeta {
  modpacks?: string[];
  tags?: string[];
}

const STORAGE_KEY = 'mc-bp-custom-meta-v1';

export function readAllCustomMeta(): Record<string, CustomBlueprintMeta> {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw) as Record<string, CustomBlueprintMeta>;
    return parsed && typeof parsed === 'object' ? parsed : {};
  } catch {
    return {};
  }
}

export function saveCustomMetaForBlueprint(
  blueprintId: string,
  meta: CustomBlueprintMeta | null
): Record<string, CustomBlueprintMeta> {
  const all = readAllCustomMeta();
  if (meta === null) {
    delete all[blueprintId];
  } else {
    all[blueprintId] = meta;
  }
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(all));
  } catch {
    // ignore storage quota errors
  }
  return all;
}

export function resolveBlueprintModpacks(
  defaultModpacks: string[] | undefined,
  legacyModpack: string | undefined,
  override?: CustomBlueprintMeta
): string[] {
  if (override?.modpacks) return override.modpacks;
  if (defaultModpacks && defaultModpacks.length > 0) return defaultModpacks;
  return legacyModpack ? [legacyModpack] : [];
}

export function resolveBlueprintTags(
  defaultTags: string[] | undefined,
  override?: CustomBlueprintMeta
): string[] {
  if (override?.tags) return override.tags;
  return defaultTags ?? [];
}
