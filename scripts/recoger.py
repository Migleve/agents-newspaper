#!/usr/bin/env python3
"""Recoge lo nuevo de los canales de fuentes.json (RSS público de YouTube) y deja un .md por vídeo
en estado/pendiente/ con metadatos, descripción y transcripción (si yt-dlp está instalado)."""
import glob, json, os, re, shutil, subprocess, sys, tempfile, urllib.request
import xml.etree.ElementTree as ET

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EST = os.path.join(RAIZ, 'estado')
VISTOS = os.path.join(EST, 'vistos.json')
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015',
      'm': 'http://search.yahoo.com/mrss/'}


def feed(channel_id):
    url = f'https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}'
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30) as r:
        root = ET.fromstring(r.read())
    for e in root.findall('a:entry', NS):
        yield {'vid': e.findtext('yt:videoId', '', NS), 'titulo': e.findtext('a:title', '', NS),
               'publicado': e.findtext('a:published', '', NS)[:10],
               'descripcion': e.findtext('m:group/m:description', '', NS)}


def vtt_a_texto(vtt):
    lineas, prev = [], None
    for l in vtt.splitlines():
        l = re.sub(r'<[^>]+>', '', l).strip()
        if not l or '-->' in l or l.startswith(('WEBVTT', 'Kind:', 'Language:')) or l == prev:
            continue
        lineas.append(l); prev = l
    return ' '.join(lineas)


def transcripcion(vid, langs):
    if not shutil.which('yt-dlp'):
        return ''
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['yt-dlp', '--skip-download', '--write-subs', '--write-auto-subs', '--sub-langs', langs,
                        '--sub-format', 'vtt', '-o', f'{d}/%(id)s', f'https://www.youtube.com/watch?v={vid}'],
                       capture_output=True, timeout=180)
        subs = sorted(glob.glob(f'{d}/*.vtt'))
        return vtt_a_texto(open(subs[0], encoding='utf-8').read()) if subs else ''


def main():
    cfg_path = os.path.join(RAIZ, 'fuentes.json')
    if not os.path.exists(cfg_path):
        sys.exit('Falta fuentes.json (copia fuentes.example.json y edítalo).')
    cfg = json.load(open(cfg_path))
    os.makedirs(f'{EST}/pendiente', exist_ok=True)
    vistos = set(json.load(open(VISTOS))) if os.path.exists(VISTOS) else set()
    nuevos = 0
    for c in cfg.get('canales', []):
        try:
            items = list(feed(c['channel_id']))[:cfg.get('max_por_canal', 3)]
        except Exception as ex:  # un canal caído no para el resto
            print(f'⚠️  {c.get("nombre")}: {ex}'); continue
        for v in items:
            if v['vid'] in vistos:
                continue
            texto = transcripcion(v['vid'], cfg.get('idioma_subtitulos', 'es,en')) or '(sin transcripción)'
            with open(f'{EST}/pendiente/{v["vid"]}.md', 'w', encoding='utf-8') as f:
                f.write(f'# {v["titulo"]}\n- vid: {v["vid"]}\n- canal: {c.get("nombre", "")}\n'
                        f'- publicado: {v["publicado"]}\n- url: https://www.youtube.com/watch?v={v["vid"]}\n\n'
                        f'## Descripción\n{v["descripcion"]}\n\n## Transcripción\n{texto}\n')
            vistos.add(v['vid']); nuevos += 1
    json.dump(sorted(vistos), open(VISTOS, 'w'))
    print(f'{nuevos} vídeo(s) nuevo(s) en estado/pendiente/')


if __name__ == '__main__':
    if '--test' in sys.argv:
        assert vtt_a_texto('WEBVTT\n\n00:00.000 --> 00:01.000\nHola <c>mundo</c>\n\n00:01.000 --> 00:02.000\nHola mundo\n') == 'Hola mundo'
        print('ok'); sys.exit(0)
    main()
