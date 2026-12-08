// «Crear PDF»: el lenguaje JSON5 para CodeMirror. Un tokenizador sencillo (StreamLanguage): lo que
// va antes de `:` es una clave; además textos, números, comentarios, `true`/`false`/`null` y
// llaves. La sangría sigue a las llaves y corchetes abiertos, y cada `{` o `[` se puede plegar.
// (El modo de JavaScript no sirve: toma el `{` del principio por un bloque de código.)
import { foldService, LanguageSupport, matchBrackets, StreamLanguage, type StringStream } from '@codemirror/language';

interface State {
  depth: number; // llaves y corchetes abiertos
  comment: boolean; // dentro de /* … */
}

const IDENTIFIER = /^[A-Za-z_$][\w$]*/;
const NUMBER = /^[+-]?(?:0x[\da-f]+|(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?|Infinity|NaN)/i;
const ATOMS = new Set(['true', 'false', 'null', 'Infinity', 'NaN']);

function skipString(stream: StringStream, quote: string): void {
  let escaped = false;
  let next: string | void;
  while ((next = stream.next()) != null) {
    if (next === quote && !escaped) return;
    escaped = !escaped && next === '\\';
  }
}

const language = StreamLanguage.define<State>({
  name: 'json5',
  startState: () => ({ depth: 0, comment: false }),
  copyState: (state) => ({ ...state }),
  token(stream, state) {
    if (state.comment) {
      state.comment = !stream.skipTo('*/');
      if (state.comment) stream.skipToEnd();
      else stream.match('*/');
      return 'comment';
    }
    if (stream.eatSpace()) return null;
    if (stream.match('//')) {
      stream.skipToEnd();
      return 'comment';
    }
    if (stream.match('/*')) {
      state.comment = true;
      return this.token!(stream, state);
    }
    const char = stream.peek()!;
    if (char === '"' || char === "'") {
      stream.next();
      skipString(stream, char);
      return stream.match(/^\s*:/, false) ? 'propertyName' : 'string';
    }
    if (stream.match(NUMBER)) return 'number';
    const word = stream.match(IDENTIFIER) as RegExpMatchArray | null;
    if (word) {
      if (stream.match(/^\s*:/, false)) return 'propertyName';
      return ATOMS.has(word[0]) ? 'atom' : 'variableName';
    }
    stream.next();
    if (char === '{' || char === '[') state.depth++;
    if (char === '}' || char === ']') state.depth = Math.max(0, state.depth - 1);
    return /[{}[\]]/.test(char) ? 'bracket' : 'punctuation';
  },
  indent(state, textAfter, context) {
    const closing = /^\s*[}\]]/.test(textAfter) ? 1 : 0;
    return Math.max(0, state.depth - closing) * context.unit;
  },
  languageData: {
    commentTokens: { line: '//', block: { open: '/*', close: '*/' } },
    closeBrackets: { brackets: ['[', '{', "'", '"'] },
    indentOnInput: /^\s*[}\]]$/,
  },
});

/** Pliega lo que abre la última `{` o `[` de la línea, si se cierra en otra. */
const folding = foldService.of((state, lineStart, lineEnd) => {
  const text = state.sliceDoc(lineStart, lineEnd);
  for (let i = text.length - 1; i >= 0; i--) {
    if (text[i] !== '{' && text[i] !== '[') continue;
    const match = matchBrackets(state, lineStart + i, 1);
    if (!match?.matched || !match.end) return null;
    if (state.doc.lineAt(match.end.from).number === state.doc.lineAt(lineStart).number) return null;
    return { from: lineStart + i + 1, to: match.end.from };
  }
  return null;
});

export function json5(): LanguageSupport {
  return new LanguageSupport(language, [folding]);
}
