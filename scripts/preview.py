"""Local-only static preview with caching disabled during edits."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import re

class PreviewHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def send_head(self):
        self.range_bytes = None
        path = Path(self.translate_path(self.path))
        if path.suffix.lower() != '.mp4' or not path.is_file():
            return super().send_head()
        stream = path.open('rb')
        size = path.stat().st_size
        start, end = 0, size - 1
        requested = self.headers.get('Range', '')
        # Single byte ranges are enough for video probing and seeking. Unsupported
        # multipart requests receive the full file, as permitted by HTTP.
        match = re.fullmatch(r'bytes=(\d*)-(\d*)', requested)
        partial_response = bool(match and not self.headers.get('If-Range'))
        if partial_response:
            first, last = match.groups()
            if first:
                start = int(first)
                end = min(int(last), size-1) if last else size-1
            elif last:
                start = max(0, size-int(last))
            else:
                start = size
            if start >= size or end < start:
                stream.close()
                self.send_response(416)
                self.send_header('Content-Range', f'bytes */{size}')
                self.send_header('Content-Length', '0')
                self.end_headers()
                return None
        self.send_response(206 if partial_response else 200)
        self.send_header('Content-Type', 'video/mp4')
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(end-start+1))
        if partial_response:
            self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.end_headers()
        stream.seek(start)
        self.range_bytes = end-start+1
        return stream

    def copyfile(self, source, outputfile):
        if self.range_bytes is None:
            return super().copyfile(source, outputfile)
        remaining = self.range_bytes
        while remaining:
            chunk = source.read(min(64*1024, remaining))
            if not chunk:
                break
            outputfile.write(chunk)
            remaining -= len(chunk)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=18765)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    server = ThreadingHTTPServer(('127.0.0.1', args.port), partial(PreviewHandler, directory=str(root)))
    print(f'Preview: http://127.0.0.1:{args.port}/ (local machine only; no cache)', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
