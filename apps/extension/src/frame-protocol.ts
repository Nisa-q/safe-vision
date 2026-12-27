export const HEADER_BYTES = 72;
export const MAX_MESSAGE_BYTES = HEADER_BYTES + 640 * 360 * 4;
export interface WireHeader {
  kind: 1 | 2;
  clock: 1 | 2;
  session: string;
  generation: number;
  frame: number;
  width: number;
  height: number;
  mediaMs: number;
  sourceMs: number;
  captureMs: number;
  processingMs: number;
}
function valid(h: WireHeader): void {
  if (
    ![1, 2].includes(h.kind) ||
    ![1, 2].includes(h.clock) ||
    !/^[0-9a-f]{32}$/.test(h.session) ||
    ![h.generation, h.frame].every(
      (v) => Number.isInteger(v) && v >= 1 && v <= 0x7fffffff,
    ) ||
    !Number.isInteger(h.width) ||
    !Number.isInteger(h.height) ||
    h.width < 1 ||
    h.width > 640 ||
    h.height < 1 ||
    h.height > 360 ||
    ![h.mediaMs, h.sourceMs, h.captureMs, h.processingMs].every(
      (v) => Number.isFinite(v) && v >= 0 && v <= 1e12,
    ) ||
    (h.kind === 1 && h.processingMs !== 0)
  )
    throw new Error('INVALID_FRAME');
}
export function encodeFrame(h: WireHeader, pixels: Uint8Array): ArrayBuffer {
  valid(h);
  if (pixels.byteLength !== h.width * h.height * 4)
    throw new Error('INVALID_LENGTH');
  const buffer = new ArrayBuffer(HEADER_BYTES + pixels.byteLength);
  const view = new DataView(buffer);
  view.setUint32(0, 0x53564631);
  view.setUint8(4, 1);
  view.setUint8(5, h.kind);
  view.setUint8(6, 1);
  view.setUint8(7, h.clock);
  const bytes = new Uint8Array(buffer);
  for (let i = 0; i < 16; i++)
    bytes[8 + i] = parseInt(h.session.slice(i * 2, i * 2 + 2), 16);
  view.setUint32(24, h.generation);
  view.setUint32(28, h.frame);
  view.setUint16(32, h.width);
  view.setUint16(34, h.height);
  view.setFloat64(36, h.mediaMs);
  view.setFloat64(44, h.sourceMs);
  view.setFloat64(52, h.captureMs);
  view.setFloat64(60, h.processingMs);
  view.setUint32(68, pixels.byteLength);
  bytes.set(pixels, HEADER_BYTES);
  return buffer;
}
export function decodeFrame(buffer: ArrayBuffer): {
  header: WireHeader;
  pixels: Uint8ClampedArray<ArrayBuffer>;
} {
  if (buffer.byteLength < HEADER_BYTES || buffer.byteLength > MAX_MESSAGE_BYTES)
    throw new Error('INVALID_LENGTH');
  const v = new DataView(buffer);
  if (
    v.getUint32(0) !== 0x53564631 ||
    v.getUint8(4) !== 1 ||
    v.getUint8(6) !== 1
  )
    throw new Error('UNSUPPORTED_VERSION');
  const h: WireHeader = {
    kind: v.getUint8(5) as 1 | 2,
    clock: v.getUint8(7) as 1 | 2,
    session: Array.from(new Uint8Array(buffer, 8, 16), (b) =>
      b.toString(16).padStart(2, '0'),
    ).join(''),
    generation: v.getUint32(24),
    frame: v.getUint32(28),
    width: v.getUint16(32),
    height: v.getUint16(34),
    mediaMs: v.getFloat64(36),
    sourceMs: v.getFloat64(44),
    captureMs: v.getFloat64(52),
    processingMs: v.getFloat64(60),
  };
  valid(h);
  if (
    v.getUint32(68) !== h.width * h.height * 4 ||
    buffer.byteLength !== HEADER_BYTES + v.getUint32(68)
  )
    throw new Error('INVALID_LENGTH');
  return {
    header: h,
    pixels: new Uint8ClampedArray(buffer.slice(HEADER_BYTES)),
  };
}
