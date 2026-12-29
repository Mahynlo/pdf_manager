<!-- Ajustes, solo en el navegador: lo que la app descargó para funcionar (lib/browser/resources.ts),
     cuánto ocupa, y descargarlo antes de necesitarlo o eliminarlo. -->
<script lang="ts">
  import { on } from '$lib/api.ts';
  import { download, isKept, keep, remove, status, type Group, type GroupStatus } from '$lib/browser/resources.ts';
  import SectionCard from '$lib/components/SectionCard.svelte';
  import Icon from '$lib/Icon.svelte';
  import { confirmDialog, toast } from '$lib/ui.ts';
  import { t } from '$texts';

  const T = t.settings.resources;
  const ICONS: Record<Group, string> = { base: 'layers', viewer: 'eye', ocr: 'scan-text' };

  /** `null`: el navegador no deja guardar. */
  let groups = $state<GroupStatus[] | null>([]);
  let kept = $state(false);
  /** Porcentaje de lo que se está descargando desde aquí. */
  let percents = $state<Partial<Record<Group, number>>>({});
  const total = $derived(groups?.reduce((sum, g) => sum + g.stored, 0) ?? 0);

  async function refresh() {
    [groups, kept] = await Promise.all([status(), isKept()]);
  }

  function describe({ group, stored, total }: GroupStatus): string {
    const percent = percents[group];
    if (percent !== undefined) return T.downloading(percent);
    if (!stored) return T.missing(T.size(total));
    return stored < total ? T.partial(T.size(stored), T.size(total)) : T.stored(T.size(total));
  }

  async function get(group: Group) {
    percents[group] = 0;
    try {
      void keep();
      await download(group, (received, size) => (percents[group] = Math.floor((received * 100) / size)));
      toast(T.downloaded(T.groups[group][0]), 'success');
    } catch (err) {
      console.warn(err);
      toast(T.failed, 'danger');
    } finally {
      delete percents[group];
      await refresh();
    }
  }

  async function drop({ group, stored }: GroupStatus) {
    const name = T.groups[group][0];
    if (!await confirmDialog(T.confirmTitle, T.confirm(name, T.size(stored)), T.remove)) return;
    await remove(group);
    await refresh();
    toast(T.removed(name), 'success');
  }

  // Al entrar, y cada vez que se ve la tarjeta: los demás también descargan (el visor, el OCR).
  function whenSeen(node: HTMLElement) {
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) refresh().catch(console.error);
    });
    observer.observe(node);
    refresh().catch(console.error);
    return { destroy: () => observer.disconnect() };
  }

  $effect(() => on<{ done?: boolean }>('ocr:download', ({ done }) => {
    if (done) void refresh();
  }));
</script>

<div class="resources" use:whenSeen>
  <SectionCard title={T.title}>
    {#if groups}
      <p class="muted">{T.intro}</p>
      {#each groups as item (item.group)}
        {@const [name, hint] = T.groups[item.group]}
        {@const busy = percents[item.group] !== undefined}
        <div class="setting-row resource" data-group={item.group}>
          <span class="panel-icon"><Icon name={ICONS[item.group]} size={20} /></span>
          <div class="grow">
            <p class="label">{name}</p>
            <p class="muted">{hint}</p>
            <p class="caption resource__state" aria-live="polite">{describe(item)}</p>
          </div>
          <div class="resource__actions">
            {#if busy || item.stored < item.total}
              <button class="btn" type="button" disabled={busy} aria-label="{T.download}: {name}" onclick={() => get(item.group)}>
                <Icon name="download" />{T.download}
              </button>
            {/if}
            {#if item.stored && !busy}
              <button class="btn" type="button" aria-label="{T.remove}: {name}" onclick={() => drop(item)}>
                <Icon name="trash" />{T.remove}
              </button>
            {/if}
          </div>
        </div>
      {/each}
      {#if total}<p class="muted">{T.total(T.size(total))} {kept ? T.kept : T.mayExpire}</p>{/if}
    {:else}
      <p class="muted">{T.unavailable}</p>
    {/if}
  </SectionCard>
</div>
