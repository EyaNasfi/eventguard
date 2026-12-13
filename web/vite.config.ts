import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { load as loadYaml } from 'js-yaml';
import { defineConfig, loadEnv } from 'vite';

/**
 * The configuration the lab actually runs, for the header badge. Read from the same
 * sources as the backend: EVENTGUARD_CONFIG in the repo-root .env (only that key is
 * read; nothing else from that file reaches the client) and its layer flags in
 * config/configurations.yaml. Anything missing or unreadable gives `unknown`, never a
 * guessed protection level. Resolved when the dev server or build starts: restart
 * `npm run dev` after changing EVENTGUARD_CONFIG.
 */
type LabConfig = { id: string; layers: Record<string, boolean>; source: string } | { id: null; reason: string };

function resolveLabConfig(repoRoot: string): LabConfig {
  let id: string | undefined;
  try {
    const dotenv = readFileSync(resolve(repoRoot, '.env'), 'utf8');
    id = /^EVENTGUARD_CONFIG=\s*([A-Za-z0-9_-]+)\s*$/m.exec(dotenv)?.[1];
  } catch {
    return { id: null, reason: 'repo-root .env not found' };
  }
  if (!id) return { id: null, reason: 'EVENTGUARD_CONFIG not set in .env' };
  try {
    const doc = loadYaml(readFileSync(resolve(repoRoot, 'config/configurations.yaml'), 'utf8')) as {
      configurations?: Record<string, { layers?: Record<string, unknown> }>;
    };
    const layers = doc.configurations?.[id]?.layers;
    if (!layers) return { id: null, reason: `${id} has no layers in configurations.yaml` };
    // Only literal `true` counts as on.
    const flags = Object.fromEntries(Object.entries(layers).map(([k, v]) => [k, v === true]));
    return { id, layers: flags, source: '.env EVENTGUARD_CONFIG + config/configurations.yaml' };
  } catch {
    return { id: null, reason: 'config/configurations.yaml unreadable' };
  }
}

/**
 * EventSim has no CORS middleware and the backend is not modified, so the browser
 * reaches it through this dev proxy at /eventsim. The proxy also attaches the bearer
 * token: client code never reads a token, so no token is inlined into the bundle.
 *
 * Token per demo role: VITE_EVENTSIM_TOKEN_<ROLE> when set, else VITE_EVENTSIM_TOKEN.
 * The client sends the role it is acting as in the X-Demo-Role header.
 */
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), 'VITE_');
  const target = env.VITE_EVENTSIM_URL || 'http://127.0.0.1:8000';

  const tokenFor = (role: string | undefined): string | undefined => {
    const key = `VITE_EVENTSIM_TOKEN_${(role ?? '').toUpperCase()}`;
    return env[key] || env.VITE_EVENTSIM_TOKEN || undefined;
  };

  return {
    plugins: [react(), tailwindcss()],
    define: { __LAB_CONFIG__: JSON.stringify(resolveLabConfig(resolve(process.cwd(), '..'))) },
    // Only these keys reach client code; tokens stay server-side in the proxy.
    envPrefix: ['VITE_USE_MOCKS'],
    server: {
      port: 5173,
      strictPort: true,
      proxy: {
        '/eventsim': {
          target,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/eventsim/, ''),
          configure: (proxy) => {
            proxy.on('proxyReq', (proxyReq, req) => {
              const role = req.headers['x-demo-role'];
              const token = tokenFor(Array.isArray(role) ? role[0] : role);
              proxyReq.removeHeader('x-demo-role');
              if (token) proxyReq.setHeader('Authorization', `Bearer ${token}`);
            });
          },
        },
      },
    },
  };
});
