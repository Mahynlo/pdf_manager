// Los archivos del usuario en el navegador. Python trabaja con rutas virtuales (/files/…); aquí se
// recuerda qué archivo es cada una, y se tiene su contenido.
//
// Python pide el contenido cuando lo necesita (`readFiles`): las herramientas lo copian a su
// sistema de archivos al elegirlo; el visor no guarda copia, lo abre desde aquí (`fileUrl`) y lo que
// guarda vuelve aquí (`writeFile`). Ver app/browser/host.py.
//
// Chrome y Edge dejan abrir y guardar sobre el archivo real (File System Access). Firefox y Safari
// no: se abre con el selector de archivos y lo que se guarda se descarga.
//
// Los archivos reales se recuerdan entre visitas (IndexedDB, `remember`), con la misma ruta: así
// los recientes de Inicio se pueden abrir después de recargar (la primera vez el navegador pide
// permiso para leerlo). Sin archivo real (Firefox, Safari) no hay nada que recordar.

import { t } from '$texts';

interface PickerType {
  description: string;
  accept: Record<string, string[]>;
}

type Access = { mode: 'read' | 'readwrite' };

interface WritableHandle {
  queryPermission(options: Access): Promise<PermissionState>;
  requestPermission(options: Access): Promise<PermissionState>;
}

type FileHandle = FileSystemFileHandle & WritableHandle;
type FolderHandle = FileSystemDirectoryHandle & WritableHandle & {
  values(): AsyncIterable<FileSystemFileHandle | FileSystemDirectoryHandle>;
};

declare global {
  interface Window {
    showOpenFilePicker?(options: { multiple: boolean; types: PickerType[] }): Promise<FileHandle[]>;
    showSaveFilePicker?(options: { suggestedName: string; types: PickerType[] }): Promise<FileHandle>;
    showDirectoryPicker?(options: { mode: 'readwrite' }): Promise<FolderHandle>;
  }
  interface DataTransferItem {
    getAsFileSystemHandle?(): Promise<FileSystemHandle | null>;
  }
}

/**
 * Un archivo del usuario. Con `handle` se lee del archivo real (y se escribe en él, si es un
 * `FileHandle`); `content` es lo que hay sin archivo real, o lo último escrito mientras se guarda.
 */
interface UserFile {
  handle?: FileSystemFileHandle;
  content?: Blob;
  size?: number; // de un archivo recordado: hasta tener permiso para leerlo no se sabe el actual
}

/** Contenido de un archivo, para Python. */
export interface FileData {
  path: string;
  data: Uint8Array;
}

const TYPES: Record<string, PickerType> = {
  pdf: { description: t.common.fileTypes.pdf, accept: { 'application/pdf': ['.pdf'] } },
  txt: { description: t.common.fileTypes.txt, accept: { 'text/plain': ['.txt'] } },
  json: { description: t.common.fileTypes.json, accept: { 'application/json': ['.json'] } },
  json5: { description: t.common.fileTypes.json5, accept: { 'text/plain': ['.json5'] } },
  // Las que dibuja la ventana: el diálogo «Imágenes a PDF» (documents.py IMAGE_SUFFIXES)
  images: {
    description: t.common.fileTypes.images,
    accept: {
      'image/png': ['.png'], 'image/jpeg': ['.jpg', '.jpeg'], 'image/webp': ['.webp'], 'image/bmp': ['.bmp'],
      'image/gif': ['.gif'], 'image/svg+xml': ['.svg'],
    },
  },
};
const IMAGE_SUFFIXES = Object.values(TYPES.images.accept).flat();
const URL_LIFETIME_MS = 120_000;

const files = new Map<string, UserFile>();
const folders = new Map<string, FolderHandle>();
let folderCount = 0;

const newFolder = () => `/files/${++folderCount}`;
const folderOf = (path: string) => Number(path.split('/')[2]) || 0;
const isPdf = (name: string) => name.toLowerCase().endsWith('.pdf');
const isImage = (name: string) => IMAGE_SUFFIXES.some((suffix) => name.toLowerCase().endsWith(suffix));
const cancelled = (err: unknown) => (err as Error).name === 'AbortError';
const writable = (handle: FileSystemFileHandle): handle is FileHandle => 'requestPermission' in handle;

/** Da una ruta a `file` (en una carpeta nueva) y lo recuerda; si es un archivo real, también en la próxima visita. */
function adopt(file: File, handle?: FileSystemFileHandle): string {
  const path = `${newFolder()}/${file.name}`;
  files.set(path, handle ? { handle } : { content: file });
  if (handle) void remember(path, handle, file.size);
  return path;
}

// ── Recordar los archivos reales entre visitas ─────────────────────────────

const DB_NAME = 'extraer-pdfs-files';
const DB_STORE = 'files';
const REMEMBERED_MAX = 50; // los más recientes; Inicio muestra 20

interface Remembered {
  path: string;
  handle: FileSystemFileHandle;
  size: number;
  at: number;
}

function request<T>(req: IDBRequest<T>): Promise<T> {
  return new Promise((resolve, reject) => {
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

function finished(tx: IDBTransaction): Promise<void> {
  return new Promise((resolve, reject) => {
    tx.oncomplete = () => resolve();
    tx.onerror = tx.onabort = () => reject(tx.error);
  });
}

/** La base de datos; `null` sin IndexedDB (p. ej. ventana privada): entonces solo se recuerda mientras está abierta. */
const database: Promise<IDBDatabase | null> = (() => {
  try {
    const open = indexedDB.open(DB_NAME, 1);
    open.onupgradeneeded = () => open.result.createObjectStore(DB_STORE, { keyPath: 'path' });
    return request(open).catch(() => null);
  } catch {
    return Promise.resolve(null);
  }
})();

/** Los archivos de visitas anteriores vuelven con su ruta (y las carpetas nuevas siguen detrás). */
async function restore(): Promise<void> {
  const db = await database;
  if (!db) return;
  const saved = await request(db.transaction(DB_STORE).objectStore(DB_STORE).getAll() as IDBRequest<Remembered[]>);
  saved.sort((a, b) => b.at - a.at);
  const tx = db.transaction(DB_STORE, 'readwrite');
  saved.forEach(({ path, handle, size }, i) => {
    if (i >= REMEMBERED_MAX) {
      tx.objectStore(DB_STORE).delete(path);
      return;
    }
    if (!files.has(path)) files.set(path, { handle, size });
    folderCount = Math.max(folderCount, folderOf(path));
  });
  await finished(tx);
}

/** Todo lo que usa `files` o crea rutas espera a tener los archivos recordados. */
const restored = restore().catch((err) => console.error('No se pudieron recuperar los archivos recordados', err));

async function remember(path: string, handle: FileSystemFileHandle, size: number): Promise<void> {
  try {
    const db = await database;
    if (!db) return;
    const tx = db.transaction(DB_STORE, 'readwrite');
    tx.objectStore(DB_STORE).put({ path, handle, size, at: Date.now() } satisfies Remembered);
    await finished(tx);
  } catch (err) {
    console.error('No se pudo recordar el archivo', err); // p. ej. un navegador que no guarda handles
  }
}

async function forget(path: string): Promise<void> {
  files.delete(path);
  try {
    const db = await database;
    if (!db) return;
    const tx = db.transaction(DB_STORE, 'readwrite');
    tx.objectStore(DB_STORE).delete(path);
    await finished(tx);
  } catch (err) {
    console.error('No se pudo olvidar el archivo', err);
  }
}

/** Si se puede leer `handle`; con `ask`, lo pide (hace falta un clic reciente del usuario, como abrir un reciente). */
async function readable(handle: FileSystemFileHandle, ask: boolean): Promise<boolean> {
  if (!writable(handle)) return true; // sin permisos que pedir
  const mode = { mode: 'read' } as const;
  if (await handle.queryPermission(mode) === 'granted') return true;
  return ask && await handle.requestPermission(mode).catch(() => 'denied') === 'granted';
}

/** Selector de archivos clásico (lo hay en todos los navegadores). */
function chooseFiles(setup: (input: HTMLInputElement) => void): Promise<File[]> {
  return new Promise((resolve) => {
    const input = document.createElement('input');
    input.type = 'file';
    setup(input);
    input.addEventListener('change', () => resolve([...input.files!]));
    input.addEventListener('cancel', () => resolve([]));
    input.click();
  });
}

/** Elige PDF (con `images`, también imágenes): sus rutas. */
export async function pickPdfs(multiple: boolean, images = false): Promise<string[]> {
  await restored;
  if (window.showOpenFilePicker) {
    try {
      const types = images ? [{ description: t.common.fileTypes.pdfAndImages, accept: { ...TYPES.pdf.accept, ...TYPES.images.accept } }, TYPES.pdf, TYPES.images] : [TYPES.pdf];
      const chosen = await window.showOpenFilePicker({ multiple, types });
      return Promise.all(chosen.map(async (handle) => adopt(await handle.getFile(), handle)));
    } catch (err) {
      if (cancelled(err)) return [];
    }
  }
  const chosen = await chooseFiles((input) => {
    input.accept = images ? ['.pdf', ...IMAGE_SUFFIXES].join(',') : '.pdf,application/pdf';
    input.multiple = multiple;
  });
  return chosen.map((file) => adopt(file));
}

/**
 * Elige el código de «Crear PDF» (.json5 o .json): su ruta, o ninguna. No va a los recientes de
 * Inicio (`adopt` los recuerda): solo se guarda el permiso para volver a escribirlo en esta visita.
 */
export async function pickCode(): Promise<string[]> {
  await restored;
  if (window.showOpenFilePicker) {
    try {
      const [handle] = await window.showOpenFilePicker({ multiple: false, types: [{ description: TYPES.json5.description, accept: { 'text/plain': ['.json5', '.json'] } }] });
      const path = `${newFolder()}/${handle.name}`;
      files.set(path, { handle });
      return [path];
    } catch (err) {
      if (cancelled(err)) return [];
    }
  }
  const [file] = await chooseFiles((input) => {
    input.accept = '.json5,.json';
  });
  if (!file) return [];
  const path = `${newFolder()}/${file.name}`;
  files.set(path, { content: file });
  return [path];
}

/** PDF e imágenes soltados en la ventana: sus rutas. Hay que llamarla durante el evento: luego `dataTransfer` queda vacío. */
export async function droppedPdfs(transfer: DataTransfer): Promise<string[]> {
  const items = [...transfer.items].filter((item) => item.kind === 'file');
  const entries = items.map((item) => ({ file: item.getAsFile(), handle: item.getAsFileSystemHandle?.() }));
  await restored;
  const paths: string[] = [];
  for (const { file, handle } of entries) {
    if (!file || !(isPdf(file.name) || isImage(file.name))) continue;
    const real = await handle?.catch(() => null);
    paths.push(adopt(file, real?.kind === 'file' ? real as FileSystemFileHandle : undefined));
  }
  return paths;
}

async function readFolder(folder: FileSystemDirectoryHandle & { values: FolderHandle['values'] }, path: string, found: string[]): Promise<void> {
  for await (const entry of folder.values()) {
    const inside = `${path}/${entry.name}`;
    if (entry.kind === 'directory') {
      await readFolder(entry as FolderHandle, inside, found);
    } else if (isPdf(entry.name)) {
      files.set(inside, { handle: entry as FileSystemFileHandle });
      found.push(inside);
    }
  }
}

/**
 * Elige una carpeta: su ruta y las de los PDF que tiene. `null` si se cancela. Con `output`, una
 * donde escribir: sin File System Access no hay dónde elegir y lo que se escriba se descargará.
 */
export async function pickFolder(output: boolean): Promise<{ path: string; files: string[] } | null> {
  await restored;
  const path = newFolder();
  if (window.showDirectoryPicker) {
    try {
      const folder = await window.showDirectoryPicker({ mode: 'readwrite' });
      const found: string[] = [];
      if (!output) await readFolder(folder, path, found);
      folders.set(path, folder);
      return { path, files: found };
    } catch (err) {
      if (cancelled(err)) return null;
    }
  }
  if (output) return { path, files: [] };
  const chosen = await chooseFiles((input) => {
    input.webkitdirectory = true;
  });
  if (!chosen.length) return null;
  const found = chosen.filter((file) => isPdf(file.name)).map((file) => {
    const inside = `${path}/${file.webkitRelativePath.split('/').slice(1).join('/')}`;
    files.set(inside, { content: file });
    return inside;
  });
  return { path, files: found };
}

/** Dónde guardar: una ruta nueva, unida al archivo que elija el usuario si el navegador deja elegir. */
export async function pickSave(name: string, kind: string): Promise<string | null> {
  await restored;
  const path = `${newFolder()}/${name}`;
  if (!window.showSaveFilePicker) return path;
  try {
    const handle = await window.showSaveFilePicker({ suggestedName: name, types: [TYPES[kind]] });
    const chosen = `${newFolder()}/${handle.name}`;
    files.set(chosen, { handle });
    return chosen;
  } catch (err) {
    return cancelled(err) ? null : path;
  }
}

// ── Contenido ──────────────────────────────────────────────────────────────

/**
 * El contenido de `path`; `null` si no es un archivo que tenga la ventana, si no dan permiso para
 * leerlo o si ya no está (entonces se olvida).
 */
async function contentOf(path: string): Promise<Blob | null> {
  await restored;
  const file = files.get(path);
  if (!file) return null;
  if (file.content || !file.handle) return file.content ?? null;
  if (!await readable(file.handle, true)) return null;
  try {
    return await file.handle.getFile();
  } catch (err) {
    if ((err as Error).name === 'NotFoundError') await forget(path); // lo movieron o lo borraron
    else console.error('No se pudo leer el archivo', err);
    return null;
  }
}

/** El contenido de los archivos `paths` que tiene la ventana (los demás no vienen). */
export async function readFiles(paths: string[]): Promise<FileData[]> {
  const found: FileData[] = [];
  for (const path of paths) {
    const content = await contentOf(path);
    if (content) found.push({ path, data: new Uint8Array(await content.arrayBuffer()) });
  }
  return found;
}

/**
 * El tamaño de `path` en bytes; `null` si no lo tiene la ventana. No pide permiso: de un archivo
 * recordado que aún no se puede leer da el tamaño que tenía (Inicio lo pregunta por cada reciente).
 */
export async function fileSize(path: string): Promise<number | null> {
  await restored;
  const file = files.get(path);
  if (file?.handle && !file.content && !await readable(file.handle, false)) return file.size ?? null;
  return (await contentOf(path))?.size ?? null;
}

/** Una URL `blob:` de `path`, sin copiarlo (dura un rato); `null` si no lo tiene la ventana. */
export async function fileUrl(path: string): Promise<string | null> {
  const content = await contentOf(path);
  if (!content) return null;
  const url = URL.createObjectURL(content);
  setTimeout(() => URL.revokeObjectURL(url), URL_LIFETIME_MS);
  return url;
}

// ── Guardar ────────────────────────────────────────────────────────────────

async function allowed(handle: WritableHandle): Promise<boolean> {
  const mode = { mode: 'readwrite' } as const;
  return await handle.queryPermission(mode) === 'granted' || await handle.requestPermission(mode) === 'granted';
}

/** El archivo real de `path` dentro de una carpeta elegida, creándolo si hace falta. */
async function inFolder(path: string): Promise<FileHandle | null> {
  for (const [root, folder] of folders) {
    if (!path.startsWith(`${root}/`)) continue;
    const parts = path.slice(root.length + 1).split('/');
    let current: FileSystemDirectoryHandle = folder;
    for (const part of parts.slice(0, -1)) current = await current.getDirectoryHandle(part, { create: true });
    return await current.getFileHandle(parts.at(-1)!, { create: true }) as FileHandle;
  }
  return null;
}

function download(path: string, data: Uint8Array<ArrayBuffer>): void {
  const url = URL.createObjectURL(new Blob([data]));
  const link = document.createElement('a');
  link.href = url;
  link.download = path.split('/').at(-1)!;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 60_000);
}

/**
 * Lleva al archivo real lo que escribió Python en su copia de `path`; si no se puede, lo descarga.
 * Si la ventana tiene ese archivo, se queda con lo nuevo.
 */
export async function writeBack(path: string, data: Uint8Array<ArrayBuffer>): Promise<void> {
  await restored;
  const file = files.get(path);
  const content = new Blob([data]);
  if (file) file.content = content; // ya, antes de esperar: lo que Python pida después es lo nuevo
  try {
    const handle = file?.handle ?? await inFolder(path);
    if (handle && writable(handle) && await allowed(handle)) {
      const output = await handle.createWritable();
      await output.write(data);
      await output.close();
      if (file?.content === content) file.content = undefined; // ya está en el archivo real
      if (file?.handle) void remember(path, file.handle, data.length); // «Guardar como»: un reciente más
      return;
    }
  } catch (err) {
    console.error('No se pudo escribir en el archivo', err);
  }
  download(path, data);
}

/** Escribe `path`, del que Python no tiene copia (un documento del visor): la ventana se lo queda. */
export async function writeFile(path: string, data: Uint8Array<ArrayBuffer>): Promise<void> {
  await restored;
  if (!files.has(path)) files.set(path, {});
  return writeBack(path, data);
}
