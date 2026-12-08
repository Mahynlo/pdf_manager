// Textos de la interfaz: nombres de botones, descripciones emergentes, menús y avisos. Están
// todos en el catálogo de cada idioma (es/, en/: un archivo por herramienta, más shell.ts para la
// ventana principal y common.ts para los diálogos de lib/), ordenados por parte de la interfaz,
// para cambiarlos sin buscar por el código:
//
//   import { t, tip } from '$texts';
//   <button title={tip(t.viewer.toolbar.undo)}>      →  «Deshacer (Ctrl+Z)»
//
// Los catálogos tienen las mismas claves (`const en: Texts = { ... }`): TypeScript avisa si falta
// alguna o sobra.
//
// El idioma se elige al cargar la página, antes que cualquier componente: el que se recuerda en
// este navegador o, la primera vez, el del sistema. main.ts lo compara con el guardado en
// Configuración (o el elegido al instalar) y, si no coincide, lo recuerda y vuelve a cargar la
// página antes de mostrar nada. Cambiarlo en Configuración se aplica al volver a abrir la app.
// Ver docs/web/idiomas.md.
import en from './en/index.ts';
import es from './es/index.ts';

export type Texts = typeof es;
export type Language = 'es' | 'en';

/** Texto de un botón, con su atajo de teclado si lo tiene. */
export type Label = string | { label: string; shortcut?: string };

const CATALOGS: Record<Language, Texts> = { es, en };
const REMEMBERED = 'language';

/** El idioma del sistema (Windows o el navegador): español si lo es; si no, inglés. */
export function systemLanguage(): Language {
  return /^es\b/i.test(navigator.language) ? 'es' : 'en';
}

function remembered(): Language | null {
  try {
    const value = localStorage.getItem(REMEMBERED);
    return value === 'es' || value === 'en' ? value : null;
  } catch {
    return null; // sin almacenamiento
  }
}

/**
 * Recuerda el idioma para la próxima carga de la página (la elección la guarda Python). Sin
 * almacenamiento no se puede (y volver a cargar no serviría de nada): devuelve si quedó guardado.
 */
export function rememberLanguage(value: Language): boolean {
  try {
    localStorage.setItem(REMEMBERED, value);
  } catch {
    // Sin almacenamiento: se queda el del sistema.
  }
  return remembered() === value;
}

/** El idioma de esta carga de la página: no cambia hasta la próxima. */
export const language: Language = remembered() ?? systemLanguage();
/** Para `Intl` y `toLocaleString`: números y fechas con el formato del idioma. */
export const locale = language;

if (typeof document !== 'undefined') document.documentElement.lang = language;

export const t: Texts = CATALOGS[language];

// Sin teclado a mano (móvil, tableta): los atajos sobran.
const TOUCH_ONLY = typeof matchMedia === 'function' && matchMedia('(hover: none) and (pointer: coarse)').matches;

/** Texto para el `title` de un botón: «Etiqueta (atajo)»; en una pantalla táctil, sin el atajo. */
export function tip(text: Label): string {
  if (typeof text === 'string') return text;
  return text.shortcut && !TOUCH_ONLY ? `${text.label} (${text.shortcut})` : text.label;
}
