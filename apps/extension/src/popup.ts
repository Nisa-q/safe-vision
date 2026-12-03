export function renderStatus(root: ParentNode): void {
  const status = root.querySelector('#status');
  const detail = root.querySelector('#detail');
  if (status) status.textContent = 'Protection is unavailable.';
  if (detail)
    detail.textContent =
      'AI filtering is not implemented. Videos are not filtered.';
}

if (typeof document !== 'undefined') renderStatus(document);
