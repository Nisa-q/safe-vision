import { ControlledPlayer, allowedFixture } from './controlled-player';
import type { MessageListener } from './chrome-api';
import type { EngineConfig } from './frame-transport';

const scope = globalThis as typeof globalThis & {
  safeVisionDemo?: { dispose: () => void };
  safeVisionEngine?: EngineConfig | null;
};
scope.safeVisionDemo?.dispose();
if (
  allowedFixture(location.href) &&
  window.top === window &&
  chrome.runtime.id
) {
  const video = document.querySelector<HTMLVideoElement>('video#source');
  const shell = document.querySelector<HTMLElement>('#video-shell');
  const output =
    document.querySelector<HTMLTextAreaElement>('#extension-result');
  const controls = document.querySelector<HTMLElement>('#extension-controls');
  if (video && shell && output && controls) {
    // Preserve an explicitly requested engine even if it expired after popup validation.
    // FrameTransport validates during start; its failure must block, not use local fallback.
    const engine = scope.safeVisionEngine ?? undefined;
    delete scope.safeVisionEngine;
    const player = new ControlledPlayer(video, shell, output, engine);
    let runtimeWatch: ReturnType<typeof setInterval> | undefined;
    const start = () => {
      try {
        player.start();
        if (player.snapshot().phase !== 'RUNNING') return;
        void video.play().catch(() => player.block('PLAYBACK_UNAVAILABLE'));
        clearInterval(runtimeWatch);
        runtimeWatch = setInterval(() => {
          if (!chrome.runtime.id) player.block('EXTENSION_UNAVAILABLE');
          if (player.snapshot().phase !== 'RUNNING')
            clearInterval(runtimeWatch);
        }, 500);
      } catch {
        if (player.snapshot().phase === 'RUNNING')
          player.block('STARTUP_UNAVAILABLE');
        else
          output.value = 'BLOCKED: FIXTURE_NOT_READY. Protection unavailable.';
      }
    };
    const listener: MessageListener = (message, sender, respond) => {
      if (
        !chrome.runtime.id ||
        sender.id !== chrome.runtime.id ||
        sender.tab ||
        typeof message !== 'object' ||
        message === null ||
        !('type' in message)
      )
        return;
      if (message.type === 'SV_DEMO_STOP') player.stop();
      else if (message.type !== 'SV_DEMO_STATUS') return;
      respond(player.snapshot());
      return false;
    };
    controls.replaceChildren();
    const button = (text: string, action: () => void) => {
      const element = document.createElement('button');
      element.textContent = text;
      element.addEventListener('click', action);
      controls.append(element);
    };
    button('Pause / resume research input', () => player.togglePlayback());
    button('Seek VOD to 0.5s', () => player.seek());
    button('Fullscreen controlled output', () => {
      void shell
        .requestFullscreen()
        .catch(() => player.block('FULLSCREEN_UNAVAILABLE'));
    });
    button('Stop research capture', () => player.stop());
    button('Restart research capture', () => {
      player.stop();
      start();
    });
    if (engine)
      for (const method of ['http', 'websocket'] as const) {
        button('Restart engine ' + method, () => {
          player.stop();
          engine.method = method;
          start();
        });
      }
    chrome.runtime.onMessage.addListener(listener);
    scope.safeVisionDemo = {
      dispose: () => {
        player.stop();
        clearInterval(runtimeWatch);
        chrome.runtime.onMessage.removeListener(listener);
        controls.replaceChildren();
        window.removeEventListener('pagehide', onHide);
      },
    };
    start();
    function onHide() {
      scope.safeVisionDemo?.dispose();
    }
    window.addEventListener('pagehide', onHide, { once: true });
  }
}
