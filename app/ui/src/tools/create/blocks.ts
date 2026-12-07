// «Crear PDF»: el documento como lo ve el panel Diseño: la página (las claves del objeto principal)
// y los bloques del contenido (párrafos, imágenes, tablas, listas, columnas…), con los de dentro de
// columnas y grupos. Cada bloque lleva su nodo del código (source.ts): lo que se edita en el panel
// se escribe ahí (edits.ts). Lo que el panel no sabe editar es un bloque «otro»: se edita en el
// código.
//
// Sin dependencias de la ventana: lo prueban las pruebas de Python con Node
// (tests/test_create_design.py).
import {
  insertItem, lineIndent, removeItem, replaceNode, setKey, swapItems, valueText, type Change,
} from './edits.ts';
import { entryOf, plain, quoted, type SourceEntry, type SourceNode } from './source.ts';

export type BlockKind =
  | 'text' | 'image' | 'svg' | 'table' | 'list' | 'columns' | 'stack' | 'pageBreak' | 'toc' | 'qr' | 'canvas' | 'other';

export interface Block {
  /** Dónde está: índices desde el contenido (`[2]`, o `[2, 0]` dentro de unas columnas). */
  path: number[];
  kind: BlockKind;
  node: SourceNode;
  /** La lista donde está el bloque (el contenido, o las columnas o el grupo que lo tiene). */
  parent: SourceNode;
  index: number;
  /** Los bloques de dentro (columnas y grupos). */
  children: Block[];
}

/** El documento para el panel, o por qué no se puede mostrar todavía. */
export type DesignDoc =
  | { ok: true; root: SourceNode; content: SourceNode; blocks: Block[] }
  | { ok: false; reason: 'wrap' } // el contenido no es una lista: `wrapChanges` lo prepara
  | { ok: false; reason: 'shape' }; // no es un documento

export function readDesign(root: SourceNode | null): DesignDoc {
  if (!root) return { ok: false, reason: 'shape' };
  if (root.type === 'array' || root.type === 'string') return { ok: false, reason: 'wrap' };
  const content = entryOf(root, 'content')?.value;
  if (!content) return { ok: false, reason: 'shape' };
  if (content.type !== 'array') return { ok: false, reason: 'wrap' };
  return { ok: true, root, content, blocks: blocksOf(content, []) };
}

/** Lo que convierte el documento en `{ content: [ … ] }` (para poder editarlo en el panel). */
export function wrapChanges(code: string, root: SourceNode | null): Change[] {
  if (!root) return [];
  if (root.type === 'array') {
    return [{ from: root.from, to: root.from, insert: '{\n  content: ' }, { from: root.to, to: root.to, insert: ',\n}' }];
  }
  if (root.type === 'string') {
    return [{ from: root.from, to: root.from, insert: '{\n  content: [' }, { from: root.to, to: root.to, insert: '],\n}' }];
  }
  const content = entryOf(root, 'content')?.value;
  if (!content || content.type === 'array') return [];
  return [{ from: content.from, to: content.from, insert: '[' }, { from: content.to, to: content.to, insert: ']' }];
}

function blocksOf(list: SourceNode, path: number[]): Block[] {
  if (list.type !== 'array') return [];
  return list.items.map((node, index) => {
    const kind = kindOf(node);
    const inner = kind === 'columns' ? entryOf(node, 'columns')?.value
      : kind === 'stack' ? (node.type === 'array' ? node : entryOf(node, 'stack')?.value) : undefined;
    const here = [...path, index];
    return { path: here, kind, node, parent: list, index, children: inner ? blocksOf(inner, here) : [] };
  });
}

export function kindOf(node: SourceNode): BlockKind {
  if (node.type === 'string') return 'text';
  if (node.type === 'array') return 'stack';
  if (node.type !== 'object') return 'other';
  const has = (key: string) => entryOf(node, key) !== undefined;
  if (has('text')) {
    const text = entryOf(node, 'text')!.value;
    return text.type === 'string' && text.value === '' && has('pageBreak') ? 'pageBreak' : 'text';
  }
  if (has('image')) return 'image';
  if (has('svg')) return 'svg';
  if (has('table')) return 'table';
  if (has('ul') || has('ol')) return 'list';
  if (entryOf(node, 'columns')?.value.type === 'array') return 'columns';
  if (entryOf(node, 'stack')?.value.type === 'array') return 'stack';
  if (has('toc')) return 'toc';
  if (has('qr')) return 'qr';
  if (has('canvas')) return 'canvas';
  return 'other';
}

/** Todos los bloques, de arriba abajo (los de dentro detrás de su contenedor). */
export function flatten(blocks: Block[]): Block[] {
  return blocks.flatMap((block) => [block, ...flatten(block.children)]);
}

/** El bloque en `path`. */
export function blockAt(blocks: Block[], path: number[]): Block | undefined {
  let list = blocks;
  let found: Block | undefined;
  for (const index of path) {
    found = list[index];
    if (!found) return undefined;
    list = found.children;
  }
  return found;
}

/** El bloque más de dentro que contiene la posición `pos` del código. */
export function blockAtPosition(blocks: Block[], pos: number): Block | undefined {
  for (const block of blocks) {
    if (pos >= block.node.from && pos <= block.node.to) return blockAtPosition(block.children, pos) ?? block;
  }
  return undefined;
}

export const samePath = (a: number[] | null, b: number[] | null) =>
  !!a && !!b && a.length === b.length && a.every((n, i) => n === b[i]);

// ── Leer las propiedades de un bloque ──────────────────────────────────────

/** El valor de `key` del bloque (un texto suelto solo tiene `text`). */
export function prop(node: SourceNode, key: string): unknown {
  if (node.type === 'string') return key === 'text' ? node.value : undefined;
  const entry = entryOf(node, key);
  return entry ? plain(entry.value) : undefined;
}

/** Los márgenes de pdfmake (un número, [h, v] o [izq, arriba, der, abajo]) como cuatro números. */
export function marginOf(value: unknown): [number, number, number, number] | null {
  if (typeof value === 'number') return [value, value, value, value];
  if (!Array.isArray(value) || !value.every((n) => typeof n === 'number')) return null;
  if (value.length === 2) return [value[0], value[1], value[0], value[1]];
  if (value.length === 4) return value as [number, number, number, number];
  return null;
}

/**
 * Un número de un campo del panel: con coma o con punto decimal (en español se escribe «12,5»).
 * `undefined` si el campo está vacío (quitar la propiedad); `null` si no es un número válido (o es
 * negativo sin `negative`): entonces no se cambia nada.
 */
export function parseNumber(text: string, negative = false): number | undefined | null {
  const clean = text.trim();
  if (!clean) return undefined;
  if (!/^-?(\d+([.,]\d*)?|[.,]\d+)$/.test(clean)) return null;
  const value = Number(clean.replace(',', '.'));
  return Number.isFinite(value) && (negative || value >= 0) ? value : null;
}

/** Un número para mostrarlo en un campo, con el separador decimal del idioma (`decimal`). */
export function formatNumber(value: unknown, decimal: string): string {
  return typeof value === 'number' && Number.isFinite(value) ? String(value).replace('.', decimal) : '';
}

/** Las filas de una tabla, si son una lista de listas. */
export function tableRows(node: SourceNode): SourceNode[] | null {
  const body = entryOf(entryOf(node, 'table')?.value, 'body')?.value;
  if (body?.type !== 'array' || !body.items.every((row) => row.type === 'array')) return null;
  return body.items;
}

/** El texto de una celda si se puede editar como texto (un texto, o `{ text: '…' }`). */
export function cellText(cell: SourceNode): string | null {
  if (cell.type === 'string') return cell.value;
  if (cell.type === 'number') return String(cell.value);
  const text = entryOf(cell, 'text')?.value;
  return text?.type === 'string' ? text.value : null;
}

/** Los elementos de una lista (`ul`/`ol`) si todos son textos. */
export function listItems(node: SourceNode): string[] | null {
  const list = (entryOf(node, 'ul') ?? entryOf(node, 'ol'))?.value;
  if (list?.type !== 'array' || !list.items.every((item) => item.type === 'string')) return null;
  return list.items.map((item) => (item as { value: string }).value);
}

// ── Cambiar un bloque ───────────────────────────────────────────────────────

/**
 * Pone `key: value` en el bloque (con `undefined`, la quita). Un texto suelto (`'Hola'`) que recibe
 * otra propiedad pasa a ser un objeto: `{ text: 'Hola', bold: true }`.
 */
export function setProp(code: string, node: SourceNode, key: string, value: unknown): Change[] {
  if (node.type === 'string') {
    if (key === 'text') return replaceNode(code, node, value ?? '');
    if (value === undefined) return [];
    return replaceNode(code, node, { text: node.value, [key]: value });
  }
  return setKey(code, node, key, value);
}

/** Cambia el nombre de una clave (`ul` → `ol`) sin tocar su valor. */
export function renameKey(code: string, entry: SourceEntry, name: string): Change[] {
  const key = /^(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|[^\s:]+)/.exec(code.slice(entry.from, entry.to))!;
  return [{ from: entry.from, to: entry.from + key[0].length, insert: name }];
}

/** Cambia el texto de una celda (`'…'` o `{ text: '…' }`). */
export function setCell(code: string, cell: SourceNode, text: string): Change[] {
  if (cell.type === 'object') return setKey(code, cell, 'text', text);
  return replaceNode(code, cell, text);
}

/** Añade una fila (vacía, con las columnas de la última) o una columna (al final de cada fila). */
export function addRow(code: string, node: SourceNode): Change[] {
  const body = entryOf(entryOf(node, 'table')?.value, 'body')?.value;
  const rows = tableRows(node);
  if (!body || !rows) return [];
  const columns = Math.max(1, ...rows.map((row) => (row.type === 'array' ? row.items.length : 0)));
  return insertItem(code, body, rows.length, valueText(code, rows[0]?.from ?? body.from, Array(columns).fill('')));
}

export function addColumn(code: string, node: SourceNode): Change[] {
  const table = entryOf(node, 'table')?.value;
  const rows = tableRows(node);
  if (!table || !rows) return [];
  const changes = rows.flatMap((row) => insertItem(code, row, Infinity, "''"));
  const widths = entryOf(table, 'widths')?.value;
  if (widths?.type === 'array') changes.push(...insertItem(code, widths, Infinity, "'auto'"));
  return changes;
}

export function removeRow(code: string, node: SourceNode): Change[] {
  const body = entryOf(entryOf(node, 'table')?.value, 'body')?.value;
  const rows = tableRows(node);
  if (!body || !rows || rows.length < 2) return [];
  return removeItem(code, body, rows.length - 1);
}

export function removeColumn(code: string, node: SourceNode): Change[] {
  const table = entryOf(node, 'table')?.value;
  const rows = tableRows(node);
  if (!table || !rows || rows.some((row) => row.type !== 'array' || row.items.length < 2)) return [];
  const changes = rows.flatMap((row) => removeItem(code, row, (row as { items: SourceNode[] }).items.length - 1));
  const widths = entryOf(table, 'widths')?.value;
  if (widths?.type === 'array' && widths.items.length > 1) changes.push(...removeItem(code, widths, widths.items.length - 1));
  return changes;
}

/** Inserta `text` (JSON5 ya escrito) en la lista `parent`, en `index`. */
export function insertBlock(code: string, parent: SourceNode, index: number, text: string): Change[] {
  const sample = parent.type === 'array' ? (parent.items[index] ?? parent.items[parent.items.length - 1]) : undefined;
  const indent = sample ? lineIndent(code, sample.from) : `${lineIndent(code, parent.from)}  `;
  return insertItem(code, parent, index, text.split('\n').join(`\n${indent}`));
}

export function removeBlock(code: string, block: Block): Change[] {
  return removeItem(code, block.parent, block.index);
}

/** Sube (`-1`) o baja (`1`) el bloque un puesto dentro de su lista. */
export function moveBlock(code: string, block: Block, step: -1 | 1): Change[] {
  return swapItems(code, block.parent, step < 0 ? block.index - 1 : block.index);
}

export function duplicateBlock(code: string, block: Block): Change[] {
  return insertItem(code, block.parent, block.index + 1, code.slice(block.node.from, block.node.to));
}

/** El código de un bloque nuevo del panel (los textos los pone la ventana, en su idioma). */
export function newBlock(kind: 'text' | 'heading' | 'list' | 'table' | 'columns' | 'pageBreak', sample: string): string {
  switch (kind) {
    case 'text': return `{ text: ${quoted(sample)} }`;
    case 'heading': return `{ text: ${quoted(sample)}, fontSize: 16, bold: true, margin: [0, 10, 0, 6] }`;
    case 'list': return `{ ul: [${quoted(sample)}, ${quoted(sample)}] }`;
    case 'table': return `{\n  table: {\n    headerRows: 1,\n    widths: ['*', '*'],\n    body: [\n      [${quoted(sample)}, ${quoted(sample)}],\n      ['', ''],\n    ],\n  },\n}`;
    case 'columns': return `{ columns: [{ text: ${quoted(sample)} }, { text: ${quoted(sample)} }], columnGap: 20 }`;
    case 'pageBreak': return "{ text: '', pageBreak: 'after' }";
  }
}
