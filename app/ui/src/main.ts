// Arranque de la interfaz: estilos, idioma y tema guardados, y componente raíz.
import { mount, unmount } from 'svelte';
import App from './App.svelte';
import { call } from './lib/api.ts';
import { listenEngineTasks } from './lib/engine.ts';
import { loadPreferences } from './lib/prefs.svelte.ts';
import type { AppSettings } from './lib/types.ts';
import { theme } from './lib/theme.svelte.ts';
import Splash from './shell/Splash.svelte';
import { language, rememberLanguage, systemLanguage, t } from '$texts';
// Estilos globales (tokens.css: colores del tema; el resto, por área de la app).
import './styles/tokens.css';
import './styles/cursors.css';
import './styles/base.css';
import './styles/components.css';
import './styles/shell.css';
import './styles/merge.css';
import './styles/security.css';
import './styles/extract.css';
import './styles/settings.css';
import './styles/help.css';
import './styles/create.css';
import './styles/viewer.css';
import './styles/style-panels.css';
import './styles/images.css';
import './styles/responsive.css';

const BACKEND_HINT_MS = 4000;

// En la versión de navegador, Python tarda unos segundos en arrancar.
let splash: { fail(message: string): void } | null = null;

/** Arranca la interfaz; `false` si en vez de eso vuelve a cargar la página (otro idioma). */
async function boot(): Promise<boolean> {
  let hint: ReturnType<typeof setTimeout> | undefined;
  if (import.meta.env.MODE === 'browser') {
    theme.restore();
    splash = mount(Splash, { target: document.body });
  } else {
    // Fuera de la app (p. ej. la URL de «pnpm dev» en un navegador) no hay backend y la
    // espera no acabaría nunca: se explica cómo abrirla en vez de dejar la página en blanco.
    hint = setTimeout(() => {
      document.body.textContent = t.shell.boot.waiting;
    }, BACKEND_HINT_MS);
  }
  const settings = await call<AppSettings>('app.settings');
  clearTimeout(hint);
  // El idioma guardado (o el elegido al instalar) manda sobre el de esta carga, que se eligió sin
  // saberlo (texts/index.ts): si no coincide, se vuelve a cargar con él antes de mostrar nada.
  // La primera vez se guarda el del sistema, para que Python hable el mismo.
  const wanted = settings.language ?? systemLanguage();
  if (!settings.language) await call('app.set_preference', 'language', wanted);
  if (wanted !== language && rememberLanguage(wanted)) {
    location.reload();
    return false;
  }
  await call('app.use_language', language);
  if (splash) void unmount(splash);
  splash = null;
  document.body.textContent = '';
  theme.init(settings);
  loadPreferences(settings);
  // En <body>: base.css lo maqueta en columna (cabecera, vistas, barra de estado).
  mount(App, { target: document.body });
  listenEngineTasks();
  return true;
}

// La ventana se crea oculta y se muestra con app.ready, ya con el tema aplicado
// (sin destello blanco). Se llama también si el arranque falla, para ver el error.
boot()
  .catch((err: Error) => {
    console.error(err);
    if (splash) splash.fail(err.message);
    else document.body.textContent = t.shell.boot.failed(err.message);
    return true;
  })
  .then((shown) => {
    if (shown) call('app.ready');
  });
