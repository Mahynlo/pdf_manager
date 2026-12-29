// La ventana en la versión de navegador: arranca el worker de Python, le pasa las llamadas y
// atiende lo que Python le pide (diálogos, el motor de EmbedPDF). Solo lo usa api.ts.
import { runTask } from '$lib/engine-tasks.ts';
import { engine } from '$lib/engine.ts';
import { t } from '$texts';
import {
  droppedPdfs, fileSize, fileUrl, pickFolder, pickCode, pickPdfs, pickSave, readFiles, writeBack, writeFile, type FileData,
} from './files.ts';
import type { OnnxReply, OnnxRequest } from './onnx-worker.ts';
import { keep } from './resources.ts';
import {
  BUSY, CONTROL_SLOTS, DATA_LENGTH, INBOX_BYTES, INBOX_LENGTH, INTERRUPTS, JSON_LENGTH, READY, REPLY_BYTES, TOO_BIG,
  type FromWorker, type ToWorker,
} from './protocol.ts';

type Result = { ok: true; value: unknown } | { ok: false; error: { code: string; message: string } };

// Los modelos se sueltan tras este tiempo sin uso, como en el escritorio (OCR_RELEASE_SECONDS): en
// Pyodide no hay temporizadores (background.py NoTimer), así que lo hace la ventana.
const ONNX_RELEASE_MS = 12_000;

const encoder = new TextEncoder();
let control: Int32Array; // sin aislar la página no existe SharedArrayBuffer: se crean en start()
let inbox: Uint8Array;
let replyBuffer: SharedArrayBuffer;
let waiting: Uint8Array[] | null = null; // la respuesta que no cabía en él, hasta que llegue `room`
let worker: Worker;
let onnx: Worker | null = null; // los modelos del OCR: se arranca cuando hacen falta
let onnxTimer: ReturnType<typeof setTimeout> | undefined;
let ids = 0;
let dirty = false;
const pending = new Map<number, (result: Result) => void>();

const post = (message: ToWorker, transfer: Transferable[] = []) => worker.postMessage(message, transfer);

/** Escribe la respuesta en la memoria compartida y despierta a Python. */
function answer(value: unknown, parts: Uint8Array[] = []): void {
  const json = encoder.encode(JSON.stringify(value ?? null));
  const dataLength = parts.reduce((total, part) => total + part.length, 0);
  Atomics.store(control, JSON_LENGTH, json.length);
  Atomics.store(control, DATA_LENGTH, dataLength);
  if (json.length + dataLength <= replyBuffer.byteLength) {
    fill(replyBuffer, [json, ...parts]);
  } else {
    waiting = [json, ...parts];
    wake(TOO_BIG);
  }
}

function wake(state: number): void {
  Atomics.store(control, READY, state);
  Atomics.notify(control, READY);
}

/** Escribe `parts` en `buffer`, una detrás de otra, y despierta a Python. */
function fill(buffer: SharedArrayBuffer, parts: Uint8Array[]): void {
  const target = new Uint8Array(buffer);
  let offset = 0;
  for (const part of parts) {
    target.set(part, offset);
    offset += part.length;
  }
  wake(1);
}

/** Respuesta con el contenido de unos archivos: la lista y su contenido, uno detrás de otro. */
function answerFiles(files: FileData[]): void {
  answer({ files: files.map(({ path, data }) => ({ path, size: data.length })) }, files.map(({ data }) => data));
}

/**
 * Pasa una petición al worker de los modelos y escribe su respuesta. Al cerrarlo por inactividad se
 * devuelve toda su memoria; la petición siguiente arranca otro, que vuelve a cargar su modelo.
 */
function runModel(request: Omit<OnnxRequest, 'id' | 'base' | 'data'>, data: Uint8Array | null): void {
  clearTimeout(onnxTimer);
  let failed = false;
  onnx ??= new Worker(new URL('./onnx-worker.ts', import.meta.url), { type: 'module' });
  onnx.onmessage = ({ data: reply }: MessageEvent<OnnxReply>) => {
    if ('download' in reply) {
      window.pdfm.emit('ocr:download', reply.download); // el mismo aviso que en el escritorio
      if ('done' in reply.download) void keep();
      failed = 'failed' in reply.download;
      return;
    }
    onnxTimer = setTimeout(() => {
      onnx?.terminate();
      onnx = null;
    }, ONNX_RELEASE_MS);
    if (reply.error) answer({ error: failed ? t.shell.ocrDownload.failed : reply.error });
    else answer({ shape: reply.shape ?? null }, reply.data ? [new Uint8Array(reply.data)] : []);
  };
  const base = new URL(import.meta.env.BASE_URL, location.href).href;
  const buffer = data?.buffer as ArrayBuffer | undefined;
  onnx.postMessage({ ...request, id: ++ids, base, data: buffer } satisfies OnnxRequest, buffer ? [buffer] : []);
}

/** Atiende una petición de Python, que espera bloqueado: tiene que responder siempre. */
async function serve(kind: string, json: string, data: Uint8Array | null): Promise<void> {
  const request = JSON.parse(json);
  try {
    if (kind === 'pick') {
      answer(request.code ? await pickCode() : await pickPdfs(request.multiple, request.images));
    } else if (kind === 'folder') {
      answer(await pickFolder(request.output));
    } else if (kind === 'read') {
      answerFiles(await readFiles(request.paths));
    } else if (kind === 'size') {
      answer(await fileSize(request.path));
    } else if (kind === 'url') {
      answer(await fileUrl(request.path));
    } else if (kind === 'save') {
      answer(await pickSave(request.name, request.kind));
    } else if (kind === 'engine') {
      const source = data!.buffer as ArrayBuffer;
      answer(null, [new Uint8Array(await runTask(await engine(), request.task, source, request.args))]);
    } else if (kind === 'onnx') {
      runModel(request, data);
    } else {
      throw new Error(`Petición desconocida: ${kind}`);
    }
  } catch (err) {
    console.error(err);
    const message = (err as Error).message ?? String(err);
    answer(kind === 'pick' ? [] : kind === 'read' ? { files: [] } : kind === 'engine' || kind === 'onnx' ? { error: message } : null);
  }
}

function receive(message: FromWorker): void {
  switch (message.type) {
    case 'result':
      pending.get(message.id)?.(JSON.parse(message.json));
      pending.delete(message.id);
      break;
    case 'emit': {
      const payload = JSON.parse(message.json);
      if (message.event === 'browser:open-url') window.open(payload, '_blank', 'noopener,noreferrer');
      else window.pdfm.emit(message.event, payload);
      break;
    }
    case 'ask':
      void serve(message.kind, message.json, message.data);
      break;
    case 'room':
      fill(message.reply, waiting!);
      waiting = null;
      break;
    case 'saved':
      void writeBack(message.path, message.data as Uint8Array<ArrayBuffer>);
      break;
    case 'write':
      void writeFile(message.path, message.data as Uint8Array<ArrayBuffer>);
      break;
    case 'dirty':
      dirty = message.dirty;
      break;
    case 'progress':
      window.pdfm.emit('boot:progress', message.step);
      break;
    case 'failed':
      console.error('Fallo en el backend:', message.message);
      break;
  }
}

/** Arranca Python; resuelve cuando ya atiende llamadas. */
export function start(): Promise<void> {
  if (!crossOriginIsolated) return Promise.reject(new Error(t.shell.boot.notIsolated));
  control = new Int32Array(new SharedArrayBuffer(CONTROL_SLOTS * 4));
  inbox = new Uint8Array(new SharedArrayBuffer(INBOX_BYTES));
  replyBuffer = new SharedArrayBuffer(REPLY_BYTES);
  worker = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module' });
  window.addEventListener('beforeunload', (ev) => {
    if (dirty) ev.preventDefault();
  });
  return new Promise((resolve, reject) => {
    worker.onerror = (ev) => reject(new Error(ev.message));
    worker.onmessage = ({ data }: MessageEvent<FromWorker>) => {
      if (data.type === 'ready') resolve();
      else if (data.type === 'failed') reject(new Error(data.message)); // tras arrancar no hace nada
      receive(data);
    };
    post({
      type: 'init',
      base: new URL(import.meta.env.BASE_URL, location.href).href,
      control: control.buffer as SharedArrayBuffer,
      reply: replyBuffer,
      inbox: inbox.buffer as SharedArrayBuffer,
    });
  });
}

export function call(method: string, args: unknown[]): Promise<Result> {
  const id = ++ids;
  const result = new Promise<Result>((resolve) => pending.set(id, resolve));
  const text = JSON.stringify(args);
  if (INTERRUPTS.has(method) && Atomics.load(control, BUSY)) {
    const message = encoder.encode(JSON.stringify({ id, method, args }));
    inbox.set(message);
    Atomics.store(control, INBOX_LENGTH, message.length);
    Atomics.notify(control, INBOX_LENGTH);
  } else {
    post({ type: 'call', id, method, args: text });
  }
  return result;
}

/** Sube `body` a `url` (de `viewer.upload_url`). */
export function upload(url: string, body: ArrayBuffer): void {
  post({ type: 'upload', url, data: new Uint8Array(body) });
}

/** PDF e imágenes soltados en la ventana: se abren en el visor, que los lee de aquí (files.ts). */
export async function openDropped(transfer: DataTransfer): Promise<void> {
  const paths = await droppedPdfs(transfer);
  if (paths.length) post({ type: 'open', paths: JSON.stringify(paths) });
}
