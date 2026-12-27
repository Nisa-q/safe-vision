// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { CapturedFrame, CaptureError } from '../src/capture';
import {
  ControlledPlayer,
  allowedFixture,
  contentGeometry,
  transformFixture,
} from '../src/controlled-player';

const captured = vi.hoisted(() => ({
  video: undefined as HTMLVideoElement | undefined,
  frame: undefined as ((f: CapturedFrame) => void) | undefined,
  error: undefined as ((e: CaptureError) => void) | undefined,
  stop: vi.fn(),
  start: vi.fn(),
}));
vi.mock('../src/capture', () => ({
  VideoCapture: class {
    stop = captured.stop;
    start = captured.start;
    diagnostics = () => ({ active: true, pendingCallback: true });
    constructor(
      video: HTMLVideoElement,
      frame: (f: CapturedFrame) => void,
      error: (e: CaptureError) => void,
    ) {
      captured.video = video;
      captured.frame = frame;
      captured.error = error;
    }
  },
}));

describe('controlled-player coordinate/transform contract', () => {
  it.each([
    'https://youtube.com/watch?v=fixture',
    'chrome://extensions',
    'http://127.0.0.1:8767/controlled-fixture.html?other=1',
    'http://127.0.0.1:8768/controlled-fixture.html',
    'http://user@127.0.0.1:8767/controlled-fixture.html',
  ])('rejects unsupported target %s', (url) =>
    expect(allowedFixture(url)).toBe(false),
  );
  it('accepts only the two explicit loopback fixture origins', () => {
    expect(
      allowedFixture('http://127.0.0.1:8767/controlled-fixture.html'),
    ).toBe(true);
    expect(
      allowedFixture('http://localhost:8767/controlled-fixture.html'),
    ).toBe(true);
  });
  it('maps letterboxing and fractional DPR without claiming a tab crop', () => {
    const box = contentGeometry(
      { x: 10, y: 20, width: 640, height: 400 },
      320,
      180,
      1.25,
    );
    expect(box.css).toEqual({ x: 10, y: 40, width: 640, height: 360 });
    expect(box.physical).toEqual({ x: 12, y: 50, width: 801, height: 450 });
  });
  it('handles DPR2 and rejects zero geometry', () => {
    expect(
      contentGeometry({ x: 0, y: 0, width: 320, height: 180 }, 320, 180, 2)
        .physical.width,
    ).toBe(640);
    expect(() =>
      contentGeometry({ x: 0, y: 0, width: 0, height: 180 }, 320, 180, 1),
    ).toThrow('INVALID_GEOMETRY');
  });
  it('performs deterministic grayscale inversion, not AI analysis', () => {
    const pixels = {
      data: new Uint8ClampedArray([255, 0, 0, 1, 255, 255, 255, 255]),
    } as ImageData;
    transformFixture(pixels);
    expect(Array.from(pixels.data)).toEqual([170, 170, 170, 255, 0, 0, 0, 255]);
  });
});

describe('controlled player lifecycle (mock APIs, not loaded-MV3 evidence)', () => {
  let video: HTMLVideoElement;
  let shell: HTMLElement;
  let output: HTMLTextAreaElement;
  let player: ControlledPlayer;
  const put = vi.fn();
  const neutral = vi.fn();
  function deliver() {
    captured.frame!({
      generation: 1,
      mediaTimeSeconds: 1,
      timestampSource: 'mediaTime',
      width: 320,
      height: 180,
      paused: false,
      playbackRate: 1,
      captureTimeMs: performance.now(),
      processingMs: 1,
      pixels: { data: new Uint8ClampedArray([255, 0, 0, 255]) } as ImageData,
    });
  }
  beforeEach(() => {
    vi.useFakeTimers();
    captured.start.mockClear();
    captured.stop.mockClear();
    put.mockClear();
    neutral.mockClear();
    document.body.innerHTML =
      '<div id="shell"><video controls></video></div><textarea></textarea>';
    video = document.querySelector('video')!;
    shell = document.querySelector('#shell')!;
    output = document.querySelector('textarea')!;
    Object.defineProperties(video, {
      readyState: { configurable: true, value: 2 },
      videoWidth: { value: 320 },
      videoHeight: { value: 180 },
      paused: { configurable: true, value: false },
    });
    vi.spyOn(video, 'getBoundingClientRect').mockReturnValue({
      x: 0,
      y: 0,
      width: 640,
      height: 360,
    } as DOMRect);
    vi.spyOn(video, 'pause').mockImplementation(() => {});
    vi.spyOn(video, 'play').mockResolvedValue();
    vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue({
      putImageData: put,
      fillRect: neutral,
      fillText: vi.fn(),
    } as unknown as CanvasRenderingContext2D);
    player = new ControlledPlayer(video, shell, output);
  });
  afterEach(() => {
    player.stop();
    vi.clearAllTimers();
    vi.useRealTimers();
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });
  it('conceals before capture, mutes, reads only video and renders separate transformed canvas', () => {
    player.start();
    deliver();
    expect(video.style.filter).toBe('brightness(0)');
    expect(video.muted).toBe(true);
    expect(video.controls).toBe(false);
    expect(captured.video).toBe(video);
    expect(captured.video).not.toBe(player.canvas);
    expect(put).toHaveBeenCalled();
    expect(player.snapshot()).toMatchObject({
      phase: 'RUNNING',
      protectionAvailable: false,
      frames: 1,
      processedOutputRecaptured: false,
    });
  });
  it.each(['http', 'websocket'] as const)(
    'blocks unavailable %s engine with neutral output and pause/mute',
    async (method) => {
      vi.stubGlobal(
        'fetch',
        vi.fn().mockRejectedValue(new Error('private backend details')),
      );
      player = new ControlledPlayer(video, shell, output, {
        origin: 'http://127.0.0.1:8765',
        token: 't'.repeat(43),
        expiresAt: Date.now() + 900000,
        method,
      });
      player.start();
      deliver();
      await vi.advanceTimersByTimeAsync(0);
      expect(player.snapshot()).toMatchObject({
        phase: 'BLOCKED',
        reason: 'ENGINE_UNAVAILABLE',
        outputState: 'neutral',
        muted: true,
        sourceBlackened: true,
        coverConnected: true,
        frames: 0,
      });
      expect(video.pause).toHaveBeenCalled();
      expect(put).not.toHaveBeenCalled();
      expect(JSON.stringify(player.snapshot())).not.toContain(
        'private backend',
      );
    },
  );
  it('blocks removed cover and leaves input paused/muted/blackened', async () => {
    player.start();
    player.cover.remove();
    await Promise.resolve();
    expect(player.snapshot()).toMatchObject({
      phase: 'BLOCKED',
      reason: 'RAW_CONCEALMENT_LOST',
      protectionAvailable: false,
    });
    expect(video.pause).toHaveBeenCalled();
    expect(video.muted).toBe(true);
    expect(video.style.filter).toBe('brightness(0)');
    const previous = put.mock.calls.length;
    deliver();
    expect(put.mock.calls.length).toBe(previous);
  });
  it('detects source blackening tamper', async () => {
    player.start();
    video.style.filter = 'none';
    await Promise.resolve();
    expect(player.snapshot().phase).toBe('BLOCKED');
    expect(video.style.filter).toBe('brightness(0)');
  });
  it('clears output immediately on seek and accepts later generation', () => {
    player.start();
    deliver();
    const n = neutral.mock.calls.length;
    video.dispatchEvent(new Event('seeking'));
    expect(neutral.mock.calls.length).toBeGreaterThan(n);
    player.seek();
    expect(video.currentTime).toBe(0.5);
  });
  it('does not forward seek a live-like stream', () => {
    Object.defineProperty(video, 'srcObject', {
      configurable: true,
      value: {},
    });
    player.start();
    player.seek();
    expect(video.currentTime).toBe(0);
    expect(player.snapshot().timing).toBe('live-no-forward-seek');
  });
  it('blocks capture errors; play controls cannot resume blocked input', () => {
    player.start();
    captured.error!('SOURCE_CHANGED');
    player.togglePlayback();
    expect(player.snapshot()).toMatchObject({
      phase: 'BLOCKED',
      reason: 'SOURCE_CHANGED',
    });
    expect(video.play).not.toHaveBeenCalled();
  });
  it('watchdog blocks missing frames but not intentional pause', async () => {
    player.start();
    Object.defineProperty(video, 'paused', { value: true });
    await vi.advanceTimersByTimeAsync(2500);
    expect(player.snapshot().phase).toBe('RUNNING');
    Object.defineProperty(video, 'paused', { value: false });
    video.dispatchEvent(new Event('playing'));
    await vi.advanceTimersByTimeAsync(250);
    expect(player.snapshot().phase).toBe('RUNNING');
    await vi.advanceTimersByTimeAsync(2250);
    expect(player.snapshot()).toMatchObject({
      phase: 'BLOCKED',
      reason: 'FRAME_TIMEOUT',
    });
  });
  it('explicit stop restores raw controls only paused/muted and releases resources', async () => {
    player.start();
    deliver();
    expect(player.snapshot().frames).toBe(1);
    player.stop();
    await vi.advanceTimersByTimeAsync(0);
    expect(player.snapshot().phase).toBe('STOPPED');
    expect(player.cover.isConnected).toBe(false);
    expect(video.controls).toBe(true);
    expect(video.muted).toBe(true);
    expect(video.style.filter).toBe('');
    expect(player.canvas.width).toBe(0);
    expect(vi.getTimerCount()).toBe(0);
    player.start();
    expect(player.snapshot().phase).toBe('RUNNING');
    expect(player.snapshot().frames).toBe(0);
  });
  it('treats source fullscreen as unsupported, not successful protection', () => {
    player.start();
    Object.defineProperty(document, 'fullscreenElement', {
      configurable: true,
      value: video,
    });
    document.dispatchEvent(new Event('fullscreenchange'));
    expect(player.snapshot()).toMatchObject({
      phase: 'BLOCKED',
      reason: 'SOURCE_FULLSCREEN_UNSUPPORTED',
    });
    Object.defineProperty(document, 'fullscreenElement', {
      configurable: true,
      value: null,
    });
  });
  it('blocks unmute during capture', () => {
    player.start();
    video.muted = false;
    video.dispatchEvent(new Event('volumechange'));
    expect(player.snapshot()).toMatchObject({
      phase: 'BLOCKED',
      reason: 'AUDIO_UNMUTED',
    });
    expect(video.muted).toBe(true);
  });
  it('freezes pre-cleanup timeout state with neutral output and a bounded safe trace', async () => {
    player.start();
    deliver();
    for (let i = 0; i < 50; i++) video.dispatchEvent(new Event('waiting'));
    await vi.advanceTimersByTimeAsync(2250);
    const snapshot = player.snapshot();
    expect(snapshot).toMatchObject({
      phase: 'BLOCKED',
      reason: 'FRAME_TIMEOUT',
      outputState: 'neutral',
      muted: true,
      sourceBlackened: true,
      coverConnected: true,
      failureState: {
        watchdogLimitMs: 2000,
        paused: false,
        callback: { pendingCallback: true },
        eventCounts: { waiting: 50 },
      },
    });
    expect(snapshot.failureState!.events).toHaveLength(16);
    expect(JSON.stringify(snapshot, null, 2).length).toBeLessThan(10000);
    expect(snapshot.failureState!.watchdogAgeMs).toBeGreaterThan(2000);
    expect(JSON.stringify(snapshot)).not.toMatch(/blob:|https?:|pixels/);
  });
  it('keeps watchdog active while hidden and neutralizes immediately on seek', async () => {
    player.start();
    deliver();
    expect(player.snapshot().outputState).toBe('transformed');
    video.dispatchEvent(new Event('seeking'));
    expect(player.snapshot().outputState).toBe('neutral');
    Object.defineProperty(document, 'visibilityState', {
      configurable: true,
      value: 'hidden',
    });
    document.dispatchEvent(new Event('visibilitychange'));
    await vi.advanceTimersByTimeAsync(2250);
    expect(player.snapshot()).toMatchObject({
      phase: 'BLOCKED',
      reason: 'FRAME_TIMEOUT',
      failureState: { visibility: 'hidden' },
    });
    delete (document as unknown as { visibilityState?: string })
      .visibilityState;
  });
});
