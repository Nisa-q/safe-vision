/** Research-only local capture. No transport, recording, or protection claim. */
export type CaptureError =
  | 'UNSUPPORTED'
  | 'PROTECTED_CONTENT'
  | 'CANVAS_BLOCKED'
  | 'INVALID_FRAME'
  | 'CAPTURE_FAILED'
  | 'SOURCE_CHANGED'
  | 'SOURCE_REMOVED'
  | 'MEDIA_ERROR';

export interface CapturedFrame {
  generation: number;
  mediaTimeSeconds: number;
  timestampSource: 'mediaTime' | 'currentTime';
  width: number;
  height: number;
  paused: boolean;
  playbackRate: number;
  captureTimeMs: number;
  processingMs: number;
  pixels: ImageData;
}

/** Light DOM only; caller explicitly chooses one video. No iframe access. */
export function findVideos(root: ParentNode = document): HTMLVideoElement[] {
  return Array.from(root.querySelectorAll('video'));
}

export class VideoCapture {
  private readonly canvas = document.createElement('canvas');
  private readonly context = this.canvas.getContext('2d', {
    willReadFrequently: true,
  });
  private pending: number | undefined;
  private callbackEpoch = 0;
  private active = false;
  private generation = 0;
  private lastTime = -1;
  private source = '';
  private sourceObject: MediaProvider | null = null;
  private readonly useVideoCallback: boolean;
  private readonly listeners: [string, EventListener][] = [];
  private observer: MutationObserver | undefined;
  private scheduled = 0;
  private received = 0;
  private stale = 0;
  private delivered = 0;

  constructor(
    private readonly video: HTMLVideoElement,
    private readonly onFrame: (frame: CapturedFrame) => void,
    private readonly onError: (error: CaptureError) => void,
    mode: 'auto' | 'animation-frame' = 'auto',
  ) {
    this.useVideoCallback =
      mode === 'auto' &&
      typeof video.requestVideoFrameCallback === 'function' &&
      typeof video.cancelVideoFrameCallback === 'function';
  }

  start(): void {
    if (this.active) return;
    if (!this.context) return this.onError('UNSUPPORTED');
    if (this.video.mediaKeys) return this.onError('PROTECTED_CONTENT');
    if (!this.video.isConnected) return this.onError('SOURCE_REMOVED');
    this.active = true;
    this.generation++;
    this.lastTime = -1;
    this.source = this.video.currentSrc;
    this.sourceObject = this.video.srcObject;
    const listen = (name: string, callback: EventListener) => {
      this.video.addEventListener(name, callback);
      this.listeners.push([name, callback]);
    };
    listen('play', () => this.schedule());
    // play can precede readiness/seek completion; playing is an idempotent retry.
    listen('playing', () => this.schedule());
    listen('pause', () => this.cancel());
    listen('ended', () => this.cancel());
    listen('seeking', () => {
      this.generation++;
      this.lastTime = -1;
      this.cancel();
    });
    listen('seeked', () => this.schedule());
    listen('loadeddata', () => this.schedule());
    listen('emptied', () => this.fail('SOURCE_CHANGED'));
    listen('error', () => this.fail('MEDIA_ERROR'));
    listen('encrypted', () => this.fail('PROTECTED_CONTENT'));
    this.observer = new MutationObserver(() => {
      if (!this.video.isConnected) this.fail('SOURCE_REMOVED');
      else if (
        this.video.currentSrc !== this.source ||
        this.video.srcObject !== this.sourceObject
      )
        this.fail('SOURCE_CHANGED');
    });
    this.observer.observe(document, {
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ['src'],
    });
    this.schedule();
  }

  stop(): void {
    this.active = false;
    this.generation++;
    this.cancel();
    for (const [name, callback] of this.listeners)
      this.video.removeEventListener(name, callback);
    this.listeners.length = 0;
    this.observer?.disconnect();
    this.observer = undefined;
    // Release the backing pixel buffer, including any tainted canvas state.
    this.canvas.width = this.canvas.height = 0;
  }

  diagnostics() {
    return {
      active: this.active,
      pendingCallback: this.pending !== undefined,
      method: this.useVideoCallback
        ? 'requestVideoFrameCallback'
        : 'requestAnimationFrame',
      generation: this.generation,
      callbackEpoch: this.callbackEpoch,
      scheduled: this.scheduled,
      received: this.received,
      stale: this.stale,
      delivered: this.delivered,
    };
  }

  private fail(error: CaptureError): void {
    this.stop();
    this.onError(error); // Never include source URLs or browser exception text.
  }

  private cancel(): void {
    this.callbackEpoch++;
    if (this.pending === undefined) return;
    if (this.useVideoCallback)
      this.video.cancelVideoFrameCallback(this.pending);
    else cancelAnimationFrame(this.pending);
    this.pending = undefined;
  }

  private schedule(): void {
    if (
      !this.active ||
      this.pending !== undefined ||
      this.video.paused ||
      this.video.ended ||
      this.video.seeking
    )
      return;
    const generation = this.generation;
    const epoch = this.callbackEpoch;
    this.scheduled++;
    if (this.useVideoCallback) {
      this.pending = this.video.requestVideoFrameCallback((_, metadata) => {
        this.received++;
        if (
          !this.active ||
          generation !== this.generation ||
          epoch !== this.callbackEpoch
        ) {
          this.stale++;
          return;
        }
        this.pending = undefined;
        this.capture(metadata.mediaTime, 'mediaTime');
      });
    } else {
      this.pending = requestAnimationFrame(() => {
        this.received++;
        if (
          !this.active ||
          generation !== this.generation ||
          epoch !== this.callbackEpoch
        ) {
          this.stale++;
          return;
        }
        this.pending = undefined;
        this.capture(this.video.currentTime, 'currentTime');
      });
    }
  }

  private capture(
    time: number,
    timestampSource: CapturedFrame['timestampSource'],
  ): void {
    const video = this.video;
    if (!video.isConnected) return this.fail('SOURCE_REMOVED');
    if (video.mediaKeys) return this.fail('PROTECTED_CONTENT');
    if (
      video.currentSrc !== this.source ||
      video.srcObject !== this.sourceObject
    )
      return this.fail('SOURCE_CHANGED');
    if (video.paused || video.ended || video.seeking) return;
    if (video.readyState < 2 || time === this.lastTime) return this.schedule();
    const width = video.videoWidth;
    const height = video.videoHeight;
    if (
      !Number.isFinite(time) ||
      time < 0 ||
      width <= 0 ||
      height <= 0 ||
      width * height > 3840 * 2160
    )
      return this.fail('INVALID_FRAME');
    const start = performance.now();
    let pixels: ImageData;
    try {
      if (this.canvas.width !== width || this.canvas.height !== height) {
        this.canvas.width = width;
        this.canvas.height = height;
      }
      this.context!.drawImage(video, 0, 0, width, height);
      pixels = this.context!.getImageData(0, 0, width, height);
    } catch (error) {
      return this.fail(
        error instanceof DOMException && error.name === 'SecurityError'
          ? 'CANVAS_BLOCKED'
          : 'CAPTURE_FAILED',
      );
    }
    this.lastTime = time;
    this.delivered++;
    try {
      this.onFrame({
        generation: this.generation,
        mediaTimeSeconds: time,
        timestampSource,
        width,
        height,
        paused: video.paused,
        playbackRate: video.playbackRate,
        captureTimeMs: start,
        processingMs: performance.now() - start,
        pixels,
      });
    } catch {
      return this.fail('CAPTURE_FAILED');
    }
    this.schedule();
  }
}
