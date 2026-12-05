<!--
  Pestaña de visor PDF: compone las barras
  de herramientas (la superior, la de anotaciones y la de formularios), las miniaturas, el lienzo
  (con la selección de texto y las anotaciones) y el panel lateral (índice, sellos, censura, OCR,
  formularios, IA y búsqueda).

  El lienzo y sus capas son código imperativo (canvas/canvas.ts, canvas/selection.ts,
  annotations/annotations.ts, annotations/editing.ts) sobre EmbedPDF. Este componente los
  crea, los coloca en la página y conecta sus avisos con el resto de la interfaz. Qué hay en
  cada carpeta: README.md.

  La abre el shell con la información de `viewer.open`. `close()` cierra la pestaña
  (acción «Cerrar documento») y `update(info)` avisa de que cambió el documento
  (cambios sin guardar, ruta tras «Guardar como»).
-->
<script lang="ts">
  import { onDestroy, onMount, tick, untrack } from 'svelte';
  import { call } from '$lib/api.ts';
  import Icon from '$lib/Icon.svelte';
  import type { ImagePage } from '$lib/images/images.ts';
  import type { MenuItem } from '$lib/menu.svelte.ts';
  import type { DocumentInfo } from '$lib/types.ts';
  import { openModal, setStatus, toast } from '$lib/ui.ts';
  import { prefs } from '$lib/prefs.svelte.ts';
  import { viewport } from '$lib/viewport.svelte.ts';
  import { t, tip } from '$texts';
  import type { Annot } from './annotations/annotations.ts';
  import AiPanel from './panels/AiPanel.svelte';
  import { Annotations } from './annotations/annotations.ts';
  import { FORM_TOOLS, PageCanvas, TOOLS } from './canvas/canvas.ts';
  import { FormFields } from './forms/fields.ts';
  import FormsPanel from './forms/FormsPanel.svelte';
  import FormsBar from './toolbars/FormsBar.svelte';
  import { AnnotationEditor } from './annotations/editing.ts';
  import { MODES, type Mode } from './canvas/layout.ts';
  import OcrPanel from './ocr/OcrPanel.svelte';
  import { PageRecognizer } from './ocr/recognize.ts';
  import { DocumentCopy } from './document/copy.ts';
  import { DocumentText } from './document/text.ts';
  import { DocumentActions } from './document/operations.ts';
  import { PageEditor } from './document/pages.ts';
  import { printPdf, release as releasePrint } from './document/print.ts';
  import { documentProperties } from './document/properties.ts';
  import PropertiesDialog from './document/PropertiesDialog.svelte';
  import RedactPanel from './redact/RedactPanel.svelte';
  import { RedactionMarks } from './redact/redaction.ts';
  import SearchPanel from './panels/SearchPanel.svelte';
  import Thumbnails from './panels/Thumbnails.svelte';
  import StampsPanel from './stamps/StampsPanel.svelte';
  import { TextSelection } from './canvas/selection.ts';
  import TocTree from './panels/TocTree.svelte';
  import Toolbar from './toolbars/Toolbar.svelte';
  import ToolsBar, { BAR_TOOLS } from './toolbars/ToolsBar.svelte';
  import { setStyle, type ToolStyle } from './annotations/styles.svelte.ts';

  const T = t.viewer;
  const INPUTS = 'input, textarea, select, [contenteditable]';
  const EDIT_TOOLS = new Set<string>([TOOLS.POINTER, TOOLS.SELECT, TOOLS.HAND]); // en las demás se dibuja
  const THUMBS_DELAY = 300; // ms tras un cambio de anotaciones antes de rehacer su miniatura
  // Paneles laterales en la barra vertical, por grupos: navegar, editar el documento y asistente.
  type DockTab = keyof typeof T.dock;
  const DOCK_GROUPS: { key: DockTab; icon: string }[][] = [
    [{ key: 'search', icon: 'search' }, { key: 'toc', icon: 'list-tree' }],
    [{ key: 'stamps', icon: 'stamp' }, { key: 'forms', icon: 'text-cursor-input' }, { key: 'redact', icon: 'eraser' }, { key: 'ocr', icon: 'scan-text' }],
    [{ key: 'ai', icon: 'sparkles' }],
  ];

  /**
   * `info`: el documento abierto (`viewer.open`, o `viewer.create` si es nuevo); `images`: las
   * páginas del documento nuevo hechas con imágenes (para «Ajustar imagen…»); `close()`: cerrar
   * la pestaña; `update(info)`: cambió el documento (cambios sin guardar, ruta tras «Guardar como»).
   */
  let { info, images = [], close, update }: {
    info: DocumentInfo;
    images?: ImagePage[];
    close: () => void;
    update: (info: DocumentInfo) => void;
  } = $props();
  const doc = untrack(() => info); // el documento se abre una vez; los cambios llegan por `actions`
  const docId = doc.id;

  // ── Estado que pinta la interfaz ───────────────────────────────────────
  // Las miniaturas, a la vista si caben junto a la página y así se eligió en Configuración (lo
  // elegido se lee sin seguirlo: cambiarlo no mueve los documentos ya abiertos).
  const thumbsFit = () => !viewport.narrow && !viewport.reading && untrack(() => prefs.viewer_thumbnails);
  let view = $state({
    page: 0, count: doc.pages.length, zoom: 1, mode: MODES.CONTINUOUS as Mode,
    canUndo: false, canRedo: false, night: false, sidebar: thumbsFit(), dock: false, tools: false,
    forms: false, // la barra «Formularios» (una de las dos: o la de anotaciones o esta)
  });
  // Con el dedo, arrastrar tiene que desplazar la página: seleccionar texto hay que pedirlo.
  const BASE_TOOL = viewport.touch ? TOOLS.HAND : TOOLS.SELECT;
  let tool = $state<string>(BASE_TOOL);
  let dockTab = $state<DockTab>('toc');
  let toc = $state.raw(doc.toc);
  let revision = $state(0); // cambia con cada operación sobre las páginas
  let versions = $state.raw<Record<number, number>>({}); // página -> cambios de sus anotaciones (rehacer su miniatura)

  let stage: HTMLDivElement;
  let toolbar = $state<Toolbar>();
  let search = $state<SearchPanel>();
  let ocr = $state<OcrPanel>();
  let redact = $state<RedactPanel>();
  let stamps = $state<StampsPanel>();
  let ai = $state<AiPanel>();

  // ── Lienzo y sus capas ─────────────────────────────────────────────────
  // Las páginas y miniaturas las dibuja EmbedPDF, que es el dueño del documento.
  const canvas = new PageCanvas(docId, doc.pages, doc.keys, {
    onPage: (i) => (view.page = i),
    onZoom: (z) => {
      view.zoom = z;
      selection.placeBar();
      editor.placeBar();
    },
    onMode: (m) => (view.mode = m),
    onTool: (t) => annotations.applyStyle(t),
    onDocument: () => annotations.documentShown(),
  });
  // La copia del documento que sale del visor (a un archivo, a la impresora o a Python) y el texto
  // de sus páginas, que es lo que lee Python.
  const copy = new DocumentCopy(canvas, () => annotations.commit());
  const text = new DocumentText(canvas, docId);
  // El OCR y la orientación: el motor dibuja las páginas y Python las reconoce.
  const recognizer = new PageRecognizer(canvas, docId);
  // La vista al abrir, la elegida en Configuración. En el móvil, siempre ajustada (al 100 % no se
  // vería la página entera) y sin doble página (no caben dos).
  if (prefs.viewer_zoom === 'page') canvas.fitPage();
  else if (prefs.viewer_zoom === 'width' || viewport.narrow || viewport.reading) canvas.fitWidth();
  else if (prefs.viewer_zoom === 'auto') canvas.fitAuto();
  if (prefs.viewer_mode !== MODES.CONTINUOUS && !(viewport.compact && prefs.viewer_mode === MODES.DOUBLE)) {
    canvas.setMode(prefs.viewer_mode);
  }
  const total = () => canvas.pageCount;
  const goTo = (index: number) => canvas.scrollToPage(Math.max(0, Math.min(total() - 1, index)));
  const thumbSelected = (index: number) => {
    if (viewport.compact) view.sidebar = false;
    goTo(index);
  };

  const selection = new TextSelection(canvas, {
    searchDocument: (text) => openSearch(text),
    markup(kind, parts) {
      annotations.markup(kind, parts);
      // Como en Qt: tras marcar con la herramienta, se vuelve a la selección de texto.
      if (canvas.tool !== TOOLS.SELECT) setTool(TOOLS.SELECT);
    },
    redact(text, parts) {
      openDockTab('redact');
      marks.addSelection(text, parts);
    },
    explain(text) {
      openDockTab('ai');
      ai!.explain(text);
    },
  });

  const actions = new DocumentActions(doc, {
    page: () => canvas.current,
    commit: () => annotations.commit(),
    apply(next, page) {
      canvas.setPages(next.pages, next.keys);
      selection.reset();
      view.count = next.pages.length;
      revision++;
      versions = {};
      toc = next.toc;
      search!.refresh();
      ocr!.refresh();
      goTo(page);
      update(next);
      showHistory();
    },
  }, { canvas, pages: new PageEditor(canvas), copy, text, recognizer });
  untrack(() => actions.registerImages(images, doc.keys.map((_, i) => actions.pages.uidAt(i))));

  // Deshacer y rehacer: primero lo de EmbedPDF (anotaciones); si no queda, las operaciones de
  // página (pages.ts). Tras una operación de página EmbedPDF empieza un historial nuevo, así que
  // el orden se respeta: lo hecho después de girar o mover se deshace antes que eso.
  let history = { canUndo: false, canRedo: false }; // el de EmbedPDF
  function showHistory() {
    view.canUndo = history.canUndo || actions.canUndoPages;
    view.canRedo = history.canRedo || actions.canRedoPages;
  }
  function undo() {
    if (history.canUndo) annotations.undo();
    else if (actions.canUndoPages) actions.undoPages();
  }
  function redo() {
    if (history.canRedo) annotations.redo();
    else if (actions.canRedoPages) actions.redoPages();
  }

  // Miniaturas de las páginas cuyas anotaciones cambiaron (juntas, tras una pausa).
  let touched = new Set<number>();
  let thumbsTimer = 0;
  function refreshThumbs(pages: number[]) {
    for (const page of pages) touched.add(page);
    clearTimeout(thumbsTimer);
    thumbsTimer = window.setTimeout(() => {
      const next = { ...versions };
      for (const page of touched) next[page] = (next[page] ?? 0) + 1;
      touched = new Set();
      versions = next;
    }, THUMBS_DELAY);
  }

  const annotations = new Annotations(canvas, {
    onHistory: ({ canUndo, canRedo }) => {
      history = { canUndo, canRedo };
      showHistory();
    },
    onChanged: () => void actions.annotationsChanged().then(() => update(actions.info)),
    onSelect: (items) => editor.setSelection(items),
    onRendered: refreshThumbs,
    setTool: (t) => setTool(t),
  });

  const editor = new AnnotationEditor(canvas, annotations, () => openDockTab('forms'));
  // Los formularios del documento: los usan su barra y su panel.
  const fields = new FormFields(annotations, docId, (widget) => {
    leavePanel();
    canvas.scrollToRect(widget.pageIndex, canvas.toView(widget.pageIndex, widget.rect));
  });
  // Python recibe las páginas al día y su texto (de `pages`, o de todas) antes de leerlo. En la cola
  // del documento: espera a las operaciones de página pendientes.
  const syncText = (pages: number[] | null = null) => actions.run(() => text.sync(pages));
  const marks = new RedactionMarks(annotations);

  /** Va a una marca de censura y la selecciona (para moverla o borrarla). */
  function showMark(mark: Annot) {
    leavePanel();
    canvas.scrollToRect(mark.pageIndex, canvas.toView(mark.pageIndex, mark.rect));
    if (!EDIT_TOOLS.has(tool)) setTool(TOOLS.POINTER);
    annotations.select([mark]);
  }

  // ── Acciones ───────────────────────────────────────────────────────────
  function setTool(next: string) {
    if (!EDIT_TOOLS.has(next)) leavePanel(); // se va a dibujar en la página
    if (next !== TOOLS.SELECT) selection.clear();
    if (!EDIT_TOOLS.has(next)) editor.clear();
    canvas.setTool(next);
    tool = next;
    // También con un atajo: se ve la barra de la herramienta activa (una barra a la vez).
    if (BAR_TOOLS.has(next)) showBar('tools');
    if (FORM_TOOLS.has(next)) showBar('forms');
  }

  /** Abre la barra de anotaciones o la de formularios (y cierra la otra). */
  function showBar(bar: 'tools' | 'forms') {
    view.tools = bar === 'tools';
    view.forms = bar === 'forms';
  }

  /** Estilo de la herramienta activa (barra de anotaciones): lo usan sus siguientes anotaciones. */
  function setToolStyle(patch: Partial<ToolStyle>) {
    setStyle(tool, patch);
    canvas.setTool(canvas.tool); // EmbedPDF toma el estilo nuevo
  }

  /** Imprimir: el diálogo de WebView2 con el PDF y sus anotaciones tal como están en el visor. */
  async function print() {
    setStatus(T.print.preparing);
    try {
      // Sin cifrado: el visor de PDF del diálogo pediría la contraseña.
      await printPdf(await copy.pdf({ decrypt: true }));
    } catch (err) {
      toast(T.print.error((err as Error).message), 'danger');
    }
  }

  /** Propiedades del documento tal como está en el visor (en la cola: tras las operaciones pendientes). */
  async function showProperties() {
    const properties = await actions.run(() => documentProperties(canvas, actions.info));
    if (properties) openModal(PropertiesDialog, properties);
  }

  /** En el móvil el panel tapa la página: se cierra al ir a ella. */
  function leavePanel() {
    if (viewport.compact) view.dock = false;
  }

  function openDockTab(key: DockTab) {
    if (viewport.compact) view.sidebar = false;
    view.dock = true;
    dockTab = key;
  }

  /** Barra vertical: abre el panel o, si es el que ya se ve, lo cierra. */
  function toggleDockTab(key: DockTab) {
    if (view.dock && dockTab === key) view.dock = false;
    else openDockTab(key);
  }

  /** Ctrl+F, botón de la barra o «Buscar en el documento» de la selección. */
  async function openSearch(text: string | null = null) {
    openDockTab('search');
    if (text) search!.setQuery(text);
    await tick(); // el panel debe estar ya a la vista para recibir el foco
    search!.focus();
  }

  // En doble página se avanza de par en par (1-2 → 3-4).
  const next = () => {
    const step = canvas.step();
    const target = Math.floor(canvas.current / step) * step + step;
    if (target < total()) goTo(target);
  };
  const prev = () => {
    const step = canvas.step();
    const target = Math.floor(canvas.current / step) * step - step;
    if (target >= 0) goTo(target);
  };

  /** Lo que no cabe en la barra superior en una pantalla estrecha: el submenú «Vista» del menú ⋮. */
  function hiddenControls(): MenuItem[] {
    if (!viewport.narrow && !toolbar?.collapsed()) return [];
    const B = T.toolbar;
    const short = (label: string) => label.replace(/\s*\(.*\)$/, ''); // sin la explicación de la descripción
    const mode = (label: string, icon: string, value: Mode): MenuItem => ({
      label: short(label), icon, checked: view.mode === value, onSelect: () => canvas.setMode(value),
    });
    return [
      ...(viewport.compact ? [
        { label: tip(B.zoomIn), icon: 'plus', onSelect: () => canvas.zoomIn() },
        { label: tip(B.zoomOut), icon: 'minus', onSelect: () => canvas.zoomOut() },
      ] : []),
      { label: B.fitWidth, icon: 'rows', onSelect: () => canvas.fitWidth() },
      { label: B.fitPage, icon: 'file', onSelect: () => canvas.fitPage() },
      'separator',
      mode(B.continuous, 'rows', MODES.CONTINUOUS),
      // En un móvil no caben dos páginas a la vez.
      ...(viewport.compact ? [] : [mode(B.double, 'book-open', MODES.DOUBLE)]),
      mode(B.single, 'file', MODES.SINGLE),
      { label: short(B.night), icon: 'moon', checked: view.night, onSelect: toolbarActions.toggleNight },
      ...(viewport.compact ? [{ label: T.more.thumbnails, icon: 'panel-left', checked: view.sidebar, onSelect: toolbarActions.toggleSidebar }] : []),
      'separator',
      { label: tip(B.first), icon: 'chevrons-left', disabled: view.page <= 0, onSelect: () => goTo(0) },
      { label: tip(B.last), icon: 'chevrons-right', disabled: view.page >= view.count - 1, onSelect: () => goTo(total() - 1) },
    ];
  }

  // Al cambiar de tamaño (girar el móvil, estrechar la ventana) se recolocan las barras.
  $effect(() => {
    view.sidebar = thumbsFit();
  });

  const toolbarActions = {
    // Lo que no cabe en la barra va en submenús («Vista», «Páginas», «Exportar»; en el móvil, también
    // en horizontal, «Girar»): así el menú cabe en la pantalla.
    moreMenu: (): MenuItem[] => {
      const [save, saveAs, , ...rotations] = actions.menuItems();
      const viewItems = hiddenControls();
      const menus = viewport.compact || Boolean(toolbar?.menusCollapsed()); // responsive.css y Toolbar.svelte: .tb-menus
      const sub = (label: string, icon: string, items: MenuItem[]): MenuItem => ({ label, icon, submenu: () => items });
      const B = T.toolbar;
      const grouped: MenuItem[] = [
        ...(viewItems.length ? [sub(T.more.view, 'eye', viewItems)] : []),
        ...(menus ? [sub(B.pages, 'files', actions.pageItems()), sub(B.export, 'download', actions.exportItems())] : []),
      ];
      return [
        save, saveAs,
        { label: tip(T.more.print), icon: 'printer', onSelect: print },
        { label: T.more.properties, icon: 'info', onSelect: showProperties },
        'separator',
        ...(viewport.reading ? [sub(T.more.rotate, 'rotate-cw', rotations)] : [...rotations, 'separator' as const]),
        ...grouped,
        ...(grouped.length || viewport.reading ? ['separator' as const] : []),
        { label: T.more.legends, icon: 'tag', onSelect: () => stamps!.manageLegends() },
        { label: T.more.close, icon: 'x', onSelect: close },
      ];
    },
    pagesMenu: () => actions.pageItems(),
    exportMenu: () => actions.exportItems(),
    first: () => goTo(0),
    prev,
    next,
    last: () => goTo(total() - 1),
    goTo,
    zoomIn: () => canvas.zoomIn(),
    zoomOut: () => canvas.zoomOut(),
    setZoom: (z: number) => canvas.setZoom(z),
    fitWidth: () => canvas.fitWidth(),
    fitPage: () => canvas.fitPage(),
    setMode: (m: string) => canvas.setMode(m as Mode),
    toggleNight: () => {
      view.night = !view.night;
      canvas.setNight(view.night);
    },
    toggleSidebar: () => {
      view.sidebar = !view.sidebar;
      if (view.sidebar) leavePanel();
    },
    toggleTools: () => {
      if (view.tools) view.tools = false;
      else showBar('tools');
      // Cerrada su barra, no se sigue dibujando ni creando campos.
      if ((!view.tools && BAR_TOOLS.has(tool)) || (!view.forms && FORM_TOOLS.has(tool))) setTool(BASE_TOOL);
    },
    toggleForms: () => {
      if (view.forms) view.forms = false;
      else showBar('forms');
      if ((!view.forms && FORM_TOOLS.has(tool)) || (!view.tools && BAR_TOOLS.has(tool))) setTool(BASE_TOOL);
    },
    setTool,
    undo,
    redo,
    toggleDock: () => (view.dock = !view.dock),
  };

  // ── Atajos (ver Configuración → Atajos de teclado) ─────────────────────
  type Keys = Record<string, () => unknown>;
  const ctrlKeys: Keys = {
    '=': () => canvas.zoomIn(),
    '+': () => canvas.zoomIn(),
    '-': () => canvas.zoomOut(),
    0: () => canvas.setZoom(1),
    h: () => canvas.fitPage(),
    w: () => canvas.fitWidth(),
    g: () => toolbar!.focusPage(),
    s: () => actions.save(),
    p: () => print(),
    f: () => openSearch(),
    home: () => goTo(0),
    end: () => goTo(total() - 1),
  };
  const ctrlShiftKeys: Keys = {
    s: () => actions.saveAs(),
    '+': () => canvas.zoomIn(), // teclados en los que «+» va con Mayúsculas
  };
  // Ctrl+C, Ctrl+A y deshacer/rehacer son del lienzo solo fuera de los campos de texto.
  const ctrlCanvasKeys: Keys = {
    c: () => selection.copy(),
    a: () => {
      selection.selectPage();
      return true;
    },
    z: () => {
      undo();
      return true;
    },
    y: () => {
      redo();
      return true;
    },
  };
  const plainKeys: Keys = {
    escape: () => selection.clear(),
    t: () => setTool(TOOLS.TEXT),
    home: () => goTo(0),
    end: () => goTo(total() - 1),
    pageup: prev,
    pagedown: next,
    arrowup: prev,
    arrowleft: prev,
    arrowdown: next,
    arrowright: next,
  };

  /** Atajos del visor; solo llegan aquí cuando esta pestaña es la activa. */
  export function onKey(ev: KeyboardEvent): boolean {
    const key = ev.key.toLowerCase();
    const inField = Boolean((ev.target as Element | null)?.closest?.(INPUTS));
    // Esc termina de marcar para censurar (aunque la marca recién puesta esté seleccionada) y
    // cancela la colocación de un sello o una firma.
    if (key === 'escape' && !inField && (tool === TOOLS.REDACT || tool === TOOLS.PLACE || tool === TOOLS.PLACE_TEXT)) {
      setTool(TOOLS.SELECT);
      return true;
    }
    // Esc deja de crear campos (con «Crear varios seguidos» la herramienta sigue): a «Editar campos».
    if (key === 'escape' && !inField && FORM_TOOLS.has(tool)) {
      setTool(TOOLS.POINTER);
      return true;
    }
    // Con anotaciones seleccionadas: Supr, Esc, Ctrl+D y flechas son para ellas.
    if (!inField && editor.onKey(ev)) return true;
    if (key === 'escape' && editor.stopTyping()) return true;
    if (key === 'f3' && !ev.ctrlKey && !ev.altKey) {
      if (!search!.step(ev.shiftKey ? -1 : 1)) openSearch();
      return true;
    }
    if (ev.ctrlKey && !ev.altKey && ev.shiftKey && key === 'z') return !inField && Boolean(ctrlCanvasKeys.y());
    if (ev.ctrlKey && !ev.altKey && !ev.shiftKey && key in ctrlCanvasKeys) {
      return !inField && Boolean(ctrlCanvasKeys[key]());
    }
    if (ev.ctrlKey && !ev.altKey) {
      const keys = ev.shiftKey ? ctrlShiftKeys : ctrlKeys;
      keys[key]?.();
      return key in keys;
    }
    // Las teclas sin modificador son para el campo de texto que tenga el foco.
    if (ev.ctrlKey || ev.altKey || inField) return false;
    plainKeys[key]?.();
    return key in plainKeys;
  }

  export function onShow() {
    canvas.el.focus({ preventScroll: true });
  }

  export function canClose() {
    return actions.canClose();
  }

  // La barra flotante de la selección y la de anotaciones se colocan sobre el lienzo.
  onMount(() => {
    stage.append(canvas.el, selection.bar, editor.bar);
    canvas.setTool(tool);
    canvas.scrollToPage(0);
  });

  onDestroy(() => {
    clearTimeout(thumbsTimer);
    releasePrint();
    actions.pages.dispose();
    void actions.releaseImages();
    canvas.destroy();
    call('viewer.close_document', docId).catch(() => {});
  });
</script>

<div class="viewer">
  <Toolbar bind:this={toolbar} {view} {tool} actions={toolbarActions} />
  <ToolsBar {tool} {setTool} setStyle={setToolStyle} visible={view.tools} />
  <FormsBar {tool} {setTool} fillTool={BASE_TOOL} visible={view.forms} {fields} panelOpen={view.dock && dockTab === 'forms'}
            togglePanel={() => toggleDockTab('forms')} />
  <div class="viewer__body">
    <Thumbnails {docId} count={view.count} current={view.page} {revision} {versions} visible={view.sidebar}
                fetchThumbs={(pages) => canvas.thumbnails(pages)} release={(url) => URL.revokeObjectURL(url)} onSelect={thumbSelected} onMove={(src, dst) => actions.move(dst, src)} />
    {#if viewport.compact && view.sidebar}
      <button class="viewer-scrim" type="button" aria-label={T.toolbar.thumbnails} onclick={() => (view.sidebar = false)}></button>
    {/if}
    <div class="viewer__stage" bind:this={stage}></div>
    <aside class="viewer-dock" hidden={!view.dock}>
      <div class="viewer-dock__panels">
        <div class="viewer-dock__panel" role="tabpanel" hidden={dockTab !== 'toc'}>
          <div class="toc-panel__head">
            <span class="toc-panel__icon"><Icon name="list-tree" size={20} /></span>
            <h2 class="heading">{T.toc.title}</h2>
            <span class="grow"></span>
            <button class="btn btn--icon btn--sm" type="button" title={T.toc.close} aria-label={T.toc.close}
                    onclick={() => (view.dock = false)}><Icon name="x" /></button>
          </div>
          <TocTree {toc} onSelect={(index) => { leavePanel(); goTo(index); }} />
        </div>
        <div class="viewer-dock__panel" role="tabpanel" hidden={dockTab !== 'ocr'}>
          <OcrPanel bind:this={ocr} {canvas} {docId} {recognizer} {syncText} page={view.page}
                    active={view.dock && dockTab === 'ocr'} close={() => (view.dock = false)} {setTool}
                    orient={() => actions.fixOrientation()} changed={() => search!.refresh()} />
        </div>
        <div class="viewer-dock__panel" role="tabpanel" hidden={dockTab !== 'redact'}>
          <RedactPanel bind:this={redact} {docId} {syncText} {marks} {tool} {setTool} close={() => (view.dock = false)}
                       show={showMark} apply={() => actions.redact(marks)} />
        </div>
        <div class="viewer-dock__panel" role="tabpanel" hidden={dockTab !== 'stamps'}>
          <StampsPanel bind:this={stamps} {canvas} {annotations} {tool} {setTool} active={view.dock && dockTab === 'stamps'}
                       close={() => (view.dock = false)} />
        </div>
        <div class="viewer-dock__panel" role="tabpanel" hidden={dockTab !== 'forms'}>
          <FormsPanel {fields} {annotations} {tool} {setTool} fillTool={BASE_TOOL} close={() => (view.dock = false)} />
        </div>
        <div class="viewer-dock__panel" role="tabpanel" hidden={dockTab !== 'ai'}>
          <AiPanel bind:this={ai} {docId} {syncText} active={view.dock && dockTab === 'ai'} close={() => (view.dock = false)}
                   redact={async (items) => {
                     openDockTab('redact');
                     for (const item of items) await redact!.addTerm(item.texto);
                   }} />
        </div>
        <div class="viewer-dock__panel" role="tabpanel" hidden={dockTab !== 'search'}>
          <SearchPanel bind:this={search} {canvas} close={() => (view.dock = false)} navigated={leavePanel}
                       redact={(query) => {
                         openDockTab('redact');
                         redact!.addTerm(query);
                       }} />
        </div>
      </div>
    </aside>
    <div class="viewer-rail" role="tablist" aria-orientation={viewport.compact ? 'horizontal' : 'vertical'} aria-label={T.toolbar.dock}>
      {#if viewport.compact}
        <!-- En el móvil, «Anotar» aquí: junto al pulgar y a la barra de anotaciones, que se abre debajo. -->
        <button class="viewer-rail__tab viewer-rail__annotate" class:is-active={view.tools} type="button"
                aria-pressed={view.tools} title={T.toolbar.tools} aria-label={T.toolbar.tools}
                onclick={toolbarActions.toggleTools}>
          <Icon name="pen-line" size={18} />
        </button>
        <button class="viewer-rail__tab viewer-rail__annotate" class:is-active={view.forms} type="button"
                aria-pressed={view.forms} title={T.toolbar.formsTip} aria-label={T.toolbar.formsTip}
                onclick={toolbarActions.toggleForms}>
          <Icon name="text-cursor-input" size={18} />
        </button>
      {/if}
      {#each DOCK_GROUPS as group, i (i)}
        {#if i}<span class="viewer-rail__sep" aria-hidden="true"></span>{/if}
        <!-- En el móvil el panel de formularios se abre desde su barra (junto al pulgar, con su botón). -->
        {#each group.filter(({ key }) => !(viewport.compact && key === 'forms')) as { key, icon } (key)}
          {@const open = view.dock && dockTab === key}
          <button class="viewer-rail__tab" class:is-active={open} type="button" role="tab" aria-selected={open}
                  title={tip(T.dock[key])} aria-label={tip(T.dock[key])} onclick={() => toggleDockTab(key)}>
            <Icon name={icon} size={18} />
          </button>
        {/each}
      {/each}
    </div>
  </div>
</div>
