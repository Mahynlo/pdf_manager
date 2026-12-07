// «Crear PDF»: lo que se recuerda de la distribución en este equipo (localStorage): el tamaño de
// los paneles que se arrastraron y las secciones de propiedades que están plegadas.

const SIZES = 'create-pdf-sizes';
const SECTIONS = 'create-pdf-sections';

/** Tamaños en píxeles; el que falta usa el de siempre (create.css). */
export interface Sizes {
  /** Vista Código: el ancho del código. */
  code?: number;
  /** Diseño en una ventana ancha: la estructura (izquierda) y las propiedades (derecha). */
  structure?: number;
  props?: number;
  /** Diseño en una ventana mediana: la columna de estructura y propiedades, y el alto de la estructura. */
  side?: number;
  tree?: number;
}

function read(key: string): Record<string, unknown> {
  try {
    const value = JSON.parse(localStorage.getItem(key) ?? '{}');
    return value && typeof value === 'object' && !Array.isArray(value) ? value : {};
  } catch {
    return {};
  }
}

function write(key: string, value: object): void {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Sin almacenamiento: la próxima vez, los tamaños de siempre.
  }
}

export function readSizes(): Sizes {
  const stored = read(SIZES);
  const sizes: Sizes = {};
  for (const key of ['code', 'structure', 'props', 'side', 'tree'] as const) {
    const value = stored[key];
    if (typeof value === 'number' && Number.isFinite(value) && value > 0) sizes[key] = Math.round(value);
  }
  return sizes;
}

const timers = new Map<keyof Sizes, number>();

/**
 * Guarda un tamaño (`undefined`: vuelve al de siempre) sin tocar los demás; mientras se arrastra,
 * solo el último.
 */
export function saveSize(key: keyof Sizes, value: number | undefined): void {
  clearTimeout(timers.get(key));
  timers.set(key, window.setTimeout(() => {
    const sizes = readSizes();
    if (value === undefined) delete sizes[key];
    else sizes[key] = Math.round(value);
    write(SIZES, sizes);
  }, 300));
}

/** El tamaño como variable CSS, o nada (el de siempre). */
export const px = (value: number | undefined): string | undefined => (value === undefined ? undefined : `${value}px`);

/** Las secciones plegadas (las demás están abiertas). */
export function readClosed(): Set<string> {
  const stored = read(SECTIONS).closed;
  return new Set(Array.isArray(stored) ? stored.filter((key): key is string => typeof key === 'string') : []);
}

export function saveClosed(closed: Set<string>): void {
  write(SECTIONS, { closed: [...closed] });
}
