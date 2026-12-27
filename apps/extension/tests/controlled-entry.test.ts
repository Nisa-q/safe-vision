// @vitest-environment jsdom
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import type { MessageListener } from '../src/chrome-api';

const player = vi.hoisted(() => ({
  engines: [] as unknown[],
  start: vi.fn(),
  stop: vi.fn(),
  block: vi.fn(),
  togglePlayback: vi.fn(),
  seek: vi.fn(),
  snapshot: vi.fn(() => ({
    version: 1,
    phase: 'RUNNING',
    protectionAvailable: false,
  })),
}));
vi.mock('../src/controlled-player', () => ({
  allowedFixture: () => true,
  ControlledPlayer: class {
    constructor(
      _video: unknown,
      _shell: unknown,
      _output: unknown,
      engine: unknown,
    ) {
      player.engines.push(engine);
    }
    start = player.start;
    stop = player.stop;
    block = player.block;
    togglePlayback = player.togglePlayback;
    seek = player.seek;
    snapshot = player.snapshot;
  },
}));
let listener: MessageListener;
const remove = vi.fn();
beforeEach(() => {
  vi.useFakeTimers();
  vi.resetModules();
  vi.clearAllMocks();
  player.engines.length = 0;
  document.body.innerHTML =
    '<div id="video-shell"><video id="source"></video></div><textarea id="extension-result"></textarea><div id="extension-controls"></div>';
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue();
  vi.stubGlobal('chrome', {
    runtime: {
      id: 'own-extension',
      onMessage: {
        addListener: (value: MessageListener) => {
          listener = value;
        },
        removeListener: remove,
      },
    },
  });
});
afterEach(() => {
  window.dispatchEvent(new Event('pagehide'));
  vi.clearAllTimers();
  vi.useRealTimers();
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
  delete (globalThis as { safeVisionDemo?: unknown }).safeVisionDemo;
});
it('rejects foreign/tab/invalid messages and accepts only own popup status/stop', async () => {
  await import('../src/controlled-entry');
  const respond = vi.fn();
  listener({ type: 'SV_DEMO_STOP' }, { id: 'foreign' }, respond);
  listener({ type: 'SV_DEMO_STOP' }, { id: 'own-extension', tab: {} }, respond);
  listener(null, { id: 'own-extension' }, respond);
  listener({ type: 'ARBITRARY_COMMAND' }, { id: 'own-extension' }, respond);
  expect(respond).not.toHaveBeenCalled();
  expect(player.stop).not.toHaveBeenCalled();
  listener({ type: 'SV_DEMO_STATUS' }, { id: 'own-extension' }, respond);
  expect(respond).toHaveBeenCalledWith(
    expect.objectContaining({ protectionAvailable: false }),
  );
  listener({ type: 'SV_DEMO_STOP' }, { id: 'own-extension' }, respond);
  expect(player.stop).toHaveBeenCalledOnce();
});
it('does not silently replace an expired requested engine with local processing', async () => {
  const expired = {
    origin: 'http://127.0.0.1:8765',
    token: 't'.repeat(43),
    expiresAt: 0,
    method: 'http',
  };
  (globalThis as { safeVisionEngine?: unknown }).safeVisionEngine = expired;
  player.start.mockImplementationOnce(() => {
    throw new Error('ENGINE_CONFIG_UNAVAILABLE');
  });
  await import('../src/controlled-entry');
  expect(player.engines).toEqual([expired]);
  expect(player.block).toHaveBeenCalledWith('STARTUP_UNAVAILABLE');
  expect(
    (globalThis as { safeVisionEngine?: unknown }).safeVisionEngine,
  ).toBeUndefined();
});
it('repeated injection disposes prior listener and controls; navigation clears all timers', async () => {
  await import('../src/controlled-entry');
  const original = listener;
  vi.resetModules();
  await import('../src/controlled-entry');
  expect(remove).toHaveBeenCalledWith(original);
  expect(document.querySelectorAll('#extension-controls button')).toHaveLength(
    5,
  );
  window.dispatchEvent(new Event('pagehide'));
  expect(remove).toHaveBeenCalledWith(listener);
  expect(document.querySelectorAll('#extension-controls button')).toHaveLength(
    0,
  );
  expect(vi.getTimerCount()).toBe(0);
});
