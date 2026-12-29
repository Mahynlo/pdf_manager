<!--
  Licencias de terceros (Configuración → Acerca de): la lista de proyectos y, si se pide, los textos
  completos (THIRD_PARTY_LICENSES.txt, que va con la app: legal.ts). Los enlaces se abren en el navegador.
-->
<script lang="ts">
  import Dialog from '$lib/components/Dialog.svelte';
  import Icon from '$lib/Icon.svelte';
  import { toast } from '$lib/ui.ts';
  import { t } from '$texts';
  import { LICENSES } from './licenses.ts';

  const T = t.settings.licenses;

  let { done }: { done: () => void } = $props();
  let dialog: Dialog;
  let texts = $state('');
  let showTexts = $state(false);
  let loading = $state(false);

  async function toggleTexts() {
    if (!showTexts && !texts) {
      loading = true;
      try {
        const response = await fetch(`${import.meta.env.BASE_URL}THIRD_PARTY_LICENSES.txt`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        texts = await response.text();
      } catch (error) {
        console.error(error);
        toast(T.failed, 'danger');
        return;
      } finally {
        loading = false;
      }
    }
    showTexts = !showTexts;
  }
</script>

<Dialog bind:this={dialog} class="licenses-dialog" onclose={() => done()}>
  <div class="dialog__head"><Icon name="book-open" size={20} /><h2 class="heading">{T.title}</h2></div>
  {#if showTexts}
    <!-- svelte-ignore a11y_no_noninteractive_tabindex -->
    <pre class="log" tabindex="0" aria-label={T.title}>{texts}</pre>
  {:else}
    <div class="dialog__body">
      <p class="muted">{T.intro}</p>
      <table class="licenses">
        <thead><tr><th>{T.project}</th><th>{T.use}</th><th>{T.license}</th></tr></thead>
        <tbody>
          {#each LICENSES as item (item.name)}
            <tr>
              <td><a href={item.url} target="_blank" rel="noopener noreferrer">{item.name}</a></td>
              <td>{T.uses[item.use]}</td>
              <td><code>{item.license}</code></td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
  <div class="dialog__actions">
    <button class="btn" type="button" disabled={loading} onclick={toggleTexts}><Icon name="file-text" />{showTexts ? T.showList : T.showTexts}</button>
    <button class="btn" type="button" onclick={() => dialog.close()}>{T.close}</button>
  </div>
</Dialog>
