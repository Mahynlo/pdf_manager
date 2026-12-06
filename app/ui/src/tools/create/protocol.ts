// Mensajes entre «Crear PDF» (builder.ts) y su worker (build.worker.ts).
import type { Problem } from './definition.ts';

export interface BuildRequest {
  id: number;
  code: string;
}

export type BuildReply =
  | { id: number; ok: true; pdf: ArrayBuffer; title: string | null }
  | { id: number; ok: false; problem: Problem };
