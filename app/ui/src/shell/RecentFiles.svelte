<!-- Archivos recientes de Inicio: abrir, quitar y menú contextual.
     Teclado como la lista de React Aria: una sola parada del tabulador (la fila activa), flechas e
     Inicio/Fin para moverse, Intro o Espacio para abrir, Supr para quitar y la tecla de menú (o
     Mayús+F10) para el menú contextual. El botón de quitar es para el ratón y el dedo. -->
<script lang="ts">
  import { tick } from 'svelte';
  import { call, on } from '$lib/api.ts';
  import Icon from '$lib/Icon.svelte';
  import { openMenu, openMenuAt } from '$lib/menu.svelte.ts';
  import type { RecentFile } from '$lib/types.ts';
  import { toast } from '$lib/ui.ts';
  import { shell } from './shell.svelte.ts';
  import { locale, t } from '$texts';

  const T = t.shell.recent;
  // En el navegador la ruta es interna (/files/3/…): no se muestra su carpeta, ni hay carpeta que abrir.
  const BROWSER = import.meta.env.MODE === 'browser';

  let files = $state<RecentFile[]>([]);

  async function run(method: string, ...args: unknown[]) {
    try {
      files = await call<RecentFile[]>(`documents.${method}`, ...args);
    } catch (err) {
      toast((err as Error).message, 'danger');
    }
  }

  const refresh = () => run('recent');
  $effect(() => on('recent:changed', refresh));
  refresh();

  const NUMBER = new Intl.NumberFormat(locale, { maximumFractionDigits: 1 });
  /** «840 KB», «12,4 MB». */
  function size(bytes: number): string {
    const kb = bytes / 1024;
    return kb < 1024 ? `${NUMBER.format(Math.max(1, Math.round(kb)))} KB` : `${NUMBER.format(kb / 1024)} MB`;
  }
  /** Lo que va bajo el nombre: el tamaño y, en el escritorio, la carpeta. */
  const details = (file: RecentFile) =>
    [file.size == null ? '' : size(file.size), BROWSER ? '' : file.folder].filter(Boolean).join(' · ');

  const open = (file: RecentFile) => shell.openDocument(file.path);
  const remove = (file: RecentFile) => run('remove_recent', file.path);

  /** La fila que recibe el tabulador (y el foco al volver a la lista). */
  let active = $state(0);
  /** `active` dentro de la lista (al quitar la última fila, la anterior). */
  const current = $derived(Math.min(active, files.length - 1));
  let list: HTMLDivElement;
  const rows = () => [...list.querySelectorAll<HTMLElement>('.recent-row')];

  function focusRow(index: number) {
    const all = rows();
    if (!all.length) return;
    active = Math.max(0, Math.min(index, all.length - 1));
    all[active].focus();
  }

  /** Quitar con Supr: el foco pasa a la fila que ocupa su lugar. */
  async function removeWithKey(index: number, file: RecentFile) {
    await remove(file);
    await tick();
    focusRow(index);
  }

  function rowKey(ev: KeyboardEvent, index: number, file: RecentFile) {
    switch (ev.key) {
      case 'ArrowDown': focusRow(index + 1); break;
      case 'ArrowUp': focusRow(index - 1); break;
      case 'Home': focusRow(0); break;
      case 'End': focusRow(files.length - 1); break;
      case 'Enter':
      case ' ': open(file); break;
      case 'Delete': removeWithKey(index, file); break;
      default: return;
    }
    ev.preventDefault();
  }

  function contextMenu(ev: MouseEvent, file: RecentFile) {
    ev.preventDefault();
    // Con el ratón, donde se hizo clic; con la tecla de menú o Mayús+F10, bajo la fila.
    const show = (items: Parameters<typeof openMenuAt>[2]) =>
      ev.button === 2 ? openMenuAt(ev.clientX, ev.clientY, items) : openMenu(ev.currentTarget as Element, items);
    show([
      { label: T.menu.open, icon: 'folder-open', onSelect: () => open(file) },
      ...(BROWSER ? [] : [
        { label: T.menu.reveal, icon: 'folder', onSelect: () => call('documents.reveal', file.path) },
        { label: T.menu.copyPath, icon: 'copy', onSelect: () => navigator.clipboard.writeText(file.path) },
      ]),
      'separator',
      { label: T.menu.remove, icon: 'x', onSelect: () => remove(file) },
    ]);
  }
</script>

<aside class="recent">
  <div class="recent__head">
    <Icon name="clock" size={16} />
    <h2 class="recent__title">{T.title}</h2>
    <button class="btn btn--ghost btn--sm" type="button" disabled={!files.length} onclick={() => run('clear_recent')}>
      {T.clear}
    </button>
  </div>
  <div bind:this={list} class="recent__list" role="listbox" aria-label={T.title}>
    {#each files as file, index (file.path)}
      <div class="recent-row" role="option" aria-selected={index === current}
           aria-keyshortcuts="Delete" tabindex={index === current ? 0 : -1}
           title={BROWSER ? file.name : file.path} onclick={() => open(file)} onfocus={() => (active = index)}
           onkeydown={(ev) => rowKey(ev, index, file)} oncontextmenu={(ev) => contextMenu(ev, file)}>
        <span class="recent-row__badge"><Icon name="file-text" size={18} /></span>
        <span class="recent-row__info">
          <span class="recent-row__name ellipsis">{file.name}</span>
          {#if details(file)}<span class="caption ellipsis">{details(file)}</span>{/if}
        </span>
        <button class="btn btn--icon btn--sm" type="button" title={T.remove} tabindex="-1" aria-hidden="true"
                onclick={(ev) => { ev.stopPropagation(); remove(file); }}>
          <Icon name="x" size={14} />
        </button>
      </div>
    {:else}
      <p class="recent__empty">{T.empty}</p>
    {/each}
  </div>
</aside>
