// «Crear PDF»: el código JSON5 como árbol con la posición de cada valor en el texto. Lo usa el panel
// Diseño (blocks.ts, edits.ts) para cambiar solo el trozo de código de lo que se edita: el resto
// (comentarios, orden, formato) queda como lo escribió el usuario.
//
// El PDF no sale de aquí: lo hace definition.ts con la librería json5. Si este lector no entiende
// el código (un error de sintaxis), el panel espera a que se corrija.
//
// Sin dependencias: lo prueban las pruebas de Python con Node (tests/test_create_design.py).

export type SourceNode =
  | { type: 'object'; from: number; to: number; entries: SourceEntry[] }
  | { type: 'array'; from: number; to: number; items: SourceNode[] }
  | { type: 'string'; from: number; to: number; value: string; quote: string }
  | { type: 'number'; from: number; to: number; value: number }
  | { type: 'literal'; from: number; to: number; value: boolean | null };

/** Una clave de un objeto: `from` es el principio de la clave y `to` el final del valor. */
export interface SourceEntry {
  key: string;
  from: number;
  to: number;
  value: SourceNode;
}

/** El árbol del código, o `null` si no es JSON5 válido. */
export function parseSource(code: string): SourceNode | null {
  try {
    const reader = new Reader(code);
    const node = reader.value();
    reader.space();
    return reader.done() ? node : null;
  } catch {
    return null;
  }
}

const ID_START = /[A-Za-z_$À-￿]/;
const ID_PART = /[\w$À-￿]/;
const ESCAPES: Record<string, string> = { b: '\b', f: '\f', n: '\n', r: '\r', t: '\t', v: '\v', 0: '\0' };

class Reader {
  pos = 0;
  readonly code: string;

  constructor(code: string) {
    this.code = code;
  }

  done(): boolean {
    return this.pos >= this.code.length;
  }

  fail(): never {
    throw new SyntaxError(`JSON5 at ${this.pos}`);
  }

  /** Salta espacios y comentarios. */
  space(): void {
    const code = this.code;
    while (this.pos < code.length) {
      const ch = code[this.pos];
      if (/\s|﻿/.test(ch)) {
        this.pos++;
      } else if (code.startsWith('//', this.pos)) {
        const end = code.indexOf('\n', this.pos);
        this.pos = end < 0 ? code.length : end + 1;
      } else if (code.startsWith('/*', this.pos)) {
        const end = code.indexOf('*/', this.pos + 2);
        if (end < 0) this.fail();
        this.pos = end + 2;
      } else {
        break;
      }
    }
  }

  value(): SourceNode {
    this.space();
    const ch = this.code[this.pos];
    if (ch === '{') return this.object();
    if (ch === '[') return this.array();
    if (ch === '"' || ch === "'") return this.string();
    const from = this.pos;
    for (const [word, value] of [['true', true], ['false', false], ['null', null]] as const) {
      if (this.code.startsWith(word, from) && !ID_PART.test(this.code[from + word.length] ?? '')) {
        this.pos += word.length;
        return { type: 'literal', from, to: this.pos, value };
      }
    }
    return this.number();
  }

  object(): SourceNode {
    const from = this.pos++;
    const entries: SourceEntry[] = [];
    for (;;) {
      this.space();
      if (this.code[this.pos] === '}') break;
      const keyFrom = this.pos;
      const key = this.key();
      this.space();
      if (this.code[this.pos++] !== ':') this.fail();
      const value = this.value();
      entries.push({ key, from: keyFrom, to: value.to, value });
      this.space();
      if (this.code[this.pos] === ',') this.pos++;
      else if (this.code[this.pos] !== '}') this.fail();
    }
    this.pos++;
    return { type: 'object', from, to: this.pos, entries };
  }

  key(): string {
    const ch = this.code[this.pos];
    if (ch === '"' || ch === "'") return (this.string() as { value: string }).value;
    if (!ch || !ID_START.test(ch)) this.fail();
    const from = this.pos;
    while (this.pos < this.code.length && ID_PART.test(this.code[this.pos])) this.pos++;
    return this.code.slice(from, this.pos);
  }

  array(): SourceNode {
    const from = this.pos++;
    const items: SourceNode[] = [];
    for (;;) {
      this.space();
      if (this.code[this.pos] === ']') break;
      items.push(this.value());
      this.space();
      if (this.code[this.pos] === ',') this.pos++;
      else if (this.code[this.pos] !== ']') this.fail();
    }
    this.pos++;
    return { type: 'array', from, to: this.pos, items };
  }

  string(): SourceNode {
    const from = this.pos;
    const quote = this.code[this.pos++];
    let value = '';
    for (;;) {
      if (this.done()) this.fail();
      const ch = this.code[this.pos++];
      if (ch === quote) break;
      if (ch === '\n' || ch === '\r') this.fail();
      if (ch !== '\\') {
        value += ch;
        continue;
      }
      const next = this.code[this.pos++];
      if (next === undefined) this.fail();
      if (next in ESCAPES) value += ESCAPES[next];
      else if (next === 'x') value += this.hex(2);
      else if (next === 'u') value += this.hex(4);
      else if (next === '\r') this.pos += this.code[this.pos] === '\n' ? 1 : 0; // línea partida
      else if (next !== '\n' && next !== ' ' && next !== ' ') value += next;
    }
    return { type: 'string', from, to: this.pos, value, quote };
  }

  hex(length: number): string {
    const digits = this.code.slice(this.pos, this.pos + length);
    if (!new RegExp(`^[0-9a-fA-F]{${length}}$`).test(digits)) this.fail();
    this.pos += length;
    return String.fromCharCode(parseInt(digits, 16));
  }

  number(): SourceNode {
    const from = this.pos;
    const match = /^[+-]?(?:Infinity|NaN|0[xX][0-9a-fA-F]+|(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)/.exec(this.code.slice(from, from + 400));
    if (!match) this.fail();
    this.pos += match[0].length;
    const text = match[0].replace(/^\+/, '');
    const negative = text.startsWith('-');
    const body = negative ? text.slice(1) : text;
    const magnitude = body === 'Infinity' ? Infinity : body === 'NaN' ? NaN : Number(body);
    return { type: 'number', from, to: this.pos, value: negative ? -magnitude : magnitude };
  }
}

/** El valor de JavaScript de un nodo (para leer lo que el panel muestra). */
export function plain(node: SourceNode): unknown {
  switch (node.type) {
    case 'object': return Object.fromEntries(node.entries.map((entry) => [entry.key, plain(entry.value)]));
    case 'array': return node.items.map(plain);
    default: return node.value;
  }
}

/** La entrada `key` de un objeto (la última, si se repite: es la que vale). */
export function entryOf(node: SourceNode | null | undefined, key: string): SourceEntry | undefined {
  if (node?.type !== 'object') return undefined;
  for (let i = node.entries.length - 1; i >= 0; i--) if (node.entries[i].key === key) return node.entries[i];
  return undefined;
}

// ── Escribir JSON5 ──────────────────────────────────────────────────────────

const KEY = /^[A-Za-z_$][\w$]*$/;
const WIDTH = 72;

/** `value` como JSON5: en una línea si cabe, si no, un elemento por línea. */
export function toJson5(value: unknown, indent = '', quote = "'"): string {
  const inline = oneLine(value, quote);
  if (inline.length + indent.length <= WIDTH || typeof value !== 'object' || value === null) return inline;
  const inner = `${indent}  `;
  if (Array.isArray(value)) return `[\n${value.map((item) => `${inner}${toJson5(item, inner, quote)},`).join('\n')}\n${indent}]`;
  const entries = Object.entries(value).map(([k, v]) => `${inner}${keyText(k)}: ${toJson5(v, inner, quote)},`);
  return `{\n${entries.join('\n')}\n${indent}}`;
}

/** Un texto entre comillas (simples, salvo que se pidan dobles). */
export function quoted(text: string, quote = "'"): string {
  const escaped = text.replace(/\\/g, '\\\\').replace(/\n/g, '\\n').replace(/\r/g, '\\r').replace(/\t/g, '\\t');
  return `${quote}${escaped.split(quote).join(`\\${quote}`)}${quote}`;
}

function oneLine(value: unknown, quote: string): string {
  if (typeof value === 'string') return quoted(value, quote);
  if (Array.isArray(value)) return `[${value.map((item) => oneLine(item, quote)).join(', ')}]`;
  if (typeof value === 'object' && value !== null) {
    const entries = Object.entries(value).map(([k, v]) => `${keyText(k)}: ${oneLine(v, quote)}`);
    return entries.length ? `{ ${entries.join(', ')} }` : '{}';
  }
  return String(value);
}

export const keyText = (name: string) => (KEY.test(name) ? name : quoted(name));
