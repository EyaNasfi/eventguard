/**
 * The configuration the lab actually runs (EVENTGUARD_CONFIG + config/configurations.yaml),
 * resolved by vite.config.ts when the dev server or build starts.
 *
 * This is the only source for the header badge. The mock engine's own active config
 * (api.gateway, sample data) never feeds the header, so the header cannot claim a
 * protection level the lab does not run.
 */
import { LAYERS } from './gateway-model';
import type { LayerId, Layers } from './types';

export type LabConfig = { known: true; id: string; layers: Layers; source: string } | { known: false; reason: string };

function fromInjected(raw: typeof __LAB_CONFIG__): LabConfig {
  if (raw.id === null) return { known: false, reason: raw.reason };
  // Every web layer defaults to off; only layers the YAML marks `true` are on.
  const layers = Object.fromEntries(LAYERS.map((l) => [l.id, raw.layers[l.id] === true])) as Record<LayerId, boolean>;
  return { known: true, id: raw.id, layers, source: raw.source };
}

export const LAB_CONFIG: LabConfig = fromInjected(__LAB_CONFIG__);
