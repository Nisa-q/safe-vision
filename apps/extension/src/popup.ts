export function renderStatus(root: ParentNode): void {
  const status = root.querySelector('#status');
  const detail = root.querySelector('#detail');
  if (status) status.textContent = 'Protection is unavailable.';
  if (detail)
    detail.textContent =
      'AI filtering is not implemented. Videos are not filtered.';
}

if (typeof document !== 'undefined') renderStatus(document);
import { allowedFixture } from './controlled-player';
import type { ChromeApi } from './chrome-api';
import { validEngineConfig } from './frame-transport';

export function setupCaptureActions(root: ParentNode, api: ChromeApi): void {
  const result = root.querySelector<HTMLElement>('#capture-result');
  const report = (text: string) => {
    if (result) result.textContent = text;
  };
  const active = async () => {
    const tabs = await api.tabs.query({ active: true, currentWindow: true });
    const tab = tabs[0];
    if (
      !tab ||
      typeof tab.id !== 'number' ||
      !tab.url ||
      !allowedFixture(tab.url)
    )
      throw new Error('UNSUPPORTED_PAGE');
    return tab.id;
  };
  const status = async (id: number, type: string) => {
    const value = await api.tabs.sendMessage(id, { type }, { frameId: 0 });
    if (
      typeof value !== 'object' ||
      value === null ||
      !('version' in value) ||
      value.version !== 1 ||
      !('protectionAvailable' in value) ||
      value.protectionAvailable !== false
    )
      throw new Error('INVALID_STATUS');
    const text = JSON.stringify(value, null, 2);
    if (text.length > 10000) throw new Error('INVALID_STATUS');
    report(text);
  };
  root.querySelector('#capture-start')?.addEventListener('click', async () => {
    report('Starting controlled research capture. Protection unavailable.');
    try {
      const id = await active();
      await api.scripting.executeScript({
        target: { tabId: id, frameIds: [0] },
        files: ['controlled-entry.js'],
        world: 'ISOLATED',
      });
      await status(id, 'SV_DEMO_STATUS');
    } catch {
      report(
        'BLOCKED: permission, fixture readiness or page unsupported. Protection unavailable.',
      );
    }
  });
  for (const [button, method] of [
    ['engine-http', 'http'],
    ['engine-websocket', 'websocket'],
  ] as const) {
    root.querySelector('#' + button)?.addEventListener('click', async () => {
      report('Starting local engine research. Protection unavailable.');
      try {
        const id = await active();
        if (!api.runtime.getURL) throw new Error('ENGINE_SETUP_UNAVAILABLE');
        const response = await fetch(
          api.runtime.getURL('engine-bootstrap.json'),
          { cache: 'no-store' },
        );
        if (!response.ok) throw new Error('ENGINE_SETUP_UNAVAILABLE');
        const text = await response.text();
        if (text.length > 4096) throw new Error('ENGINE_SETUP_UNAVAILABLE');
        const config: unknown = { ...JSON.parse(text), method };
        if (!validEngineConfig(config))
          throw new Error('ENGINE_SETUP_UNAVAILABLE');
        await api.scripting.executeScript({
          target: { tabId: id, frameIds: [0] },
          world: 'ISOLATED',
          args: [config],
          func: (config) => {
            (
              globalThis as typeof globalThis & { safeVisionEngine?: unknown }
            ).safeVisionEngine = config;
          },
        });
        await api.scripting.executeScript({
          target: { tabId: id, frameIds: [0] },
          files: ['controlled-entry.js'],
          world: 'ISOLATED',
        });
        await status(id, 'SV_DEMO_STATUS');
      } catch {
        report(
          'BLOCKED: local engine setup unavailable. Protection unavailable.',
        );
      }
    });
  }
  for (const [id, type] of [
    ['capture-status', 'SV_DEMO_STATUS'],
    ['capture-stop', 'SV_DEMO_STOP'],
  ]) {
    root.querySelector(`#${id}`)?.addEventListener('click', async () => {
      try {
        await status(await active(), type!);
      } catch {
        report(
          'No controlled capture session available. Protection unavailable.',
        );
      }
    });
  }
}

if (typeof document !== 'undefined' && typeof chrome !== 'undefined')
  setupCaptureActions(document, chrome);
