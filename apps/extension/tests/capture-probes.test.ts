// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { CapturedFrame, CaptureError } from '../src/capture';
import { runCorsCheck } from '../src/capture-cors-check';
import { ONLINE_SOURCE, runOnlineCheck } from '../src/capture-online-check';

const state = vi.hoisted(() => ({
  instances: [] as {
    frame: (frame: CapturedFrame) => void;
    error: (error: CaptureError) => void;
    stop: ReturnType<typeof vi.fn>;
  }[],
}));
vi.mock('../src/capture', () => ({
  VideoCapture: class {
    stop = vi.fn();
    start = vi.fn();
    constructor(
      _video: HTMLVideoElement,
      frame: (frame: CapturedFrame) => void,
      error: (error: CaptureError) => void,
    ) {
      state.instances.push({ frame, error, stop: this.stop });
    }
  },
}));

let video: HTMLVideoElement;
const latest = () => state.instances.at(-1)!;
beforeEach(() => {
  vi.useFakeTimers();
  state.instances.length = 0;
  document.body.innerHTML = '<video></video>';
  video = document.querySelector('video')!;
  vi.spyOn(video, 'load').mockImplementation(() => {});
  vi.spyOn(video, 'pause').mockImplementation(() => {});
  vi.spyOn(video, 'play').mockResolvedValue();
  Object.defineProperty(video, 'requestVideoFrameCallback', {
    configurable: true,
    value: vi.fn(),
  });
});
afterEach(() => {
  vi.clearAllTimers();
  vi.useRealTimers();
  vi.restoreAllMocks();
});

describe('expected CORS denial probe (mocked APIs, not browser evidence)', () => {
  it('passes only on CANVAS_BLOCKED without delivered frames and cleans up', async () => {
    const result = runCorsCheck(video, 'http://localhost/cors-fixture.webm');
    video.dispatchEvent(new Event('loadeddata'));
    latest().error('CANVAS_BLOCKED');
    expect(await result).toMatchObject({
      status: 'PASS',
      error: 'CANVAS_BLOCKED',
      deliveredFrames: 0,
    });
    expect(latest().stop).toHaveBeenCalledOnce();
    expect(vi.getTimerCount()).toBe(0);
  });
  it('fails immediately on delivered frames; later timeout cannot hide failure', async () => {
    const result = runCorsCheck(video, 'http://localhost/cors-fixture.webm');
    video.dispatchEvent(new Event('loadeddata'));
    latest().frame({} as CapturedFrame);
    await vi.advanceTimersByTimeAsync(8000);
    expect(await result).toMatchObject({
      status: 'FAIL',
      reason: 'UNEXPECTED_FRAME_DELIVERED',
      deliveredFrames: 1,
    });
    expect(latest().stop).toHaveBeenCalledOnce();
  });
  it('does not turn a delivered-frame failure into PASS after a later denial', async () => {
    const result = runCorsCheck(video, 'http://localhost/cors-fixture.webm');
    video.dispatchEvent(new Event('loadeddata'));
    latest().frame({} as CapturedFrame);
    latest().error('CANVAS_BLOCKED');
    expect((await result).status).toBe('FAIL');
  });
  it('reports no decoded frame at timeout as NOT RUN', async () => {
    const result = runCorsCheck(video, 'http://localhost/missing.webm');
    await vi.advanceTimersByTimeAsync(8000);
    expect(await result).toMatchObject({
      status: 'NOT RUN',
      reason: 'NO_DECODED_FRAME',
      decodedFrameReady: false,
    });
    video.dispatchEvent(new Event('loadeddata'));
    expect(state.instances).toHaveLength(0);
  });
  it('fails timeout after decoded data without the expected denial', async () => {
    const result = runCorsCheck(video, 'http://localhost/cors-fixture.webm');
    video.dispatchEvent(new Event('loadeddata'));
    await vi.advanceTimersByTimeAsync(8000);
    expect(await result).toMatchObject({
      status: 'FAIL',
      reason: 'EXPECTED_DENIAL_MISSING',
      decodedFrameReady: true,
    });
  });
  it('reports unavailable media before decoding as NOT RUN', async () => {
    const result = runCorsCheck(video, 'http://localhost/missing.webm');
    video.dispatchEvent(new Event('error'));
    expect((await result).status).toBe('NOT RUN');
    expect(vi.getTimerCount()).toBe(0);
  });
  it('does not count unrelated capture errors as successful CORS denial', async () => {
    const result = runCorsCheck(video, 'http://localhost/cors-fixture.webm');
    video.dispatchEvent(new Event('loadeddata'));
    latest().error('CAPTURE_FAILED');
    expect((await result).status).toBe('FAIL');
  });
  it('reports playback rejection without pixels as NOT RUN', async () => {
    vi.mocked(video.play).mockRejectedValue(new Error('private detail'));
    const result = runCorsCheck(video, 'http://localhost/cors-fixture.webm');
    video.dispatchEvent(new Event('loadeddata'));
    expect(await result).toMatchObject({
      status: 'NOT RUN',
      reason: 'PLAYBACK_UNAVAILABLE',
      deliveredFrames: 0,
    });
    expect(JSON.stringify(await result)).not.toContain('private detail');
  });
  it('cancels and removes load listeners before later decoded data arrives', async () => {
    const abort = new AbortController();
    const result = runCorsCheck(
      video,
      'http://localhost/cors-fixture.webm',
      abort.signal,
    );
    abort.abort();
    expect((await result).reason).toBe('CANCELLED');
    video.dispatchEvent(new Event('loadeddata'));
    expect(state.instances).toHaveLength(0);
    expect(vi.getTimerCount()).toBe(0);
  });
});

describe('single authorized online source probe', () => {
  const frame = (i: number): CapturedFrame => ({
    generation: 1,
    mediaTimeSeconds: i / 30,
    timestampSource: 'mediaTime',
    width: 1920,
    height: 1080,
    paused: false,
    playbackRate: 1,
    captureTimeMs: i * 34,
    processingMs: 1,
    pixels: { data: { length: 1920 * 1080 * 4 } } as ImageData,
  });
  it('uses only the fixed source with anonymous CORS/mute and bounded metrics', async () => {
    const result = runOnlineCheck(video);
    expect(video.src).toBe(ONLINE_SOURCE.url);
    expect(video.crossOrigin).toBe('anonymous');
    expect(video.muted).toBe(true);
    video.dispatchEvent(new Event('loadeddata'));
    for (let i = 1; i <= 35; i++) latest().frame(frame(i));
    expect(await result).toMatchObject({
      status: 'PASS',
      frames: 35,
      samples: 30,
      width: 1920,
      height: 1080,
    });
    expect(JSON.stringify(await result)).not.toContain('pixels');
    expect(latest().stop).toHaveBeenCalledOnce();
    // jsdom queues a zero-delay volumechange event when muted is set.
    await vi.advanceTimersByTimeAsync(0);
    expect(vi.getTimerCount()).toBe(0);
  });
  it('reports normal CORS denial as BLOCKED without alternate retrieval', async () => {
    const result = runOnlineCheck(video);
    video.dispatchEvent(new Event('loadeddata'));
    latest().error('CANVAS_BLOCKED');
    expect(await result).toMatchObject({
      status: 'BLOCKED',
      reason: 'CANVAS_BLOCKED',
      frames: 0,
    });
    expect(video.src).toBe(ONLINE_SOURCE.url);
    expect(state.instances).toHaveLength(1);
  });
  it('rejects invalid frame metadata', async () => {
    const result = runOnlineCheck(video);
    video.dispatchEvent(new Event('loadeddata'));
    latest().frame({ ...frame(1), width: 0 });
    expect((await result).status).toBe('FAIL');
  });
  it('reports unavailable online playback as BLOCKED and cleans up', async () => {
    const result = runOnlineCheck(video);
    await vi.advanceTimersByTimeAsync(16000);
    expect(await result).toMatchObject({
      status: 'BLOCKED',
      reason: 'CAPTURE_TIMEOUT',
      frames: 0,
    });
    video.dispatchEvent(new Event('loadeddata'));
    expect(state.instances).toHaveLength(0);
  });
});
