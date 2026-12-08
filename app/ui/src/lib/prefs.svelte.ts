// Preferencias de Configuración que leen otras partes de la interfaz (el visor al abrir un
// documento). Las guarda Python (app/backend/settings.py), que valida cada valor; aquí se
// cargan al arrancar (main.ts) y se cambian con `setPreference`. El tema va aparte
// (theme.svelte.ts) y el idioma también (texts/index.ts: se aplica al volver a abrir la app).
import { call } from './api.ts';
import type { AppSettings } from './types.ts';

export type Preferences = Pick<AppSettings, 'viewer_zoom' | 'viewer_mode' | 'viewer_thumbnails'>;

export const prefs = $state<Preferences>({ viewer_zoom: 'auto', viewer_mode: 'continuous', viewer_thumbnails: true });

export function loadPreferences(settings: AppSettings): void {
  prefs.viewer_zoom = settings.viewer_zoom;
  prefs.viewer_mode = settings.viewer_mode;
  prefs.viewer_thumbnails = settings.viewer_thumbnails;
}

export function setPreference<K extends keyof Preferences>(key: K, value: Preferences[K]): void {
  prefs[key] = value;
  call('app.set_preference', key, value);
}
