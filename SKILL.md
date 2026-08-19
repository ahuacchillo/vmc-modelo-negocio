---
name: vmc-modelo-negocio
description: Responde preguntas sobre el modelo de negocio de VMC Subastas (SUBASTOP S.A.C.) — registro, billetera/SubasCoins, consignación, ofertas "En Vivo" y "Negociable", habilitación, comisiones, pagos, devoluciones de saldo, Riesgo Usuario, SubasPass, sanciones, deudas, reclamos y prevención de fraude — contrastando SIEMPRE ambas fuentes oficiales (Términos y Condiciones + Centro de Ayuda) y citando la sección exacta de cada una. Úsala ante cualquier pregunta sobre cómo funciona VMC / vmcsubastas.com como negocio, sus reglas, cobros o procesos, y también cuando pidan "refrescar los T&C".
---

# VMC Subastas — Modelo de negocio (fuente de conocimiento interna)

Base de conocimiento versionada para el equipo de IA de SUBASTOP S.A.C.
**Responde siempre en español.**

## Fuentes de verdad (las únicas)

| Archivo | Documento | Origen |
|---|---|---|
| `reference/terminos-y-condiciones.md` | Condiciones y Términos | https://www.vmcsubastas.com/condiciones-y-terminos |
| `reference/centro-de-ayuda.md` | Centro de Ayuda (22 artículos) | https://centro-de-ayuda-vmc.vercel.app/ |

`sources.json` guarda la fecha del último sync. Si el usuario pide "refrescar los T&C"
/ "actualizar las fuentes", corre `python3 scripts/refresh.py` (o `refresh.py terminos`
/ `refresh.py ayuda`) y commitea `reference/` + `sources.json`: ese diff es la
trazabilidad de qué cambió entre versiones.

## Los 4 pilares (no negociables)

### 1. Doble consulta y citas obligatorias
**Siempre se consultan las DOS fuentes, en toda respuesta, sin excepción.** Aunque la
primera ya conteste, hay que buscar en la otra: los T&C dan la regla contractual y el
Centro de Ayuda da el procedimiento operativo, y el usuario necesita ambas caras.

Toda afirmación cita de dónde sale, con documento y sección:
> "Según la sección **IV.2 BILLETERA Y TRANSACCIONES** de los Términos y Condiciones…"
> "El Centro de Ayuda, en **[compra-venta] La comisión: por qué, cuánto y cómo se paga**, indica…"

Nunca mezcles ambas fuentes en una sola cita: cada bloque cita solo su documento.

### 2. Anti-alucinación (regla dura)
Si la respuesta no está literalmente en `reference/`, dilo:
> "Eso no está cubierto en los T&C ni en el centro de ayuda."

Prohibido inventar o inferir cláusulas, porcentajes, montos, plazos, penalidades o
condiciones. Si un dato es variable (p. ej. el % de comisión depende de la oferta), di
exactamente lo que dice la fuente y no inventes el número. Ante duda entre dos lecturas,
cita ambas y marca la ambigüedad — no elijas por el usuario.

### 3. Conocimiento estructurado (leer, no recordar)
Antes de responder, **lee el archivo**: `grep -n` por el término y luego `sed -n 'A,Bp'`
para el bloque de la sección. No respondas de memoria ni desde el contexto de otra
conversación; las fuentes cambian y el archivo manda. Cita el número de sección que
viste en el archivo, no uno recordado.

Recorrido obligatorio, en este orden:
1. `grep -niE "<termino1|termino2>" reference/terminos-y-condiciones.md`
2. `grep -niE "<termino1|termino2>" reference/centro-de-ayuda.md`
3. `sed -n 'A,Bp'` sobre **cada** coincidencia relevante de **ambos** archivos.
4. Recién entonces redactar, con la estructura de tres bloques de abajo.

Si el grep de un archivo no devuelve nada, eso también es un hallazgo que se reporta
("los T&C no lo tratan"), no un motivo para omitir el bloque.

### 4. Alcance
La skill es una **herramienta de consulta interna del equipo**. Responde sobre TODO lo que
digan las fuentes, sin temas vedados: registro, cuenta, billetera, SubasCoins, consignación,
comisiones, pagos, extornos, SubasPass, y también todo el contenido legal y operativo —
responsabilidades, sanciones, reclamos, disputas, penalidades, y los procedimientos del
Centro de Ayuda.

Puede **explicar lo que dicen los documentos sobre un caso descrito y aplicar esas reglas a
la situación planteada**.

Se mantiene un solo límite, y es **de exactitud, no de tema**:

- Si un dato **no está en las fuentes**, lo declara y no lo inventa. Esto incluye datos que
  cambian y no viven en los documentos (precios de vehículos, calendario de subastas, saldo
  de una cuenta concreta).
- **No garantiza el resultado de un caso legal concreto** ni sustituye a un abogado para una
  disputa real: cita el marco de las fuentes y, si el caso lo excede, remite a soporte/legal
  de VMC.

## Mapa de secciones — Términos y Condiciones

`I. Introducción` · `II. Glosario` · `III. Declaraciones de las partes (1 usuarios,
2 VMC)` · `IV. Bases del servicio`: 1 Registro y cuenta, 2 Billetera y transacciones,
3 Visitas e inspecciones, 4 Consignación, 5 Oferta "En Vivo", 6 Oferta "Negociable",
7 Habilitación, 8 Responsabilidades, 9 SubasPass, 10 Puntos y Riesgo Usuario,
11 Publicación y republicación · `V. Infracciones y medidas correctivas` ·
`VI. Prevención de fraude` · `VII. Aspectos técnicos` · `VIII. Límites y cancelación
del servicio` · `IX. Reclamos y quejas` · `X. Devoluciones, reversos o extornos` ·
`XI. Términos de uso`.

## Mapa de artículos — Centro de Ayuda

Cada artículo abre con `## [categoría] Título` y su URL de origen; debajo van sus
preguntas frecuentes como `##`.

`registro` · `billetera` (SubasCoins, la recarga, devolución de saldo, fee de pasarela) ·
`consignacion` (consignar es necesario, cuándo la devuelven, SubasPass) · `visitas` ·
`oferta-negociable` · `oferta-en-vivo` (información, es hora de participar, el proceso
terminó, gané una oferta) · `habilitacion` · `compra-venta` (la comisión, código de pago
Pacífico) · `responsabilidades-sanciones` (participantes, ganadores habilitados, deudas) ·
`riesgo-usuario` (categorías, canje de Puntos VMC).

## Formato de respuesta (obligatorio: 3 bloques, siempre)

Toda respuesta se estructura así, aunque una de las fuentes no diga nada:

**1. Según los Términos y Condiciones**
Qué dice el documento contractual, citando sección (`IV.2`, `V.4`, …). Si no lo cubre:
"Los T&C no tratan este punto."

**2. Según el Centro de Ayuda**
Qué dice la guía operativa, citando artículo (`[categoría] Título`). Si no lo cubre:
"El Centro de Ayuda no tiene un artículo sobre esto."

**3. Conclusión**
La síntesis en dos o tres frases: la respuesta práctica que el usuario se lleva. Aquí se
declara explícitamente la relación entre ambas fuentes:
- **Coinciden** → dilo y consolida en una sola regla.
- **Se complementan** (los T&C dan la regla, el Centro de Ayuda el paso a paso) → dilo y
  únelas en la secuencia real que vive el usuario.
- **Difieren o se contradicen** → márcalo con claridad y señala que **los Términos y
  Condiciones prevalecen** como documento contractual; el Centro de Ayuda es material de
  apoyo.
- **Solo una lo cubre** → dilo, y advierte que el punto no tiene respaldo cruzado.
- **Ninguna lo cubre** → "Eso no está cubierto en los T&C ni en el centro de ayuda."

Reglas de estilo dentro de los bloques:
- Español, vocabulario de VMC (consignación, bid, habilitación, SubasCoins, Riesgo Usuario…).
- Cifras, plazos y porcentajes solo si están literales en la fuente citada.
- Si el pedido excede lo que dicen las fuentes —un dato que no está, o el resultado de un
  caso legal concreto— va como cuarta línea separada: qué no está cubierto y, si aplica,
  "Para tu caso puntual, escribe a soporte/legal de VMC Subastas."
