import type { EngineConfig } from './frame-transport';
/** Deliberately only the MV3 methods used here; no new runtime/type dependency. */
export interface ChromeApi {
  runtime: {
    id?: string;
    getURL?(path: string): string;
    onMessage: {
      addListener(listener: MessageListener): void;
      removeListener(listener: MessageListener): void;
    };
  };
  tabs: {
    query(query: {
      active: true;
      currentWindow: true;
    }): Promise<{ id?: number; url?: string }[]>;
    sendMessage(
      tabId: number,
      message: { type: string },
      options: { frameId: 0 },
    ): Promise<unknown>;
  };
  scripting: {
    executeScript(
      options:
        | {
            target: { tabId: number; frameIds: [0] };
            files: ['controlled-entry.js'];
            world: 'ISOLATED';
          }
        | {
            target: { tabId: number; frameIds: [0] };
            world: 'ISOLATED';
            func: (config: EngineConfig | null) => void;
            args: [EngineConfig | null];
          },
    ): Promise<unknown>;
  };
}
export type MessageListener = (
  message: unknown,
  sender: { id?: string; tab?: unknown },
  respond: (response: unknown) => void,
) => boolean | undefined;
declare global {
  const chrome: ChromeApi;
}
