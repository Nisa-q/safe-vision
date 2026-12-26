import { VideoCapture, type CapturedFrame } from './capture';

const delay = (ms: number) =>
  new Promise<void>((resolve) => setTimeout(resolve, ms));

function event(target: EventTarget, name: string): Promise<void> {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      target.removeEventListener(name, done);
      reject(new Error('EVENT_TIMEOUT'));
    }, 8000);
    function done() {
      clearTimeout(timer);
      resolve();
    }
    target.addEventListener(name, done, { once: true });
  });
}

async function seek(video: HTMLVideoElement, seconds: number): Promise<void> {
  if (video.currentTime === seconds) return;
  const ready = event(video, 'seeked');
  video.currentTime = seconds;
  await ready;
}

/** Invoked only by a visible research-page button, with the in-memory fixture. */
export async function runControlledChecks(
  video: HTMLVideoElement,
  fixtureSha256: string,
) {
  const results: Record<string, unknown>[] = [];
  let controller: VideoCapture | undefined;
  let count = 0;
  let generation = 0;
  const errors: string[] = [];
  const originalSource = video.src;
  const originalParent = video.parentNode!;
  const originalNext = video.nextSibling;
  const check = (condition: boolean, label: string) => {
    if (!condition) throw new Error(label);
  };
  try {
    check(
      typeof video.requestVideoFrameCallback === 'function',
      'RVFC_UNSUPPORTED',
    );
    for (const mode of ['auto', 'animation-frame'] as const) {
      for (let repeat = 1; repeat <= 3; repeat++) {
        video.pause();
        await seek(video, 0);
        const costs: number[] = [];
        const times: number[] = [];
        let callbacks = 0;
        let invalidFrames = 0;
        let coloredFrames = 0;
        let maxMediaClockDeltaSeconds = 0;
        let lastMediaTime = -1;
        let nonIncreasingTimestamps = 0;
        const sample = (frame: CapturedFrame) => {
          callbacks++;
          if (
            frame.width !== 320 ||
            frame.height !== 180 ||
            frame.pixels.data.length !== 320 * 180 * 4 ||
            frame.paused
          )
            invalidFrames++;
          if (frame.mediaTimeSeconds <= lastMediaTime)
            nonIncreasingTimestamps++;
          lastMediaTime = frame.mediaTimeSeconds;
          maxMediaClockDeltaSeconds = Math.max(
            maxMediaClockDeltaSeconds,
            Math.abs(video.currentTime - frame.mediaTimeSeconds),
          );
          const [r, , b] = frame.pixels.data;
          if ((r! > 200 && b! < 40) || (b! > 200 && r! < 40)) coloredFrames++;
          // Five callbacks warm up each mode; report only the remaining samples.
          if (callbacks > 5) {
            times.push(frame.captureTimeMs);
            costs.push(frame.processingMs);
          }
        };
        controller = new VideoCapture(
          video,
          sample,
          (error) => errors.push(error),
          mode,
        );
        controller.start();
        const ended = event(video, 'ended');
        await video.play();
        await ended;
        controller.stop();
        check(
          errors.length === 0 &&
            costs.length > 1 &&
            invalidFrames === 0 &&
            nonIncreasingTimestamps === 0 &&
            coloredFrames > 0,
          'CAPTURE_VALIDATION_FAILED',
        );
        const sorted = [...costs].sort((a, b) => a - b);
        const intervalMs = times.at(-1)! - times[0]!;
        results.push({
          mode,
          repeat,
          callbacks,
          warmupCallbacks: 5,
          samples: costs.length,
          intervalMs,
          callbackFps: ((costs.length - 1) * 1000) / intervalMs,
          processingMeanMs: costs.reduce((a, b) => a + b, 0) / costs.length,
          processingMedianMs: sorted[Math.floor(sorted.length / 2)],
          processingP95Ms: sorted[Math.ceil(sorted.length * 0.95) - 1],
          invalidFrames,
          nonIncreasingTimestamps,
          coloredFrames,
          maxMediaClockDeltaSeconds,
        });
      }
    }

    await seek(video, 0);
    controller = new VideoCapture(
      video,
      (frame) => {
        count++;
        generation = frame.generation;
      },
      (error) => errors.push(error),
    );
    controller.start();
    await video.play();
    await delay(500);
    check(count > 0, 'NO_INITIAL_FRAMES');
    video.pause();
    const beforePause = count;
    await delay(250);
    check(count === beforePause, 'PAUSE_DELIVERED_FRAME');
    await video.play();
    await delay(400);
    check(count > beforePause, 'RESUME_NO_FRAMES');
    const beforeSeekGeneration = generation;
    await seek(video, 0.5);
    await delay(400);
    check(generation > beforeSeekGeneration, 'SEEK_GENERATION_UNCHANGED');
    controller.stop();
    const beforeStop = count;
    await delay(200);
    check(count === beforeStop, 'STOP_DELIVERED_FRAME');
    controller.start();
    video.remove();
    await delay(50);
    check(errors.at(-1) === 'SOURCE_REMOVED', 'REMOVAL_NOT_DETECTED');
    originalParent.insertBefore(video, originalNext);
    controller.start();
    video.src = originalSource;
    video.load();
    await delay(100);
    check(errors.at(-1) === 'SOURCE_CHANGED', 'SOURCE_CHANGE_NOT_DETECTED');
    return {
      status: 'PASS',
      fixture: 'silent-geometric-v1',
      fixtureSha256,
      browser: navigator.userAgent,
      width: 320,
      height: 180,
      codec: 'vp8/webm',
      runs: results,
      lifecycle: {
        pause: 'PASS',
        resume: 'PASS',
        seek: 'PASS',
        stop: 'PASS',
        removal: 'PASS',
        sourceChange: 'PASS',
        errors,
      },
      corsBrowser: 'NOT RUN',
      onlineSource: 'NOT RUN',
    };
  } catch (error) {
    return {
      status: 'FAIL',
      reason: error instanceof Error ? error.message : 'CHECK_FAILED',
      runs: results,
      errors,
    };
  } finally {
    controller?.stop();
    video.pause();
    if (!video.isConnected) originalParent.insertBefore(video, originalNext);
  }
}
