// «Crear PDF»: pide los PDF al worker (build.worker.ts). Solo importa el último pedido: si llega
// otro antes de terminar, el anterior se descarta. Si uno tarda demasiado (un documento enorme),
// se para el worker y se empieza otro.
import type { Problem } from './definition.ts';
import type { BuildReply } from './protocol.ts';

const TIMEOUT_MS = 30_000;

export type BuildResult = { pdf: ArrayBuffer; title: string | null } | { problem: Problem };

export class Builder {
  #worker: Worker | null = null;
  #last = 0;
  #waiting = new Map<number, { resolve: (result: BuildResult | null) => void; timer: number }>();

  /** El PDF de `code`, o `null` si un pedido posterior lo dejó sin valor. */
  build(code: string): Promise<BuildResult | null> {
    const id = ++this.#last;
    for (const older of [...this.#waiting.keys()]) this.#settle(older, null);
    return new Promise((resolve) => {
      const timer = window.setTimeout(() => {
        this.#restart();
        this.#settle(id, { problem: { kind: 'timeout' } });
      }, TIMEOUT_MS);
      this.#waiting.set(id, { resolve, timer });
      this.#start().postMessage({ id, code });
    });
  }

  dispose(): void {
    this.#restart();
    for (const id of [...this.#waiting.keys()]) this.#settle(id, null);
  }

  #start(): Worker {
    if (this.#worker) return this.#worker;
    const worker = new Worker(new URL('./build.worker.ts', import.meta.url), { type: 'module' });
    worker.onmessage = ({ data }: MessageEvent<BuildReply>) => {
      this.#settle(data.id, data.ok ? { pdf: data.pdf, title: data.title } : { problem: data.problem });
    };
    worker.onerror = (ev) => {
      ev.preventDefault();
      this.#restart();
      this.#settle(this.#last, { problem: { kind: 'pdf', detail: ev.message || 'worker' } });
    };
    this.#worker = worker;
    return worker;
  }

  #restart(): void {
    this.#worker?.terminate();
    this.#worker = null;
  }

  #settle(id: number, result: BuildResult | null): void {
    const wait = this.#waiting.get(id);
    if (!wait) return;
    this.#waiting.delete(id);
    clearTimeout(wait.timer);
    wait.resolve(id === this.#last ? result : null);
  }
}
