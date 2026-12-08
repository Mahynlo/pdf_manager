<!--
  «Crear PDF»: el documento se escribe como código de pdfmake (JSON5, editor.ts) y la vista previa
  se rehace al dejar de escribir (builder.ts hace el PDF en un worker; preview.ts dibuja sus páginas
  con el motor PDFium de la app). «Abrir en el visor» lo abre como documento nuevo: allí se guarda.
  El código se recuerda en este equipo (localStorage) hasta la próxima vez, y el menú «Archivo» lo
  abre y lo guarda como archivo .json5 (servicio `create` de Python, con los diálogos del sistema o
  del navegador). Si no cabe en localStorage, se avisa.
  «Código | Diseño» elige cómo se edita: el código a la izquierda y la vista previa a la derecha (el
  separador cambia el ancho), o el panel Diseño (Design.svelte), que edita el mismo código sin
  escribirlo y lleva la vista previa en medio. Al cambiar de uno a otro, el bloque elegido y el
  cursor se siguen. En una ventana estrecha, código, diseño y vista previa van en pestañas. Ver
  docs/web/crear-pdf.md.
-->
<script lang="ts">
  import { onDestroy, onMount, tick } from 'svelte';
  import ToolHeader from '$lib/components/ToolHeader.svelte';
  import Icon from '$lib/Icon.svelte';
  import { call } from '$lib/api.ts';
  import { pickImageFiles } from '$lib/images/pick.ts';
  import { openMenu } from '$lib/menu.svelte.ts';
  import { setStatus, toast } from '$lib/ui.ts';
  import { t, tip } from '$texts';
  import { shell } from '../../shell/shell.svelte.ts';
  import type { Tool } from '../../shell/tools.ts';
  import { blockAt, blockAtPosition, readDesign } from './blocks.ts';
  import { Builder } from './builder.ts';
  import Design, { type Selection } from './Design.svelte';
  import type { Change } from './edits.ts';
  import type { Problem } from './definition.ts';
  import { createEditor, type CodeEditor } from './editor.ts';
  import { imageCode, imageData, type ImageData } from './image.ts';
  import { px, readSizes, saveSize } from './layout.ts';
  import { MAX_PAGES, releasePages, renderPages } from './preview.ts';
  import { parseSource, type SourceNode } from './source.ts';
  import Splitter from './Splitter.svelte';
  import { blank, template, TEMPLATE_KEYS } from './templates.ts';

  const T = t.create;
  const DRAFT = 'create-pdf-code';
  const VIEW = 'create-pdf-view'; // código o diseño, la última vez
  const FILE = 'create-pdf-file'; // el archivo .json5 del código: { name, path, saved }
  const BUILD_DELAY = 400; // ms sin escribir antes de rehacer la vista previa
  const SAVE_DELAY = 1000;
  const DOCS = 'https://pdfmake.github.io/docs/';
  const VIEW_ICONS = { code: 'file-code', design: 'sliders-horizontal', preview: 'eye' } as const;

  let { tool }: { tool: Tool } = $props();

  let host: HTMLElement;
  let previewBox = $state<HTMLElement>();
  let body = $state<HTMLElement>();
  let codeBox = $state<HTMLElement>();
  /** El ancho del código que se arrastró (layout.ts); si no, el de siempre. */
  let codeWidth = $state(readSizes().code);
  let editor: CodeEditor | null = null;
  let designPanel = $state<ReturnType<typeof Design>>();
  const builder = new Builder();

  /** El archivo .json5 del código (`path` lo da Python; en el navegador, una ruta de la ventana). */
  interface CodeFile { name: string; path: string }

  const draft = readDraft() ?? template('welcome');
  const remembered = readFile();
  let code = $state.raw(draft);
  let file = $state.raw<CodeFile | null>(remembered?.file ?? null);
  /** El código tal como está en el archivo (null: no se sabe, tras cerrar con cambios). */
  let savedCode: string | null = remembered?.saved ? draft : null;
  /** El código tiene cambios que no están en su archivo. */
  let modified = $state(remembered !== null && !remembered.saved);
  /** Ya se avisó de que el código no cabe en localStorage (hasta que vuelva a caber). */
  let draftWarned = false;
  /** A la izquierda: el código o el panel Diseño. */
  let left = $state<'code' | 'design'>(readView());
  /** En una ventana estrecha: lo de la izquierda o la vista previa. */
  let pane = $state<'left' | 'preview'>('left');
  /** El árbol del código para el panel Diseño (solo se lee mientras se ve). */
  let source = $state.raw<SourceNode | null>(null);
  let selected = $state<Selection>(null);
  let building = $state(false);
  let problem = $state.raw<Problem | null>(null);
  let pages = $state.raw<string[]>([]);
  let total = $state(0);
  let pdf: { data: ArrayBuffer; title: string | null; code: string } | null = null;
  let buildTimer = 0;
  let saveTimer = 0;
  let renderSerial = 0;
  /** El ancho con el que se dibujaron las páginas: si la columna cambia mucho, se redibujan. */
  let renderedWidth = 0;

  function readView(): 'code' | 'design' {
    try {
      return localStorage.getItem(VIEW) === 'design' ? 'design' : 'code';
    } catch {
      return 'code';
    }
  }

  function readDraft(): string | null {
    try {
      return localStorage.getItem(DRAFT);
    } catch {
      return null;
    }
  }

  function readFile(): { file: CodeFile; saved: boolean } | null {
    try {
      const value = JSON.parse(localStorage.getItem(FILE) ?? 'null');
      if (typeof value?.name !== 'string' || typeof value?.path !== 'string') return null;
      return { file: { name: value.name, path: value.path }, saved: value.saved === true };
    } catch {
      return null;
    }
  }

  /**
   * Recuerda el código y su archivo en este equipo. Si el código no cabe (imágenes muy grandes) se
   * queda el de antes, y se avisa una vez si no está a salvo en su archivo.
   */
  function saveDraft(): void {
    clearTimeout(saveTimer);
    let stored = false;
    try {
      localStorage.setItem(DRAFT, code);
      stored = true;
    } catch {
      // sin almacenamiento, o no cabe
    }
    try {
      if (file) localStorage.setItem(FILE, JSON.stringify({ ...file, saved: stored && !modified }));
      else localStorage.removeItem(FILE);
    } catch {
      // sin almacenamiento
    }
    if (stored) draftWarned = false;
    else if (!draftWarned && (!file || modified)) {
      draftWarned = true;
      toast(T.draftTooBig, 'warning', 10_000);
    }
  }

  function resizeCode(value: number | undefined): void {
    codeWidth = value;
    saveSize('code', value);
  }

  function changed(next: string): void {
    code = next;
    modified = file !== null && next !== savedCode;
    if (left === 'design') source = parseSource(next);
    clearTimeout(buildTimer);
    buildTimer = window.setTimeout(refresh, BUILD_DELAY);
    clearTimeout(saveTimer);
    saveTimer = window.setTimeout(saveDraft, SAVE_DELAY);
  }

  /** El detalle de un error de JSON5 (en inglés), traducido si es de los habituales. */
  function syntaxDetail(detail: string): string {
    const char = /^invalid character '(.+)'$/.exec(detail);
    if (char) return T.problem.unexpected(char[1]);
    if (detail === 'invalid end of input') return T.problem.unfinished;
    return detail;
  }

  function describe(p: Problem): string {
    switch (p.kind) {
      case 'syntax': return T.problem.syntax(p.line, p.column, syntaxDetail(p.detail));
      case 'shape': return T.problem.shape;
      case 'url': return T.problem.url(p.url);
      case 'pdf': return T.problem.pdf(p.detail);
      case 'timeout': return T.problem.timeout;
    }
  }

  /** Hace el PDF del código actual; si sale, rehace la vista previa. */
  async function refresh(): Promise<void> {
    clearTimeout(buildTimer);
    const source = code;
    building = true;
    const result = await builder.build(source);
    if (!result) return; // llegó otro código: lo atiende su propia llamada
    building = false;
    if ('problem' in result) {
      problem = result.problem;
      editor?.showProblem(problem.kind === 'syntax' ? { ...problem, message: describe(problem) } : null);
      return;
    }
    problem = null;
    editor?.showProblem(null);
    pdf = { data: result.pdf, title: result.title, code: source };
    await showPages(result.pdf);
  }

  async function showPages(data: ArrayBuffer): Promise<void> {
    const serial = ++renderSerial;
    const width = (previewBox?.clientWidth || innerWidth) - 32;
    renderedWidth = width;
    try {
      const rendered = await renderPages(data, Math.max(240, width), () => serial !== renderSerial);
      if (!rendered) return;
      releasePages(pages);
      pages = rendered.pages;
      total = rendered.total;
    } catch (err) {
      console.error(err);
    }
  }

  /**
   * Cambia lo de la izquierda. Al ir al diseño se elige el bloque donde estaba el cursor; al volver
   * al código, el cursor va al bloque elegido.
   */
  async function showView(view: 'code' | 'design'): Promise<void> {
    pane = 'left';
    if (view === left) return;
    left = view;
    try {
      localStorage.setItem(VIEW, view);
    } catch {
      // Sin almacenamiento: la próxima vez empieza por el código.
    }
    if (view === 'design') {
      source = parseSource(code);
      const design = readDesign(source);
      const block = design.ok && editor ? blockAtPosition(design.blocks, editor.cursor()) : undefined;
      if (block) selected = block.path;
      return;
    }
    const design = readDesign(source);
    const block = design.ok && Array.isArray(selected) ? blockAt(design.blocks, selected) : undefined;
    await tick();
    if (block) editor?.select(block.node.from, block.node.to);
    editor?.focus();
  }

  /** Lo que cambia el panel Diseño: al editor (y a su historial), y el bloque que queda elegido. */
  function applyDesign(changes: Change[], select: Selection | undefined = undefined): void {
    editor?.apply(changes);
    if (select !== undefined) selected = select;
  }

  /** «Ver en el código»: el código, con `node` seleccionado. */
  async function editCode(node: SourceNode | undefined = undefined): Promise<void> {
    left = 'code';
    pane = 'left';
    await tick();
    if (node) editor?.select(node.from, node.to);
    editor?.focus();
  }

  async function goToProblem(line: number, column: number): Promise<void> {
    await editCode();
    editor?.goTo(line, column);
  }

  async function pickImage(): Promise<ImageData | null> {
    const [file] = await pickImageFiles();
    if (!file) return null;
    try {
      return await imageData(file.blob);
    } catch {
      toast(T.imageFailed(file.name), 'danger');
      return null;
    }
  }

  /**
   * Cambia todo el código (una plantilla, el documento en blanco, un archivo abierto); Ctrl+Z lo
   * deshace. Queda unido a `linked`, o a ningún archivo: «Guardar código» preguntará dónde.
   */
  function replaceCode(text: string, linked: CodeFile | null, message: string): void {
    const next = text.replace(/\r\n?/g, '\n'); // como lo deja el editor: si no, un archivo de Windows siempre tendría cambios
    file = linked;
    savedCode = linked ? next : null;
    editor?.replaceAll(next);
    modified = false;
    selected = null;
    saveDraft();
    toast(message);
  }

  function showTemplates(anchor: Element): void {
    openMenu(anchor, TEMPLATE_KEYS.map((key) => ({
      label: T.templates[key].name,
      onSelect: () => replaceCode(template(key), null, T.templateLoaded(T.templates[key].name)),
    })));
  }

  function showFileMenu(anchor: Element): void {
    openMenu(anchor, [
      { label: T.file.blank, icon: 'file-plus', onSelect: () => replaceCode(blank(), null, T.file.blankDone) },
      { label: T.file.open, icon: 'folder-open', onSelect: openCode },
      'separator',
      { label: tip(T.file.save), icon: 'save', onSelect: () => saveCode(false) },
      { label: tip(T.file.saveAs), icon: 'save', onSelect: () => saveCode(true) },
    ]);
  }

  async function openCode(): Promise<void> {
    try {
      const opened = await call<{ path: string; name: string; text: string } | null>('create.open_code');
      if (opened) replaceCode(opened.text, { name: opened.name, path: opened.path }, T.file.opened(opened.name));
    } catch (err) {
      toast((err as Error).message, 'danger');
    }
  }

  /** «Guardar código»: en su archivo, o pregunta dónde si no tiene. Con `ask`, «Guardar código como…». */
  async function saveCode(ask: boolean): Promise<void> {
    const text = code;
    const name = file?.name ?? pdf?.title ?? T.untitled;
    try {
      const saved = await call<{ path: string; name: string } | null>('create.save_code', text, name, ask ? null : file?.path ?? null);
      if (!saved) return;
      file = { name: saved.name, path: saved.path };
      savedCode = text;
      modified = code !== text;
      saveDraft();
      setStatus(T.file.saved(saved.name));
    } catch (err) {
      toast((err as Error).message, 'danger');
    }
  }

  /** Ctrl+S y Ctrl+Shift+S guardan el código (el shell da las teclas a la pestaña activa). */
  export function onKey(ev: KeyboardEvent): boolean {
    if (!ev.ctrlKey || ev.altKey || ev.key.toLowerCase() !== 's') return false;
    void saveCode(ev.shiftKey);
    return true;
  }

  async function insertImages(): Promise<void> {
    if (left === 'design' && designPanel) {
      await designPanel.addImage();
      return;
    }
    const files = await pickImageFiles();
    const pieces: string[] = [];
    for (const { name, blob } of files) {
      try {
        pieces.push(await imageCode(blob));
      } catch {
        toast(T.imageFailed(name), 'danger');
      }
    }
    if (pieces.length) editor?.insert(pieces.map((piece) => `${piece},\n`).join(''));
  }

  async function openInViewer(): Promise<void> {
    if (!pdf || pdf.code !== code) await refresh();
    if (problem) {
      toast(describe(problem), 'danger');
      return;
    }
    if (!pdf) return;
    const name = `${pdf.title ?? file?.name.replace(/\.json5?$/i, '') ?? T.untitled}.pdf`;
    try {
      if (await shell.openCreated(name, pdf.data)) setStatus(T.opened(name));
    } catch (err) {
      toast((err as Error).message, 'danger');
    }
  }

  // Al arrastrar un separador (o cambiar de vista o de ventana), las páginas se redibujan al ancho
  // nuevo para que no se vean borrosas.
  $effect(() => {
    const box = previewBox;
    if (!box) return;
    let timer = 0;
    const observer = new ResizeObserver(() => {
      clearTimeout(timer);
      timer = window.setTimeout(() => {
        const width = box.clientWidth - 32;
        if (pdf && width > 0 && Math.abs(width - renderedWidth) > 48) void showPages(pdf.data);
      }, 250);
    });
    observer.observe(box);
    return () => {
      observer.disconnect();
      clearTimeout(timer);
    };
  });

  onMount(() => {
    editor = createEditor(host, {
      doc: code,
      keys: Object.entries(T.keys).map(([key, info]) => ({ key, info })),
      placeholder: T.editor.placeholder,
      imageLabel: T.editor.image,
      onChange: changed,
    });
    if (left === 'design') source = parseSource(code);
    void refresh();
  });

  onDestroy(() => {
    clearTimeout(buildTimer);
    saveDraft();
    builder.dispose();
    renderSerial++;
    releasePages(pages);
    editor?.destroy();
  });
</script>

<div class="create" data-pane={pane} data-left={left}>
  <ToolHeader icon={tool.icon} color={tool.color} title={T.title} subtitle={T.subtitle} beta={tool.beta} />

  <div class="create__bar">
    <div class="create__views segmented" role="tablist" title={T.panesTip}>
      {#each ['code', 'design'] as const as key (key)}
        <button class="segmented__item" class:is-checked={left === key} type="button" role="tab" aria-selected={left === key}
                onclick={() => showView(key)}>
          <Icon name={VIEW_ICONS[key]} size={14} />{T.panes[key]}
        </button>
      {/each}
    </div>
    <button class="btn" type="button" title={T.toolbar.fileTip} onclick={(ev) => showFileMenu(ev.currentTarget)}>
      <Icon name="folder-open" />{T.toolbar.file}<Icon name="chevron-down" size={14} />
    </button>
    <button class="btn" type="button" title={T.toolbar.templatesTip} onclick={(ev) => showTemplates(ev.currentTarget)}>
      <Icon name="file-text" />{T.toolbar.templates}<Icon name="chevron-down" size={14} />
    </button>
    <button class="btn" type="button" title={T.toolbar.imageTip} onclick={insertImages}>
      <Icon name="image" />{T.toolbar.image}
    </button>
    <a class="btn btn--ghost" href={DOCS} target="_blank" rel="noopener noreferrer">
      <Icon name="book-open" />{T.toolbar.docs}
    </a>
    <span class="spacer"></span>
    {#if file}
      <span class="create__file" title={modified ? `${file.path}\n${T.file.modified}` : file.path}>
        <Icon name="file-code" size={14} /><span class="create__file-name">{modified ? '• ' : ''}{file.name}</span>
      </span>
    {/if}
    <button class="btn btn--primary" type="button" title={T.toolbar.openTip} onclick={openInViewer}>
      <Icon name="eye" />{T.toolbar.open}
    </button>
  </div>

  <div class="create__tabs" role="tablist">
    {#each ['code', 'design', 'preview'] as const as key (key)}
      {@const active = key === 'preview' ? pane === 'preview' : pane === 'left' && left === key}
      <button class="create__tab" class:is-active={active} type="button" role="tab" aria-selected={active}
              onclick={() => (key === 'preview' ? (pane = 'preview') : showView(key))}>
        <Icon name={VIEW_ICONS[key]} />{T.panes[key]}
      </button>
    {/each}
  </div>

  {#snippet problemBar()}
    {#if problem}
      <div class="create__problem" role="alert">
        <Icon name="circle-alert" />
        <span class="create__problem-text">{describe(problem)}</span>
        {#if problem.kind === 'syntax'}
          {@const at = problem}
          <button class="btn btn--sm" type="button" onclick={() => goToProblem(at.line, at.column)}>{T.problem.goTo}</button>
        {/if}
      </div>
    {/if}
  {/snippet}

  {#snippet preview()}
    <section class="card create__preview" aria-label={T.panes.preview}>
      <div class="create__preview-head">
        <Icon name="eye" />
        <span class="create__preview-status" aria-live="polite">
          {#if building}
            {T.status.building}
          {:else if problem && pages.length}
            {T.status.stale}
          {:else if total > MAX_PAGES}
            {T.status.partial(MAX_PAGES, total)}
          {:else if total}
            {T.status.ready(total)}
          {/if}
        </span>
      </div>
      <div class="create__pages" class:is-stale={problem !== null} bind:this={previewBox}>
        {#each pages as url, index (url)}
          <img class="create__page" src={url} alt={T.status.page(index + 1)} />
        {:else}
          <p class="create__empty">{T.status.empty}</p>
        {/each}
      </div>
    </section>
  {/snippet}

  <div class="create__body" bind:this={body} style:--create-code={px(codeWidth)}>
    <!-- El editor sigue vivo con el panel Diseño a la vista (su historial es el del documento). -->
    <section class="card create__code" aria-label={T.editor.label} bind:this={codeBox}>
      <div class="create__editor" bind:this={host}></div>
      {#if left === 'code'}{@render problemBar()}{/if}
    </section>
    {#if left === 'design'}
      <Design bind:this={designPanel} bind:selected {code} {source} apply={applyDesign} {editCode} {pickImage} {preview} />
    {:else}
      <Splitter class="create__split" label={T.resize.code} min={280}
                max={() => (body?.clientWidth ?? 0) - 280 - 10} measure={() => codeBox?.offsetWidth ?? 0}
                value={codeWidth} onresize={resizeCode} onreset={() => resizeCode(undefined)} />
      {@render preview()}
    {/if}
  </div>
  {#if left === 'design'}{@render problemBar()}{/if}
</div>
