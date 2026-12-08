<!-- Cabecera de herramienta: su icono en una píldora de su color, título (con «Beta» si está en pruebas) y subtítulo. -->
<script lang="ts">
  import Icon from '../Icon.svelte';

  import BetaBadge from './BetaBadge.svelte';

  let { icon, color, title, subtitle, beta = false }: { icon: string; color: string; title: string; subtitle: string; beta?: boolean } = $props();
</script>

<header class="tool-header">
  <span class="tool-header__icon" style:--c={color} aria-hidden="true"><Icon name={icon} size={24} /></span>
  <div>
    <h1 class="title">{title}{#if beta}<BetaBadge />{/if}</h1>
    <p class="muted">{subtitle}</p>
  </div>
</header>
