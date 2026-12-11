---
name: genera-contextualizacion
description: Genera un handoff (traspaso de contexto) de la sesión actual y lo guarda con fecha en handoffs/, para que otro agente o sesión continúe el trabajo sin releer todo. Úsala cuando el usuario diga «Genera contextualizacion» (o «genera contextualización», «haz un handoff», «/genera-contextualizacion»).
---

# Genera contextualización (handoff)

Objetivo: dejar por escrito, en un solo archivo corto, todo lo que otro agente necesita para seguir
trabajando sin repetir la exploración. Ahorra tokens: el siguiente agente lee el handoff, no la historia.

## Qué hacer

1. **Reunir el contexto, sin explorar de más.** Usar lo que ya está en la conversación. Completar solo con:
   - `git status --short` y `git log --oneline -8` (qué tiene commit y qué no);
   - la entrada más reciente de `notas/bitacora-sesiones.md`;
   - el handoff anterior más reciente de `handoffs/` (para no repetir lo que ya estaba y marcar qué cambió).
2. **Escribir el archivo** `handoffs/handoff-AAAA-MM-DD.md` con la fecha de hoy. Si ya existe uno de hoy,
   usar `handoffs/handoff-AAAA-MM-DD-HHMM.md` (hora local). Nunca sobrescribir un handoff anterior.
3. **Copiarlo también a `handoff.md` en la raíz del repo** (siempre es el más reciente), para que un agente
   nuevo lo encuentre sin buscar.
4. **Responder al usuario** en 3 a 5 líneas: ruta del archivo y el resumen de «estado» y «próximos pasos».
   No hacer commit salvo que el usuario lo pida.

## Formato obligatorio (cinco secciones, en este orden)

```markdown
# Handoff · AAAA-MM-DD

Proyecto, equipo y qué leer primero (CLAUDE.md, bitácora, handoff anterior si aplica).

## 1. Objetivo
Qué pidió el usuario en esta tanda de trabajo y para qué (entregable y fecha límite si la hay).

## 2. En qué estado terminó todo
Qué quedó terminado, qué quedó a medias y qué tiene commit/push. Cifras o resultados clave,
literales (tablas, valores P), no resumidos.

## 3. Qué archivos se cambiaron y qué se tocó
Lista con ruta y una línea de qué cambió, separando «con commit» y «sin commit». Incluir lo que está
fuera del repo (memoria, archivos temporales que importen).

## 4. Qué intentos fallaron
Herramientas que no están, comandos denegados, errores y cómo se resolvieron o por qué se abandonaron.
Es la sección que más tokens ahorra: que el siguiente agente no repita lo mismo.

## 5. Cuáles son los próximos pasos
Lista numerada y accionable, en orden de prioridad, con fechas del calendario del curso si aplican.
```

## Reglas

- Español, frases cortas, rutas exactas y clicables. Máximo ~150 líneas.
- Nada de datos personales de terceros (el repo es público): solo los nombres del equipo.
- Si algo no se sabe, decirlo («no verificado») en vez de suponerlo.
- No duplicar lo que ya está en `CLAUDE.md`; enlazarlo.
- Registrar en `notas/bitacora-sesiones.md` solo si la sesión no tiene ya su entrada.
