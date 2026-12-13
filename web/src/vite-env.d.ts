/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_USE_MOCKS?: string;
}

/** Injected by vite.config.ts: the configuration the lab runs (see src/api/lab-config.ts). */
declare const __LAB_CONFIG__: { id: string; layers: Record<string, boolean>; source: string } | { id: null; reason: string };

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
