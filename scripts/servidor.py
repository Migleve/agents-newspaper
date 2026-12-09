#!/usr/bin/env python3
"""Sirve web/ en http://127.0.0.1:8787 (DIARIO_PORT) y guarda los clics (POST api/acciones) en estado/acciones.json.
Tu agente lee ese archivo al empezar cada vuelta. Solo escucha en local: si lo expones, protégelo tú."""
import json, os, re, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACC = os.path.join(RAIZ, 'estado', 'acciones.json')
VALIDAS = {'implement', 'undo', 'comment'}


def registrar(req):
    vid, act = str(req.get('vid', '')), req.get('action')
    if not re.fullmatch(r'[\w-]{1,64}', vid) or act not in VALIDAS:
        return False
    acc = json.load(open(ACC, encoding='utf-8')) if os.path.exists(ACC) else {}
    acc[vid] = {'action': act, 'text': str(req.get('text', ''))[:4000], 'status': 'pendiente'}
    os.makedirs(os.path.dirname(ACC), exist_ok=True)
    json.dump(acc, open(ACC, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return True


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=os.path.join(RAIZ, 'web'), **k)

    def do_POST(self):
        ok = False
        if self.path.rstrip('/').endswith('api/acciones'):
            try:
                n = min(int(self.headers.get('Content-Length', 0)), 10000)
                ok = registrar(json.loads(self.rfile.read(n) or b'{}'))
            except ValueError:
                pass
        self.send_response(200 if ok else 400); self.end_headers()


if __name__ == '__main__':
    if '--test' in sys.argv:
        ACC = os.path.join(RAIZ, 'estado', 'test-acciones.json')
        assert registrar({'vid': 'abc_1', 'action': 'comment', 'text': 'hola'})
        assert not registrar({'vid': '../x', 'action': 'implement'}) and not registrar({'vid': 'a', 'action': 'rm'})
        os.remove(ACC); print('ok'); sys.exit(0)
    port = int(os.environ.get('DIARIO_PORT', 8787))
    print(f'Diario en http://127.0.0.1:{port}')
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
