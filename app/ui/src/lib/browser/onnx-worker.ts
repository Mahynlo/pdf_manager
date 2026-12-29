// Los modelos del OCR con onnxruntime-web, en su propio worker: el de Python espera bloqueado
// mientras tanto, y en la ventana bloquearían la interfaz. Lo usa client.ts.
import * as ort from 'onnxruntime-web/wasm';
import { download, read } from './resources.ts';

export interface OnnxRequest {
  id: number;
  base: string; // URL de la raíz de la web
  model: string;
  input?: string; // sin él, solo carga el modelo
  shape?: number[];
  data?: ArrayBuffer;
}

/** `download`: descargando los modelos (la primera vez); no es la respuesta, que llega después. */
export type OnnxReply =
  | { id: number; shape?: readonly number[]; data?: ArrayBuffer; error?: string }
  | { download: { percent: number; megabytes?: number } | { done: true } | { failed: true } };

const scope = self as unknown as {
  postMessage(message: OnnxReply, transfer?: Transferable[]): void;
  onmessage: ((event: MessageEvent<OnnxRequest>) => void) | null;
};

const sessions = new Map<string, Promise<ort.InferenceSession>>();

/** Deja guardados todos los modelos, como en el escritorio (services/ocr_models.py), y avisa si hay que descargarlos. */
async function ensure(): Promise<void> {
  let last = -1;
  try {
    await download('ocr', (received, total) => {
      const percent = Math.floor((received * 100) / total);
      if (percent === last) return;
      const megabytes = last < 0 ? Math.round(total / 1e6) : undefined; // solo en el primer aviso
      last = percent;
      scope.postMessage({ download: { percent, megabytes } });
    });
  } catch (err) {
    scope.postMessage({ download: { failed: true } });
    throw err;
  }
  if (last >= 0) scope.postMessage({ download: { done: true } });
}

let ready: Promise<void> | null = null;

async function prepare(base: string): Promise<void> {
  await ensure();
  // Sus archivos tal cual: cada hilo carga ese script, y empaquetado sería este worker (y se colgaría).
  ort.env.wasm.wasmPaths = `${base}onnx/`;
  ort.env.wasm.wasmBinary = await read('onnx/ort-wasm-simd-threaded.wasm');
}

async function load(base: string, model: string): Promise<ort.InferenceSession> {
  await (ready ??= prepare(base));
  return ort.InferenceSession.create(await read(`ocr_models/${model}`));
}

function session(base: string, model: string): Promise<ort.InferenceSession> {
  if (!sessions.has(model)) {
    const loading = load(base, model);
    sessions.set(model, loading);
    loading.catch(() => { // que el siguiente intento empiece de cero (sin conexión, por ejemplo)
      sessions.delete(model);
      ready = null;
    });
  }
  return sessions.get(model)!;
}

async function serve({ id, base, model, input, shape, data }: OnnxRequest): Promise<void> {
  try {
    const loaded = await session(base, model);
    if (!input) {
      scope.postMessage({ id });
      return;
    }
    const tensor = new ort.Tensor('float32', new Float32Array(data!), shape!);
    const outputs = await loaded.run({ [input]: tensor });
    const output = outputs[loaded.outputNames[0]];
    const values = (output.data as Float32Array).slice();
    scope.postMessage({ id, shape: output.dims, data: values.buffer }, [values.buffer]);
  } catch (err) {
    scope.postMessage({ id, error: (err as Error).message ?? String(err) });
  }
}

scope.onmessage = ({ data }) => void serve(data);
