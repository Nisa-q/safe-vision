import { VideoCapture, type CaptureError } from './capture';

export interface CorsCheckResult {
  check: 'cross-origin-video-canvas';
  status: 'PASS' | 'FAIL' | 'NOT RUN';
  reason: string;
  error?: CaptureError;
  deliveredFrames: number;
  decodedFrameReady: boolean;
}

/** A test of expected denial, never an alternate way to read blocked content. */
export function runCorsCheck(
  video: HTMLVideoElement,
  source: string,
  signal?: AbortSignal,
): Promise<CorsCheckResult> {
  return new Promise((resolve) => {
    let capture: VideoCapture | undefined;
    let settled = false;
    let deliveredFrames = 0;
    let decodedFrameReady = false;
    const finish = (
      status: CorsCheckResult['status'],
      reason: string,
      error?: CaptureError,
    ) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      video.removeEventListener('loadeddata', loaded);
      video.removeEventListener('error', mediaError);
      signal?.removeEventListener('abort', aborted);
      capture?.stop();
      video.pause();
      resolve({
        check: 'cross-origin-video-canvas',
        status,
        reason,
        error,
        deliveredFrames,
        decodedFrameReady,
      });
    };
    const timer = setTimeout(() => {
      // A delivered frame or a decoded source without the expected rejection
      // must not be hidden as an unavailable fixture.
      finish(
        deliveredFrames > 0 || decodedFrameReady ? 'FAIL' : 'NOT RUN',
        decodedFrameReady ? 'EXPECTED_DENIAL_MISSING' : 'NO_DECODED_FRAME',
      );
    }, 8000);
    const mediaError = () =>
      finish(decodedFrameReady ? 'FAIL' : 'NOT RUN', 'MEDIA_UNAVAILABLE');
    const aborted = () =>
      finish(deliveredFrames > 0 ? 'FAIL' : 'NOT RUN', 'CANCELLED');
    const loaded = () => {
      decodedFrameReady = true;
      capture = new VideoCapture(
        video,
        () => {
          deliveredFrames++;
          finish('FAIL', 'UNEXPECTED_FRAME_DELIVERED');
        },
        (error) => {
          finish(
            error === 'CANVAS_BLOCKED' && deliveredFrames === 0
              ? 'PASS'
              : 'FAIL',
            error === 'CANVAS_BLOCKED'
              ? 'EXPECTED_CANVAS_DENIAL'
              : 'CAPTURE_ERROR',
            error,
          );
        },
      );
      capture.start();
      if (!settled) {
        void video
          .play()
          .catch(() =>
            finish(
              deliveredFrames > 0 ? 'FAIL' : 'NOT RUN',
              'PLAYBACK_UNAVAILABLE',
            ),
          );
      }
    };
    video.addEventListener('loadeddata', loaded, { once: true });
    video.addEventListener('error', mediaError, { once: true });
    signal?.addEventListener('abort', aborted, { once: true });
    if (signal?.aborted) return aborted();
    video.removeAttribute('crossorigin');
    video.src = source;
    video.load();
  });
}
