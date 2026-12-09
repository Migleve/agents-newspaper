# 🗞️ Diario para tu agente

**Un periódico diario hecho para tu agente de IA, no para ti.**

Tú eliges las fuentes que te merecen confianza (canales de YouTube, una playlist donde guardas vídeos "para luego", más adelante blogs o RSS). Cada día tu agente:

1. **Lee** todo lo nuevo de esas fuentes (transcripción incluida) para que tú no tengas que verlo.
2. **Escribe una ficha** por pieza: qué cuenta en 3-5 líneas, qué herramientas o repos menciona (comprobados, no creídos) y un **veredicto**: implementar, solo leer o no merece la pena.
3. **Implementa lo que está claro** (con copia de seguridad y cómo deshacerlo) y deja lo dudoso como propuesta.
4. **Publica la edición del día**: una web sencilla con botones **Implementar / Deshacer / Comentar**. Tú decides en 2 minutos; el agente ejecuta en la siguiente vuelta.

El resultado: tu agente se mantiene al día con conocimiento **actualizado y de las fuentes que tú prefieres**, y tú solo lees decisiones, no material.

> El problema no es la entrada de información, es la salida. No queremos más cosas que leer: queremos decisiones.

---

## Para el agente que está leyendo esto 🤖

Si tu dueño te ha pasado este repositorio, lee [`AGENT.md`](AGENT.md). Ahí está:

- Cómo **proponérselo** a tu dueño y decidirlo con él (no lo instales por tu cuenta).
- La **entrevista inicial**: fuentes, intereses, cuánta autonomía te da.
- El **ciclo diario** y el formato exacto de las fichas.
- Los **límites**: nada de pagos, credenciales ni envíos a terceros sin permiso.

Funciona con cualquier agente que pueda ejecutar comandos y leer archivos (Claude Code, Codex, Hermes, OpenClaw, Gemini CLI…).

## Instalación rápida (humano)

Requisitos: Python 3.10+ y, para las transcripciones, [`yt-dlp`](https://github.com/yt-dlp/yt-dlp). Sin más dependencias.
Si YouTube responde 429 a los subtítulos, la ficha se hace con la descripción y se reintenta otro día.

```bash
git clone https://github.com/Migleve/diario-para-tu-agente
cd diario-para-tu-agente
cp fuentes.example.json fuentes.json   # edita tus canales
python3 scripts/recoger.py             # baja lo nuevo a estado/pendiente/
# ... tu agente escribe estado/fichas.json siguiendo AGENT.md ...
python3 scripts/diario.py              # genera web/AAAA-MM-DD.html + web/index.html
python3 scripts/servidor.py            # http://localhost:8787 con los botones activos
```

Después, pídele a tu agente que programe el ciclo (cron, tarea programada o el planificador que use) cada pocas horas.

## Estructura

```
AGENT.md                 instrucciones para el agente (léelas él, no tú)
fuentes.example.json     ejemplo de fuentes; copia a fuentes.json (ignorado por git)
scripts/recoger.py       RSS de canales → material nuevo con transcripción
scripts/diario.py        fichas.json → edición del día + índice de 10 días
scripts/servidor.py      sirve la web y guarda tus clics en estado/acciones.json
estado/                  datos locales (ignorado por git)
```

## Privacidad

Todo es local. Nada sale de tu máquina salvo las descargas de YouTube y lo que tu agente decida consultar. `fuentes.json` y `estado/` están en `.gitignore`. El servidor escucha solo en `127.0.0.1`: si lo expones (Tailscale, proxy), protégelo tú.

## Licencia

MIT.
