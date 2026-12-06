<!--
  «Crear PDF»: el documento se escribe como código de pdfmake (JSON5, editor.ts) y la vista previa
  se rehace al dejar de escribir (builder.ts hace el PDF en un worker; preview.ts dibuja sus páginas
  con el motor PDFium de la app). «Abrir en el visor» lo abre como documento nuevo: allí se guarda.
  El código se recuerda en este equipo (localStorage) hasta la próxima vez.
  En una ventana estrecha, el código y la vista previa van en pestañas. Ver docs/web/crear-pdf.md.
-->
<script lang="ts">
  import { onDestroy, onMount } from 'svelte';
  import ToolHeader from '$lib/components/ToolHeader.svelte';
  import Icon from '$lib/Icon.svelte';
  import { pickImageFiles } from '$lib/images/pick.ts';
  import { openMenu } from '$lib/menu.svelte.ts';
  import { setStatus, toast } from '$lib/ui.ts';
  import { t } from '$texts';
  import { shell } from '../../shell/shell.svelte.ts';
  import type { Tool } from '../../shell/tools.ts';
  import { Builder } from './builder.ts';
  import type { Problem } from './definition.ts';
  import { createEditor, type CodeEditor } from './editor.ts';
  import { imageCode } from './image.ts';
  import { MAX_PAGES, releasePages, renderPages } from './preview.ts';
  import { template, TEMPLATE_KEYS } from './templates.ts';

  const T = t.create;
  const DRAFT = 'create-pdf-code';
  const BUILD_DELAY = 400; // ms sin escribir antes de rehacer la vista previa
  const SAVE_DELAY = 1000;
  const DOCS = 'https://pdfmake.github.io/docs/';

  let { tool }: { tool: Tool } = $props();

  let host: HTMLElement;
  let previewBox: HTMLElement;
  let editor: CodeEditor | null = null;
  const builder = new Builder();

  let code = readDraft() ?? template('welcome');
  let pane = $state<'code' | 'preview'>('code');
  let building = $state(false);
  let problem = $state.raw<Problem | null>(null);
  let pages = $state.raw<string[]>([]);
  let total = $state(0);
  let pdf: { data: ArrayBuffer; title: string | null; code: string } | null = null;
  let buildTimer = 0;
  let saveTimer = 0;
  let renderSerial = 0;

  function readDraft(): string | null {
    try {
      return localStorage.getItem(DRAFT);
    } catch {
      return null;
    }
  }

  function saveDraft(): void {
    clearTimeout(saveTimer);
    try {
      localStorage.setItem(DRAFT, code);
    } catch {
      // Sin almacenamiento, o el código no cabe (imágenes muy grandes): no se recuerda.
    }
  }

  function changed(next: string): void {
    code = next;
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

  function showTemplates(anchor: Element): void {
    openMenu(anchor, TEMPLATE_KEYS.map((key) => ({
      label: T.templates[key].name,
      onSelect: () => {
        editor?.replaceAll(template(key));
        toast(T.templateLoaded(T.templates[key].name));
      },
    })));
  }

  async function insertImages(): Promise<void> {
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
    const name = `${pdf.title ?? T.untitled}.pdf`;
    try {
      if (await shell.openCreated(name, pdf.data)) setStatus(T.opened(name));
    } catch (err) {
      toast((err as Error).message, 'danger');
    }
  }

  onMount(() => {
    editor = createEditor(host, {
      doc: code,
      keys: Object.entries(T.keys).map(([key, info]) => ({ key, info })),
      placeholder: T.editor.placeholder,
      imageLabel: T.editor.image,
      onChange: changed,
    });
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

<div class="create" data-pane={pane}>
  <ToolHeader icon={tool.icon} color={tool.color} title={T.title} subtitle={T.subtitle} />

  <div class="create__bar">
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
    <button class="btn btn--primary" type="button" title={T.toolbar.openTip} onclick={openInViewer}>
      <Icon name="eye" />{T.toolbar.open}
    </button>
  </div>

  <div class="create__tabs" role="tablist">
    {#each ['code', 'preview'] as const as key (key)}
      <button class="create__tab" class:is-active={pane === key} type="button" role="tab" aria-selected={pane === key}
              onclick={() => (pane = key)}>
        <Icon name={key === 'code' ? 'file-code' : 'eye'} />{T.panes[key]}
      </button>
    {/each}
  </div>

  <div class="create__body">
    <section class="card create__code" aria-label={T.editor.label}>
      <div class="create__editor" bind:this={host}></div>
      {#if problem}
        <div class="create__problem" role="alert">
          <Icon name="circle-alert" />
          <span class="create__problem-text">{describe(problem)}</span>
          {#if problem.kind === 'syntax'}
            {@const at = problem}
            <button class="btn btn--sm" type="button" onclick={() => editor?.goTo(at.line, at.column)}>{T.problem.goTo}</button>
          {/if}
        </div>
      {/if}
    </section>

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
  </div>
</div>
