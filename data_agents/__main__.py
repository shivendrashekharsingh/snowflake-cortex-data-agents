import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .agents import answer

PAGE = Path(__file__).resolve().parent.parent / 'web' / 'index.html'


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, body, content_type):
        encoded = body.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('Content-Length', str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        if self.path != '/':
            self.respond(404, 'Not found', 'text/plain')
            return
        self.respond(200, PAGE.read_text(encoding='utf-8'), 'text/html')

    def do_POST(self):
        if self.path != '/ask':
            self.respond(404, 'Not found', 'text/plain')
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 4096:
                raise ValueError('Invalid request size.')
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict) or not isinstance(payload.get('question'), str):
                raise ValueError('A question is required.')
            result = answer(payload['question'], payload.get('agent', 'auto'))
            self.respond(200, json.dumps(result), 'application/json')
        except (ValueError, TypeError) as error:
            self.respond(400, json.dumps({'error': str(error)}), 'application/json')


def main():
    parser = argparse.ArgumentParser(description='Local data agent demonstration')
    sub = parser.add_subparsers(dest='command', required=True)
    ask = sub.add_parser('ask')
    ask.add_argument('question')
    ask.add_argument('--agent', choices=['auto', 'sales', 'inventory'], default='auto')
    serve = sub.add_parser('serve')
    serve.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    if args.command == 'ask':
        try:
            print(json.dumps(answer(args.question, args.agent), indent=2))
        except ValueError as error:
            parser.error(str(error))
    else:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
        print(f'Local demo at http://127.0.0.1:{args.port}  (Ctrl+C to stop)', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()


if __name__ == '__main__':
    main()
