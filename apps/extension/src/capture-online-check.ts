import { VideoCapture } from './capture';

/** Only the single source expressly authorized for M2-WP01 review completion. */
export const ONLINE_SOURCE = {
  id: 'commons-bumblebee-on-flowers',
  page: 'https://commons.wikimedia.org/wiki/File:Bumblebee_on_flowers.webm',
  url: 'https://upload.wikimedia.org/wikipedia/commons/0/04/Bumblebee_on_flowers.webm',
  license: 'CC0-1.0',
} as const;

export function runOnlineCheck(video: HTMLVideoElement, signal?: AbortSignal) {
  return new Promise<Record<string, unknown>>((resolve) => {
    let capture: VideoCapture | undefined;
    let settled = false;
    let frames = 0;
    let firstMediaTime: number | undefined;
    let lastMediaTime = -1;
    let width = 0;
    let height = 0;
    const times: number[] = [];
    const costs: number[] = [];
    const finish = (status: 'PASS' | 'FAIL' | 'BLOCKED', reason: string) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      video.removeEventListener('loadeddata', loaded);
      video.removeEventListener('error', mediaError);
      video.removeEventListener('ended', ended);
      signal?.removeEventListener('abort', aborted);
      capture?.stop();
      video.pause();
      const sorted = [...costs].sort((a, b) => a - b);
      const intervalMs = times.length > 1 ? times.at(-1)! - times[0]! : 0;
      resolve({
        check: 'permitted-online-video',
        status,
        reason,
        source: ONLINE_SOURCE.id,
        license: ONLINE_SOURCE.license,
        crossOrigin: video.crossOrigin,
        muted: video.muted,
        browser: navigator.userAgent,
        frames,
        samples: costs.length,
        warmupCallbacks: 5,
        width,
        height,
        firstMediaTime,
        lastMediaTime,
        timestampSource: 'mediaTime',
        intervalMs,
        callbackFps:
          intervalMs > 0 ? ((times.length - 1) * 1000) / intervalMs : null,
        processingMeanMs: costs.length
          ? costs.reduce((a, b) => a + b, 0) / costs.length
          : null,
        processingP95Ms: sorted.length
          ? sorted[Math.ceil(sorted.length * 0.95) - 1]
          : null,
      });
    };
    const timer = setTimeout(
      () => finish(frames ? 'FAIL' : 'BLOCKED', 'CAPTURE_TIMEOUT'),
      16000,
    );
    const mediaError = () => finish('BLOCKED', 'MEDIA_OR_CORS_UNAVAILABLE');
    const ended = () => finish('FAIL', 'INSUFFICIENT_SAMPLES');
    const aborted = () => finish('BLOCKED', 'CANCELLED');
    const loaded = () => {
      if (typeof video.requestVideoFrameCallback !== 'function')
        return finish('BLOCKED', 'RVFC_UNSUPPORTED');
      capture = new VideoCapture(
        video,
        (frame) => {
          if (
            frame.timestampSource !== 'mediaTime' ||
            frame.mediaTimeSeconds <= lastMediaTime ||
            frame.paused ||
            frame.width !== 1920 ||
            frame.height !== 1080 ||
            frame.pixels.data.length !== frame.width * frame.height * 4
          )
            return finish('FAIL', 'INVALID_FRAME_METADATA');
          frames++;
          firstMediaTime ??= frame.mediaTimeSeconds;
          lastMediaTime = frame.mediaTimeSeconds;
          width = frame.width;
          height = frame.height;
          if (frames > 5) {
            times.push(frame.captureTimeMs);
            costs.push(frame.processingMs);
          }
          if (costs.length === 30) finish('PASS', 'NORMAL_HTML5_CORS_CAPTURE');
        },
        (error) =>
          finish(
            error === 'CANVAS_BLOCKED' || error === 'PROTECTED_CONTENT'
              ? 'BLOCKED'
              : 'FAIL',
            error,
          ),
      );
      capture.start();
      if (!settled)
        void video
          .play()
          .catch(() => finish('BLOCKED', 'PLAYBACK_UNAVAILABLE'));
    };
    video.addEventListener('loadeddata', loaded, { once: true });
    video.addEventListener('error', mediaError, { once: true });
    video.addEventListener('ended', ended, { once: true });
    signal?.addEventListener('abort', aborted, { once: true });
    if (signal?.aborted) return aborted();
    video.muted = true;
    video.crossOrigin = 'anonymous';
    video.src = ONLINE_SOURCE.url;
    video.load();
  });
}
