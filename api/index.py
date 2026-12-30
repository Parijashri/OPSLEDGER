import json, sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from tools import connect, execute, reset
from agent import reply

class handler(BaseHTTPRequestHandler):
    def send(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, default=str).encode())

    def do_GET(self):
        db = connect("/tmp/ops.db")
        q = """SELECT o.id, a.name, a.tier, o.total_paise, o.status, r.paise AS refunded
               FROM orders o JOIN accounts a ON a.id=o.account_id
               LEFT JOIN refunds r ON r.order_id=o.id ORDER BY o.id"""
        self.send(200, [dict(x) for x in db.execute(q).fetchall()])

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 30000)))
            db = connect("/tmp/ops.db")
            if body.get("reset") is True:
                reset(db)
                return self.send(200, {"status": "reset"})
            if "confirm" in body:
                return self.send(200, execute(db, str(body["confirm"]), body.get("chaos") is True))
            self.send(200, reply(db, body["messages"]))
        except Exception as e:
            print(repr(e))
            self.send(500, {"error": "Something went wrong. No new action was confirmed; check the table."})
