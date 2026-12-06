// «Crear PDF»: el editor de código (CodeMirror 6). Resalta el JSON5 (json5.ts), sugiere las
// propiedades de pdfmake, marca el error en su línea y muestra las imágenes incrustadas
// (`data:image/…`, muy largas) como una etiqueta.
// Los colores salen de las variables del tema (styles/create.css).
import {
  autocompletion, closeBrackets, closeBracketsKeymap, completionKeymap,
  type Completion, type CompletionContext, type CompletionResult,
} from '@codemirror/autocomplete';
import { defaultKeymap, history, historyKeymap, indentWithTab } from '@codemirror/commands';
import {
  bracketMatching, foldGutter, foldKeymap, HighlightStyle, indentOnInput, syntaxHighlighting, syntaxTree,
} from '@codemirror/language';
import { lintGutter, setDiagnostics } from '@codemirror/lint';
import { highlightSelectionMatches, searchKeymap } from '@codemirror/search';
import { EditorState } from '@codemirror/state';
import {
  Decoration, drawSelection, EditorView, highlightActiveLine, highlightActiveLineGutter, keymap, lineNumbers,
  MatchDecorator, placeholder, ViewPlugin, WidgetType, type DecorationSet, type ViewUpdate,
} from '@codemirror/view';
import { tags } from '@lezer/highlight';
import type { Change } from './edits.ts';
import { json5 } from './json5.ts';

/** Propiedad de pdfmake que sugiere el editor: su nombre y qué hace (del catálogo de textos). */
export interface KeyHelp {
  key: string;
  info: string;
}

export interface EditorOptions {
  doc: string;
  keys: KeyHelp[];
  placeholder: string;
  imageLabel: (kilobytes: number) => string;
  onChange: (code: string) => void;
}

export interface CodeEditor {
  /** Sustituye todo el código (se puede deshacer con Ctrl+Z). */
  replaceAll(code: string): void;
  /** Escribe `text` donde está el cursor. */
  insert(text: string): void;
  /** Marca el error en `line`:`column` (desde 1), o quita la marca con `null`. */
  showProblem(problem: { line: number; column: number; message: string } | null): void;
  /** Aplica los cambios del panel Diseño (de una vez: Ctrl+Z los deshace juntos). */
  apply(changes: Change[]): void;
  /** Dónde está el cursor. */
  cursor(): number;
  /** Selecciona de `from` a `to` y lo lleva a la vista (sin quitar el foco a nadie). */
  select(from: number, to: number): void;
  /** Lleva el cursor a `line`:`column`. */
  goTo(line: number, column: number): void;
  focus(): void;
  destroy(): void;
}

// Clases de los colores (styles/create.css): siguen al tema claro u oscuro.
const highlight = HighlightStyle.define([
  { tag: [tags.propertyName, tags.definition(tags.propertyName)], class: 'cm-x-key' },
  { tag: [tags.string, tags.special(tags.string)], class: 'cm-x-string' },
  { tag: [tags.number, tags.atom], class: 'cm-x-number' },
  { tag: tags.comment, class: 'cm-x-comment' },
  { tag: [tags.bracket, tags.squareBracket, tags.brace, tags.punctuation, tags.separator], class: 'cm-x-punct' },
  { tag: tags.variableName, class: 'cm-x-name' },
]);

// Una imagen incrustada: `data:image/png;base64,` y muchos caracteres.
const DATA_IMAGE = /data:image\/[a-z+.-]+;base64,[A-Za-z0-9+/=\s]{120,}/g;

class ImageWidget extends WidgetType {
  constructor(readonly label: string) {
    super();
  }

  eq(other: ImageWidget): boolean {
    return other.label === this.label;
  }

  toDOM(): HTMLElement {
    const span = document.createElement('span');
    span.className = 'cm-x-image';
    span.textContent = this.label;
    return span;
  }
}

function dataImages(label: (kilobytes: number) => string) {
  const decorator = new MatchDecorator({
    regexp: DATA_IMAGE,
    decoration: (match) => Decoration.replace({ widget: new ImageWidget(label(Math.max(1, Math.round((match[0].length * 3) / 4 / 1024)))) }),
  });
  return ViewPlugin.fromClass(class {
    decorations: DecorationSet;
    constructor(view: EditorView) {
      this.decorations = decorator.createDeco(view);
    }

    update(update: ViewUpdate) {
      this.decorations = decorator.updateDeco(update, this.decorations);
    }
  }, {
    decorations: (plugin) => plugin.decorations,
    // El cursor salta la imagen entera: no se edita a mano.
    provide: (plugin) => EditorView.atomicRanges.of((view) => view.plugin(plugin)?.decorations ?? Decoration.none),
  });
}

/** Sugiere las propiedades de pdfmake donde va una clave: tras `{` o `,`, fuera de un texto. */
function keyCompletions(keys: KeyHelp[]) {
  const options: Completion[] = keys.map(({ key, info }) => ({ label: key, type: 'property', info, apply: `${key}: ` }));
  return (context: CompletionContext): CompletionResult | null => {
    const word = context.matchBefore(/[A-Za-z]*/);
    if (!word || (word.from === word.to && !context.explicit)) return null;
    const node = syntaxTree(context.state).resolveInner(context.pos, -1);
    if (/string|comment/i.test(node.name)) return null;
    const before = context.state.sliceDoc(Math.max(0, word.from - 200), word.from).replace(/\s+$/, '');
    if (before && !/[{,]$/.test(before)) return null;
    return { from: word.from, options, validFor: /^[A-Za-z]*$/ };
  };
}

export function createEditor(parent: HTMLElement, options: EditorOptions): CodeEditor {
  const view = new EditorView({
    parent,
    state: EditorState.create({
      doc: options.doc,
      extensions: [
        lineNumbers(), highlightActiveLineGutter(), foldGutter(), lintGutter(),
        history(), drawSelection(), indentOnInput(), bracketMatching(), closeBrackets(),
        highlightActiveLine(), highlightSelectionMatches(),
        autocompletion({ override: [keyCompletions(options.keys)], icons: false }),
        keymap.of([
          ...closeBracketsKeymap, ...defaultKeymap, ...searchKeymap, ...historyKeymap, ...foldKeymap,
          ...completionKeymap, indentWithTab,
        ]),
        json5(),
        syntaxHighlighting(highlight),
        EditorState.tabSize.of(2),
        placeholder(options.placeholder),
        dataImages(options.imageLabel),
        EditorView.updateListener.of((update) => {
          if (update.docChanged) options.onChange(update.state.doc.toString());
        }),
        EditorView.contentAttributes.of({ spellcheck: 'false', autocapitalize: 'off', autocorrect: 'off' }),
      ],
    }),
  });

  const position = (line: number, column: number): number => {
    const doc = view.state.doc;
    const info = doc.line(Math.min(Math.max(1, line), doc.lines));
    return Math.min(info.from + Math.max(0, column - 1), info.to);
  };

  return {
    replaceAll(code) {
      view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: code }, selection: { anchor: 0 } });
      view.scrollDOM.scrollTop = 0;
    },
    insert(text) {
      const { from, to } = view.state.selection.main;
      view.dispatch({ changes: { from, to, insert: text }, selection: { anchor: from + text.length }, scrollIntoView: true });
      view.focus();
    },
    showProblem(problem) {
      if (!problem) {
        view.dispatch(setDiagnostics(view.state, []));
        return;
      }
      const from = position(problem.line, problem.column);
      const to = Math.min(from + 1, view.state.doc.line(view.state.doc.lineAt(from).number).to);
      view.dispatch(setDiagnostics(view.state, [{ from, to: Math.max(from, to), severity: 'error', message: problem.message }]));
    },
    apply(changes) {
      if (!changes.length) return;
      view.dispatch({ changes: [...changes].sort((a, b) => a.from - b.from), userEvent: 'input.design' });
    },
    cursor: () => view.state.selection.main.head,
    select(from, to) {
      view.dispatch({ selection: { anchor: from, head: to }, effects: EditorView.scrollIntoView(from, { y: 'start', yMargin: 40 }) });
    },
    goTo(line, column) {
      const pos = position(line, column);
      view.dispatch({ selection: { anchor: pos }, scrollIntoView: true });
      view.focus();
    },
    focus: () => view.focus(),
    destroy: () => view.destroy(),
  };
}
