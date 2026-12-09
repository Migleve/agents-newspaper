#!/usr/bin/env python3
"""Convierte estado/fichas.json en la edición del día (web/AAAA-MM-DD.html) y el índice de 10 días.
Las fichas ya publicadas en días anteriores no se repiten (campo `publicado`)."""
import glob, html, json, os, sys
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FICHAS = os.path.join(RAIZ, 'estado', 'fichas.json')
WEB = os.path.join(RAIZ, 'web')
KEEP = 10
e = html.escape
LABEL = {'implementado': '✅ Implementado', 'propuesto': '💡 Propuesto', 'leer': '📖 Para leer',
         'no': '🚫 No merece la pena', 'deshecho': '↩️ Deshecho'}
CSS = ('body{font:17px/1.5 system-ui,sans-serif;max-width:760px;margin:auto;padding:16px;background:#fafaf7;color:#1d1d1f}'
       'article{background:#fff;border-radius:12px;padding:14px 16px;margin:14px 0;box-shadow:0 1px 3px #0002}'
       'h2{font-size:1.1em;margin:0 0 4px}a{color:#0a58ca}.meta{color:#666;margin:0}'
       'button{font-size:1em;padding:9px 14px;border-radius:9px;border:0;background:#0a58ca;color:#fff;cursor:pointer}'
       'button.undo{background:#b3261e}button.com{background:#555}button.send{margin-top:6px;background:#1e7d32}'
       'textarea{width:100%;box-sizing:border-box;font:inherit;padding:8px;border-radius:8px;border:1px solid #bbb}'
       '.st{color:#555;margin-left:8px}.hecho{background:#eef7ee;padding:6px 8px;border-radius:6px}'
       '.d{display:flex;gap:12px;padding:14px;margin:8px 0;background:#fff;border-radius:10px;text-decoration:none;color:#1d1d1f;box-shadow:0 1px 3px #0002}.d span{flex:1;color:#666}')
JS = """<script>
async function post(vid,body,b){b.disabled=true;let ok=false;
 try{ok=(await fetch('api/acciones',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({vid,...body})})).ok}catch(x){}
 document.getElementById('st-'+vid).textContent=ok?'⏳ En cola: tu agente lo hará en la próxima vuelta':'⚠️ Sin servidor (python3 scripts/servidor.py)';if(!ok)b.disabled=false}
document.querySelectorAll('button[data-act]').forEach(b=>b.onclick=()=>post(b.dataset.vid,{action:b.dataset.act},b));
document.querySelectorAll('button.com').forEach(b=>b.onclick=()=>{const x=document.getElementById('box-'+b.dataset.vid);x.hidden=!x.hidden});
document.querySelectorAll('button.send').forEach(b=>b.onclick=()=>{const t=document.getElementById('tx-'+b.dataset.vid).value.trim();if(t)post(b.dataset.vid,{action:'comment',text:t},b)});
</script>"""


def card(f):
    vid, est = e(f.get('vid', '')), f.get('estado', 'leer')
    repos = ''.join(f'<li><b>{e(r.get("repo", ""))}</b> — {e(r.get("nota", ""))} → <i>{e(r.get("veredicto", ""))}</i></li>'
                    for r in f.get('repos') or [])
    hecho = f'<p class="hecho"><b>Qué se hizo:</b> {e(f["que_se_hizo"])}</p>' if f.get('que_se_hizo') else ''
    btn = (f'<button data-vid="{vid}" data-act="undo" class="undo">↩️ Deshacer</button>' if est == 'implementado'
           else f'<button data-vid="{vid}" data-act="implement">🛠️ Implementar</button>')
    return (f'<article><h2><a href="https://www.youtube.com/watch?v={vid}">{e(f.get("titulo", ""))}</a></h2>'
            f'<p class="meta">{e(f.get("canal", ""))} · {e(f.get("duracion", ""))} · <b>{LABEL.get(est, e(est))}</b></p>'
            f'<ul>{"".join(f"<li>{e(x)}</li>" for x in f.get("resumen") or [])}</ul>'
            + (f'<p><b>Repos:</b></p><ul>{repos}</ul>' if repos else '')
            + f'<p><b>Por qué:</b> {e(f.get("por_que", ""))}</p>{hecho}<p>{btn} '
            f'<button class="com" data-vid="{vid}">💬 Comentar</button> <span class="st" id="st-{vid}"></span></p>'
            f'<div id="box-{vid}" hidden><textarea id="tx-{vid}" rows="3" placeholder="Qué quieres que haga tu agente con esto…"></textarea>'
            f'<button class="send" data-vid="{vid}">Enviar</button></div></article>')


def pagina(titulo, cuerpo):
    return f'<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{titulo}</title><style>{CSS}</style><h1>{titulo}</h1>{cuerpo}</html>'


def indice():
    dias = sorted((os.path.basename(p)[:10] for p in glob.glob(f'{WEB}/????-??-??.html')), reverse=True)
    for d in dias[KEEP:]:
        os.remove(f'{WEB}/{d}.html')
    filas = ''.join(f'<a class="d" href="{d}.html"><b>{d}</b><span>edición</span></a>' for d in dias[:KEEP])
    open(f'{WEB}/index.html', 'w', encoding='utf-8').write(pagina('🗞️ Diario para tu agente', filas or '<p>Sin ediciones todavía.</p>'))


def main():
    fichas = json.load(open(FICHAS, encoding='utf-8')) if os.path.exists(FICHAS) else []
    hoy = date.today().isoformat()
    items = [f for f in fichas if f.get('publicado') in (None, hoy)]
    os.makedirs(WEB, exist_ok=True)
    if items:
        cuerpo = '<p>Lo claro ya está hecho; lo demás lo decides tú con los botones.</p>' + ''.join(map(card, items)) + JS
        open(f'{WEB}/{hoy}.html', 'w', encoding='utf-8').write(pagina(f'🗞️ Diario — {hoy}', cuerpo))
        for f in items:
            f['publicado'] = hoy
        json.dump(fichas, open(FICHAS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    indice()
    print(f'{len(items)} ficha(s) en web/{hoy}.html' if items else 'Sin fichas nuevas; índice actualizado.')


if __name__ == '__main__':
    if '--test' in sys.argv:
        h = card({'vid': 'x<1', 'titulo': '<script>', 'estado': 'implementado', 'resumen': ['a']})
        assert '<script>' not in h and 'undo' in h and 'x&lt;1' in h
        print('ok'); sys.exit(0)
    main()
