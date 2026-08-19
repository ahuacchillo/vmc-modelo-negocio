# vmc-modelo-negocio

Skill de Claude Code que responde preguntas sobre el **modelo de negocio de VMC Subastas
(SUBASTOP S.A.C.)** usando como única fuente de verdad los Términos y Condiciones y el
Centro de Ayuda oficiales. Fuente de conocimiento interna para el equipo de IA.
Responde en español.

No es un chatbot de cara al cliente ni un asesor legal: es el lugar donde el equipo
verifica qué dicen exactamente los documentos oficiales, con la cita a la mano.

## Cómo funciona

El contenido de las fuentes **no se descarga en cada pregunta**. Se ingesta una vez, se
guarda como Markdown en `reference/` y se commitea. Claude responde leyendo esos
archivos.

```
Fuentes web  ──(scripts/refresh.py, a demanda)──>  reference/*.md  ──(grep + lectura)──>  respuesta citada
                                                   sources.json (fecha de sync)
```

Ventaja del patrón: la respuesta es reproducible y auditable. Cuando VMC cambia los T&C,
se corre el refresh y **el `git diff` muestra exactamente qué cláusula cambió**. Eso es la
trazabilidad de versión; no hay estado oculto.

### Fuentes

| Archivo | Documento | Origen |
|---|---|---|
| `reference/terminos-y-condiciones.md` | Condiciones y Términos | https://www.vmcsubastas.com/condiciones-y-terminos |
| `reference/centro-de-ayuda.md` | Centro de Ayuda (22 artículos) | https://centro-de-ayuda-vmc.vercel.app/ |

Estado del último sync (2026-08-19):

- **T&C**: 1 documento, ~84 300 caracteres, 61 encabezados, secciones `I`–`XI`.
- **Centro de Ayuda**: 22 artículos, ~54 900 caracteres, 136 encabezados, 10 categorías.
- Ambas se ingestaron en modo `requests` (contenido server-side; no hizo falta Playwright).

## Estructura

```
vmc-modelo-negocio/
  SKILL.md                          # las instrucciones que Claude obedece (los 4 pilares)
  README.md                         # este archivo
  sources.json                      # URLs, fecha de sync, modo de ingesta, tamaños
  reference/
    terminos-y-condiciones.md       # generado — no editar a mano
    centro-de-ayuda.md              # generado — no editar a mano
  scripts/
    refresh.py                      # el ingestor
    .venv/                          # se crea solo, está en .gitignore
```

Los archivos de `reference/` llevan una cabecera `<!-- Generado por scripts/refresh.py … -->`.
**Editarlos a mano no sirve**: el siguiente refresh los sobrescribe. Si algo está mal, el
problema está en la fuente web o en el extractor.

## Cómo se responde: 3 bloques, siempre

Toda respuesta consulta **las dos fuentes** —aunque la primera ya conteste— y se estructura
igual, para que el usuario tenga siempre el detalle completo:

1. **Según los Términos y Condiciones** — la regla contractual, citando sección (`IV.2`, `V.4`…).
   Si no lo cubre, se dice: "Los T&C no tratan este punto."
2. **Según el Centro de Ayuda** — el procedimiento operativo, citando artículo (`[categoría] Título`).
   Si no lo cubre, se dice igual.
3. **Conclusión** — la síntesis práctica, declarando la relación entre ambas: coinciden,
   se complementan, difieren (→ **prevalecen los T&C**), solo una lo cubre, o ninguna.

Los T&C dan el marco contractual y el Centro de Ayuda el paso a paso real; separarlos evita
que una guía simplificada se lea como si fuera la cláusula.

## Los 4 pilares (en `SKILL.md`)

1. **Doble consulta y citas obligatorias** — se buscan ambas fuentes en toda respuesta, y cada
   afirmación cita documento + sección. Nunca se mezclan las dos fuentes en una sola cita.
2. **Anti-alucinación (regla dura)** — si no está en `reference/`, la respuesta es
   *"Eso no está cubierto en los T&C ni en el centro de ayuda."* Prohibido inventar o inferir
   cláusulas, porcentajes, montos, plazos o penalidades. Ante ambigüedad, se citan las dos
   lecturas y se marca la ambigüedad.
3. **Conocimiento estructurado** — se responde leyendo el archivo (`grep -n` → `sed -n 'A,Bp'`),
   nunca de memoria. Las fuentes cambian; el archivo manda.
4. **Alcance** — herramienta de consulta interna: responde sobre **todo lo que digan las
   fuentes, sin temas vedados**, incluido el contenido legal y operativo (responsabilidades,
   sanciones, reclamos, disputas, penalidades), y puede aplicar esas reglas a un caso descrito.
   El único límite es **de exactitud, no de tema**: no inventa lo que no está en `reference/`
   —incluidos datos vivos como precios, calendario o saldo de una cuenta— y no garantiza el
   resultado de un caso legal concreto; si el caso excede las fuentes, remite a soporte/legal de VMC.

## Refrescar las fuentes

Cuando cambien los T&C o el Centro de Ayuda:

```bash
python3 scripts/refresh.py            # ambas fuentes
python3 scripts/refresh.py terminos   # solo los T&C
python3 scripts/refresh.py ayuda      # solo el centro de ayuda
git diff reference/                   # ← acá se ve qué cambió
git add reference/ sources.json && git commit -m "sync: T&C al $(date +%F)"
```

En una sesión de Claude Code basta pedir *"refrescá los T&C"*.

### Qué hace el script

1. **Detecta si la fuente es server-side o SPA**: baja el HTML crudo con `requests` y lo
   extrae. Si sale menos de 800 caracteres de texto útil, asume cascarón SPA y **cae a
   Playwright headless** (que instala solo en ese momento, junto con Chromium). Hoy ninguna
   de las dos lo necesita, pero si el centro de ayuda pasa a renderizar en cliente, sigue
   funcionando sin cambios.
2. **Extrae solo el contenido principal** con `trafilatura` (descarta nav, header, footer,
   banners de cookies) y lo convierte a Markdown conservando los encabezados de sección.
3. **El centro de ayuda se recorre completo**: lee el índice, descubre las rutas
   `/categorias/<cat>/<slug>`, baja cada artículo y los concatena en un solo documento, con
   el título derivado del slug y la **URL de origen debajo de cada artículo** para poder citarla.
4. **Sobrescribe siempre los mismos archivos** (idempotente) y actualiza `sources.json` con
   URL, fecha de sync, modo de ingesta, número de documentos, encabezados y caracteres.

Dependencias: se autogestionan. El script crea `scripts/.venv` en la primera corrida e
instala `requests` + `trafilatura` (Ubuntu es PEP-668, no permite instalar global).
Solo necesitas `python3`.

## Instalación

La skill se carga desde `~/.claude/skills/`. Acá está enlazada por symlink para que el
código viva en el repo y el diff se commitee desde el proyecto:

```bash
ln -sfn "$PWD" ~/.claude/skills/vmc-modelo-negocio
```

Se dispara sola cuando preguntás por comisiones, consignación, bids, habilitación,
devoluciones de saldo, Riesgo Usuario, sanciones, etc. También se puede invocar directo:
`/vmc-modelo-negocio`.

## Límites conocidos

- **Foto del día del sync.** Las respuestas reflejan `reference/` en la fecha de
  `sources.json`, no la web en vivo. Si el equipo legal acaba de cambiar los T&C, hay que
  refrescar antes de responder algo crítico.
- **Sin datos operativos.** No sabe precios de vehículos, calendario de subastas ni estado
  de cuentas: eso no está en las fuentes y por diseño no lo inventa.
- **Encabezados planos en el Centro de Ayuda.** Los artículos y sus preguntas frecuentes
  quedan ambos en nivel `##`; el artículo se distingue por el prefijo `[categoría]`.
- **Depende del HTML de las fuentes.** Un rediseño grande de vmcsubastas.com puede cambiar
  lo que extrae `trafilatura`. Revisá el `git diff` después de cada refresh: si el
  documento se encoge mucho, la extracción falló, no los T&C.
