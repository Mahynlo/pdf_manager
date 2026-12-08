<!-- Licencias de terceros (Configuración → Acerca de). Los enlaces se abren en el navegador. -->
<script lang="ts">
  import Dialog from '$lib/components/Dialog.svelte';
  import Icon from '$lib/Icon.svelte';
  import { t } from '$texts';
  import { LICENSES } from './licenses.ts';

  const T = t.settings.licenses;

  let { done }: { done: () => void } = $props();
  let dialog: Dialog;
</script>

<Dialog bind:this={dialog} class="licenses-dialog" onclose={() => done()}>
  <div class="dialog__head"><Icon name="book-open" size={20} /><h2 class="heading">{T.title}</h2></div>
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
  <div class="dialog__actions"><button class="btn" type="button" onclick={() => dialog.close()}>{T.close}</button></div>
</Dialog>
