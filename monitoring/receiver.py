from http.server import BaseHTTPRequestHandler, HTTPServer
import json


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 131072:
                self.send_error(413)
                return
            data = json.loads(self.rfile.read(size))
            for alert in data["alerts"]:
                print(json.dumps({"alert": alert["labels"]["alertname"],
                                  "status": alert["status"]}), flush=True)
        except (ValueError, KeyError, TypeError):
            self.send_error(400)
            return
        self.send_response(204)
        self.end_headers()


if __name__ == "__main__":
    HTTPServer(("", 8080), Receiver).serve_forever()
