#!/usr/bin/env python3
"""Turn state/cards.json into today's edition (web/YYYY-MM-DD.html) plus a 10-day index.
Cards already published on earlier days are not repeated (`published` field)."""
import glob, html, json, os, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, 'state', 'cards.json')
WEB = os.path.join(ROOT, 'web')
KEEP = 10
e = html.escape
LABEL = {'implemented': '✅ Implemented', 'proposed': '💡 Proposed', 'read': '📖 Worth reading',
         'skip': '🚫 Not worth it', 'undone': '↩️ Undone'}
CSS = ('body{font:17px/1.5 system-ui,sans-serif;max-width:760px;margin:auto;padding:16px;background:#fafaf7;color:#1d1d1f}'
       'article{background:#fff;border-radius:12px;padding:14px 16px;margin:14px 0;box-shadow:0 1px 3px #0002}'
       'h2{font-size:1.1em;margin:0 0 4px}a{color:#0a58ca}.meta{color:#666;margin:0}'
       'button{font-size:1em;padding:9px 14px;border-radius:9px;border:0;background:#0a58ca;color:#fff;cursor:pointer}'
       'button.undo{background:#b3261e}button.com{background:#555}button.send{margin-top:6px;background:#1e7d32}'
       'textarea{width:100%;box-sizing:border-box;font:inherit;padding:8px;border-radius:8px;border:1px solid #bbb}'
       '.st{color:#555;margin-left:8px}.done{background:#eef7ee;padding:6px 8px;border-radius:6px}'
       '.d{display:flex;gap:12px;padding:14px;margin:8px 0;background:#fff;border-radius:10px;text-decoration:none;color:#1d1d1f;box-shadow:0 1px 3px #0002}.d span{flex:1;color:#666}')
JS = """<script>
async function post(vid,body,b){b.disabled=true;let ok=false;
 try{ok=(await fetch('api/actions',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({vid,...body})})).ok}catch(x){}
 document.getElementById('st-'+vid).textContent=ok?'⏳ Queued: your agent will do it next round':'⚠️ No server (python3 scripts/server.py)';if(!ok)b.disabled=false}
document.querySelectorAll('button[data-act]').forEach(b=>b.onclick=()=>post(b.dataset.vid,{action:b.dataset.act},b));
document.querySelectorAll('button.com').forEach(b=>b.onclick=()=>{const x=document.getElementById('box-'+b.dataset.vid);x.hidden=!x.hidden});
document.querySelectorAll('button.send').forEach(b=>b.onclick=()=>{const t=document.getElementById('tx-'+b.dataset.vid).value.trim();if(t)post(b.dataset.vid,{action:'comment',text:t},b)});
</script>"""


def card(c):
    vid, st = e(c.get('vid', '')), c.get('status', 'read')
    repos = ''.join(f'<li><b>{e(r.get("repo", ""))}</b> — {e(r.get("note", ""))} → <i>{e(r.get("verdict", ""))}</i></li>'
                    for r in c.get('repos') or [])
    done = f'<p class="done"><b>What was done:</b> {e(c["what_was_done"])}</p>' if c.get('what_was_done') else ''
    btn = (f'<button data-vid="{vid}" data-act="undo" class="undo">↩️ Undo</button>' if st == 'implemented'
           else f'<button data-vid="{vid}" data-act="implement">🛠️ Implement</button>')
    return (f'<article><h2><a href="https://www.youtube.com/watch?v={vid}">{e(c.get("title", ""))}</a></h2>'
            f'<p class="meta">{e(c.get("channel", ""))} · {e(c.get("duration", ""))} · <b>{LABEL.get(st, e(st))}</b></p>'
            f'<ul>{"".join(f"<li>{e(x)}</li>" for x in c.get("summary") or [])}</ul>'
            + (f'<p><b>Repos:</b></p><ul>{repos}</ul>' if repos else '')
            + f'<p><b>Why:</b> {e(c.get("why", ""))}</p>{done}<p>{btn} '
            f'<button class="com" data-vid="{vid}">💬 Comment</button> <span class="st" id="st-{vid}"></span></p>'
            f'<div id="box-{vid}" hidden><textarea id="tx-{vid}" rows="3" placeholder="What should your agent do with this…"></textarea>'
            f'<button class="send" data-vid="{vid}">Send</button></div></article>')


def page(title, body):
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{CSS}</style><h1>{title}</h1>{body}</html>'


def index():
    days = sorted((os.path.basename(p)[:10] for p in glob.glob(f'{WEB}/????-??-??.html')), reverse=True)
    for d in days[KEEP:]:
        os.remove(f'{WEB}/{d}.html')
    rows = ''.join(f'<a class="d" href="{d}.html"><b>{d}</b><span>edition</span></a>' for d in days[:KEEP])
    open(f'{WEB}/index.html', 'w', encoding='utf-8').write(page("🗞️ Agents Newspaper", rows or '<p>No editions yet.</p>'))


def main():
    cards = json.load(open(CARDS, encoding='utf-8')) if os.path.exists(CARDS) else []
    today = date.today().isoformat()
    items = [c for c in cards if c.get('published') in (None, today)]
    os.makedirs(WEB, exist_ok=True)
    if items:
        body = '<p>Clear-cut items are already done; you decide the rest with the buttons.</p>' + ''.join(map(card, items)) + JS
        open(f'{WEB}/{today}.html', 'w', encoding='utf-8').write(page(f'🗞️ Agents Newspaper — {today}', body))
        for c in items:
            c['published'] = today
        json.dump(cards, open(CARDS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    index()
    print(f'{len(items)} card(s) in web/{today}.html' if items else 'No new cards; index updated.')


if __name__ == '__main__':
    if '--test' in sys.argv:
        h = card({'vid': 'x<1', 'title': '<script>', 'status': 'implemented', 'summary': ['a']})
        assert '<script>' not in h and 'undo' in h and 'x&lt;1' in h
        print('ok'); sys.exit(0)
    main()
