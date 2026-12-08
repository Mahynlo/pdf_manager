// Menús emergentes (como QMenu): bajo un botón o en la posición del clic derecho.
// Solo hay uno abierto a la vez; lo pinta Menu.svelte (en App.svelte).
//
//   openMenu(ev.currentTarget, [
//     { label: 'Abrir', icon: 'folder-open', onSelect: abrir },
//     'separator',
//     { label: 'Quitar', icon: 'x', checked: false, disabled: false, onSelect: quitar },
//     { label: 'Rojo', color: '#E53935', onSelect: … },   // muestra de color en vez de icono
//     { label: 'Exportar', icon: 'download', submenu: () => [...] },  // se abre en el mismo sitio, con «volver»
//   ]);

export interface MenuOption {
  label: string;
  icon?: string;
  color?: string;
  checked?: boolean;
  disabled?: boolean;
  onSelect?: () => unknown;
  /** Etiqueta «Beta» (herramienta en pruebas). */
  beta?: boolean;
  /** Sus opciones sustituyen a las del menú (la primera vuelve atrás): para menús largos en el móvil. */
  submenu?: () => MenuItem[];
  /** La opción «volver» de un submenú (la pone Menu.svelte). */
  back?: boolean;
}

export type MenuItem = MenuOption | 'separator';

export const menu = $state<{ items: MenuItem[] | null; x: number; y: number; anchor: DOMRect | null }>({
  items: null, // null: cerrado
  x: 0,
  y: 0,
  anchor: null, // DOMRect del botón (para alinearlo a su derecha si no cabe)
});

export function closeMenu(): void {
  menu.items = null;
}

/** Muestra el menú en (x, y); Menu.svelte lo mantiene dentro de la ventana. */
export function openMenuAt(x: number, y: number, items: MenuItem[]): void {
  Object.assign(menu, { items, x, y, anchor: null });
}

/** Muestra el menú bajo `anchor` (alineado a su izquierda, o a su derecha si no cabe). */
export function openMenu(anchor: Element, items: MenuItem[]): void {
  const box = anchor.getBoundingClientRect();
  Object.assign(menu, { items, x: box.left, y: box.bottom + 4, anchor: box });
}
