#!/usr/bin/env python3
"""Fetch what's new from the channels in sources.json (public YouTube RSS) and write one .md per video
to state/pending/ with metadata, description and transcript (when yt-dlp is installed)."""
import glob, json, os, re, shutil, subprocess, sys, tempfile, urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, 'state')
SEEN = os.path.join(STATE, 'seen.json')
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015',
      'm': 'http://search.yahoo.com/mrss/'}


def feed(channel_id):
    url = f'https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}'
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30) as r:
        root = ET.fromstring(r.read())
    for e in root.findall('a:entry', NS):
        yield {'vid': e.findtext('yt:videoId', '', NS), 'title': e.findtext('a:title', '', NS),
               'published': e.findtext('a:published', '', NS)[:10],
               'description': e.findtext('m:group/m:description', '', NS)}


def vtt_to_text(vtt):
    lines, prev = [], None
    for l in vtt.splitlines():
        l = re.sub(r'<[^>]+>', '', l).strip()
        if not l or '-->' in l or l.startswith(('WEBVTT', 'Kind:', 'Language:')) or l == prev:
            continue
        lines.append(l); prev = l
    return ' '.join(lines)


def transcript(vid, langs):
    if not shutil.which('yt-dlp'):
        return ''
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['yt-dlp', '--skip-download', '--write-subs', '--write-auto-subs', '--sub-langs', langs,
                        '--sub-format', 'vtt', '-o', f'{d}/%(id)s', f'https://www.youtube.com/watch?v={vid}'],
                       capture_output=True, timeout=180)
        subs = sorted(glob.glob(f'{d}/*.vtt'))
        return vtt_to_text(open(subs[0], encoding='utf-8').read()) if subs else ''


def main():
    cfg_path = os.path.join(ROOT, 'sources.json')
    if not os.path.exists(cfg_path):
        sys.exit('Missing sources.json (copy sources.example.json and edit it).')
    cfg = json.load(open(cfg_path))
    os.makedirs(f'{STATE}/pending', exist_ok=True)
    seen = set(json.load(open(SEEN))) if os.path.exists(SEEN) else set()
    new = 0
    for c in cfg.get('channels', []):
        try:
            items = list(feed(c['channel_id']))[:cfg.get('max_per_channel', 3)]
        except Exception as ex:  # one broken channel must not stop the rest
            print(f'⚠️  {c.get("name")}: {ex}'); continue
        for v in items:
            if v['vid'] in seen:
                continue
            text = transcript(v['vid'], cfg.get('subtitle_langs', 'en')) or '(no transcript)'
            with open(f'{STATE}/pending/{v["vid"]}.md', 'w', encoding='utf-8') as f:
                f.write(f'# {v["title"]}\n- vid: {v["vid"]}\n- channel: {c.get("name", "")}\n'
                        f'- published: {v["published"]}\n- url: https://www.youtube.com/watch?v={v["vid"]}\n\n'
                        f'## Description\n{v["description"]}\n\n## Transcript\n{text}\n')
            seen.add(v['vid']); new += 1
    json.dump(sorted(seen), open(SEEN, 'w'))
    print(f'{new} new video(s) in state/pending/')


if __name__ == '__main__':
    if '--test' in sys.argv:
        assert vtt_to_text('WEBVTT\n\n00:00.000 --> 00:01.000\nHello <c>world</c>\n\n00:01.000 --> 00:02.000\nHello world\n') == 'Hello world'
        print('ok'); sys.exit(0)
    main()
