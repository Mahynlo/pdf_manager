// Tema claro/oscuro compartido: un atributo en <html> cambia todas las variables de
// tokens.css. Cualquier componente lee `theme.dark` y se actualiza solo.
//
// El elegido (`theme.mode`) puede ser «según el sistema»: entonces sigue al modo de Windows o del
// navegador, también si cambia con la app abierta.
import { call } from './api.ts';
import type { AppSettings } from './types.ts';

export type ThemeMode = AppSettings['theme'];

const system = matchMedia('(prefers-color-scheme: dark)');
let mode = $state<ThemeMode>('light');
let dark = $state(false);

const REMEMBERED = 'theme'; // copia para la pantalla de carga: el tema guardado lo tiene Python

function apply(): void {
  const value = dark ? 'dark' : 'light';
  document.documentElement.dataset.theme = value;
  try {
    localStorage.setItem(REMEMBERED, value);
  } catch {
    // Sin almacenamiento, la pantalla de carga sale con el tema claro.
  }
}

/** Aplica `next` y se lo dice a Python (lo guarda y pone la barra de título a juego). */
function choose(next: ThemeMode): void {
  mode = next;
  dark = next === 'system' ? system.matches : next === 'dark';
  apply();
  call('app.set_theme', mode, dark);
}

system.addEventListener('change', () => {
  if (mode === 'system') choose('system');
});

export const theme = {
  get dark(): boolean {
    return dark;
  },
  get mode(): ThemeMode {
    return mode;
  },
  /** El tema de la última vez, antes de que Python diga el guardado (pantalla de carga). */
  restore(): void {
    try {
      if (localStorage.getItem(REMEMBERED) === 'dark') document.documentElement.dataset.theme = 'dark';
    } catch {
      // Sin almacenamiento, tema claro.
    }
  },
  /** Tema guardado al arrancar. Según el sistema, se avisa a Python si cambió desde la última vez. */
  init(settings: Pick<AppSettings, 'theme' | 'dark_theme'>): void {
    mode = settings.theme;
    dark = mode === 'system' ? system.matches : mode === 'dark';
    apply();
    if (dark !== settings.dark_theme) call('app.set_theme', mode, dark);
  },
  set(next: ThemeMode): void {
    if (next !== mode) choose(next);
  },
  /** El botón de la cabecera: pasa al contrario del que se ve (deja de seguir al sistema). */
  toggle(): void {
    choose(dark ? 'light' : 'dark');
  },
};
