// «Crear PDF»: del código que escribe el usuario a la definición de documento de pdfmake. El código
// es JSON5 (JSON con comentarios, comillas simples, claves sin comillas y comas al final): solo
// datos, nunca se ejecuta (la CSP de la app no deja `eval`, y así queda). Lo que en pdfmake son
// funciones (el número de página en el encabezado o el pie) se escribe con marcas: `{page}` y
// `{pages}`, que aquí se convierten en la función. Ver docs/web/crear-pdf.md.
//
// Sin dependencias de la ventana: lo usa el worker (build.worker.ts) y lo prueban las pruebas de
// Python con Node (tests/test_create_pdf.py).
import JSON5 from 'json5';

/** Por qué no se pudo hacer el PDF. Los textos los pone la ventana (catálogo `t.create`). */
export type Problem =
  | { kind: 'syntax'; line: number; column: number; detail: string } // el código no es JSON5
  | { kind: 'shape' } // no es un documento: ni objeto con `content`, ni lista, ni texto
  | { kind: 'url'; url: string } // una imagen o fuente de internet: no se descargan
  | { kind: 'pdf'; detail: string } // pdfmake no pudo (fuente desconocida, imagen rota…)
  | { kind: 'timeout' }; // tardó demasiado (lo decide quien espera al worker)

/** Una definición de documento de pdfmake (objeto con `content`). */
export type Definition = Record<string, unknown> & { content: unknown };

/** Las marcas del número de página en `header` y `footer`. */
const PAGE = '{page}';
const PAGES = '{pages}';
/** Partes del documento que pdfmake acepta como función de la página. */
const PER_PAGE = ['header', 'footer'] as const;

/** Lee el código: la definición, o el problema (con línea y columna si es de sintaxis). */
export function parseDefinition(code: string): { definition: Definition } | { problem: Problem } {
  let value: unknown;
  try {
    value = JSON5.parse(code);
  } catch (err) {
    const error = err as SyntaxError & { lineNumber?: number; columnNumber?: number };
    // «JSON5: invalid character 'x' at 3:5» → «invalid character 'x'»
    const detail = error.message.replace(/^JSON5:\s*/, '').replace(/\s+at \d+:\d+$/, '');
    return { problem: { kind: 'syntax', line: error.lineNumber ?? 1, column: error.columnNumber ?? 1, detail } };
  }
  const definition = asDefinition(value);
  if (!definition) return { problem: { kind: 'shape' } };
  const url = findUrl(definition);
  if (url) return { problem: { kind: 'url', url } };
  for (const key of PER_PAGE) {
    if (definition[key] !== undefined && mentionsPage(definition[key])) definition[key] = perPage(definition[key]);
  }
  return { definition };
}

/** Un objeto con `content`; una lista o un texto sueltos son el contenido. */
function asDefinition(value: unknown): Definition | null {
  if (Array.isArray(value) || typeof value === 'string') return { content: value };
  if (isObject(value) && 'content' in value) return value as Definition;
  return null;
}

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

/**
 * La primera dirección de internet donde pdfmake la descargaría: una imagen (`image`, el
 * diccionario `images`), un archivo adjunto (`files`, `attachment`) o una fuente. Nada sale del
 * equipo: las imágenes van dentro del código (`data:`).
 */
export function findUrl(value: unknown): string | null {
  const isUrl = (text: unknown): text is string => typeof text === 'string' && /^\s*https?:/i.test(text);
  const stack: unknown[] = [value];
  while (stack.length) {
    const item = stack.pop();
    if (Array.isArray(item)) {
      stack.push(...item);
    } else if (isObject(item)) {
      for (const [key, child] of Object.entries(item)) {
        if ((key === 'image' || key === 'src') && isUrl(child)) return child.trim();
        if ((key === 'images' || key === 'files') && isObject(child)) {
          for (const entry of Object.values(child)) {
            if (isUrl(entry)) return entry.trim();
            if (isObject(entry) && isUrl(entry.url)) return entry.url.trim();
            if (isObject(entry) && isUrl(entry.src)) return entry.src.trim();
          }
        }
        stack.push(child);
      }
    }
  }
  return null;
}

function mentionsPage(value: unknown): boolean {
  const text = JSON.stringify(value);
  return text.includes(PAGE) || text.includes(PAGES);
}

/** `value` como función de pdfmake: una copia con las marcas cambiadas por la página y el total. */
function perPage(value: unknown): (current: number, total: number) => unknown {
  return (current, total) => fill(value, String(current), String(total));
}

function fill(value: unknown, current: string, total: string): unknown {
  if (typeof value === 'string') return value.replaceAll(PAGE, current).replaceAll(PAGES, total);
  if (Array.isArray(value)) return value.map((item) => fill(item, current, total));
  if (isObject(value)) return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, fill(v, current, total)]));
  return value;
}

/** Nombre del PDF: el título del documento (`info.title`), si tiene. */
export function titleOf(definition: Definition): string | null {
  const info = definition.info;
  if (!isObject(info) || typeof info.title !== 'string') return null;
  const title = info.title.replace(/[\\/:*?"<>|]+/g, ' ').replace(/\s+/g, ' ').trim();
  return title || null;
}
