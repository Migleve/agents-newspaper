#!/usr/bin/env python3
"""Serve web/ on http://127.0.0.1:8787 (DIARIO_PORT) and store button clicks (POST api/actions) in
state/actions.json. Your agent reads that file at the start of each round. Local only: if you expose it, protect it."""
import json, os, re, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACTIONS = os.path.join(ROOT, 'state', 'actions.json')
VALID = {'implement', 'undo', 'comment'}


def record(req):
    vid, act = str(req.get('vid', '')), req.get('action')
    if not re.fullmatch(r'[\w-]{1,64}', vid) or act not in VALID:
        return False
    acts = json.load(open(ACTIONS, encoding='utf-8')) if os.path.exists(ACTIONS) else {}
    acts[vid] = {'action': act, 'text': str(req.get('text', ''))[:4000], 'status': 'pending'}
    os.makedirs(os.path.dirname(ACTIONS), exist_ok=True)
    json.dump(acts, open(ACTIONS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return True


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=os.path.join(ROOT, 'web'), **k)

    def do_POST(self):
        ok = False
        if self.path.rstrip('/').endswith('api/actions'):
            try:
                n = min(int(self.headers.get('Content-Length', 0)), 10000)
                ok = record(json.loads(self.rfile.read(n) or b'{}'))
            except ValueError:
                pass
        self.send_response(200 if ok else 400); self.end_headers()


if __name__ == '__main__':
    if '--test' in sys.argv:
        ACTIONS = os.path.join(ROOT, 'state', 'test-actions.json')
        assert record({'vid': 'abc_1', 'action': 'comment', 'text': 'hi'})
        assert not record({'vid': '../x', 'action': 'implement'}) and not record({'vid': 'a', 'action': 'rm'})
        os.remove(ACTIONS); print('ok'); sys.exit(0)
    port = int(os.environ.get('DIARIO_PORT', 8787))
    print(f"Your Agent's Daily on http://127.0.0.1:{port}")
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
