// Lo pesado que descarga la versión de navegador (Python, el motor del visor, los modelos del OCR)
// se guarda en el almacén del navegador (Cache Storage) y no se vuelve a descargar. Cada archivo se
// identifica por su suma SHA-256: una versión nueva de la app solo descarga lo que cambió. La lista
// la hace installer/browser/prepare.py (backend.json). Lo usan los workers, y Ajustes para
// administrarlo (Resources.svelte). Ver docs/web/navegador.md, «Recursos descargados».
import pdfiumUrl from '@embedpdf/pdfium/pdfium.wasm?url';

export type Group = 'base' | 'viewer' | 'ocr';
export const GROUPS: readonly Group[] = ['base', 'viewer', 'ocr'];

interface Resource {
  path: string; // desde la raíz de la web
  group: Group;
  size: number;
  sha256: string;
}

/** `backend.json`. */
interface Manifest {
  packages: string[];
  wheels: string[];
  resources: Resource[];
}

/** Lo que hay guardado de un grupo, en bytes. */
export interface GroupStatus {
  group: Group;
  stored: number;
  total: number;
}

export type OnProgress = (received: number, total: number) => void;

const STORE = 'pdfm-resources';
const root = new URL(import.meta.env.BASE_URL, self.location.origin).href;
// El de Python sustituye `fetch` por `fetchStored` (worker.ts): aquí siempre el del navegador.
const network = self.fetch.bind(self);

// El wasm del visor lo publica Vite, con un hash en el nombre.
const urlOf = ({ path }: Resource): string => new URL(path === 'pdfium.wasm' ? pdfiumUrl : path, root).href;
const keyOf = ({ sha256 }: Resource): string => `${root}resources/${sha256}`;

let loading: Promise<Manifest> | null = null;

export function manifest(): Promise<Manifest> {
  loading ??= network(`${root}backend.json`, { cache: 'no-cache' }).then((response) => {
    if (!response.ok) throw new Error(`backend.json: ${response.status}`);
    return response.json();
  });
  loading.catch(() => (loading = null)); // sin conexión: se vuelve a intentar la próxima vez
  return loading;
}

/** El almacén, o `null` si el navegador no lo permite (algunas ventanas privadas). */
async function openStore(): Promise<Cache | null> {
  try {
    return await caches.open(STORE);
  } catch {
    return null;
  }
}

async function receive(resource: Resource, onBytes: (count: number) => void): Promise<Uint8Array<ArrayBuffer>> {
  // `no-store`: ya se guarda aquí; en la caché normal ocuparía el doble y no se podría eliminar.
  const response = await network(urlOf(resource), { cache: 'no-store' });
  if (!response.ok) throw new Error(`${resource.path}: ${response.status}`);
  const data = new Uint8Array(resource.size);
  const reader = response.body!.getReader();
  let received = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    if (received + value.length > data.length) throw new Error(`${resource.path}: no es el archivo esperado`);
    data.set(value, received);
    received += value.length;
    onBytes(value.length);
  }
  const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', data));
  const sha256 = [...digest].map((byte) => byte.toString(16).padStart(2, '0')).join('');
  if (sha256 !== resource.sha256) throw new Error(`${resource.path}: no es el archivo esperado`);
  return data;
}

/** El recurso guardado o, si no está, descargado (y guardado, si hay sitio). */
async function obtain(resource: Resource, onBytes: (count: number) => void = () => {}): Promise<Response> {
  const store = await openStore();
  const stored = await store?.match(keyOf(resource));
  if (stored) return stored;
  const data = await receive(resource, onBytes);
  const type = resource.path.endsWith('.wasm') ? 'application/wasm' : 'application/octet-stream';
  const response = new Response(data, { headers: { 'Content-Type': type, 'Content-Length': String(data.length) } });
  // Sin espacio se trabaja igual: la próxima vez se descarga de nuevo.
  await store?.put(keyOf(resource), response.clone()).catch((err) => console.warn('No se pudo guardar', resource.path, err));
  return response;
}

/** El contenido de un recurso por su ruta en `backend.json`. */
export async function read(path: string): Promise<ArrayBuffer> {
  const resource = (await manifest()).resources.find((r) => r.path === path);
  if (!resource) throw new Error(`Recurso desconocido: ${path}`);
  return (await obtain(resource)).arrayBuffer();
}

/** Como `fetch`, pero los recursos salen del almacén. Para lo que descarga Pyodide por su cuenta. */
export async function fetchStored(input: RequestInfo | URL, init?: RequestInit): Promise<Response> {
  const url = new URL(input instanceof Request ? input.url : input, self.location.href).href;
  const resource = (await manifest()).resources.find((r) => urlOf(r) === url);
  return resource ? obtain(resource) : network(input, init);
}

async function split(store: Cache | null, resources: Resource[]): Promise<{ stored: Resource[]; missing: Resource[] }> {
  const keys = new Set((await store?.keys())?.map((request) => request.url));
  return {
    stored: resources.filter((r) => keys.has(keyOf(r))),
    missing: resources.filter((r) => !keys.has(keyOf(r))),
  };
}

const ofGroup = async (group: Group): Promise<Resource[]> => (await manifest()).resources.filter((r) => r.group === group);
const bytes = (resources: Resource[]): number => resources.reduce((sum, r) => sum + r.size, 0);

/** Descarga lo que falte de un grupo. `onProgress` solo se llama si falta algo. */
export async function download(group: Group, onProgress: OnProgress): Promise<void> {
  const { missing } = await split(await openStore(), await ofGroup(group));
  if (!missing.length) return;
  const total = bytes(missing);
  let received = 0;
  onProgress(0, total);
  for (const resource of missing) await obtain(resource, (count) => onProgress((received += count), total));
}

/** Lo guardado de cada grupo, o `null` si este navegador no deja guardar. */
export async function status(): Promise<GroupStatus[] | null> {
  const store = await openStore();
  if (!store) return null;
  return Promise.all(GROUPS.map(async (group) => {
    const resources = await ofGroup(group);
    return { group, stored: bytes((await split(store, resources)).stored), total: bytes(resources) };
  }));
}

export async function remove(group: Group): Promise<void> {
  const store = await openStore();
  for (const resource of await ofGroup(group)) await store?.delete(keyOf(resource));
}

/** Quita lo que guardó una versión anterior y esta ya no usa. */
export async function prune(): Promise<void> {
  const store = await openStore();
  const used = new Set((await manifest()).resources.map(keyOf));
  for (const request of (await store?.keys()) ?? []) if (!used.has(request.url)) await store!.delete(request);
}

/** Pide al navegador que no borre lo guardado cuando le falte espacio; dice si lo concede. */
export async function keep(): Promise<boolean> {
  return (await navigator.storage?.persist?.().catch(() => false)) ?? false;
}

export async function isKept(): Promise<boolean> {
  return (await navigator.storage?.persisted?.().catch(() => false)) ?? false;
}
