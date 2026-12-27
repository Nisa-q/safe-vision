// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { VideoCapture, findVideos, type CapturedFrame } from '../src/capture';

describe('local HTML5 capture lifecycle (mock browser APIs, not browser proof)', () => {
  let video: HTMLVideoElement;
  let callback: VideoFrameRequestCallback;
  let frames: CapturedFrame[];
  let errors: string[];
  let controller: VideoCapture;
  const drawImage = vi.fn();
  const getImageData = vi.fn();
  const cancel = vi.fn();
  function property(name: string, value: unknown) {
    Object.defineProperty(video, name, { configurable: true, value });
  }
  function frame(time = 1) {
    callback(100, { mediaTime: time } as VideoFrameCallbackMetadata);
  }
  beforeEach(() => {
    document.body.innerHTML = '<video></video><video></video>';
    video = findVideos()[0]!;
    frames = [];
    errors = [];
    drawImage.mockReset();
    getImageData
      .mockReset()
      .mockReturnValue({ data: new Uint8ClampedArray(16) });
    cancel.mockReset();
    vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue({
      drawImage,
      getImageData,
    } as unknown as CanvasRenderingContext2D);
    property('paused', false);
    property('readyState', 2);
    property('videoWidth', 320);
    property('videoHeight', 180);
    property(
      'requestVideoFrameCallback',
      vi.fn((cb: VideoFrameRequestCallback) => {
        callback = cb;
        return 1;
      }),
    );
    property('cancelVideoFrameCallback', cancel);
    controller = new VideoCapture(
      video,
      (f) => frames.push(f),
      (e) => errors.push(e),
    );
  });
  afterEach(() => {
    controller.stop();
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });
  it('discovers light-DOM videos, captures native dimensions and media timestamp', () => {
    expect(findVideos()).toHaveLength(2);
    controller.start();
    controller.start();
    frame(1.25);
    expect(frames[0]).toMatchObject({
      width: 320,
      height: 180,
      mediaTimeSeconds: 1.25,
      timestampSource: 'mediaTime',
      paused: false,
      playbackRate: 1,
    });
    expect(drawImage).toHaveBeenCalledWith(video, 0, 0, 320, 180);
    expect(frames[0]!.processingMs).toBeGreaterThanOrEqual(0);
  });
  it('cancels on pause, resumes and rejects a callback from before seek', () => {
    controller.start();
    const stale = callback;
    property('paused', true);
    video.dispatchEvent(new Event('pause'));
    expect(cancel).toHaveBeenCalled();
    property('seeking', true);
    video.dispatchEvent(new Event('seeking'));
    stale!(0, { mediaTime: 7 } as VideoFrameCallbackMetadata);
    expect(frames).toHaveLength(0);
    property('seeking', false);
    property('paused', false);
    video.dispatchEvent(new Event('seeked'));
    frame(0.5);
    expect(frames[0]!.generation).toBe(2);
  });
  it('stops and cleans listeners; restart does not duplicate scheduling', () => {
    controller.start();
    const stale = callback;
    controller.stop();
    stale!(0, { mediaTime: 1 } as VideoFrameCallbackMetadata);
    video.dispatchEvent(new Event('play'));
    expect(frames).toHaveLength(0);
    controller.start();
    frame();
    expect(frames).toHaveLength(1);
  });
  it('discards a cancelled callback after pause and resume', () => {
    controller.start();
    const stale = callback;
    video.dispatchEvent(new Event('pause'));
    video.dispatchEvent(new Event('play'));
    stale!(0, { mediaTime: 5 } as VideoFrameCallbackMetadata);
    expect(frames).toHaveLength(0);
    frame(1);
    expect(frames).toHaveLength(1);
  });
  it('adapts to native resolution changes', () => {
    controller.start();
    frame(1);
    property('videoWidth', 640);
    property('videoHeight', 360);
    frame(2);
    expect(frames[1]).toMatchObject({ width: 640, height: 360 });
    expect(drawImage).toHaveBeenLastCalledWith(video, 0, 0, 640, 360);
  });
  it('waits for decoded data and rejects nonfinite timestamps', () => {
    controller.start();
    property('readyState', 1);
    frame();
    expect(frames).toHaveLength(0);
    property('readyState', 2);
    frame(NaN);
    expect(errors).toEqual(['INVALID_FRAME']);
  });
  it('reports generic canvas failures without exception details', () => {
    drawImage.mockImplementationOnce(() => {
      throw new Error('private source');
    });
    controller.start();
    frame();
    expect(errors).toEqual(['CAPTURE_FAILED']);
    expect(frames).toHaveLength(0);
  });
  it.each(['emptied', 'error', 'encrypted'])('stops on %s', (event) => {
    controller.start();
    video.dispatchEvent(new Event(event));
    frame();
    expect(errors).toHaveLength(1);
    expect(frames).toHaveLength(0);
  });
  it('fails on CORS taint without pixels, exception text, or retry', () => {
    getImageData.mockImplementation(() => {
      throw new DOMException('private-url', 'SecurityError');
    });
    controller.start();
    frame();
    expect(errors).toEqual(['CANVAS_BLOCKED']);
    expect(frames).toHaveLength(0);
    frame();
    expect(errors).toHaveLength(1);
  });
  it('rejects protected content before any canvas read', () => {
    property('mediaKeys', {});
    controller.start();
    expect(errors).toEqual(['PROTECTED_CONTENT']);
    expect(drawImage).not.toHaveBeenCalled();
  });
  it.each([0, 10000])('rejects invalid or oversized width %s', (width) => {
    property('videoWidth', width);
    property('videoHeight', 10000);
    controller.start();
    frame();
    expect(errors).toEqual(['INVALID_FRAME']);
  });
  it('stops on detached video', async () => {
    controller.start();
    video.remove();
    await Promise.resolve();
    expect(errors).toEqual(['SOURCE_REMOVED']);
  });
  it('stops on replacement source object', () => {
    controller.start();
    property('srcObject', {});
    frame();
    expect(errors).toEqual(['SOURCE_CHANGED']);
  });
  it('handles callback consumer failure', () => {
    controller = new VideoCapture(
      video,
      () => {
        throw new Error('private');
      },
      (e) => errors.push(e),
    );
    controller.start();
    frame();
    expect(errors).toEqual(['CAPTURE_FAILED']);
  });
  it('falls back to animation frame and labels approximate timestamps', () => {
    property('requestVideoFrameCallback', undefined);
    let animation: FrameRequestCallback = () => {};
    vi.stubGlobal(
      'requestAnimationFrame',
      vi.fn((cb: FrameRequestCallback) => {
        animation = cb;
        return 2;
      }),
    );
    vi.stubGlobal('cancelAnimationFrame', vi.fn());
    controller = new VideoCapture(
      video,
      (f) => frames.push(f),
      (e) => errors.push(e),
    );
    property('currentTime', 2.5);
    controller.start();
    animation(0);
    animation(1);
    expect(frames).toHaveLength(1);
    expect(frames[0]!.timestampSource).toBe('currentTime');
    controller.stop();
    expect(cancelAnimationFrame).toHaveBeenCalled();
  });
  it('retries on playing when play was gated by ended or seeking; no duplicate callbacks', () => {
    property('ended', true);
    controller.start();
    video.dispatchEvent(new Event('play'));
    expect(controller.diagnostics().pendingCallback).toBe(false);
    property('ended', false);
    video.dispatchEvent(new Event('playing'));
    expect(controller.diagnostics().pendingCallback).toBe(true);
    video.dispatchEvent(new Event('playing'));
    expect(controller.diagnostics().scheduled).toBe(1);
    frame(0);
    property('paused', true);
    video.dispatchEvent(new Event('pause'));
    property('paused', false);
    property('seeking', true);
    video.dispatchEvent(new Event('play'));
    expect(controller.diagnostics().pendingCallback).toBe(false);
    property('seeking', false);
    video.dispatchEvent(new Event('playing'));
    frame(0.5);
    expect(frames).toHaveLength(2);
    expect(errors).toEqual([]);
  });
  it('maintains one callback through repeated VOD loops and discards old generations', () => {
    controller.start();
    for (let i = 0; i < 40; i++) {
      frame(1);
      const stale = callback;
      property('seeking', true);
      video.dispatchEvent(new Event('seeking'));
      stale(0, { mediaTime: 3 } as VideoFrameCallbackMetadata);
      property('seeking', false);
      video.dispatchEvent(new Event('seeked'));
      video.dispatchEvent(new Event('playing'));
      frame(0);
    }
    expect(frames).toHaveLength(80);
    expect(controller.diagnostics()).toMatchObject({
      stale: 40,
      delivered: 80,
      pendingCallback: true,
      generation: 41,
    });
  });
});
