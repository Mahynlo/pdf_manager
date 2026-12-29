<!-- Herramienta Ajustes: apariencia e idioma, visor, atajos de teclado, almacenamiento/diagnóstico y
     «Acerca de». Lo que se elige aquí lo guarda Python (app/backend/settings.py). -->
<script lang="ts">
  import { call } from '$lib/api.ts';
  import Checkbox from '$lib/components/Checkbox.svelte';
  import SectionCard from '$lib/components/SectionCard.svelte';
  import ToolHeader from '$lib/components/ToolHeader.svelte';
  import Icon from '$lib/Icon.svelte';
  import { prefs, setPreference, type Preferences } from '$lib/prefs.svelte.ts';
  import { theme, type ThemeMode } from '$lib/theme.svelte.ts';
  import { openModal, toast } from '$lib/ui.ts';
  import { language, rememberLanguage, t, type Language } from '$texts';
  import logo from '../../assets/logo.png';
  import type { Tool } from '../../shell/tools.ts';
  import LicensesDialog from './LicensesDialog.svelte';
  import LogDialog from './LogDialog.svelte';
  import Resources from './Resources.svelte';

  /** `app.about`. */
  interface About {
    app: string;
    pdfium: string;
    pywebview: string;
    python: string;
  }

  const T = t.settings;
  const BROWSER = import.meta.env.MODE === 'browser';
  const REPO = 'https://github.com/Mahynlo/pdf_manager';
  // Cada idioma con su propio nombre, como en cualquier selector de idioma.
  const LANGUAGES: [Language, string][] = [['es', 'Español'], ['en', 'English']];

  let { tool }: { tool: Tool } = $props();

  const about = call<About>('app.about');
  // El elegido, que puede no ser aún el de esta ventana (se aplica al volver a abrirla).
  let chosenLanguage = $state<Language>(language);

  function setLanguage(value: Language) {
    chosenLanguage = value;
    call('app.set_preference', 'language', value);
    rememberLanguage(value);
    toast(T.appearance.languageChanged, 'info');
  }

  function choose<K extends keyof Preferences>(key: K) {
    return (ev: Event & { currentTarget: HTMLSelectElement }) =>
      setPreference(key, ev.currentTarget.value as Preferences[K]);
  }

  async function clearRecent() {
    await call('documents.clear_recent');
    toast(T.storage.recentCleared, 'success');
  }

  async function showLog() {
    openModal(LogDialog, { text: await call<string>('app.diagnostics_log') });
  }
</script>

{#snippet keys(combo: string[])}
  {#each combo as key, i (i)}
    {#if i > 0}<span class="muted">+</span>{/if}<kbd class="keycap">{key}</kbd>
  {/each}
{/snippet}

{#snippet label(icon: string, text: string, hint: string)}
  <span class="panel-icon"><Icon name={icon} size={20} /></span>
  <div class="grow">
    <p class="label">{text}</p>
    <p class="muted">{hint}</p>
  </div>
{/snippet}

<div class="tool-page">
  <ToolHeader icon={tool.icon} color={tool.color} title={T.title} subtitle={T.subtitle} />
  <hr class="divider" />
  <div class="settings">
    <SectionCard title={T.appearance.title}>
      <div class="setting-row">
        {@render label(theme.dark ? 'moon' : 'sun', T.appearance.theme, T.appearance.themeHint)}
        <select class="input select setting-select" aria-label={T.appearance.theme} value={theme.mode}
                onchange={(ev) => theme.set(ev.currentTarget.value as ThemeMode)}>
          <option value="light">{T.appearance.light}</option>
          <option value="dark">{T.appearance.dark}</option>
          <option value="system">{T.appearance.system}</option>
        </select>
      </div>
      <div class="setting-row">
        {@render label('globe', T.appearance.language, T.appearance.languageHint)}
        <select class="input select setting-select" aria-label={T.appearance.language} value={chosenLanguage}
                onchange={(ev) => setLanguage(ev.currentTarget.value as Language)}>
          {#each LANGUAGES as [code, name] (code)}
            <option value={code} lang={code}>{name}</option>
          {/each}
        </select>
      </div>
    </SectionCard>

    <SectionCard title={T.viewer.title}>
      <div class="setting-row">
        {@render label('scan-search', T.viewer.zoom, T.viewer.zoomHint)}
        <select class="input select setting-select" aria-label={T.viewer.zoom} value={prefs.viewer_zoom}
                onchange={choose('viewer_zoom')}>
          <option value="auto">{T.viewer.zoomAuto}</option>
          <option value="width">{T.viewer.zoomWidth}</option>
          <option value="page">{T.viewer.zoomPage}</option>
          <option value="actual">{T.viewer.zoomActual}</option>
        </select>
      </div>
      <div class="setting-row">
        {@render label('book-open', T.viewer.mode, T.viewer.modeHint)}
        <select class="input select setting-select" aria-label={T.viewer.mode} value={prefs.viewer_mode}
                onchange={choose('viewer_mode')}>
          <option value="continuous">{T.viewer.continuous}</option>
          <option value="single">{T.viewer.single}</option>
          <option value="double">{T.viewer.double}</option>
        </select>
      </div>
      <div class="setting-row">
        <span class="panel-icon"><Icon name="panel-left" size={20} /></span>
        <div class="grow">
          <Checkbox label={T.viewer.thumbnails} checked={prefs.viewer_thumbnails}
                    onchange={(ev) => setPreference('viewer_thumbnails', ev.currentTarget.checked)} />
          <p class="muted">{T.viewer.thumbnailsHint}</p>
        </div>
      </div>
    </SectionCard>

    <SectionCard title={T.shortcuts.title}>
      {#each T.shortcuts.groups as [group, rows] (group)}
        <p class="caption shortcut-group">{group}</p>
        {#each rows as [desc, combos] (desc)}
          <div class="shortcut-row">
            <span class="grow">{desc}</span>
            <span class="shortcut-keys">
              {#each combos as combo, i (i)}
                {#if i > 0}<span class="muted">{T.shortcuts.or}</span>{/if}{@render keys(combo)}
              {/each}
            </span>
          </div>
        {/each}
      {/each}
    </SectionCard>

    {#if BROWSER}<Resources />{/if}

    <SectionCard title={T.storage.title}>
      <div class="setting-row">
        <span class="grow">{T.storage.recent}</span>
        <button class="btn" type="button" onclick={clearRecent}>{T.storage.clearRecent}</button>
      </div>
      <div class="setting-row">
        <span class="grow">{T.storage.log}</span>
        <button class="btn" type="button" onclick={showLog}><Icon name="file-text" />{T.storage.showLog}</button>
      </div>
    </SectionCard>

    <SectionCard title={T.about.title}>
      <div class="about">
        <img class="about__logo" src={logo} alt="" width="56" height="56" />
        <div class="grow">
          <p class="about__name">Extraer PDFs</p>
          {#await about then v}
            <p>{T.about.version(v.app)}</p>
            <p class="muted">{T.about.engines(v)}</p>
          {/await}
          <p class="muted">{T.about.tagline}</p>
          <p class="muted">{T.about.license} <a href="{REPO}/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">Apache 2.0</a>.</p>
        </div>
      </div>
      <div class="about__links">
        <a class="btn" href="{REPO}/blob/main/CHANGELOG.md" target="_blank" rel="noopener noreferrer"><Icon name="sparkles" />{T.about.changes}</a>
        <a class="btn" href="{REPO}/releases" target="_blank" rel="noopener noreferrer"><Icon name="download" />{T.about.downloads}</a>
        <a class="btn" href="{REPO}/issues" target="_blank" rel="noopener noreferrer"><Icon name="circle-alert" />{T.about.report}</a>
        <button class="btn" type="button" onclick={() => openModal(LicensesDialog, {})}><Icon name="book-open" />{T.about.licenses}</button>
      </div>
    </SectionCard>
  </div>
</div>
