const source = document.querySelector<HTMLVideoElement>('#source')!;
const fixtureState = document.querySelector<HTMLElement>('#fixture-state')!;
let release: (() => void) | undefined;
let objectUrl: string | undefined;
let serial = 0;
function generate(live: boolean): void {
  const current = ++serial;
  release?.();
  source.pause();
  source.srcObject = null;
  if (objectUrl) URL.revokeObjectURL(objectUrl);
  const canvas = document.createElement('canvas');
  canvas.width = 320;
  canvas.height = 180;
  const context = canvas.getContext('2d')!;
  let tick = 0;
  const draw = () => {
    context.fillStyle = tick % 2 ? '#ff0000' : '#0000ff';
    context.fillRect(0, 0, 320, 180);
    context.fillStyle = '#fff';
    context.fillRect((tick * 5) % 300, 50, 20, 20);
    tick++;
  };
  draw();
  const stream = canvas.captureStream(20);
  const recorder =
    !live && MediaRecorder.isTypeSupported('video/webm;codecs=vp8')
      ? new MediaRecorder(stream, { mimeType: 'video/webm;codecs=vp8' })
      : undefined;
  const chunks: Blob[] = [];
  const timer = setInterval(() => {
    draw();
    if (!live && tick === 81) recorder?.stop();
  }, 50);
  release = () => {
    clearInterval(timer);
    if (recorder) {
      recorder.onstop = null;
      if (recorder.state !== 'inactive') recorder.stop();
    }
    stream.getTracks().forEach((track) => track.stop());
  };
  fixtureState.textContent = live
    ? 'Live-like stream ready. Open extension popup to start. No forward seek.'
    : 'Generating four-second VOD in memory…';
  if (live) {
    source.srcObject = stream;
    source.muted = true;
    void source.play();
    return;
  }
  if (!recorder) {
    release();
    fixtureState.textContent = 'Fixture codec unsupported';
    return;
  }
  recorder.ondataavailable = (event) => chunks.push(event.data);
  recorder.onstop = () => {
    clearInterval(timer);
    stream.getTracks().forEach((track) => track.stop());
    if (current !== serial) return;
    objectUrl = URL.createObjectURL(new Blob(chunks, { type: 'video/webm' }));
    source.src = objectUrl;
    source.loop = true;
    source.muted = true;
    source.load();
    fixtureState.textContent =
      'VOD ready. Open loaded SafeVision popup → Start controlled demo. Source loops; seek supported.';
  };
  recorder.start();
}
document
  .querySelector('#vod')!
  .addEventListener('click', () => generate(false));
document
  .querySelector('#live')!
  .addEventListener('click', () => generate(true));
document.querySelector('#resize')!.addEventListener('click', () => {
  const shell = document.getElementById('video-shell')!;
  shell.style.width = shell.style.width === '480px' ? '640px' : '480px';
});
document
  .querySelector('#remove')!
  .addEventListener('click', () => source.remove());
window.addEventListener('pagehide', () => {
  serial++;
  release?.();
  if (objectUrl) URL.revokeObjectURL(objectUrl);
});
