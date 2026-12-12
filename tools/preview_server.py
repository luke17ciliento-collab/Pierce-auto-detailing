# Serves the updated HTML from site-new; anything missing (images, fonts, JS) is fetched from the live site.
import http.server, os, sys, urllib.request
ROOT = sys.argv[1]; PORT = int(sys.argv[2])
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def do_GET(self):
        path = self.path.split('?')[0]
        local = os.path.join(ROOT, path.lstrip('/'))
        if path.endswith('/'): local = os.path.join(local, 'index.html')
        if os.path.isfile(local): return super().do_GET()
        try:
            with urllib.request.urlopen('https://pierceautodetailing.com' + self.path, timeout=20) as r:
                body = r.read(); self.send_response(200)
                self.send_header('Content-Type', r.headers.get('Content-Type', 'application/octet-stream')); self.end_headers(); self.wfile.write(body)
        except Exception as e:
            self.send_error(404, str(e))
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
