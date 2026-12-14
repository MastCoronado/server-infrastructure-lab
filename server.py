from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime
import os
root = Path(__file__).resolve().parent
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        mode = (root/'mode.txt').read_text(encoding='utf-8-sig').strip() if (root/'mode.txt').exists() else ''
        if self.path == '/health':
            status, body = 200, 'Process alive'
        elif self.path != '/':
            status, body = 404, 'Page not found'
        elif mode != 'normal':
            status, body = 503, 'Service unavailable'
        else:
            status, body = 200, 'Welcome! Server is running.'
        line = f'{datetime.now():%Y-%m-%d %H:%M:%S} pid={os.getpid()} GET {self.path!r} status={status}'
        if status == 503:
            line += f' ERROR mode.txt mode={mode!r} expected=normal'
        with (root/'access.log').open('a',encoding='utf-8') as f:
            print(line,file=f)
        print(line,flush=True)
        self.send_response(status)
        self.send_header('Content-Type','text/plain; charset=utf-8')
        self.end_headers()
        self.wfile.write(body.encode())
    def log_message(self,*args): pass
if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1',8765),Handler) as server:
        print('http://127.0.0.1:8765/   PID:',os.getpid(),'   Stop: Ctrl+C',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
