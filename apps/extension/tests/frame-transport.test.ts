// @vitest-environment jsdom
import golden from '../../../schemas/frame-v1.json';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { CapturedFrame } from '../src/capture';
import {
  encodeFrame,
  decodeFrame,
  type WireHeader,
} from '../src/frame-protocol';
import { FrameTransport } from '../src/frame-transport';

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});
const sid = '11'.repeat(16);
const config = {
  origin: 'http://127.0.0.1:8765',
  token: 't'.repeat(43),
  expiresAt: Date.now() + 900000,
  method: 'http' as const,
};
function frame(generation = 7): CapturedFrame {
  return {
    generation,
    width: 2,
    height: 2,
    mediaTimeSeconds: 0.1235,
    captureTimeMs: performance.now(),
    processingMs: 0,
    timestampSource: 'mediaTime',
    paused: false,
    playbackRate: 1,
    pixels: {
      data: new Uint8ClampedArray(16).fill(255),
      width: 2,
      height: 2,
    } as ImageData,
  };
}
function setup() {
  vi.stubGlobal(
    'ImageData',
    class {
      constructor(
        public data: Uint8ClampedArray,
        public width: number,
        public height: number,
      ) {}
    },
  );
  const requests: { header: WireHeader; resolve: (value: Response) => void }[] =
    [];
  vi.stubGlobal(
    'fetch',
    vi.fn((url: string, options: RequestInit) => {
      if (url.endsWith('/sessions'))
        return Promise.resolve(
          new Response(
            JSON.stringify({
              protocol_version: 1,
              session_id: sid,
              session_token: 's'.repeat(43),
              max_width: 640,
              max_height: 360,
              max_inflight: 1,
              protection_available: false,
            }),
          ),
        );
      if (url.endsWith('/reset'))
        return Promise.resolve(new Response(options.body as string));
      if (url.endsWith('/session'))
        return Promise.resolve(new Response(null, { status: 204 }));
      const decoded = decodeFrame(options.body as ArrayBuffer);
      return new Promise<Response>((resolve) =>
        requests.push({ header: decoded.header, resolve }),
      );
    }),
  );
  const finish = (index: number, corrupt = false) => {
    const h = requests[index]!.header;
    const reply = encodeFrame(
      {
        ...h,
        kind: 2,
        frame: corrupt ? h.frame + 1 : h.frame,
        processingMs: 1,
      },
      new Uint8Array(16),
    );
    requests[index]!.resolve(
      new Response(reply, {
        headers: {
          'content-type': 'application/octet-stream',
          'content-length': String(reply.byteLength),
        },
      }),
    );
  };
  return { requests, finish };
}
describe('binary v1 contract (not native evidence)', () => {
  it('rejects a correctly bound result older than the presentation deadline', async () => {
    const server = setup();
    const output = vi.fn();
    const fail = vi.fn();
    const client = new FrameTransport(config, output, fail);
    const input = frame();
    client.offer(input, 120, 1);
    await vi.waitFor(() => expect(server.requests).toHaveLength(1));
    vi.spyOn(performance, 'now').mockReturnValue(input.captureTimeMs + 1100);
    server.finish(0);
    await vi.waitFor(() => expect(fail).toHaveBeenCalledOnce());
    expect(output).not.toHaveBeenCalled();
    client.close();
  });
  it('never presents a late result after stop', async () => {
    const server = setup();
    const output = vi.fn();
    const fail = vi.fn();
    const client = new FrameTransport(config, output, fail);
    client.offer(frame(), 120, 1);
    await vi.waitFor(() => expect(server.requests).toHaveLength(1));
    client.close();
    server.finish(0);
    await vi.waitFor(() => expect(client.snapshot().stale).toBe(1));
    expect(output).not.toHaveBeenCalled();
    expect(fail).not.toHaveBeenCalled();
  });
  it('handles binary WebSocket roundtrip and idle disconnect without raw fallback', async () => {
    setup();
    class FakeSocket extends EventTarget {
      static instances: FakeSocket[] = [];
      static OPEN = 1;
      readyState = 1;
      binaryType = '';
      onopen: (() => void) | null = null;
      onclose: (() => void) | null = null;
      onerror: (() => void) | null = null;
      onmessage: ((event: MessageEvent<unknown>) => void) | null = null;
      constructor(
        public url: string,
        public protocols: string[],
      ) {
        super();
        FakeSocket.instances.push(this);
        queueMicrotask(() => this.onopen?.());
      }
      close() {
        this.readyState = 3;
      }
      send(body: ArrayBuffer) {
        const { header, pixels } = decodeFrame(body);
        const response = encodeFrame(
          { ...header, kind: 2 },
          new Uint8Array(pixels),
        );
        queueMicrotask(() =>
          this.onmessage?.(new MessageEvent('message', { data: response })),
        );
      }
    }
    vi.stubGlobal('WebSocket', FakeSocket);
    const output = vi.fn();
    const fail = vi.fn();
    const client = new FrameTransport(
      { ...config, method: 'websocket' },
      output,
      fail,
    );
    client.offer(frame(), 120, 1);
    await vi.waitFor(() => expect(output).toHaveBeenCalledOnce());
    const current = FakeSocket.instances[0]!;
    expect(current.url).not.toContain(config.token);
    expect(current.protocols[0]).toBe('safevision.v1');
    current.dispatchEvent(new Event('close'));
    expect(fail).toHaveBeenCalledOnce();
    client.offer(frame(), 120, 1);
    expect(client.snapshot().offered).toBe(1);
    client.close();
  });
  it('matches shared Python golden bytes and rejects malformed headers', () => {
    const h: WireHeader = {
      kind: 1,
      clock: 1,
      session: sid,
      generation: 7,
      frame: 9,
      width: 2,
      height: 2,
      mediaMs: 123.5,
      sourceMs: 120,
      captureMs: 42,
      processingMs: 0,
    };
    const encoded = encodeFrame(
      h,
      new Uint8Array(golden.rgba_hex.match(/../g)!.map((v) => parseInt(v, 16))),
    );
    expect(
      Array.from(new Uint8Array(encoded), (b) =>
        b.toString(16).padStart(2, '0'),
      ).join(''),
    ).toBe(golden.wire_hex);
    expect(decodeFrame(encoded).header).toEqual(h);
    new DataView(encoded).setUint8(4, 2);
    expect(() => decodeFrame(encoded)).toThrow('UNSUPPORTED_VERSION');
  });
  it('keeps one inflight plus the latest pending frame under backpressure', async () => {
    const server = setup();
    const output = vi.fn();
    const fail = vi.fn();
    const client = new FrameTransport(config, output, fail);
    client.offer(frame(), 120, 1);
    await vi.waitFor(() => expect(server.requests).toHaveLength(1));
    for (let i = 0; i < 50; i++) client.offer(frame(), 120, 1);
    expect(client.snapshot()).toMatchObject({
      maxFrameSlots: 2,
      queued: 1,
      dropped: 49,
    });
    server.finish(0);
    await vi.waitFor(() => expect(server.requests).toHaveLength(2));
    server.finish(1);
    await vi.waitFor(() => expect(output).toHaveBeenCalledTimes(2));
    expect(fail).not.toHaveBeenCalled();
    client.close();
  });
  it('discards a late result across seek/reset then accepts the new generation', async () => {
    const server = setup();
    const output = vi.fn();
    const fail = vi.fn();
    const client = new FrameTransport(config, output, fail);
    client.offer(frame(), 120, 1);
    await vi.waitFor(() => expect(server.requests).toHaveLength(1));
    client.invalidate();
    client.offer(frame(8), 500, 1);
    server.finish(0);
    await vi.waitFor(() => expect(server.requests).toHaveLength(2));
    server.finish(1);
    await vi.waitFor(() => expect(output).toHaveBeenCalledTimes(1));
    expect(output.mock.calls[0]![0].generation).toBe(8);
    expect(client.snapshot().stale).toBe(1);
    expect(fail).not.toHaveBeenCalled();
    client.close();
  });
  it('never presents a mismatched result and fails closed when backend is unavailable', async () => {
    const server = setup();
    const output = vi.fn();
    const fail = vi.fn();
    const client = new FrameTransport(config, output, fail);
    client.offer(frame(), 120, 1);
    await vi.waitFor(() => expect(server.requests).toHaveLength(1));
    server.finish(0, true);
    await vi.waitFor(() => expect(fail).toHaveBeenCalledOnce());
    expect(output).not.toHaveBeenCalled();
    client.close();
    vi.stubGlobal(
      'fetch',
      vi.fn().mockRejectedValue(new Error('private network details')),
    );
    const unavailable = new FrameTransport(config, output, fail);
    unavailable.offer(frame(), 0, 1);
    await vi.waitFor(() => expect(fail).toHaveBeenCalledTimes(2));
    expect(JSON.stringify(unavailable.snapshot())).not.toContain(config.token);
    unavailable.close();
  });
});
