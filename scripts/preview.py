"""Local-only static preview with caching disabled during edits."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

class PreviewHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    server = ThreadingHTTPServer(('127.0.0.1', 18766), partial(PreviewHandler, directory=str(root)))
    print('Preview: http://127.0.0.1:18766/ (local machine only)', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
