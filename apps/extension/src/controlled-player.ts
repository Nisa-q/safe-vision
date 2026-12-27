import { VideoCapture, type CapturedFrame } from './capture';
import { FrameTransport, type EngineConfig } from './frame-transport';

export function allowedFixture(url: string): boolean {
  try {
    const parsed = new URL(url);
    return (
      parsed.protocol === 'http:' &&
      ['127.0.0.1', 'localhost'].includes(parsed.hostname) &&
      parsed.port === '8767' &&
      parsed.pathname === '/controlled-fixture.html' &&
      !parsed.search &&
      !parsed.hash &&
      !parsed.username &&
      !parsed.password
    );
  } catch {
    return false;
  }
}

/** CSS object-fit:contain content coordinates; not a screen/tab capture crop. */
export function contentGeometry(
  rect: Pick<DOMRect, 'x' | 'y' | 'width' | 'height'>,
  width: number,
  height: number,
  dpr: number,
) {
  if (
    ![rect.x, rect.y, rect.width, rect.height, width, height, dpr].every(
      Number.isFinite,
    ) ||
    rect.width <= 0 ||
    rect.height <= 0 ||
    width <= 0 ||
    height <= 0 ||
    dpr <= 0
  )
    throw new Error('INVALID_GEOMETRY');
  const scale = Math.min(rect.width / width, rect.height / height);
  const css = {
    x: rect.x + (rect.width - width * scale) / 2,
    y: rect.y + (rect.height - height * scale) / 2,
    width: width * scale,
    height: height * scale,
  };
  return {
    css,
    physical: {
      x: Math.floor(css.x * dpr),
      y: Math.floor(css.y * dpr),
      width: Math.ceil((css.x + css.width) * dpr) - Math.floor(css.x * dpr),
      height: Math.ceil((css.y + css.height) * dpr) - Math.floor(css.y * dpr),
    },
    dpr,
  };
}

/** Deterministic monochrome inversion on a private capture copy, never AI filtering. */
export function transformFixture(pixels: ImageData): void {
  const p = pixels.data;
  for (let i = 0; i < p.length; i += 4) {
    const value = 255 - Math.round((p[i]! + p[i + 1]! + p[i + 2]!) / 3);
    p[i] = p[i + 1] = p[i + 2] = value;
    p[i + 3] = 255;
  }
}

export class ControlledPlayer {
  readonly canvas = document.createElement('canvas');
  readonly cover = document.createElement('div');
  private readonly context = this.canvas.getContext('2d');
  private readonly capture: VideoCapture;
  private phase: 'RUNNING' | 'BLOCKED' | 'STOPPED' = 'STOPPED';
  private reason = 'NOT_STARTED';
  private frames = 0;
  private firstMs = 0;
  private lastMs = 0;
  private lastFrameAt = 0;
  private costs: number[] = [];
  private mediaTimeSeconds = 0;
  private generation = 0;
  private geometry: ReturnType<typeof contentGeometry> | undefined;
  private timer: number | undefined;
  private observer: MutationObserver | undefined;
  private readonly listeners: [EventTarget, string, EventListener][] = [];
  private originalFilter = '';
  private originalPriority = '';
  private originalControls = false;
  private originalPip = false;
  private originalRemote = false;
  private startedAt = 0;
  private lastActualFrameAt: number | undefined;
  private maxFrameGapMs = 0;
  private readonly eventCounts: Record<string, number> = {};
  private events: {
    event: string;
    elapsedMs: number;
    paused: boolean;
    seeking: boolean;
    ended: boolean;
    readyState: number;
    visibility: string;
    focused: boolean;
  }[] = [];
  private failureState: ReturnType<ControlledPlayer['diagnostics']> | undefined;
  private outputState: 'neutral' | 'transformed' | 'released' = 'released';
  private transport: FrameTransport | undefined;
  private transportGeneration = 0;

  constructor(
    private readonly video: HTMLVideoElement,
    private readonly shell: HTMLElement,
    private readonly output: HTMLTextAreaElement,
    private readonly engine?: EngineConfig,
  ) {
    this.capture = new VideoCapture(
      video,
      (frame) => this.consume(frame),
      (error) => this.block(error),
    );
  }

  start(): void {
    if (this.phase !== 'STOPPED') return;
    if (
      !this.context ||
      !this.video.isConnected ||
      !this.shell.contains(this.video) ||
      this.video.readyState < 2
    )
      throw new Error('FIXTURE_NOT_READY');
    this.originalFilter = this.video.style.getPropertyValue('filter');
    this.originalPriority = this.video.style.getPropertyPriority('filter');
    this.originalControls = this.video.controls;
    this.originalPip = this.video.disablePictureInPicture;
    this.originalRemote = this.video.disableRemotePlayback;
    this.phase = 'RUNNING';
    this.reason = 'RESEARCH_ONLY';
    this.startedAt = performance.now();
    this.lastActualFrameAt = undefined;
    this.maxFrameGapMs = 0;
    this.events = [];
    for (const key of Object.keys(this.eventCounts))
      delete this.eventCounts[key];
    this.failureState = undefined;
    this.frames = 0;
    this.firstMs = this.lastMs = 0;
    this.costs = [];
    this.geometry = undefined;
    this.mediaTimeSeconds = this.generation = 0;
    this.video.muted = true;
    this.video.controls = false;
    this.video.disablePictureInPicture = true;
    this.video.disableRemotePlayback = true;
    this.video.style.setProperty('filter', 'brightness(0)', 'important');
    this.cover.dataset.safevision = 'research-cover';
    this.cover.style.cssText =
      'position:absolute;inset:0;z-index:2147483647;background:#111;pointer-events:none;';
    this.canvas.style.cssText =
      'width:100%;height:100%;object-fit:contain;background:#111;display:block;';
    this.cover.append(this.canvas);
    this.shell.append(this.cover);
    this.neutral();
    const listen = (
      target: EventTarget,
      name: string,
      handler: EventListener,
    ) => {
      target.addEventListener(name, handler);
      this.listeners.push([target, name, handler]);
    };
    for (const event of [
      'play',
      'playing',
      'pause',
      'seeking',
      'seeked',
      'ended',
      'waiting',
      'stalled',
      'loadeddata',
      'emptied',
    ])
      listen(this.video, event, () => this.record(event));
    listen(document, 'visibilitychange', () => this.record('visibilitychange'));
    listen(window, 'focus', () => this.record('focus'));
    listen(window, 'blur', () => this.record('blur'));
    this.record('start');
    listen(this.video, 'seeking', () => this.neutral());
    listen(this.video, 'seeking', () => this.transport?.invalidate());
    listen(this.video, 'pause', () => this.transport?.invalidate());
    for (const event of ['playing', 'seeked'])
      listen(this.video, event, () => {
        this.lastFrameAt = performance.now();
      });
    listen(this.video, 'volumechange', () => {
      if (!this.video.muted) this.block('AUDIO_UNMUTED');
    });
    listen(this.video, 'enterpictureinpicture', () =>
      this.block('PICTURE_IN_PICTURE_UNSUPPORTED'),
    );
    listen(document, 'fullscreenchange', () => {
      if (
        document.fullscreenElement &&
        document.fullscreenElement !== this.shell
      )
        this.block('SOURCE_FULLSCREEN_UNSUPPORTED');
    });
    listen(window, 'pagehide', () => this.stop());
    this.lastFrameAt = performance.now();
    this.timer = window.setInterval(() => {
      if (this.phase !== 'RUNNING') return;
      if (!this.guard()) return;
      if (
        !this.video.paused &&
        !this.video.seeking &&
        performance.now() - this.lastFrameAt > 2000
      )
        this.block('FRAME_TIMEOUT');
      else this.publish();
    }, 250);
    this.observer = new MutationObserver(() => {
      if (this.phase === 'RUNNING') this.guard();
    });
    this.observer.observe(document, {
      subtree: true,
      childList: true,
      attributes: true,
      attributeFilter: ['style', 'controls', 'src'],
    });
    this.transportGeneration = 0;
    this.transport = this.engine
      ? new FrameTransport(
          this.engine,
          (frame) => {
            if (
              this.phase === 'RUNNING' &&
              !this.video.paused &&
              !this.video.seeking &&
              frame.generation === this.capture.diagnostics().generation
            )
              this.render(frame, true);
          },
          () => this.block('ENGINE_UNAVAILABLE'),
        )
      : undefined;
    this.capture.start();
    this.publish();
  }

  private guard(): boolean {
    if (
      !this.video.isConnected ||
      !this.shell.isConnected ||
      !this.cover.isConnected ||
      this.cover.parentNode !== this.shell ||
      !this.cover.contains(this.canvas) ||
      !this.shell.contains(this.video) ||
      this.shell.querySelectorAll('video').length !== 1 ||
      this.video.controls ||
      this.video.style.getPropertyValue('filter') !== 'brightness(0)' ||
      this.video.style.getPropertyPriority('filter') !== 'important'
    ) {
      this.block('RAW_CONCEALMENT_LOST');
      return false;
    }
    return true;
  }

  private consume(frame: CapturedFrame): void {
    if (!this.transport) return this.render(frame);
    if (this.phase !== 'RUNNING' || !this.guard()) return;
    if (this.transportGeneration !== frame.generation) {
      this.transport.invalidate();
      this.neutral();
      this.transportGeneration = frame.generation;
    }
    this.transport.offer(
      frame,
      this.video.currentTime * 1000,
      this.video.srcObject ? 2 : 1,
    );
  }

  private render(frame: CapturedFrame, processed = false): void {
    if (this.phase !== 'RUNNING' || !this.guard()) return;
    this.video.muted = true;
    const rect = this.video.getBoundingClientRect();
    this.geometry = contentGeometry(
      rect,
      frame.width,
      frame.height,
      window.devicePixelRatio,
    );
    if (
      this.canvas.width !== frame.width ||
      this.canvas.height !== frame.height
    ) {
      this.canvas.width = frame.width;
      this.canvas.height = frame.height;
    }
    if (!processed) transformFixture(frame.pixels);
    this.context!.putImageData(frame.pixels, 0, 0);
    this.outputState = 'transformed';
    const now = performance.now();
    if (this.lastActualFrameAt !== undefined)
      this.maxFrameGapMs = Math.max(
        this.maxFrameGapMs,
        now - this.lastActualFrameAt,
      );
    this.lastActualFrameAt = now;
    this.frames++;
    if (this.frames === 1) this.firstMs = frame.captureTimeMs;
    this.lastMs = frame.captureTimeMs;
    this.lastFrameAt = performance.now();
    this.mediaTimeSeconds = frame.mediaTimeSeconds;
    this.generation = frame.generation;
    if (this.costs.length < 300)
      this.costs.push(performance.now() - frame.captureTimeMs);
    if (this.frames % 10 === 0) this.publish();
  }

  private neutral(): void {
    this.outputState = 'neutral';
    this.canvas.width = 320;
    this.canvas.height = 180;
    if (!this.context) return;
    this.context.fillStyle = '#111';
    this.context.fillRect(0, 0, 320, 180);
    this.context.fillStyle = '#fff';
    this.context.fillText('Research output unavailable', 15, 90);
  }

  block(reason: string): void {
    if (this.phase !== 'RUNNING') return;
    this.record('block');
    this.failureState = this.diagnostics();
    this.transport?.close();
    this.phase = 'BLOCKED';
    this.reason = reason;
    this.capture.stop();
    this.video.pause();
    this.video.muted = true;
    this.video.style.setProperty('filter', 'brightness(0)', 'important');
    if (this.shell.isConnected && this.cover.parentNode !== this.shell)
      this.shell.append(this.cover);
    this.neutral();
    this.releaseWatchers();
    this.publish();
  }

  stop(): void {
    if (this.phase === 'STOPPED') return;
    this.transport?.close();
    this.capture.stop();
    this.releaseWatchers();
    this.video.pause();
    this.video.muted = true;
    this.cover.remove();
    this.video.style.setProperty(
      'filter',
      this.originalFilter,
      this.originalPriority,
    );
    this.video.controls = this.originalControls;
    this.video.disablePictureInPicture = this.originalPip;
    this.video.disableRemotePlayback = this.originalRemote;
    this.canvas.width = this.canvas.height = 0;
    this.outputState = 'released';
    this.phase = 'STOPPED';
    this.reason = 'EXPLICIT_EXIT_UNPROTECTED';
    this.publish();
  }

  togglePlayback(): void {
    if (this.phase !== 'RUNNING') return;
    if (this.video.paused)
      void this.video.play().catch(() => this.block('PLAYBACK_UNAVAILABLE'));
    else this.video.pause();
  }

  seek(): void {
    if (this.phase !== 'RUNNING' || this.video.srcObject) return;
    this.neutral();
    this.video.currentTime = 0.5;
  }

  private releaseWatchers(): void {
    if (this.timer !== undefined) clearInterval(this.timer);
    this.timer = undefined;
    this.observer?.disconnect();
    this.observer = undefined;
    for (const [target, name, handler] of this.listeners)
      target.removeEventListener(name, handler);
    this.listeners.length = 0;
  }

  private record(event: string): void {
    this.eventCounts[event] = (this.eventCounts[event] ?? 0) + 1;
    this.events.push({
      event,
      elapsedMs: performance.now() - this.startedAt,
      paused: this.video.paused,
      seeking: this.video.seeking,
      ended: this.video.ended,
      readyState: this.video.readyState,
      visibility: document.visibilityState,
      focused: document.hasFocus(),
    });
    if (this.events.length > 16) this.events.shift();
  }

  private diagnostics() {
    const now = performance.now();
    return {
      elapsedMs: now - this.startedAt,
      visibility: document.visibilityState,
      focused: document.hasFocus(),
      paused: this.video.paused,
      seeking: this.video.seeking,
      ended: this.video.ended,
      readyState: this.video.readyState,
      networkState: this.video.networkState,
      sourceTimeSeconds: this.video.currentTime,
      durationSeconds: Number.isFinite(this.video.duration)
        ? this.video.duration
        : null,
      loop: this.video.loop,
      playbackRate: this.video.playbackRate,
      actualFrameAgeMs:
        this.lastActualFrameAt === undefined
          ? null
          : now - this.lastActualFrameAt,
      watchdogAgeMs: now - this.lastFrameAt,
      watchdogLimitMs: 2000,
      maxFrameGapMs: this.maxFrameGapMs,
      callback: this.capture.diagnostics(),
      eventCounts: { ...this.eventCounts },
      events: this.events.map((e) => ({ ...e })),
    };
  }

  snapshot() {
    const sorted = [...this.costs].sort((a, b) => a - b);
    return {
      version: 1,
      buildTag: 'wp03-transport-v1',
      phase: this.phase,
      reason: this.reason,
      protectionAvailable: false,
      captureInput: 'HTMLVideoElement',
      output: 'HTMLCanvasElement',
      transform: this.engine ? 'opencv-gray-invert-v1' : 'monochrome-invert-v1',
      transport: this.transport?.snapshot(),
      frames: this.frames,
      intervalMs: this.lastMs - this.firstMs,
      callbackFps:
        this.frames > 1 && this.lastMs > this.firstMs
          ? ((this.frames - 1) * 1000) / (this.lastMs - this.firstMs)
          : null,
      captureToCanvasMeanMs: this.costs.length
        ? this.costs.reduce((a, b) => a + b, 0) / this.costs.length
        : null,
      captureToCanvasP95Ms: sorted.length
        ? sorted[Math.ceil(sorted.length * 0.95) - 1]
        : null,
      timing: this.video.srcObject ? 'live-no-forward-seek' : 'vod',
      mediaTimeSeconds: this.mediaTimeSeconds,
      generation: this.generation,
      resolution: {
        width: this.video.videoWidth,
        height: this.video.videoHeight,
      },
      geometry: this.geometry,
      paused: this.video.paused,
      muted: this.video.muted,
      sourceBlackened:
        this.video.style.getPropertyValue('filter') === 'brightness(0)',
      coverConnected: this.cover.isConnected,
      fullscreen: document.fullscreenElement === this.shell,
      processedOutputRecaptured: false,
      outputState: this.outputState,
      diagnostics: this.failureState ? undefined : this.diagnostics(),
      failureState: this.failureState,
    };
  }

  private publish(): void {
    this.output.value = JSON.stringify(this.snapshot(), null, 2);
  }
}
