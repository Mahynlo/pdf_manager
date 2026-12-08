<!--
  «Crear PDF», panel Diseño: el documento sin escribir código. A la izquierda, la estructura (la
  página y los bloques del contenido, con los de dentro de columnas y grupos); en medio, la vista
  previa (`preview`, de Create.svelte); a la derecha, las propiedades de lo elegido, en secciones
  plegables (Section.svelte). Los separadores cambian el ancho de las columnas (layout.ts lo
  recuerda). En una ventana mediana, estructura y propiedades van una encima de otra; en una
  estrecha, la estructura y, al tocar un bloque, sus propiedades («‹ Estructura» vuelve). Cada cambio es una edición pequeña del código (blocks.ts, edits.ts) que el editor aplica:
  el código sigue siendo el documento, con sus comentarios, y Ctrl+Z deshace también lo hecho aquí.
  Lo que el panel no sabe editar se edita en el código («Ver en el código»).
-->
<script module lang="ts">
  export type Selection = number[] | 'page' | null;
</script>

<script lang="ts">
  import type { Snippet } from 'svelte';
  import Icon from '$lib/Icon.svelte';
  import { openMenu } from '$lib/menu.svelte.ts';
  import { language, t } from '$texts';
  import {
    addColumn, addRow, blockAt, cellText, duplicateBlock, flatten, formatNumber, insertBlock, listItems, marginOf, moveBlock,
    newBlock, parseNumber, prop, readDesign, removeBlock, removeColumn, removeRow, renameKey, samePath, setCell, setProp,
    tableRows, wrapChanges, type Block, type BlockKind,
  } from './blocks.ts';
  import { replaceNode, setKey, setPath, type Change } from './edits.ts';
  import type { ImageData } from './image.ts';
  import { px, readSizes, saveSize, type Sizes } from './layout.ts';
  import Section from './Section.svelte';
  import Splitter from './Splitter.svelte';
  import { entryOf, plain, type SourceNode } from './source.ts';

  let { code, source, selected = $bindable(), apply, editCode, pickImage, preview }: {
    code: string;
    /** El árbol del código, o `null` si tiene un error de sintaxis. */
    source: SourceNode | null;
    selected: Selection;
    /** Aplica los cambios en el editor y elige `select` (si se da). */
    apply: (changes: Change[], select?: Selection) => void;
    /** Lleva al código, a `node` si se da. */
    editCode: (node?: SourceNode) => void;
    pickImage: () => Promise<ImageData | null>;
    /** La vista previa, en la columna del medio. */
    preview: Snippet;
  } = $props();

  const T = t.create.design;
  const S = T.sections;
  const R = t.create.resize;
  const PREVIEW_MIN = 280; // px que siempre le quedan a la vista previa
  const SPLIT = 10; // ancho de un separador (create.css)
  const F = T.fields;
  const P = T.pageFields;
  const FONTS = ['Roboto', 'Helvetica', 'Times', 'Courier'];
  const DECIMAL = language === 'es' ? ',' : '.'; // los números se muestran como se escriben en cada idioma
  const SIZES = ['A3', 'A4', 'A5', 'LETTER', 'LEGAL'];
  const ALIGNS = ['left', 'center', 'right', 'justify'] as const;
  const LAYOUTS = ['default', 'lightHorizontalLines', 'headerLineOnly', 'noBorders'] as const;
  const ICONS: Record<BlockKind | 'heading', string> = {
    text: 'type', heading: 'heading', image: 'image', svg: 'image', table: 'table', list: 'list', columns: 'columns-2',
    stack: 'layers', pageBreak: 'separator-horizontal', toc: 'list-tree', qr: 'qr-code', canvas: 'pentagon', other: 'file-code',
  };

  const design = $derived(readDesign(source));
  const blocks = $derived(design.ok ? flatten(design.blocks) : []);
  const current = $derived(design.ok && Array.isArray(selected) ? blockAt(design.blocks, selected) : undefined);
  const styles = $derived.by(() => {
    const node = design.ok ? entryOf(design.root, 'styles')?.value : undefined;
    return node?.type === 'object' ? node.entries.map((entry) => entry.key) : [];
  });

  // ── Distribución ────────────────────────────────────────────────────────

  let root = $state<HTMLElement>();
  let structureBox = $state<HTMLElement>();
  let propsBox = $state<HTMLElement>();
  let sizes = $state<Sizes>(readSizes());
  /** En una ventana estrecha: las propiedades del bloque elegido en vez de la estructura. */
  let detail = $state(false);

  function resize(key: keyof Sizes, value: number | undefined): void {
    sizes[key] = value;
    saveSize(key, value);
  }

  const width = (box: HTMLElement | undefined) => box?.offsetWidth ?? 0;

  function choose(selection: Selection): void {
    selected = selection;
    detail = true;
  }

  // ── Resumen de cada bloque en la estructura ──────────────────────────────

  function textOf(node: SourceNode): string | null {
    const value = prop(node, 'text');
    if (typeof value === 'string') return value;
    if (Array.isArray(value)) return value.map((piece) => (typeof piece === 'string' ? piece : (piece as { text?: unknown })?.text ?? '')).join('');
    return null;
  }

  function isHeading(block: Block): boolean {
    if (block.kind !== 'text' || block.node.type !== 'object') return false;
    const style = prop(block.node, 'style');
    const size = prop(block.node, 'fontSize');
    return (typeof style === 'string' && /title|heading|t[ií]tulo|header|^h\d$/i.test(style)) || (typeof size === 'number' && size >= 15);
  }

  function kindLabel(block: Block): string {
    return isHeading(block) ? T.kinds.heading : T.kinds[block.kind];
  }

  function icon(block: Block): string {
    if (isHeading(block)) return ICONS.heading;
    if (block.kind === 'list' && entryOf(block.node, 'ol')) return 'list-ordered';
    return ICONS[block.kind];
  }

  function summary(block: Block): string {
    const node = block.node;
    switch (block.kind) {
      case 'text': {
        const text = (textOf(node) ?? '').replace(/\s+/g, ' ').trim();
        return text ? (text.length > 60 ? `${text.slice(0, 60)}…` : text) : T.summary.empty;
      }
      case 'image': case 'svg': {
        const width = prop(node, 'width');
        return typeof width === 'number' ? T.summary.points(width) : '';
      }
      case 'table': {
        const rows = tableRows(node);
        return rows ? T.summary.table(rows.length, Math.max(0, ...rows.map((row) => (row.type === 'array' ? row.items.length : 0)))) : '';
      }
      case 'list': {
        const items = prop(node, 'ul') ?? prop(node, 'ol');
        return Array.isArray(items) ? T.summary.count(items.length) : '';
      }
      case 'columns': case 'stack': return T.summary.count(block.children.length);
      case 'qr': return String(prop(node, 'qr') ?? '');
      default: return '';
    }
  }

  // ── Acciones ────────────────────────────────────────────────────────────

  function wrap(): void {
    apply(wrapChanges(code, source), null);
  }

  type NewKind = Parameters<typeof newBlock>[0] | 'image';
  const ADD: { kind: NewKind; icon: string; label: string }[] = [
    { kind: 'heading', icon: 'heading', label: T.kinds.heading },
    { kind: 'text', icon: 'type', label: T.kinds.text },
    { kind: 'image', icon: 'image', label: T.kinds.image },
    { kind: 'list', icon: 'list', label: T.kinds.list },
    { kind: 'table', icon: 'table', label: T.kinds.table },
    { kind: 'columns', icon: 'columns-2', label: T.kinds.columns },
    { kind: 'pageBreak', icon: 'separator-horizontal', label: T.kinds.pageBreak },
  ];

  /**
   * Dónde va un bloque nuevo: debajo del elegido, o al final del documento. Con `top`, fuera de
   * columnas y grupos (debajo del bloque que contiene al elegido): un salto de página dentro de una
   * columna no hace nada.
   */
  function target(top = false): { parent: SourceNode; index: number; path: number[] } | null {
    if (!design.ok) return null;
    const after = top && current && current.path.length > 1 ? blockAt(design.blocks, current.path.slice(0, 1)) : current;
    if (after) return { parent: after.parent, index: after.index + 1, path: [...after.path.slice(0, -1), after.index + 1] };
    const items = design.content.type === 'array' ? design.content.items.length : 0;
    return { parent: design.content, index: items, path: [items] };
  }

  function showAdd(anchor: Element): void {
    openMenu(anchor, ADD.map(({ kind, icon, label }) => ({ label, icon, onSelect: () => void add(kind) })));
  }

  async function add(kind: NewKind): Promise<void> {
    let text: string;
    if (kind === 'image') {
      const data = await pickImage();
      if (!data) return;
      text = 'svg' in data ? `{ svg: ${JSON.stringify(data.svg)}, width: ${data.width} }` : `{ image: '${data.image}', width: ${data.width} }`;
    } else {
      const S = T.samples;
      const sample = kind === 'heading' ? S.heading : kind === 'list' ? S.item : kind === 'table' ? S.cell : kind === 'columns' ? S.column : S.text;
      text = newBlock(kind, sample);
    }
    const at = target(kind === 'pageBreak'); // después de elegir la imagen: el código pudo cambiar
    if (!at) return;
    apply(insertBlock(code, at.parent, at.index, text), at.path);
    detail = kind !== 'pageBreak';
  }

  /** «Insertar imagen» de la barra, con el panel a la vista: un bloque de imagen debajo del elegido. */
  export function addImage(): Promise<void> {
    return add('image');
  }

  function move(step: -1 | 1): void {
    if (!current) return;
    const index = current.index + step;
    if (index < 0 || current.parent.type !== 'array' || index >= current.parent.items.length) return;
    apply(moveBlock(code, current, step), [...current.path.slice(0, -1), index]);
  }

  function duplicate(): void {
    if (current) apply(duplicateBlock(code, current), [...current.path.slice(0, -1), current.index + 1]);
  }

  function remove(): void {
    if (!current) return;
    const after = current.index > 0 ? [...current.path.slice(0, -1), current.index - 1] : current.path.length > 1 ? current.path.slice(0, -1) : null;
    apply(removeBlock(code, current), after);
  }

  // ── Editar propiedades ──────────────────────────────────────────────────

  const set = (node: SourceNode, key: string, value: unknown) => apply(setProp(code, node, key, value));

  /**
   * Lo escrito en un campo numérico (coma o punto): vacío quita la propiedad; algo que no es un
   * número (o negativo sin `negative`) no cambia nada y el campo vuelve a lo que había.
   */
  function commitNumber(input: HTMLInputElement, previous: unknown, negative: boolean, done: (value: number | undefined) => void): void {
    const value = parseNumber(input.value, negative);
    if (value === null) input.value = formatNumber(previous, DECIMAL);
    else done(value);
  }
  const hex = (value: unknown) => (typeof value === 'string' && /^#[0-9a-f]{6}$/i.test(value) ? value : '#000000');

  function setMargin(node: SourceNode, key: string, side: number, input: HTMLInputElement): void {
    const margin = marginOf(prop(node, key));
    const now = margin ?? [0, 0, 0, 0];
    commitNumber(input, margin ? now[side] : undefined, true, (typed) => {
      const next = [...now];
      next[side] = typed ?? 0;
      apply(setProp(code, node, key, next.every((n) => n === 0) ? undefined : next));
    });
  }

  async function changeImage(block: Block): Promise<void> {
    const data = await pickImage();
    if (!data) return;
    const node = (design.ok && blockAt(design.blocks, block.path)?.node) || block.node;
    if ('image' in data && entryOf(node, 'image')) {
      apply(setKey(code, node, 'image', data.image));
    } else {
      const rest = Object.fromEntries(Object.entries(plain(node) as object).filter(([key]) => key !== 'image' && key !== 'svg'));
      apply(replaceNode(code, node, { ...data, ...rest }));
    }
  }

  function setItems(node: SourceNode, text: string): void {
    const entry = entryOf(node, 'ul') ?? entryOf(node, 'ol');
    if (entry) apply(replaceNode(code, entry.value, text.split('\n')));
  }

  function setNumbered(node: SourceNode, numbered: boolean): void {
    const entry = entryOf(node, numbered ? 'ul' : 'ol');
    if (entry) apply(renameKey(code, entry, numbered ? 'ol' : 'ul'));
  }

  function infoText(root: SourceNode, key: string): string {
    const info = entryOf(root, 'info')?.value;
    const value = info ? prop(info, key) : undefined;
    return typeof value === 'string' ? value : '';
  }

  /** El texto del encabezado o el pie: `''` si no hay, `null` si no es un texto sencillo. */
  function perPageText(root: SourceNode, key: 'header' | 'footer'): string | null {
    const value = entryOf(root, key)?.value;
    if (!value) return '';
    if (value.type === 'string') return value.value;
    const text = entryOf(value, 'text')?.value;
    return text?.type === 'string' ? text.value : null;
  }

  /**
   * Cambia el texto del encabezado o el pie. Uno nuevo lleva el estilo de las plantillas (centrado,
   * pequeño y separado del borde: un texto suelto, pdfmake lo pega a la esquina de la hoja); sin
   * texto, se quita.
   */
  function setPerPage(root: SourceNode, key: 'header' | 'footer', text: string): void {
    const value = entryOf(root, key)?.value;
    if (!text) apply(setKey(code, root, key, undefined));
    else if (value?.type === 'object') apply(setKey(code, value, 'text', text));
    else if (value) apply(setKey(code, root, key, text));
    else apply(setKey(code, root, key, { text, alignment: 'center', fontSize: 9, color: '#64748B', margin: [0, 20, 0, 0] }));
  }
</script>

{#snippet numberField(label: string, value: unknown, onchange: (value: number | undefined) => void)}
  <label class="field">
    <span>{label}</span>
    <input class="input input--sm" type="text" inputmode="decimal" value={formatNumber(value, DECIMAL)}
           onchange={(ev) => commitNumber(ev.currentTarget, value, false, onchange)} />
  </label>
{/snippet}

{#snippet marginField(label: string, value: unknown, onside: (side: number, input: HTMLInputElement) => void)}
  {@const margin = marginOf(value)}
  <div class="field">
    <span>{label}</span>
    <div class="design__margin">
      {#each F.sides as side, i (side)}
        <label>
          <input class="input input--sm" type="text" inputmode="decimal" value={margin ? formatNumber(margin[i], DECIMAL) : ''}
                 aria-label={`${label}: ${side}`} onchange={(ev) => onside(i, ev.currentTarget)} />
          <small>{side}</small>
        </label>
      {/each}
    </div>
  </div>
{/snippet}

{#snippet alignField(node: SourceNode)}
  {@const align = prop(node, 'alignment')}
  <div class="field">
    <span>{F.alignment}</span>
    <div class="segmented">
      {#each ALIGNS as key (key)}
        <button class="segmented__item" class:is-checked={align === key} type="button" aria-pressed={align === key}
                onclick={() => set(node, 'alignment', align === key ? undefined : key)}>{F.align[key]}</button>
      {/each}
    </div>
  </div>
{/snippet}

{#snippet colorField(node: SourceNode)}
  {@const color = prop(node, 'color')}
  <div class="field">
    <span>{F.color}</span>
    <div class="design__color">
      <input type="color" value={hex(color)} aria-label={F.color} onchange={(ev) => set(node, 'color', ev.currentTarget.value.toUpperCase())} />
      <input class="input input--sm" type="text" value={typeof color === 'string' ? color : ''} placeholder="#1E40AF" spellcheck="false"
             onchange={(ev) => set(node, 'color', ev.currentTarget.value.trim() || undefined)} />
      {#if color !== undefined}
        <button class="btn btn--sm btn--icon" type="button" title={F.colorClear} aria-label={F.colorClear}
                onclick={() => set(node, 'color', undefined)}><Icon name="x" size={14} /></button>
      {/if}
    </div>
  </div>
{/snippet}

{#snippet textStyle(node: SourceNode)}
  {#if styles.length}
    {@const style = prop(node, 'style')}
    <label class="field">
      <span>{F.style}</span>
      <select class="input input--sm select" value={typeof style === 'string' ? style : ''}
              onchange={(ev) => set(node, 'style', ev.currentTarget.value || undefined)}>
        <option value="">{F.noStyle}</option>
        {#each styles as name (name)}<option value={name}>{name}</option>{/each}
        {#if typeof style === 'string' && !styles.includes(style)}<option value={style}>{style}</option>{/if}
      </select>
    </label>
  {/if}
  {@render numberField(F.fontSize, prop(node, 'fontSize'), (value) => set(node, 'fontSize', value))}
  <div class="field">
    <span>{F.format}</span>
    <div class="design__checks">
      <label class="check"><input type="checkbox" checked={prop(node, 'bold') === true} onchange={(ev) => set(node, 'bold', ev.currentTarget.checked || undefined)} />{F.bold}</label>
      <label class="check"><input type="checkbox" checked={prop(node, 'italics') === true} onchange={(ev) => set(node, 'italics', ev.currentTarget.checked || undefined)} />{F.italics}</label>
      <label class="check"><input type="checkbox" checked={prop(node, 'decoration') === 'underline'} onchange={(ev) => set(node, 'decoration', ev.currentTarget.checked ? 'underline' : undefined)} />{F.underline}</label>
    </div>
  </div>
  {@render colorField(node)}
  {@render alignField(node)}
{/snippet}

{#snippet blockCommon(node: SourceNode)}
  {@render marginField(F.margin, prop(node, 'margin'), (side, input) => setMargin(node, 'margin', side, input))}
  <label class="check"><input type="checkbox" checked={prop(node, 'pageBreak') === 'before'}
         onchange={(ev) => set(node, 'pageBreak', ev.currentTarget.checked ? 'before' : undefined)} />{F.pageBreakBefore}</label>
{/snippet}

{#snippet advanced(node: SourceNode)}
  <p class="design__note">{T.advanced}</p>
  <button class="btn btn--sm" type="button" onclick={() => editCode(node)}><Icon name="file-code" />{T.actions.code}</button>
{/snippet}

{#snippet pageProps(root: SourceNode)}
  {@const size = prop(root, 'pageSize')}
  {@const orientation = prop(root, 'pageOrientation')}
  <Section key="document" title={S.document}>
    <label class="field">
      <span>{P.title}</span>
      <input class="input input--sm" type="text" value={infoText(root, 'title')}
             oninput={(ev) => apply(setPath(code, root, ['info', 'title'], ev.currentTarget.value || undefined))} />
    </label>
    <label class="field">
      <span>{P.author}</span>
      <input class="input input--sm" type="text" value={infoText(root, 'author')}
             oninput={(ev) => apply(setPath(code, root, ['info', 'author'], ev.currentTarget.value || undefined))} />
    </label>
  </Section>
  <Section key="sheet" title={S.sheet}>
    <div class="design__row">
      <label class="field">
        <span>{P.size}</span>
        <select class="input input--sm select" value={typeof size === 'string' ? size.toUpperCase() : size === undefined ? 'A4' : 'custom'}
                onchange={(ev) => apply(setKey(code, root, 'pageSize', ev.currentTarget.value))}>
          {#each SIZES as name (name)}<option value={name}>{name}</option>{/each}
          {#if typeof size === 'string' && !SIZES.includes(size.toUpperCase())}<option value={size.toUpperCase()}>{size}</option>{/if}
          {#if size !== undefined && typeof size !== 'string'}<option value="custom" disabled>{P.custom(JSON.stringify(size))}</option>{/if}
        </select>
      </label>
      <div class="field">
        <span>{P.orientation}</span>
        <div class="segmented">
          {#each ['portrait', 'landscape'] as const as key (key)}
            <button class="segmented__item" type="button" class:is-checked={(orientation ?? 'portrait') === key} aria-pressed={(orientation ?? 'portrait') === key}
                    onclick={() => apply(setKey(code, root, 'pageOrientation', key === 'portrait' ? undefined : key))}>{P[key]}</button>
          {/each}
        </div>
      </div>
    </div>
    {@render marginField(P.margins, prop(root, 'pageMargins'), (side, input) => setMargin(root, 'pageMargins', side, input))}
  </Section>
  {#if entryOf(root, 'defaultStyle') === undefined || entryOf(root, 'defaultStyle')?.value.type === 'object'}
    {@const style = entryOf(root, 'defaultStyle')?.value}
    {@const font = style ? prop(style, 'font') : undefined}
    <Section key="defaults" title={S.defaults}>
      <div class="design__row">
        <label class="field">
          <span>{P.font}</span>
          <select class="input input--sm select" value={typeof font === 'string' ? font : 'Roboto'}
                  onchange={(ev) => apply(setPath(code, root, ['defaultStyle', 'font'], ev.currentTarget.value))}>
            {#each FONTS as name (name)}<option value={name}>{name}</option>{/each}
            {#if typeof font === 'string' && !FONTS.includes(font)}<option value={font}>{font}</option>{/if}
          </select>
        </label>
        {@render numberField(P.fontSize, style ? prop(style, 'fontSize') : undefined, (value) => apply(setPath(code, root, ['defaultStyle', 'fontSize'], value)))}
      </div>
    </Section>
  {/if}
  <Section key="perPage" title={S.perPage}>
    {#each ['header', 'footer'] as const as key (key)}
      {@const text = perPageText(root, key)}
      <label class="field">
        <span>{P[key]}</span>
        {#if text === null}
          <button class="btn btn--sm" type="button" onclick={() => editCode(entryOf(root, key)?.value)}><Icon name="file-code" />{T.actions.code}</button>
        {:else}
          <input class="input input--sm" type="text" value={text} placeholder={key === 'footer' ? '{page} / {pages}' : ''}
                 oninput={(ev) => setPerPage(root, key, ev.currentTarget.value)} />
        {/if}
      </label>
    {/each}
    <p class="design__note">{P.pageHint}</p>
  </Section>
{/snippet}

{#snippet spacing(node: SourceNode)}
  <Section key="spacing" title={S.spacing}>{@render blockCommon(node)}</Section>
{/snippet}

{#snippet blockProps(block: Block)}
  {@const node = block.node}
  {#if block.kind === 'text'}
    {@const text = prop(node, 'text')}
    <Section key="content" title={S.content}>
      <label class="field">
        <span>{F.text}</span>
        {#if typeof text === 'string'}
          <textarea class="input design__text" rows="4" value={text} oninput={(ev) => set(node, 'text', ev.currentTarget.value)}></textarea>
        {:else}
          <span class="design__note">{T.richText}</span>
        {/if}
      </label>
      <label class="check"><input type="checkbox" checked={prop(node, 'tocItem') === true}
             onchange={(ev) => set(node, 'tocItem', ev.currentTarget.checked || undefined)} />{F.tocItem}</label>
    </Section>
    <Section key="format" title={S.format}>{@render textStyle(node)}</Section>
    {@render spacing(node)}
  {:else if block.kind === 'image' || block.kind === 'svg'}
    <Section key="image" title={S.image}>
      {#if block.kind === 'image'}
        <button class="btn btn--sm" type="button" onclick={() => changeImage(block)}><Icon name="image" />{F.changeImage}</button>
      {/if}
      {@render numberField(F.width, prop(node, 'width'), (value) => set(node, 'width', value))}
      {@render alignField(node)}
    </Section>
    {@render spacing(node)}
  {:else if block.kind === 'list'}
    {@const items = listItems(node)}
    <Section key="content" title={S.content}>
      {#if items}
        <label class="field">
          <span>{F.items}</span>
          <textarea class="input design__text" rows={Math.min(10, Math.max(3, items.length + 1))} value={items.join('\n')}
                    oninput={(ev) => setItems(node, ev.currentTarget.value)}></textarea>
        </label>
      {:else}
        <p class="design__note">{T.advanced}</p>
      {/if}
      <label class="check"><input type="checkbox" checked={entryOf(node, 'ol') !== undefined}
             onchange={(ev) => setNumbered(node, ev.currentTarget.checked)} />{F.numbered}</label>
    </Section>
    <Section key="format" title={S.format}>
      {@render numberField(F.fontSize, prop(node, 'fontSize'), (value) => set(node, 'fontSize', value))}
      {@render colorField(node)}
    </Section>
    {@render spacing(node)}
  {:else if block.kind === 'table'}
    {@const rows = tableRows(node)}
    {@const table = entryOf(node, 'table')?.value}
    {@const layout = prop(node, 'layout')}
    {#if rows && table}
      <Section key="cells" title={S.cells}>
        <div class="design__table-wrap">
          <table class="design__table" aria-label={F.cells}>
            <tbody>
              {#each rows as row, r (r)}
                <tr>
                  {#each row.type === 'array' ? row.items : [] as cell, c (c)}
                    {@const value = cellText(cell)}
                    <td>
                      {#if value === null}
                        <button class="btn btn--sm btn--ghost" type="button" title={T.actions.code} onclick={() => editCode(cell)}>…</button>
                      {:else}
                        <input class="input input--sm" type="text" value={value} aria-label={`${F.cells} ${r + 1}, ${c + 1}`}
                               oninput={(ev) => apply(setCell(code, cell, ev.currentTarget.value))} />
                      {/if}
                    </td>
                  {/each}
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
        <div class="design__checks">
          <button class="btn btn--sm" type="button" onclick={() => apply(addRow(code, node))}><Icon name="plus" size={14} />{F.addRow}</button>
          <button class="btn btn--sm" type="button" onclick={() => apply(addColumn(code, node))}><Icon name="plus" size={14} />{F.addColumn}</button>
          <button class="btn btn--sm btn--icon" type="button" title={F.removeRow} aria-label={F.removeRow} disabled={rows.length < 2}
                  onclick={() => apply(removeRow(code, node))}><Icon name="rows" size={14} /></button>
          <button class="btn btn--sm btn--icon" type="button" title={F.removeColumn} aria-label={F.removeColumn}
                  onclick={() => apply(removeColumn(code, node))}><Icon name="columns-2" size={14} /></button>
        </div>
      </Section>
      <Section key="format" title={S.format}>
        <div class="design__row">
          {@render numberField(F.headerRows, prop(table, 'headerRows'), (value) => apply(setKey(code, table, 'headerRows', value)))}
          {#if layout === undefined || typeof layout === 'string'}
            <label class="field">
              <span>{F.layout}</span>
              <select class="input input--sm select" value={layout ?? 'default'}
                      onchange={(ev) => set(node, 'layout', ev.currentTarget.value === 'default' ? undefined : ev.currentTarget.value)}>
                {#each LAYOUTS as key (key)}<option value={key}>{F.layouts[key]}</option>{/each}
                {#if typeof layout === 'string' && !(LAYOUTS as readonly string[]).includes(layout)}<option value={layout}>{layout}</option>{/if}
              </select>
            </label>
          {/if}
        </div>
      </Section>
    {:else}
      <p class="design__note">{T.advanced}</p>
    {/if}
    {@render spacing(node)}
  {:else if block.kind === 'columns'}
    <Section key="columns" title={S.columns}>
      <p class="design__note">{F.children}</p>
      {@render numberField(F.columnGap, prop(node, 'columnGap'), (value) => set(node, 'columnGap', value))}
    </Section>
    {@render spacing(node)}
  {:else if block.kind === 'stack'}
    <p class="design__note">{F.children}</p>
    {#if node.type === 'object'}{@render spacing(node)}{/if}
  {:else if block.kind === 'qr'}
    {@const value = prop(node, 'qr')}
    <Section key="content" title={S.content}>
      <label class="field">
        <span>{F.qr}</span>
        <input class="input input--sm" type="text" value={typeof value === 'string' ? value : ''} oninput={(ev) => set(node, 'qr', ev.currentTarget.value)} />
      </label>
      {@render numberField(F.qrSize, prop(node, 'fit'), (value) => set(node, 'fit', value))}
      {@render alignField(node)}
    </Section>
    {@render spacing(node)}
  {:else if block.kind === 'pageBreak'}
    <p class="design__note">{T.kinds.pageBreak}</p>
  {:else}
    {@render advanced(node)}
  {/if}
{/snippet}

<div class="design" data-detail={detail} bind:this={root}
     style:--design-structure={px(sizes.structure)} style:--design-props={px(sizes.props)}
     style:--design-side={px(sizes.side)} style:--design-tree={px(sizes.tree)}>
  <section class="card design__structure" aria-label={T.structure} bind:this={structureBox}>
    {#if !source}
      <p class="design__message"><Icon name="circle-alert" />{T.waiting}</p>
    {:else if !design.ok && design.reason === 'wrap'}
      <div class="design__message">
        <p>{T.wrap}</p>
        <button class="btn btn--primary btn--sm" type="button" onclick={wrap}>{T.wrapButton}</button>
      </div>
    {:else if !design.ok}
      <p class="design__message"><Icon name="circle-alert" />{T.shape}</p>
    {:else}
      <div class="design__tools">
        <button class="btn btn--sm" type="button" title={T.addTip} onclick={(ev) => showAdd(ev.currentTarget)}>
          <Icon name="plus" size={14} />{T.add}<Icon name="chevron-down" size={14} />
        </button>
        <span class="spacer"></span>
        <button class="btn btn--sm btn--icon" type="button" title={T.actions.up} aria-label={T.actions.up}
                disabled={!current || current.index === 0} onclick={() => move(-1)}><Icon name="arrow-up" size={15} /></button>
        <button class="btn btn--sm btn--icon" type="button" title={T.actions.down} aria-label={T.actions.down}
                disabled={!current || current.parent.type !== 'array' || current.index >= current.parent.items.length - 1}
                onclick={() => move(1)}><Icon name="arrow-down" size={15} /></button>
        <button class="btn btn--sm btn--icon" type="button" title={T.actions.duplicate} aria-label={T.actions.duplicate}
                disabled={!current} onclick={duplicate}><Icon name="copy" size={15} /></button>
        <button class="btn btn--sm btn--icon is-danger" type="button" title={T.actions.remove} aria-label={T.actions.remove}
                disabled={!current} onclick={remove}><Icon name="trash" size={15} /></button>
      </div>
      <ul class="design__list" role="listbox" aria-label={T.structure}>
        <li>
          <button class="design__item" class:is-selected={selected === 'page'} type="button" role="option" aria-selected={selected === 'page'}
                  onclick={() => choose('page')}>
            <Icon name="file" size={15} /><span class="design__item-kind">{T.page}</span>
          </button>
        </li>
        {#each blocks as block (block.path.join('.'))}
          {@const active = samePath(Array.isArray(selected) ? selected : null, block.path)}
          <li>
            <button class="design__item" class:is-selected={active} type="button" role="option" aria-selected={active}
                    style:padding-left={`${8 + block.path.length * 14}px`} onclick={() => choose(block.path)}>
              <Icon name={icon(block)} size={15} />
              <span class="design__item-kind">{kindLabel(block)}</span>
              <span class="design__item-text">{summary(block)}</span>
            </button>
          </li>
        {:else}
          <li class="design__note">{T.empty}</li>
        {/each}
      </ul>
    {/if}
  </section>

  <!-- Ventana ancha: el ancho de la estructura; mediana: el de la columna de estructura y propiedades. -->
  <Splitter class="design__split design__split--structure" label={R.structure} min={160}
            max={() => width(root) - width(propsBox) - PREVIEW_MIN - 2 * SPLIT} measure={() => width(structureBox)}
            value={sizes.structure} onresize={(value) => resize('structure', value)} onreset={() => resize('structure', undefined)} />
  <Splitter class="design__split design__split--side" label={R.side} min={260}
            max={() => width(root) - PREVIEW_MIN - SPLIT} measure={() => width(structureBox)}
            value={sizes.side} onresize={(value) => resize('side', value)} onreset={() => resize('side', undefined)} />
  <Splitter class="design__split design__split--tree" rows label={R.tree} min={96}
            max={() => (root?.offsetHeight ?? 0) - 160 - SPLIT} measure={() => structureBox?.offsetHeight ?? 0}
            value={sizes.tree} onresize={(value) => resize('tree', value)} onreset={() => resize('tree', undefined)} />

  {@render preview()}

  <Splitter class="design__split design__split--props" invert label={R.props} min={240}
            max={() => width(root) - width(structureBox) - PREVIEW_MIN - 2 * SPLIT} measure={() => width(propsBox)}
            value={sizes.props} onresize={(value) => resize('props', value)} onreset={() => resize('props', undefined)} />

  <section class="card design__props" bind:this={propsBox}
           aria-label={current ? kindLabel(current) : selected === 'page' ? T.page : T.properties}>
    <button class="btn btn--sm btn--ghost design__back" type="button" onclick={() => (detail = false)}>
      <Icon name="chevron-left" size={15} />{T.back}
    </button>
    {#if design.ok && selected === 'page'}
      <h3 class="design__title"><Icon name="file" size={16} />{T.page}</h3>
      {@render pageProps(design.root)}
    {:else if current}
      <h3 class="design__title">
        <Icon name={icon(current)} size={16} />{kindLabel(current)}
        <button class="btn btn--sm btn--ghost design__to-code" type="button" onclick={() => editCode(current.node)}>
          <Icon name="file-code" size={14} />{T.actions.code}
        </button>
      </h3>
      {#key current.path.join('.')}
        {@render blockProps(current)}
      {/key}
    {:else if design.ok}
      <p class="design__note">{T.none}</p>
    {:else}
      <h3 class="design__title"><Icon name="sliders-horizontal" size={16} />{T.properties}</h3>
    {/if}
  </section>
</div>
