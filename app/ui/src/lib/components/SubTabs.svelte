<!--
  Pestañas internas de una herramienta (QTabWidget). Los paneles siguen montados al
  cambiar de pestaña, así no pierden lo escrito.

  Teclado como Tabs de React Aria: una sola parada del tabulador (la pestaña elegida), ← → para
  cambiar de pestaña e Inicio/Fin para la primera y la última.

    {#snippet chat()}…{/snippet}
    <SubTabs tabs={[{ label: 'Chat', icon: 'message-circle', panel: chat }, …]} bind:current />
-->
<script lang="ts">
  import Icon from '../Icon.svelte';
  import { strip } from '../strip.ts';

  import type { Snippet } from 'svelte';

  let { tabs, current = $bindable(0) }: {
    tabs: { label: string; icon: string; panel: Snippet }[];
    current?: number;
  } = $props();

  const id = $props.id();
  let bar: HTMLDivElement;

  function select(index: number) {
    current = (index + tabs.length) % tabs.length;
    bar.querySelectorAll<HTMLElement>('[role="tab"]')[current]?.focus();
  }

  function onkeydown(ev: KeyboardEvent) {
    const next = { ArrowRight: current + 1, ArrowLeft: current - 1, Home: 0, End: tabs.length - 1 }[ev.key];
    if (next === undefined) return;
    ev.preventDefault();
    select(next);
  }
</script>

<div class="subtabs">
  <div class="subtabs__bar" role="tablist" tabindex="-1" bind:this={bar} use:strip {onkeydown}>
    {#each tabs as tab, i (i)}
      <button class="subtabs__tab" class:is-active={current === i} type="button" role="tab"
              id="{id}-tab-{i}" aria-controls="{id}-panel-{i}" aria-selected={current === i}
              tabindex={current === i ? 0 : -1} onclick={() => (current = i)}>
        <Icon name={tab.icon} />{tab.label}
      </button>
    {/each}
  </div>
  {#each tabs as tab, i (i)}
    <div class="subtabs__panel" role="tabpanel" id="{id}-panel-{i}" aria-labelledby="{id}-tab-{i}"
         hidden={current !== i}>
      {@render tab.panel()}
    </div>
  {/each}
</div>
