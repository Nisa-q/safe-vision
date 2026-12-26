import { VideoCapture, findVideos, type CapturedFrame } from './capture';
import { runControlledChecks } from './capture-browser-checks';

const video = findVideos()[0]!;
const output = document.querySelector<HTMLTextAreaElement>('#result')!;
let capture: VideoCapture | undefined;
let objectUrl: string | undefined;
let cleanupFixture: (() => void) | undefined;
let frames = 0;
let costs: number[] = [];
let first = 0;
let last = 0;
let fixtureSha256 = '';
let busy = false;
let fixtureSequence = 0;
let cleanupCors: (() => void) | undefined;
const buttons = ['auto', 'fallback', 'checks'].map(
  (id) => document.getElementById(id) as HTMLButtonElement,
);
const fixtureButton = document.querySelector<HTMLButtonElement>('#fixture')!;
const corsButton = document.querySelector<HTMLButtonElement>('#cors')!;
const stopButton = document.querySelector<HTMLButtonElement>('#stop')!;
function ready(enabled: boolean): void {
  buttons.forEach((button) => {
    button.disabled = !enabled || busy;
  });
}
ready(false);
video.addEventListener('loadeddata', () => ready(true));
function setBusy(value: boolean): void {
  busy = value;
  fixtureButton.disabled = corsButton.disabled = stopButton.disabled = value;
  ready(video.readyState >= 2);
}

function report(frame: CapturedFrame): void {
  frames++;
  if (frames === 1) first = frame.captureTimeMs;
  last = frame.captureTimeMs;
  // Bounded metrics only; never retain pixels.
  if (costs.length < 10000) costs.push(frame.processingMs);
  const sorted = [...costs].sort((a, b) => a - b);
  output.value = JSON.stringify(
    {
      fixture: 'silent-geometric-v1',
      userAgent: navigator.userAgent,
      frames,
      intervalMs: last - first,
      fps: frames > 1 ? ((frames - 1) * 1000) / (last - first) : null,
      processingMeanMs: costs.reduce((a, b) => a + b, 0) / costs.length,
      processingP95Ms: sorted[Math.ceil(sorted.length * 0.95) - 1],
      mediaTimeSeconds: frame.mediaTimeSeconds,
      timestampSource: frame.timestampSource,
      width: frame.width,
      height: frame.height,
      generation: frame.generation,
      paused: frame.paused,
      playbackRate: frame.playbackRate,
      pixelBytes: frame.pixels.data.length,
    },
    null,
    2,
  );
}

function start(mode: 'auto' | 'animation-frame'): void {
  capture?.stop();
  frames = 0;
  costs = [];
  capture = new VideoCapture(
    video,
    report,
    (error) => {
      output.value = `Stopped: ${error}`;
    },
    mode,
  );
  capture.start();
}

document.querySelector('#auto')!.addEventListener('click', () => start('auto'));
document
  .querySelector('#fallback')!
  .addEventListener('click', () => start('animation-frame'));
document
  .querySelector('#stop')!
  .addEventListener('click', () => capture?.stop());
document.querySelector('#checks')!.addEventListener('click', async () => {
  if (!fixtureSha256 || video.currentSrc !== objectUrl) {
    output.value =
      'Create a new synthetic fixture before running controlled checks.';
    return;
  }
  capture?.stop();
  setBusy(true);
  output.value = 'Running six controlled capture trials and lifecycle checks…';
  const result = await runControlledChecks(video, fixtureSha256);
  output.value = JSON.stringify(result, null, 2);
  setBusy(false);
});

document.querySelector('#cors')!.addEventListener('click', async () => {
  capture?.stop();
  cleanupCors?.();
  if (
    location.protocol !== 'http:' ||
    !['127.0.0.1', 'localhost'].includes(location.hostname)
  ) {
    output.value = 'CORS check requires the documented loopback test server.';
    return;
  }
  setBusy(true);
  let delivered = 0;
  const alternate = new URL('/cors-fixture.webm', location.href);
  alternate.hostname =
    location.hostname === '127.0.0.1' ? 'localhost' : '127.0.0.1';
  const timeout = setTimeout(() => {
    cleanupCors?.();
    output.value =
      'CORS check NOT RUN: local fixture unavailable or no decoded frame.';
  }, 8000);
  const loaded = async () => {
    capture = new VideoCapture(
      video,
      () => {
        delivered++;
      },
      (error) => {
        cleanupCors?.();
        output.value = JSON.stringify(
          {
            check: 'cross-origin-video-canvas',
            status:
              error === 'CANVAS_BLOCKED' && delivered === 0 ? 'PASS' : 'FAIL',
            error,
            deliveredFrames: delivered,
            browser: navigator.userAgent,
          },
          null,
          2,
        );
      },
    );
    capture.start();
    try {
      await video.play();
    } catch {
      cleanupCors?.();
      output.value = 'CORS check NOT RUN: playback unavailable.';
    }
  };
  cleanupCors = () => {
    clearTimeout(timeout);
    video.removeEventListener('loadeddata', loaded);
    capture?.stop();
    video.pause();
    setBusy(false);
    cleanupCors = undefined;
  };
  video.addEventListener('loadeddata', loaded, { once: true });
  video.removeAttribute('crossorigin');
  video.src = alternate.href;
  video.load();
});

fixtureButton.addEventListener('click', () => {
  const sequence = ++fixtureSequence;
  cleanupCors?.();
  ready(false);
  capture?.stop();
  cleanupFixture?.();
  if (objectUrl) URL.revokeObjectURL(objectUrl);
  output.value = 'Generating 4-second silent geometric fixture in memory…';
  const canvas = document.createElement('canvas');
  canvas.width = 320;
  canvas.height = 180;
  const context = canvas.getContext('2d')!;
  const stream = canvas.captureStream(20);
  if (!MediaRecorder.isTypeSupported('video/webm;codecs=vp8')) {
    stream.getTracks().forEach((track) => track.stop());
    output.value = 'Fixture codec unsupported';
    return;
  }
  const recorder = new MediaRecorder(stream, {
    mimeType: 'video/webm;codecs=vp8',
  });
  const chunks: Blob[] = [];
  recorder.ondataavailable = (event) => chunks.push(event.data);
  let tick = 0;
  const timer = window.setInterval(() => {
    context.fillStyle = tick % 2 ? '#ff0000' : '#0000ff';
    context.fillRect(0, 0, 320, 180);
    context.fillStyle = '#ffffff';
    context.fillRect((tick * 4) % 300, 60, 20, 20);
    tick++;
    if (tick === 80) recorder.stop();
  }, 50);
  cleanupFixture = () => {
    clearInterval(timer);
    recorder.onstop = null;
    if (recorder.state !== 'inactive') recorder.stop();
    stream.getTracks().forEach((track) => track.stop());
  };
  recorder.onstop = async () => {
    clearInterval(timer);
    stream.getTracks().forEach((track) => track.stop());
    const blob = new Blob(chunks, { type: recorder.mimeType });
    const digest = await crypto.subtle.digest(
      'SHA-256',
      await blob.arrayBuffer(),
    );
    if (sequence !== fixtureSequence) return;
    fixtureSha256 = Array.from(new Uint8Array(digest), (byte) =>
      byte.toString(16).padStart(2, '0'),
    ).join('');
    objectUrl = URL.createObjectURL(blob);
    video.src = objectUrl;
    video.load();
    output.value =
      'Fixture ready. Start capture, then press Play. No upload or disk write.';
  };
  recorder.start();
});

window.addEventListener('pagehide', () => {
  fixtureSequence++;
  cleanupCors?.();
  capture?.stop();
  cleanupFixture?.();
  video.removeAttribute('src');
  video.load();
  if (objectUrl) URL.revokeObjectURL(objectUrl);
});
