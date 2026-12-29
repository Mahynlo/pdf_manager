# Política de seguridad

*[English summary below](#english).*

## Versiones con soporte

| Versión | Correcciones de seguridad |
|---|---|
| La última publicada de la versión web (`-web`), aunque sea beta | Sí, en la siguiente versión |
| Versiones web anteriores | No: actualiza a la última |
| 0.1.28 y anteriores (Flet) | No: ya no se desarrollan |

Las versiones están en [Releases](https://github.com/Mahynlo/pdf_manager/releases); la que tienes
instalada se ve en **Ajustes**.

## Cómo avisar de una vulnerabilidad

**No abras un issue público**: cualquiera podría aprovechar el fallo antes de que esté corregido.
Avisa en privado desde GitHub: **[Report a vulnerability](https://github.com/Mahynlo/pdf_manager/security/advisories/new)**
(pestaña *Security* del repositorio; hace falta una cuenta de GitHub).

Incluye, si puedes:

1. qué se puede conseguir con el fallo y los pasos para reproducirlo;
2. la versión de la app y si es la de escritorio o la de navegador (y cuál navegador);
3. un PDF de ejemplo **sin datos privados**, si hace falta uno para reproducirlo.

Revisa lo que adjuntas: no envíes claves de API, contraseñas ni documentos personales. El registro de
la app puede contener nombres y rutas de tus archivos.

## Qué pasa después

El proyecto lo mantiene una persona, así que no hay plazos garantizados. El aviso se revisa y se
responde en ese mismo hilo privado. Si se confirma, se corrige en una versión nueva y después se
publica, con tu nombre si quieres que aparezca. Hasta entonces, no difundas los detalles, por favor.

## Qué cuenta como vulnerabilidad

Por ejemplo:

- que un PDF, una imagen o una respuesta de la IA ejecute código o lea archivos del equipo;
- que el texto censurado se pueda recuperar del PDF guardado;
- que un PDF protegido se pueda abrir sin su contraseña por un fallo de la app;
- que la clave de API o el contenido de un documento lleguen a donde no deben;
- que otra web u otro usuario del equipo accedan a los datos de la app.

No hace falta avisar en privado de:

- los [riesgos ya conocidos y aceptados](docs/web/seguridad.md#riesgos-aceptados), salvo que encuentres
  una forma real de aprovecharlos;
- el aviso de Windows SmartScreen: el instalador todavía no está firmado;
- los fallos sin efecto en la seguridad: esos van en un [issue](https://github.com/Mahynlo/pdf_manager/issues).

Si el fallo está en una dependencia (PDFium, EmbedPDF, Pyodide…), avisa también a ese proyecto.

## Cómo se protege la app

Los PDF se procesan en tu equipo. El texto de un documento solo sale de él si configuras el asistente
IA con un proveedor externo (Gemini, OpenAI o un servidor tuyo). Las medidas, los riesgos aceptados y
cómo comprobarlo están en [docs/web/seguridad.md](docs/web/seguridad.md).

## English

Please **do not open a public issue** for a security problem. Report it privately through
**[Report a vulnerability](https://github.com/Mahynlo/pdf_manager/security/advisories/new)**, in
Spanish or English, with the steps to reproduce it, the app version and whether it is the desktop or
the browser version. Do not attach private documents, passwords or API keys.

Only the latest published `-web` version gets security fixes. The project is maintained by one person,
so there are no guaranteed response times. Please keep the details private until a fix is released.
