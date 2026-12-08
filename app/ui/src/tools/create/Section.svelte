<!--
  «Crear PDF», panel Diseño: una sección plegable de las propiedades. Empiezan abiertas; las que se
  pliegan se recuerdan en este equipo (layout.ts), por su `key`, para todos los bloques.
-->
<script module lang="ts">
  import { readClosed, saveClosed } from './layout.ts';

  const closed = readClosed();
</script>

<script lang="ts">
  import type { Snippet } from 'svelte';

  let { key, title, children }: { key: string; title: string; children: Snippet } = $props();

  function toggle(ev: Event): void {
    const open = (ev.currentTarget as HTMLDetailsElement).open;
    if (open === !closed.has(key)) return;
    if (open) closed.delete(key);
    else closed.add(key);
    saveClosed(closed);
  }
</script>

<details class="design__section" open={!closed.has(key)} ontoggle={toggle}>
  <summary class="design__section-title">{title}</summary>
  <div class="design__section-body">{@render children()}</div>
</details>
