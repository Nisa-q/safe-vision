// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest';
import { setupCaptureActions } from '../src/popup';
import type { ChromeApi } from '../src/chrome-api';

afterEach(() => vi.restoreAllMocks());
async function action(url: string, failure = false) {
  document.body.innerHTML =
    '<button id="capture-start">Start</button><button id="capture-stop">Stop</button><pre id="capture-result"></pre>';
  const query = vi.fn().mockResolvedValue([{ id: 7, url }]);
  const executeScript = failure
    ? vi.fn().mockRejectedValue(new Error('private source'))
    : vi.fn().mockResolvedValue([]);
  const sendMessage = vi.fn().mockResolvedValue({
    version: 1,
    phase: 'RUNNING',
    protectionAvailable: false,
  });
  const api = {
    tabs: { query, sendMessage },
    scripting: { executeScript },
  } as unknown as ChromeApi;
  setupCaptureActions(document, api);
  document.querySelector<HTMLButtonElement>('#capture-start')!.click();
  await vi.waitFor(() => expect(query).toHaveBeenCalled());
  await vi.waitFor(() =>
    expect(
      document.querySelector('#capture-result')?.textContent,
    ).not.toContain('Starting'),
  );
  return { executeScript, sendMessage };
}
describe('explicit popup capture boundary', () => {
  it('requires the fixed owned page and never injects into a general video platform', async () => {
    const api = await action('https://youtube.com/watch?v=fixture');
    expect(api.executeScript).not.toHaveBeenCalled();
    expect(api.sendMessage).not.toHaveBeenCalled();
  });
  it('injects only bundled code into isolated top frame after the explicit click', async () => {
    const api = await action('http://127.0.0.1:8767/controlled-fixture.html');
    expect(api.executeScript).toHaveBeenCalledWith({
      target: { tabId: 7, frameIds: [0] },
      files: ['controlled-entry.js'],
      world: 'ISOLATED',
    });
    expect(api.sendMessage).toHaveBeenCalledWith(
      7,
      { type: 'SV_DEMO_STATUS' },
      { frameId: 0 },
    );
  });
  it('shows unavailable on permission/API failure without leaking exception details', async () => {
    await action('http://127.0.0.1:8767/controlled-fixture.html', true);
    const text = document.querySelector('#capture-result')!.textContent;
    expect(text).toContain('BLOCKED');
    expect(text).not.toContain('private source');
  });
});
