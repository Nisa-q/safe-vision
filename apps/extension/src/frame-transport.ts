import type { CapturedFrame } from './capture';
import {
  decodeFrame,
  encodeFrame,
  MAX_MESSAGE_BYTES,
  type WireHeader,
} from './frame-protocol';

export interface EngineConfig {
  origin: string;
  token: string;
  expiresAt: number;
  method: 'http' | 'websocket';
}
export function validEngineConfig(value: unknown): value is EngineConfig {
  if (!value || typeof value !== 'object') return false;
  const v = value as Partial<EngineConfig>;
  return (
    v.origin === 'http://127.0.0.1:8765' &&
    typeof v.token === 'string' &&
    /^[A-Za-z0-9_-]{43}$/.test(v.token) &&
    typeof v.expiresAt === 'number' &&
    Number.isFinite(v.expiresAt) &&
    v.expiresAt > Date.now() &&
    (v.method === 'http' || v.method === 'websocket')
  );
}
interface Pending {
  frame: CapturedFrame;
  sourceMs: number;
  clock: 1 | 2;
  epoch: number;
}
interface Session {
  id: string;
  secret: string;
}
export class FrameTransport {
  private session: Session | undefined;
  private generation = 0;
  private frameId = 0;
  private epoch = 0;
  private stopped = false;
  private pumping = false;
  private pending: Pending | undefined;
  private abort: AbortController | undefined;
  private socket: WebSocket | undefined;
  private offered = 0;
  private completed = 0;
  private dropped = 0;
  private stale = 0;
  private maxSlots = 0;
  private readonly latencies: number[] = [];
  private readonly rtts: number[] = [];
  private readonly processing: number[] = [];
  constructor(
    private readonly config: EngineConfig,
    private readonly output: (frame: CapturedFrame) => void,
    private readonly failure: () => void,
  ) {
    if (!validEngineConfig(config))
      throw new Error('ENGINE_CONFIG_UNAVAILABLE');
  }
  offer(frame: CapturedFrame, sourceMs: number, clock: 1 | 2): void {
    if (this.stopped) return;
    this.offered++;
    if (this.pending) this.dropped++;
    this.pending = { frame, sourceMs, clock, epoch: this.epoch };
    this.maxSlots = Math.max(this.maxSlots, (this.pumping ? 1 : 0) + 1);
    if (!this.pumping) void this.pump();
  }
  invalidate(): void {
    this.epoch++;
    if (this.pending) this.dropped++;
    this.pending = undefined;
    this.abort?.abort();
    this.socket?.close();
    this.socket = undefined;
  }
  close(): void {
    this.stopped = true;
    this.invalidate();
    if (this.session) {
      void fetch(this.config.origin + '/v1/session', {
        method: 'DELETE',
        headers: this.headers(),
        keepalive: true,
        cache: 'no-store',
      }).catch(() => {});
    }
  }
  private headers(): Record<string, string> {
    return {
      authorization: 'Bearer ' + (this.session?.secret ?? this.config.token),
      ...(this.session ? { 'x-safevision-session': this.session.id } : {}),
    };
  }
  private async json(
    path: string,
    value: unknown,
    signal: AbortSignal,
  ): Promise<unknown> {
    const response = await fetch(this.config.origin + path, {
      method: 'POST',
      headers: { ...this.headers(), 'content-type': 'application/json' },
      body: JSON.stringify(value),
      signal,
      cache: 'no-store',
    });
    if (!response.ok) throw new Error('ENGINE_UNAVAILABLE');
    const text = await response.text();
    if (text.length > 2048) throw new Error('INVALID_RESPONSE');
    return JSON.parse(text) as unknown;
  }
  private async connect(signal: AbortSignal): Promise<void> {
    if (this.session) return;
    const value = await this.json(
      '/v1/sessions',
      { protocol_version: 1 },
      signal,
    );
    if (!value || typeof value !== 'object')
      throw new Error('INVALID_HANDSHAKE');
    const v = value as Record<string, unknown>;
    if (
      v.protocol_version !== 1 ||
      typeof v.session_id !== 'string' ||
      !/^[0-9a-f]{32}$/.test(v.session_id) ||
      typeof v.session_token !== 'string' ||
      !/^[A-Za-z0-9_-]{43}$/.test(v.session_token) ||
      v.max_width !== 640 ||
      v.max_height !== 360 ||
      v.max_inflight !== 1 ||
      v.protection_available !== false
    )
      throw new Error('INVALID_HANDSHAKE');
    this.session = { id: v.session_id, secret: v.session_token };
  }
  private async websocket(signal: AbortSignal): Promise<WebSocket> {
    if (this.socket?.readyState === WebSocket.OPEN) return this.socket;
    const session = this.session!;
    const socket = new WebSocket(
      this.config.origin.replace('http:', 'ws:') + '/v1/frames',
      ['safevision.v1', 'session.' + session.id, 'bearer.' + session.secret],
    );
    socket.binaryType = 'arraybuffer';
    this.socket = socket;
    socket.addEventListener('close', () => {
      if (!this.stopped && this.socket === socket) {
        this.stopped = true;
        this.pending = undefined;
        this.failure();
      }
    });
    await new Promise<void>((resolve, reject) => {
      const fail = () => {
        socket.close();
        reject(new Error('ENGINE_DISCONNECTED'));
      };
      signal.addEventListener('abort', fail, { once: true });
      socket.onopen = () => {
        signal.removeEventListener('abort', fail);
        resolve();
      };
      socket.onerror = socket.onclose = fail;
    });
    return socket;
  }
  private async exchange(
    body: ArrayBuffer,
    signal: AbortSignal,
  ): Promise<ArrayBuffer | undefined> {
    if (this.config.method === 'http') {
      const response = await fetch(this.config.origin + '/v1/frame', {
        method: 'POST',
        headers: {
          ...this.headers(),
          'content-type': 'application/octet-stream',
        },
        body,
        signal,
        cache: 'no-store',
      });
      if (response.status === 429) return undefined;
      if (
        !response.ok ||
        response.headers.get('content-type') !== 'application/octet-stream'
      )
        throw new Error('ENGINE_UNAVAILABLE');
      const length = Number(response.headers.get('content-length'));
      if (
        !Number.isInteger(length) ||
        length < 72 ||
        length > MAX_MESSAGE_BYTES
      )
        throw new Error('INVALID_RESPONSE');
      const result = await response.arrayBuffer();
      if (result.byteLength !== length) throw new Error('INVALID_RESPONSE');
      return result;
    }
    const socket = await this.websocket(signal);
    return new Promise<ArrayBuffer | undefined>((resolve, reject) => {
      const fail = () => {
        socket.close();
        reject(new Error('ENGINE_DISCONNECTED'));
      };
      const finish = () => signal.removeEventListener('abort', fail);
      signal.addEventListener('abort', fail, { once: true });
      socket.onclose = socket.onerror = () => {
        finish();
        fail();
      };
      socket.onmessage = (event: MessageEvent<unknown>) => {
        finish();
        if (
          event.data instanceof ArrayBuffer &&
          event.data.byteLength <= MAX_MESSAGE_BYTES
        )
          resolve(event.data);
        else if (
          typeof event.data === 'string' &&
          event.data.length < 100 &&
          event.data.includes('"BUSY"')
        )
          resolve(undefined);
        else reject(new Error('INVALID_RESPONSE'));
      };
      socket.send(body);
    });
  }
  private async pump(): Promise<void> {
    this.pumping = true;
    while (this.pending && !this.stopped) {
      const work = this.pending;
      this.pending = undefined;
      const controller = new AbortController();
      this.abort = controller;
      const timeout = setTimeout(() => controller.abort(), 1000);
      try {
        await this.connect(controller.signal);
        if (work.epoch !== this.epoch || this.stopped) {
          this.stale++;
          continue;
        }
        if (this.generation !== work.frame.generation) {
          const ack = (await this.json(
            '/v1/reset',
            { protocol_version: 1, generation: work.frame.generation },
            controller.signal,
          )) as { generation?: unknown; protocol_version?: unknown };
          if (
            ack.protocol_version !== 1 ||
            ack.generation !== work.frame.generation
          )
            throw new Error('INVALID_RESET');
          this.generation = work.frame.generation;
          this.frameId = 0;
        }
        const header: WireHeader = {
          kind: 1,
          clock: work.clock,
          session: this.session!.id,
          generation: work.frame.generation,
          frame: ++this.frameId,
          width: work.frame.width,
          height: work.frame.height,
          mediaMs: work.frame.mediaTimeSeconds * 1000,
          sourceMs: work.sourceMs,
          captureMs: work.frame.captureTimeMs,
          processingMs: 0,
        };
        const body = encodeFrame(
          header,
          new Uint8Array(work.frame.pixels.data),
        );
        const start = performance.now();
        const result = await this.exchange(body, controller.signal);
        if (work.epoch !== this.epoch || this.stopped) {
          this.stale++;
          continue;
        }
        if (!result) {
          this.dropped++;
          continue;
        }
        const decoded = decodeFrame(result);
        if (performance.now() - work.frame.captureTimeMs > 1000)
          throw new Error('EXPIRED_RESULT');
        const reply = decoded.header;
        if (
          reply.kind !== 2 ||
          reply.session !== header.session ||
          reply.generation !== header.generation ||
          reply.frame !== header.frame ||
          reply.clock !== header.clock ||
          reply.mediaMs !== header.mediaMs ||
          reply.sourceMs !== header.sourceMs ||
          reply.captureMs !== header.captureMs ||
          reply.width !== header.width ||
          reply.height !== header.height
        )
          throw new Error('STALE_RESULT');
        this.completed++;
        for (const [array, value] of [
          [this.rtts, performance.now() - start],
          [this.latencies, performance.now() - work.frame.captureTimeMs],
          [this.processing, reply.processingMs],
        ] as const) {
          array.push(value);
          if (array.length > 512) array.shift();
        }
        this.output({
          ...work.frame,
          pixels: new ImageData(decoded.pixels, header.width, header.height),
        });
      } catch {
        if (work.epoch !== this.epoch || this.stopped) this.stale++;
        else {
          this.stopped = true;
          this.pending = undefined;
          this.failure();
        }
      } finally {
        clearTimeout(timeout);
      }
    }
    this.pumping = false;
  }
  snapshot() {
    const summary = (values: number[]) => {
      const sorted = [...values].sort((a, b) => a - b);
      return {
        samples: sorted.length,
        p50: sorted.length ? sorted[Math.ceil(sorted.length * 0.5) - 1] : null,
        p95: sorted.length ? sorted[Math.ceil(sorted.length * 0.95) - 1] : null,
      };
    };
    return {
      method: this.config.method,
      offered: this.offered,
      completed: this.completed,
      dropped: this.dropped,
      stale: this.stale,
      inFlight: this.pumping,
      queued: this.pending ? 1 : 0,
      maxFrameSlots: this.maxSlots,
      epoch: this.epoch,
      rttMs: summary(this.rtts),
      captureToResultMs: summary(this.latencies),
      backendProcessingMs: summary(this.processing),
      protectionAvailable: false,
    };
  }
}
