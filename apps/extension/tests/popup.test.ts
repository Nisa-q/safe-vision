// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import { renderStatus } from '../src/popup';

describe('prototype status', () => {
  it('replaces misleading protection text with the actual unavailable state', () => {
    document.body.innerHTML =
      '<p id="status">Protected</p><p id="detail">Ready</p>';
    renderStatus(document);
    expect(document.querySelector('#status')?.textContent).toBe(
      'Protection is unavailable.',
    );
    expect(document.querySelector('#detail')?.textContent).toBe(
      'AI filtering is not implemented. Videos are not filtered.',
    );
  });

  it('tolerates absent status elements', () => {
    document.body.innerHTML = '';
    expect(() => renderStatus(document)).not.toThrow();
  });
});
