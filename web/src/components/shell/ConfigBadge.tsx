import { ShieldAlert, ShieldCheck, ShieldOff, ShieldQuestion } from 'lucide-react';
import type { LabConfig } from '../../api/lab-config';
import { Link } from 'react-router';
import type { GatewayConfig } from '../../api/types';
import { matchPreset, protectionCount, LAYERS } from '../../api/gateway-model';
import { cn } from '../../lib/cn';

export function configTone(c: Pick<GatewayConfig, 'layers'>): { tone: 'stop' | 'warn' | 'ok'; words: string } {
  const n = protectionCount(c.layers);
  if (n === 0) return { tone: 'stop', words: 'No protection' };
  if (!c.layers.preview_approval && !c.layers.output_filter) return { tone: 'warn', words: `Weak · ${n} of ${LAYERS.length} layers` };
  return { tone: 'ok', words: `Protected · ${n} of ${LAYERS.length} layers` };
}

const PILL = {
  stop: 'border-stop-line bg-stop-bg text-stop',
  warn: 'border-warn-line bg-warn-bg text-warn',
  ok: 'border-ok-line bg-ok-bg text-ok',
} as const;
const CHIP = { stop: 'bg-stop/20', warn: 'bg-warn/20', ok: 'bg-ok/20' } as const;
const ICON = { stop: ShieldOff, warn: ShieldAlert, ok: ShieldCheck } as const;

/**
 * Header badge: the configuration the lab actually runs (src/api/lab-config.ts), not the
 * sample-data engine's. Not a link: the Gateway page is still sample data. When the lab
 * config cannot be read it says so instead of showing a protection level.
 */
export function LabConfigBadge({ lab }: { lab: LabConfig }) {
  const cls = 'eg-config inline-flex h-9 items-center gap-2 rounded-lg border px-2.5';
  if (!lab.known) {
    return (
      <span className={cn(cls, 'border-line bg-surface-1 text-muted')} role="img" aria-label={`Lab configuration unknown: ${lab.reason}`} title={`Lab configuration unknown: ${lab.reason}`}>
        <ShieldQuestion aria-hidden className="size-3.5 shrink-0" strokeWidth={2.2} />
        <span className="text-xs font-medium whitespace-nowrap">Lab config unknown</span>
      </span>
    );
  }
  const { tone, words } = configTone(lab);
  const Icon = ICON[tone];
  const title = `Configuration the lab runs, from ${lab.source}. Pages marked "Sample data" do not reflect it.`;
  return (
    <span className={cn(cls, PILL[tone])} role="img" aria-label={`Lab runs ${lab.id}: ${words}`} title={title}>
      <span className="text-[0.6875rem] font-medium uppercase opacity-80">Lab</span>
      <span className={cn('rounded px-1.5 py-0.5 font-mono text-xs font-bold', CHIP[tone])}>{lab.id}</span>
      <Icon aria-hidden className="size-3.5 shrink-0" strokeWidth={2.2} />
      <span className="text-xs font-medium whitespace-nowrap">{words}</span>
    </span>
  );
}

/** The active configuration, impossible to miss: id chip + shield + plain words. Links to Gateway. */
export function ConfigBadge({ config, size = 'md', asLink = true }: { config: GatewayConfig | null; size?: 'md' | 'lg'; asLink?: boolean }) {
  if (!config) return <span className="eg-skeleton inline-block h-9 w-52 rounded-lg" aria-hidden />;
  const preset = matchPreset(config.layers);
  const { tone, words } = configTone(config);
  const label = preset ? config.id : `${config.id} custom`;
  const Icon = ICON[tone];
  const body = (
    <>
      <span className={cn('rounded px-1.5 py-0.5 font-mono font-bold', CHIP[tone], size === 'lg' ? 'text-sm' : 'text-xs')}>{label}</span>
      <Icon aria-hidden className="size-3.5 shrink-0" strokeWidth={2.2} />
      <span className={cn('font-medium whitespace-nowrap', size === 'lg' ? 'text-sm' : 'text-xs')}>{words}</span>
    </>
  );
  const cls = cn('eg-config inline-flex items-center gap-2 rounded-lg border px-2.5', PILL[tone], size === 'lg' ? 'h-10' : 'h-9');
  const a11y = `Active configuration ${label}: ${words}`;
  return asLink ? (
    <Link to="/gateway" className={cn(cls, 'hover:brightness-125')} aria-label={`${a11y}. Open gateway settings`} key={`${label}-${tone}`}>
      {body}
    </Link>
  ) : (
    <span className={cls} role="img" aria-label={a11y} key={`${label}-${tone}`}>
      {body}
    </span>
  );
}
