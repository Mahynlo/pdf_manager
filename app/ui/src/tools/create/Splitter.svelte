<!--
  «Crear PDF»: separador que cambia el tamaño de un panel al arrastrarlo (o con las flechas del
  teclado). `measure` da el tamaño del panel al empezar; `invert` es para el panel que está detrás
  del separador (a la derecha o abajo): al arrastrar hacia él, se achica. Doble clic: `onreset`.
-->
<script lang="ts">
  import { t } from '$texts';

  let { label, rows = false, invert = false, value, min, max, measure, onresize, onreset, class: extra = '' }: {
    label: string;
    /** Separa filas (se arrastra en vertical); si no, columnas. */
    rows?: boolean;
    invert?: boolean;
    /** El tamaño arrastrado, si lo hay (para los lectores de pantalla). */
    value?: number;
    min: number;
    /** El máximo en este momento (depende del sitio que haya). */
    max: () => number;
    measure: () => number;
    onresize: (size: number) => void;
    onreset: () => void;
    class?: string;
  } = $props();

  const STEP = 16;
  let start: { at: number; size: number } | null = null;
  let dragging = $state(false);

  const clamp = (size: number) => Math.round(Math.min(Math.max(size, min), Math.max(min, max())));
  const coordinate = (ev: PointerEvent) => (rows ? ev.clientY : ev.clientX);

  function down(ev: PointerEvent): void {
    if (ev.button !== 0) return;
    ev.preventDefault();
    (ev.currentTarget as HTMLElement).setPointerCapture(ev.pointerId);
    start = { at: coordinate(ev), size: measure() };
    dragging = true;
  }

  function move(ev: PointerEvent): void {
    if (!start) return;
    const delta = coordinate(ev) - start.at;
    onresize(clamp(start.size + (invert ? -delta : delta)));
  }

  function up(): void {
    start = null;
    dragging = false;
  }

  function key(ev: KeyboardEvent): void {
    const keys = rows ? { less: 'ArrowUp', more: 'ArrowDown' } : { less: 'ArrowLeft', more: 'ArrowRight' };
    let step = ev.key === keys.less ? -STEP : ev.key === keys.more ? STEP : 0;
    if (ev.key === 'Home') step = -Infinity;
    else if (ev.key === 'End') step = Infinity;
    else if (!step) return;
    ev.preventDefault();
    const size = measure();
    onresize(clamp(Number.isFinite(step) ? size + (invert ? -step : step) : step < 0 ? min : max()));
  }
</script>

<!-- Un «separator» enfocable que se mueve con el teclado es un control (ARIA), aunque Svelte no lo sepa. -->
<!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
<div class="splitter {extra}" class:splitter--rows={rows} class:is-dragging={dragging} role="separator" tabindex="0"
     aria-orientation={rows ? 'horizontal' : 'vertical'} aria-label={label} aria-valuemin={min} aria-valuenow={value} title={t.create.resize.tip}
     onpointerdown={down} onpointermove={move} onpointerup={up} onpointercancel={up} onlostpointercapture={up}
     ondblclick={onreset} onkeydown={key}></div>
