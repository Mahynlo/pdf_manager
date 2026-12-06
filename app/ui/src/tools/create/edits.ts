// «Crear PDF»: los cambios del panel Diseño como ediciones pequeñas del código (source.ts). Cada
// función devuelve los trozos de texto que cambian, con posiciones del código original: el editor
// los aplica de una vez y Ctrl+Z los deshace. Lo que no se toca (comentarios, orden, formato) queda
// como estaba.
//
// Sin dependencias: lo prueban las pruebas de Python con Node (tests/test_create_design.py).
import { entryOf, keyText, toJson5, type SourceNode } from './source.ts';

/** Un trozo que cambia: el texto de `from` a `to` del código original pasa a ser `insert`. */
export interface Change {
  from: number;
  to: number;
  insert: string;
}

type Container = Extract<SourceNode, { type: 'object' | 'array' }>;
type Element = { from: number; to: number };

const elementsOf = (node: Container): Element[] => (node.type === 'object' ? node.entries : node.items);

/** Aplica los cambios a `code` (para las pruebas y para quien no tiene el editor). */
export function applyChanges(code: string, changes: Change[]): string {
  let out = code;
  for (const change of [...changes].sort((a, b) => b.from - a.from)) {
    out = out.slice(0, change.from) + change.insert + out.slice(change.to);
  }
  return out;
}

/** Los espacios del principio de la línea donde está `pos`. */
export function lineIndent(code: string, pos: number): string {
  const start = code.lastIndexOf('\n', pos - 1) + 1;
  return /^[ \t]*/.exec(code.slice(start))![0];
}

const lineStart = (code: string, pos: number) => code.lastIndexOf('\n', pos - 1) + 1;
const lineEnd = (code: string, pos: number) => {
  const end = code.indexOf('\n', pos);
  return end < 0 ? code.length : end;
};
/** ¿Solo hay espacios (o un comentario de línea) de `pos` al final de la línea? */
const restIsEmpty = (code: string, pos: number) => /^[ \t]*(\/\/.*)?$/.test(code.slice(pos, lineEnd(code, pos)));
const startsLine = (code: string, pos: number) => /^[ \t]*$/.test(code.slice(lineStart(code, pos), pos));
const multiLine = (code: string, node: Container) => code.slice(node.from, node.to).includes('\n');

/** La posición de la coma que sigue a `pos` (solo con espacios entre medias), o -1. */
function commaAfter(code: string, pos: number): number {
  const match = /^\s*,/.exec(code.slice(pos, pos + 200));
  return match ? pos + match[0].length - 1 : -1;
}

/** `value` escrito como JSON5, sangrado como la línea de `pos`. */
export function valueText(code: string, pos: number, value: unknown, quote = "'"): string {
  return toJson5(value, lineIndent(code, pos), quote);
}

/** Cambia el nodo por `value` (un texto conserva sus comillas). */
export function replaceNode(code: string, node: SourceNode, value: unknown): Change[] {
  const quote = node.type === 'string' ? node.quote : "'";
  return [{ from: node.from, to: node.to, insert: valueText(code, node.from, value, quote) }];
}

/** La sangría de un elemento nuevo del contenedor. */
function childIndent(code: string, node: Container): string {
  const elements = elementsOf(node);
  const last = elements[elements.length - 1];
  if (last && startsLine(code, last.from)) return lineIndent(code, last.from);
  return `${lineIndent(code, node.from)}  `;
}

/** Añade `text` (ya escrito) como último elemento del contenedor. */
function append(code: string, node: Container, text: string): Change[] {
  const elements = elementsOf(node);
  const last = elements[elements.length - 1];
  const close = node.to - 1;
  if (!last) {
    const [open, end] = node.type === 'object' ? ['{', '}'] : ['[', ']'];
    if (!multiLine(code, node)) return [{ from: node.from, to: node.to, insert: `${open} ${text} ${end}` }];
    const indent = lineIndent(code, node.from);
    return [{ from: node.from, to: node.to, insert: `${open}\n${indent}  ${text},\n${indent}${end}` }];
  }
  const comma = commaAfter(code, last.to);
  if (!multiLine(code, node)) {
    return comma >= 0 && comma < close
      ? [{ from: comma + 1, to: comma + 1, insert: ` ${text},` }]
      : [{ from: last.to, to: last.to, insert: `, ${text}` }];
  }
  const indent = childIndent(code, node);
  if (comma >= 0 && comma < close) {
    const at = restIsEmpty(code, comma + 1) ? lineEnd(code, comma + 1) : comma + 1;
    return [{ from: at, to: at, insert: `\n${indent}${text},` }];
  }
  const at = restIsEmpty(code, last.to) ? lineEnd(code, last.to) : last.to;
  if (at === last.to) return [{ from: at, to: at, insert: `,\n${indent}${text}` }];
  return [{ from: last.to, to: last.to, insert: ',' }, { from: at, to: at, insert: `\n${indent}${text}` }];
}

/** Quita el elemento `index` del contenedor (y su coma; la línea entera si estaba solo en ella). */
function removeAt(code: string, node: Container, index: number): Change[] {
  const elements = elementsOf(node);
  const element = elements[index];
  if (!element) return [];
  const comma = commaAfter(code, element.to);
  const end = comma >= 0 && comma < node.to - 1 ? comma + 1 : element.to;
  if (startsLine(code, element.from) && restIsEmpty(code, end) && lineEnd(code, end) < node.to - 1) {
    return [{ from: lineStart(code, element.from), to: lineEnd(code, end) + 1, insert: '' }];
  }
  if (end > element.to) {
    const spaces = /^[ \t]*/.exec(code.slice(end))![0].length;
    return [{ from: element.from, to: end + spaces, insert: '' }];
  }
  const previous = elements[index - 1];
  if (previous) return [{ from: previous.to, to: element.to, insert: '' }];
  return [{ from: element.from, to: element.to, insert: '' }];
}

/**
 * Pone `key: value` en el objeto: cambia el valor si ya está, lo añade si no; con `undefined`, lo
 * quita.
 */
export function setKey(code: string, node: SourceNode, key: string, value: unknown): Change[] {
  if (node.type !== 'object') return [];
  const entry = entryOf(node, key);
  if (entry) {
    if (value === undefined) return removeAt(code, node, node.entries.indexOf(entry));
    return replaceNode(code, entry.value, value);
  }
  if (value === undefined) return [];
  const indent = multiLine(code, node) ? childIndent(code, node) : lineIndent(code, node.from);
  return append(code, node, `${keyText(key)}: ${toJson5(value, indent)}`);
}

/**
 * Pone `value` en `keys` dentro del objeto (`['info', 'title']`): crea los objetos que falten; con
 * `undefined`, quita la última clave.
 */
export function setPath(code: string, node: SourceNode, keys: string[], value: unknown): Change[] {
  const [key, ...rest] = keys;
  if (!rest.length) return setKey(code, node, key, value);
  const entry = entryOf(node, key);
  if (entry?.value.type === 'object') return setPath(code, entry.value, rest, value);
  if (value === undefined) return [];
  const nested = rest.reduceRight<unknown>((inner, name) => ({ [name]: inner }), value);
  return setKey(code, node, key, nested);
}

/** Inserta `text` (ya escrito como JSON5) en la posición `index` de la lista. */
export function insertItem(code: string, node: SourceNode, index: number, text: string): Change[] {
  if (node.type !== 'array') return [];
  const next = node.items[index];
  if (!next) return append(code, node, text);
  if (multiLine(code, node) && startsLine(code, next.from)) {
    const indent = lineIndent(code, next.from);
    const at = lineStart(code, next.from);
    return [{ from: at, to: at, insert: `${indent}${text},\n` }];
  }
  return [{ from: next.from, to: next.from, insert: `${text}, ` }];
}

/** Quita el elemento `index` de la lista. */
export function removeItem(code: string, node: SourceNode, index: number): Change[] {
  return node.type === 'array' ? removeAt(code, node, index) : [];
}

/** Cambia de sitio los elementos `index` e `index + 1` de la lista. */
export function swapItems(code: string, node: SourceNode, index: number): Change[] {
  if (node.type !== 'array') return [];
  const [a, b] = [node.items[index], node.items[index + 1]];
  if (!a || !b) return [];
  return [
    { from: a.from, to: a.to, insert: code.slice(b.from, b.to) },
    { from: b.from, to: b.to, insert: code.slice(a.from, a.to) },
  ];
}

