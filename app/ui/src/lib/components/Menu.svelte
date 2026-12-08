<!-- Menú emergente abierto con openMenu()/openMenuAt() (ver menu.svelte.ts). -->
<script lang="ts">
  import Icon from '../Icon.svelte';
  import BetaBadge from './BetaBadge.svelte';
  import { closeMenu, menu, type MenuItem, type MenuOption } from '../menu.svelte.ts';

  let el = $state<HTMLDivElement>();
  // Menús de los que se ha entrado a un submenú: «volver» saca el último.
  let parents: MenuItem[][] = [];
  const BACK: MenuOption = { label: '', icon: 'chevron-left', back: true };

  // Lo mantiene dentro de la ventana y enfoca la primera opción.
  $effect(() => {
    if (!el || !menu.items) return;
    const { width, height } = el.getBoundingClientRect();
    let left = Math.min(menu.x, innerWidth - width - 4);
    if (menu.anchor && menu.x + width > innerWidth - 4) left = menu.anchor.right - width;
    el.style.left = `${Math.max(4, left)}px`;
    el.style.top = `${Math.max(4, Math.min(menu.y, innerHeight - height - 4))}px`;
    el.querySelector<HTMLElement>('.menu__item:not(:disabled)')?.focus();
  });

  // Se escucha tras el clic que abrió el menú, para no cerrarlo en el acto.
  $effect(() => {
    if (!menu.items) {
      parents = [];
      return;
    }
    const onOutside = (ev: PointerEvent) => el && !el.contains(ev.target as Node) && closeMenu();
    const onKey = (ev: KeyboardEvent) => {
      if (ev.key !== 'Escape') return;
      ev.preventDefault();
      closeMenu();
    };
    const timer = setTimeout(() => {
      document.addEventListener('pointerdown', onOutside, true);
      document.addEventListener('keydown', onKey, true);
      window.addEventListener('blur', closeMenu);
    });
    return () => {
      clearTimeout(timer);
      document.removeEventListener('pointerdown', onOutside, true);
      document.removeEventListener('keydown', onKey, true);
      window.removeEventListener('blur', closeMenu);
    };
  });

  function select(item: MenuOption) {
    if (item.submenu) {
      parents.push(menu.items!);
      menu.items = [{ ...BACK, label: item.label }, 'separator', ...item.submenu()];
    } else if (item.back && parents.length) {
      menu.items = parents.pop()!;
    } else {
      closeMenu();
      item.onSelect?.();
    }
  }
</script>

{#if menu.items}
  <div class="menu" role="menu" bind:this={el}>
    {#each menu.items as item, i (i)}
      {#if item === 'separator'}
        <div class="menu__sep" role="separator"></div>
      {:else}
        <button class="menu__item" class:is-checked={item.checked} type="button" role="menuitem"
                disabled={Boolean(item.disabled)} onclick={() => select(item)}>
          {#if item.color}<span class="menu__swatch" style:--swatch={item.color}></span>
          {:else if item.icon}<Icon name={item.icon} />{:else}<span class="menu__spacer"></span>{/if}
          <span class="ellipsis">{item.label}</span>
          {#if item.beta}<BetaBadge />{/if}
          {#if item.submenu}<span class="menu__more"><Icon name="chevron-right" size={14} /></span>{/if}
        </button>
      {/if}
    {/each}
  </div>
{/if}
