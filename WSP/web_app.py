import http.server
import io
import json
import mimetypes
import os
import secrets
import socket
import sqlite3
import sys
import threading
import urllib.parse
import webbrowser
from http import cookies
from pathlib import Path
from socketserver import ThreadingMixIn

import qrcode

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "wsp.db"
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

# In-memory session store: token -> {"username": str, "role": str}
SESSIONS = {}


STATIC_ALLOWED_EXTS = {".css", ".js", ".png", ".jpg", ".jpeg", ".svg", ".ico", ".webp", ".json"}
MAX_JSON_BODY_BYTES = 1024 * 1024  # 1 MB


def get_db():
    con = sqlite3.connect(str(DB_PATH))
    con.row_factory = sqlite3.Row
    return con


def init_db():
    con = get_db()
    cur = con.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS employee("
        "eid INTEGER PRIMARY KEY AUTOINCREMENT, name text, email text, gender text, "
        "contact text, dob text, doj text, pass text, utype text, city text, salary text)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS customer("
        "cid INTEGER PRIMARY KEY AUTOINCREMENT, name text, email text, gender text, "
        "contact text, area text, city text)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS category("
        "cid INTEGER PRIMARY KEY AUTOINCREMENT, name text)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS product("
        "pid INTEGER PRIMARY KEY AUTOINCREMENT, cat text, name text, price text, "
        "qty text, status text)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS vehicl("
        "vehicl_no INTEGER PRIMARY KEY AUTOINCREMENT, vehicl_name text, driver_name text)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS bill("
        "cou_id INTEGER PRIMARY KEY AUTOINCREMENT, name text, area text, date text, "
        "amount text, status text)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS quote("
        "qid INTEGER PRIMARY KEY AUTOINCREMENT, name text, email text, phone text, "
        "service text, message text, status text DEFAULT 'Pending', "
        "created_at text DEFAULT (datetime('now','localtime')))"
    )
    cols = [r[1] for r in cur.execute("PRAGMA table_info(quote)").fetchall()]
    if "status" not in cols:
        cur.execute("ALTER TABLE quote ADD COLUMN status text DEFAULT 'Pending'")
    cur.execute(
        "CREATE TABLE IF NOT EXISTS feedback("
        "fid INTEGER PRIMARY KEY AUTOINCREMENT, name text, area text, rating integer, "
        "message text, created_at text DEFAULT (datetime('now','localtime')))"
    )
    con.commit()
    con.close()


def get_lan_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"


def rows_to_dicts(rows):
    return [dict(r) for r in rows]


class ThreadingHTTPServer(ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


class WSPHandler(http.server.BaseHTTPRequestHandler):
    server_version = "WaterServiceProvider/2.0"

    def log_message(self, format, *args):
        # Keep console output clean and concise
        print(f"[WSP] {self.address_string()} - {format % args}")

    # ---------- Helpers ----------
    def get_session(self):
        raw_cookie = self.headers.get("Cookie", "")
        if not raw_cookie:
            return None, None
        c = cookies.SimpleCookie()
        try:
            c.load(raw_cookie)
        except Exception:
            return None, None
        morsel = c.get("wsp_session")
        if not morsel:
            return None, None
        token = morsel.value
        return token, SESSIONS.get(token)

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        super().end_headers()

    def read_json_body(self):
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        if length > MAX_JSON_BODY_BYTES:
            raise ValueError("Payload too large")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def send_json(self, data, status=200, extra_headers=None):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def send_html_file(self, filename, status=200):
        path = (TEMPLATES_DIR / filename).resolve()
        if not path.is_file():
            self.send_error(404, "Page not found")
            return
        content = path.read_bytes()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_redirect(self, location):
        self.send_response(302)
        self.send_header("Location", location)
        self.end_headers()

    def require_auth(self):
        _, session = self.get_session()
        if not session:
            self.send_json({"error": "Authentication required"}, status=401)
            return None
        return session

    # ---------- Routing ----------
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        # Static assets (strictly locked to WSP/static with allowlisted extensions)
        if path.startswith("/static/"):
            rel = path[len("/static/"):]
            static_root = STATIC_DIR.resolve()
            target = (static_root / rel).resolve()
            if (
                not target.is_relative_to(static_root)
                or target.is_symlink()
                or not target.is_file()
                or target.suffix.lower() not in STATIC_ALLOWED_EXTS
                or any(part.startswith(".") for part in target.relative_to(static_root).parts)
            ):
                self.send_error(404, "Static file not found")
                return
            mime, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", mime or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        # HTML Pages
        page_routes = {
            "/": "index.html",
            "/about": "about.html",
            "/services": "services.html",
            "/products": "products.html",
            "/contact": "contact.html",
            "/login": "login.html",
        }
        if path in page_routes:
            self.send_html_file(page_routes[path])
            return

        if path == "/dashboard":
            _, session = self.get_session()
            if not session:
                self.send_redirect("/login")
                return
            self.send_html_file("dashboard.html")
            return

        # SEO & Crawlers
        if path == "/robots.txt":
            txt = b"User-agent: *\nAllow: /\nDisallow: /dashboard\nDisallow: /api/\nSitemap: /sitemap.xml\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(txt)))
            self.end_headers()
            self.wfile.write(txt)
            return

        if path == "/sitemap.xml":
            xml = (
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                '  <url><loc>https://www.waterserviceprovider.com/</loc></url>\n'
                '  <url><loc>https://www.waterserviceprovider.com/about</loc></url>\n'
                '  <url><loc>https://www.waterserviceprovider.com/services</loc></url>\n'
                '  <url><loc>https://www.waterserviceprovider.com/products</loc></url>\n'
                '  <url><loc>https://www.waterserviceprovider.com/contact</loc></url>\n'
                '</urlset>\n'
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/xml; charset=utf-8")
            self.send_header("Content-Length", str(len(xml)))
            self.end_headers()
            self.wfile.write(xml)
            return

        # Public APIs
        if path == "/api/me":
            _, session = self.get_session()
            self.send_json({"authenticated": bool(session), "user": session})
            return

        if path == "/api/public/products":
            self.handle_public_products(qs)
            return

        if path == "/api/public/bill":
            self.handle_public_bill_lookup(qs)
            return

        if path == "/api/public/quote-status":
            self.handle_public_quote_status(qs)
            return

        if path == "/api/public/feedback":
            self.handle_public_feedback()
            return

        if path.startswith("/api/bills/") and path.endswith("/qr"):
            parts = path.strip("/").split("/")
            if len(parts) == 4:
                self.handle_bill_qr(parts[2])
                return

        # Authenticated Admin APIs
        if path == "/api/server-info":
            if not self.require_auth():
                return
            port = self.server.server_port
            lan_ip = get_lan_ip()
            self.send_json({"lan_url": f"http://{lan_ip}:{port}/", "local_url": f"http://127.0.0.1:{port}/"})
            return

        if path == "/api/mobile-qr":
            if not self.require_auth():
                return
            port = self.server.server_port
            lan_url = f"http://{get_lan_ip()}:{port}/"
            self.send_qr_png(lan_url)
            return

        if path == "/api/stats":
            if not self.require_auth():
                return
            self.handle_stats()
            return

        if path == "/api/employees":
            if not self.require_auth():
                return
            self.handle_list_employees(qs)
            return

        if path == "/api/customers":
            if not self.require_auth():
                return
            self.handle_list("customer", qs, {"Email": "email", "Name": "name", "Contact": "contact"}, "cid")
            return

        if path == "/api/categories":
            if not self.require_auth():
                return
            self.handle_list("category", qs, {"Name": "name"}, "cid")
            return

        if path == "/api/products":
            if not self.require_auth():
                return
            self.handle_list("product", qs, {"Category": "cat", "Name": "name"}, "pid")
            return

        if path == "/api/vehicles":
            if not self.require_auth():
                return
            self.handle_list("vehicl", qs, {"Name": "vehicl_name", "Driver": "driver_name"}, "vehicl_no")
            return

        if path == "/api/bills":
            if not self.require_auth():
                return
            self.handle_list_bills(qs)
            return

        if path == "/api/quotes":
            if not self.require_auth():
                return
            self.handle_list("quote", qs, {"Name": "name", "Service": "service"}, "qid")
            return

        if path == "/api/feedback":
            if not self.require_auth():
                return
            self.handle_list("feedback", qs, {"Name": "name", "Area": "area"}, "fid")
            return

        self.send_error(404, "Endpoint not found")

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        try:
            body = self.read_json_body()
        except Exception:
            self.send_json({"error": "Invalid JSON body"}, status=400)
            return

        if path == "/api/login":
            self.handle_login(body)
            return

        if path == "/api/logout":
            token, _ = self.get_session()
            if token and token in SESSIONS:
                del SESSIONS[token]
            self.send_json(
                {"ok": True},
                extra_headers={"Set-Cookie": "wsp_session=; Path=/; HttpOnly; Max-Age=0"},
            )
            return

        if path == "/api/quotes":
            self.handle_create_quote(body)
            return

        if path == "/api/feedback":
            self.handle_create_feedback(body)
            return

        if path.startswith("/api/public/bills/") and path.endswith("/pay"):
            parts = path.strip("/").split("/")
            if len(parts) == 5:
                self.handle_pay_bill(parts[3], body)
                return

        if not self.require_auth():
            return

        if path == "/api/employees":
            self.handle_create_employee(body)
        elif path == "/api/customers":
            self.handle_create_customer(body)
        elif path == "/api/categories":
            self.handle_create_category(body)
        elif path == "/api/products":
            self.handle_create_product(body)
        elif path == "/api/vehicles":
            self.handle_create_vehicle(body)
        elif path == "/api/bills":
            self.handle_create_bill(body)
        elif path.startswith("/api/bills/") and path.endswith("/pay"):
            parts = path.strip("/").split("/")
            if len(parts) == 4:
                self.handle_pay_bill(parts[2], body)
            else:
                self.send_error(404)
        else:
            self.send_error(404, "Endpoint not found")

    def do_PUT(self):
        if not self.require_auth():
            return
        path = urllib.parse.urlparse(self.path).path
        try:
            body = self.read_json_body()
        except Exception:
            self.send_json({"error": "Invalid JSON body"}, status=400)
            return

        parts = path.strip("/").split("/")
        if len(parts) != 3 or parts[0] != "api":
            self.send_error(404)
            return
        resource, item_id = parts[1], parts[2]

        if resource == "employees":
            self.handle_update_employee(item_id, body)
        elif resource == "customers":
            self.handle_update_customer(item_id, body)
        elif resource == "products":
            self.handle_update_product(item_id, body)
        elif resource == "vehicles":
            self.handle_update_vehicle(item_id, body)
        elif resource == "bills":
            self.handle_update_bill(item_id, body)
        elif resource == "quotes":
            self.handle_update_quote_status(item_id, body)
        else:
            self.send_error(404)

    def do_DELETE(self):
        if not self.require_auth():
            return
        path = urllib.parse.urlparse(self.path).path
        parts = path.strip("/").split("/")
        if len(parts) != 3 or parts[0] != "api":
            self.send_error(404)
            return
        resource, item_id = parts[1], parts[2]
        table_pk = {
            "employees": ("employee", "eid"),
            "customers": ("customer", "cid"),
            "categories": ("category", "cid"),
            "products": ("product", "pid"),
            "vehicles": ("vehicl", "vehicl_no"),
            "bills": ("bill", "cou_id"),
            "quotes": ("quote", "qid"),
            "feedback": ("feedback", "fid"),
        }
        if resource not in table_pk:
            self.send_error(404)
            return
        table, pk = table_pk[resource]
        con = get_db()
        try:
            cur = con.cursor()
            cur.execute(f"SELECT 1 FROM {table} WHERE {pk}=?", (item_id,))
            if cur.fetchone() is None:
                self.send_json({"error": f"Invalid {pk}"}, status=404)
                return
            cur.execute(f"DELETE FROM {table} WHERE {pk}=?", (item_id,))
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    # ---------- Auth ----------
    def handle_login(self, body):
        username = (body.get("username") or "").strip()
        password = (body.get("password") or "").strip()
        if not username or not password:
            self.send_json({"error": "All fields are required"}, status=400)
            return

        role = None
        display_name = username
        if username == "nayan" and password == "nayan":
            role = "Admin"
            display_name = "Nayan (Admin)"
        else:
            con = get_db()
            try:
                row = con.execute(
                    "SELECT name, utype FROM employee WHERE (email=? OR name=?) AND pass=?",
                    (username, username, password),
                ).fetchone()
                if row:
                    display_name = row["name"]
                    role = row["utype"] or "Employee"
            finally:
                con.close()

        if not role:
            self.send_json({"error": "Username or Password Incorrect"}, status=401)
            return

        token = secrets.token_urlsafe(24)
        user_info = {"username": display_name, "role": role}
        SESSIONS[token] = user_info
        self.send_json(
            {"ok": True, "user": user_info},
            extra_headers={"Set-Cookie": f"wsp_session={token}; Path=/; HttpOnly; SameSite=Lax"},
        )

    # ---------- Public Handlers ----------
    def handle_public_products(self, qs):
        cat = (qs.get("category", [""])[0] or "").strip()
        con = get_db()
        try:
            cats = rows_to_dicts(con.execute("SELECT cid, name FROM category ORDER BY name").fetchall())
            if cat and cat.lower() != "all":
                prods = rows_to_dicts(
                    con.execute(
                        "SELECT pid, cat, name, price, qty, status FROM product WHERE cat=? ORDER BY pid DESC",
                        (cat,),
                    ).fetchall()
                )
            else:
                prods = rows_to_dicts(
                    con.execute("SELECT pid, cat, name, price, qty, status FROM product ORDER BY pid DESC").fetchall()
                )
            fleet_count = con.execute("SELECT COUNT(*) FROM vehicl").fetchone()[0]
            self.send_json({"categories": cats, "products": prods, "fleet_count": fleet_count})
        finally:
            con.close()

    def handle_public_bill_lookup(self, qs):
        cou_id = (qs.get("cou_id", [""])[0] or "").strip()
        if not cou_id:
            self.send_json({"error": "Please enter a Bill / Customer ID"}, status=400)
            return
        con = get_db()
        try:
            row = con.execute(
                "SELECT cou_id, name, area, date, amount, status FROM bill WHERE cou_id=?",
                (cou_id,),
            ).fetchone()
            if not row:
                self.send_json({"error": "No bill found with that ID"}, status=404)
                return
            self.send_json({"bill": dict(row)})
        finally:
            con.close()

    def handle_create_quote(self, body):
        name = (body.get("name") or "").strip()
        email = (body.get("email") or "").strip()
        phone = (body.get("phone") or "").strip()
        service = (body.get("service") or "Water Delivery").strip()
        message = (body.get("message") or "").strip()
        if not name or not phone:
            self.send_json({"error": "Name and Phone number are required"}, status=400)
            return
        con = get_db()
        try:
            cur = con.execute(
                "INSERT INTO quote (name, email, phone, service, message, status) VALUES (?,?,?,?,?,'Pending')",
                (name, email, phone, service, message),
            )
            con.commit()
            self.send_json({
                "ok": True,
                "qid": cur.lastrowid,
                "message": f"Thank you! Request #{cur.lastrowid} submitted (Status: Pending).",
            })
        finally:
            con.close()

    def handle_public_quote_status(self, qs):
        q = (qs.get("q", [""])[0] or "").strip()
        if not q:
            self.send_json({"error": "Enter your Phone Number or Request ID"}, status=400)
            return
        con = get_db()
        try:
            rows = rows_to_dicts(
                con.execute(
                    "SELECT qid, name, phone, service, COALESCE(status,'Pending') AS status, created_at "
                    "FROM quote WHERE phone=? OR CAST(qid AS TEXT)=? ORDER BY qid DESC",
                    (q, q),
                ).fetchall()
            )
            if not rows:
                self.send_json({"error": "No request found for that Phone or ID"}, status=404)
                return
            self.send_json({"requests": rows})
        finally:
            con.close()

    def handle_update_quote_status(self, qid, body):
        status = (body.get("status") or "").strip()
        if status not in ("Pending", "Accepted", "Rejected"):
            self.send_json({"error": "Invalid status"}, status=400)
            return
        con = get_db()
        try:
            if not con.execute("SELECT 1 FROM quote WHERE qid=?", (qid,)).fetchone():
                self.send_json({"error": "Quote request not found"}, status=404)
                return
            con.execute("UPDATE quote SET status=? WHERE qid=?", (status, qid))
            con.commit()
            self.send_json({"ok": True, "status": status})
        finally:
            con.close()

    def handle_public_feedback(self):
        con = get_db()
        try:
            items = rows_to_dicts(
                con.execute("SELECT fid, name, area, rating, message, created_at FROM feedback ORDER BY fid DESC LIMIT 12").fetchall()
            )
            avg_row = con.execute("SELECT COUNT(*) AS cnt, AVG(rating) AS avg_r FROM feedback").fetchone()
            self.send_json({
                "items": items,
                "count": avg_row["cnt"] or 0,
                "avg_rating": round(avg_row["avg_r"] or 0, 1),
            })
        finally:
            con.close()

    def handle_create_feedback(self, body):
        name = (body.get("name") or "").strip()
        area = (body.get("area") or "").strip()
        message = (body.get("message") or "").strip()
        try:
            rating = int(body.get("rating") or 5)
        except (TypeError, ValueError):
            rating = 5
        rating = max(1, min(5, rating))
        if not name or not message:
            self.send_json({"error": "Please enter your Name and Feedback message"}, status=400)
            return
        con = get_db()
        try:
            con.execute(
                "INSERT INTO feedback (name, area, rating, message) VALUES (?,?,?,?)",
                (name, area or "Customer", rating, message),
            )
            con.commit()
            self.send_json({"ok": True, "message": "Thank you for your valuable feedback!"})
        finally:
            con.close()

    # ---------- Stats & List ----------
    def handle_stats(self):
        con = get_db()
        try:
            stats = {
                "employees": con.execute("SELECT COUNT(*) FROM employee").fetchone()[0],
                "customers": con.execute("SELECT COUNT(*) FROM customer").fetchone()[0],
                "categories": con.execute("SELECT COUNT(*) FROM category").fetchone()[0],
                "products": con.execute("SELECT COUNT(*) FROM product").fetchone()[0],
                "vehicles": con.execute("SELECT COUNT(*) FROM vehicl").fetchone()[0],
                "bills": con.execute("SELECT COUNT(*) FROM bill").fetchone()[0],
                "unpaid_bills": con.execute("SELECT COUNT(*) FROM bill WHERE status='Unpaid'").fetchone()[0],
                "quotes": con.execute("SELECT COUNT(*) FROM quote").fetchone()[0],
                "pending_quotes": con.execute("SELECT COUNT(*) FROM quote WHERE COALESCE(status,'Pending')='Pending'").fetchone()[0],
                "feedbacks": con.execute("SELECT COUNT(*) FROM feedback").fetchone()[0],
            }
            self.send_json(stats)
        finally:
            con.close()

    def handle_list_employees(self, qs):
        search_by = (qs.get("search_by", [""])[0] or "").strip()
        q = (qs.get("q", [""])[0] or "").strip()
        allowed_cols = {"Email": "email", "Name": "name", "Contact": "contact"}
        cols = "eid, name, email, gender, contact, dob, doj, '' AS pass, utype, city, salary"
        con = get_db()
        try:
            if search_by in allowed_cols and q:
                col = allowed_cols[search_by]
                rows = con.execute(
                    f"SELECT {cols} FROM employee WHERE {col} LIKE ? ORDER BY eid DESC",
                    (f"%{q}%",),
                ).fetchall()
            else:
                rows = con.execute(f"SELECT {cols} FROM employee ORDER BY eid DESC").fetchall()
            self.send_json({"items": rows_to_dicts(rows)})
        finally:
            con.close()

    def handle_list(self, table, qs, allowed_cols, order_col):
        search_by = (qs.get("search_by", [""])[0] or "").strip()
        q = (qs.get("q", [""])[0] or "").strip()
        con = get_db()
        try:
            if search_by in allowed_cols and q:
                col = allowed_cols[search_by]
                rows = con.execute(
                    f"SELECT * FROM {table} WHERE {col} LIKE ? ORDER BY {order_col} DESC",
                    (f"%{q}%",),
                ).fetchall()
            else:
                rows = con.execute(f"SELECT * FROM {table} ORDER BY {order_col} DESC").fetchall()
            self.send_json({"items": rows_to_dicts(rows)})
        finally:
            con.close()

    def handle_list_bills(self, qs):
        status_filter = (qs.get("status", [""])[0] or "").strip()
        search_by = (qs.get("search_by", [""])[0] or "").strip()
        q = (qs.get("q", [""])[0] or "").strip()
        allowed = {"Cou ID": "cou_id", "Name": "name", "Area": "area", "Status": "status"}
        con = get_db()
        try:
            if status_filter:
                rows = con.execute("SELECT * FROM bill WHERE status=? ORDER BY cou_id DESC", (status_filter,)).fetchall()
            elif search_by in allowed and q:
                col = allowed[search_by]
                rows = con.execute(
                    f"SELECT * FROM bill WHERE CAST({col} AS TEXT) LIKE ? ORDER BY cou_id DESC",
                    (f"%{q}%",),
                ).fetchall()
            else:
                rows = con.execute("SELECT * FROM bill ORDER BY cou_id DESC").fetchall()
            self.send_json({"items": rows_to_dicts(rows)})
        finally:
            con.close()

    # ---------- CRUD Handlers ----------
    def handle_create_employee(self, b):
        eid = str(b.get("eid") or "").strip()
        if not eid:
            self.send_json({"error": "Employee ID is required"}, status=400)
            return
        con = get_db()
        try:
            if con.execute("SELECT 1 FROM employee WHERE eid=?", (eid,)).fetchone():
                self.send_json({"error": "This Employee ID is already assigned"}, status=409)
                return
            con.execute(
                "INSERT INTO employee (eid,name,email,gender,contact,dob,doj,pass,utype,city,salary) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (
                    eid,
                    b.get("name", ""),
                    b.get("email", ""),
                    b.get("gender", "Male"),
                    b.get("contact", ""),
                    b.get("dob", ""),
                    b.get("doj", ""),
                    b.get("pass", ""),
                    b.get("utype", "Employee"),
                    b.get("city", ""),
                    b.get("salary", ""),
                ),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_update_employee(self, eid, b):
        con = get_db()
        try:
            existing = con.execute("SELECT pass FROM employee WHERE eid=?", (eid,)).fetchone()
            if not existing:
                self.send_json({"error": "Invalid Employee ID"}, status=404)
                return
            new_pass = (b.get("pass") or "").strip() or existing["pass"]
            con.execute(
                "UPDATE employee SET name=?,email=?,gender=?,contact=?,dob=?,doj=?,pass=?,utype=?,city=?,salary=? WHERE eid=?",
                (
                    b.get("name", ""),
                    b.get("email", ""),
                    b.get("gender", "Male"),
                    b.get("contact", ""),
                    b.get("dob", ""),
                    b.get("doj", ""),
                    new_pass,
                    b.get("utype", "Employee"),
                    b.get("city", ""),
                    b.get("salary", ""),
                    eid,
                ),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_create_customer(self, b):
        cid = str(b.get("cid") or "").strip()
        if not cid:
            self.send_json({"error": "Customer ID is required"}, status=400)
            return
        con = get_db()
        try:
            if con.execute("SELECT 1 FROM customer WHERE cid=?", (cid,)).fetchone():
                self.send_json({"error": "This Customer ID is already assigned"}, status=409)
                return
            con.execute(
                "INSERT INTO customer (cid,name,email,gender,contact,area,city) VALUES (?,?,?,?,?,?,?)",
                (
                    cid,
                    b.get("name", ""),
                    b.get("email", ""),
                    b.get("gender", "Male"),
                    b.get("contact", ""),
                    b.get("area", ""),
                    b.get("city", ""),
                ),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_update_customer(self, cid, b):
        con = get_db()
        try:
            if not con.execute("SELECT 1 FROM customer WHERE cid=?", (cid,)).fetchone():
                self.send_json({"error": "Invalid Customer ID"}, status=404)
                return
            con.execute(
                "UPDATE customer SET name=?,email=?,gender=?,contact=?,area=?,city=? WHERE cid=?",
                (
                    b.get("name", ""),
                    b.get("email", ""),
                    b.get("gender", "Male"),
                    b.get("contact", ""),
                    b.get("area", ""),
                    b.get("city", ""),
                    cid,
                ),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_create_category(self, b):
        name = (b.get("name") or "").strip()
        if not name:
            self.send_json({"error": "Category Name is required"}, status=400)
            return
        con = get_db()
        try:
            if con.execute("SELECT 1 FROM category WHERE name=?", (name,)).fetchone():
                self.send_json({"error": "Category already exists"}, status=409)
                return
            con.execute("INSERT INTO category (name) VALUES (?)", (name,))
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_create_product(self, b):
        cat = (b.get("cat") or "").strip()
        name = (b.get("name") or "").strip()
        if not cat or not name or cat == "Select":
            self.send_json({"error": "Category and Product Name are required"}, status=400)
            return
        con = get_db()
        try:
            if con.execute("SELECT 1 FROM product WHERE name=?", (name,)).fetchone():
                self.send_json({"error": "Product already present, try different"}, status=409)
                return
            con.execute(
                "INSERT INTO product (cat,name,price,qty,status) VALUES (?,?,?,?,?)",
                (cat, name, str(b.get("price", "")), str(b.get("qty", "")), b.get("status", "Active")),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_update_product(self, pid, b):
        con = get_db()
        try:
            if not con.execute("SELECT 1 FROM product WHERE pid=?", (pid,)).fetchone():
                self.send_json({"error": "Invalid Product ID"}, status=404)
                return
            con.execute(
                "UPDATE product SET cat=?,name=?,price=?,qty=?,status=? WHERE pid=?",
                (
                    b.get("cat", ""),
                    b.get("name", ""),
                    str(b.get("price", "")),
                    str(b.get("qty", "")),
                    b.get("status", "Active"),
                    pid,
                ),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_create_vehicle(self, b):
        vno = str(b.get("vehicl_no") or "").strip()
        if not vno:
            self.send_json({"error": "Vehicle No is required"}, status=400)
            return
        con = get_db()
        try:
            if con.execute("SELECT 1 FROM vehicl WHERE vehicl_no=?", (vno,)).fetchone():
                self.send_json({"error": "This Vehicle No is already assigned"}, status=409)
                return
            con.execute(
                "INSERT INTO vehicl (vehicl_no,vehicl_name,driver_name) VALUES (?,?,?)",
                (vno, b.get("vehicl_name", ""), b.get("driver_name", "")),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_update_vehicle(self, vno, b):
        con = get_db()
        try:
            if not con.execute("SELECT 1 FROM vehicl WHERE vehicl_no=?", (vno,)).fetchone():
                self.send_json({"error": "Invalid Vehicle No"}, status=404)
                return
            con.execute(
                "UPDATE vehicl SET vehicl_name=?,driver_name=? WHERE vehicl_no=?",
                (b.get("vehicl_name", ""), b.get("driver_name", ""), vno),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_create_bill(self, b):
        cou_id = str(b.get("cou_id") or "").strip()
        if not cou_id:
            self.send_json({"error": "Bill / Cou ID is required"}, status=400)
            return
        con = get_db()
        try:
            if con.execute("SELECT 1 FROM bill WHERE cou_id=?", (cou_id,)).fetchone():
                self.send_json({"error": "This Bill ID is already assigned"}, status=409)
                return
            con.execute(
                "INSERT INTO bill (cou_id,name,area,date,amount,status) VALUES (?,?,?,?,?,?)",
                (
                    cou_id,
                    b.get("name", ""),
                    b.get("area", ""),
                    b.get("date", ""),
                    str(b.get("amount", "")),
                    b.get("status", "Unpaid"),
                ),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    def handle_update_bill(self, cou_id, b):
        con = get_db()
        try:
            if not con.execute("SELECT 1 FROM bill WHERE cou_id=?", (cou_id,)).fetchone():
                self.send_json({"error": "Invalid Bill ID"}, status=404)
                return
            con.execute(
                "UPDATE bill SET name=?,area=?,date=?,amount=?,status=? WHERE cou_id=?",
                (
                    b.get("name", ""),
                    b.get("area", ""),
                    b.get("date", ""),
                    str(b.get("amount", "")),
                    b.get("status", "Unpaid"),
                    cou_id,
                ),
            )
            con.commit()
            self.send_json({"ok": True})
        finally:
            con.close()

    # ---------- Payment & QR Code ----------
    def send_qr_png(self, payload_text):
        qr = qrcode.QRCode(version=1, box_size=8, border=3)
        qr.add_data(payload_text)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#061c3d", back_color="white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        data = buf.getvalue()
        self.send_response(200)
        self.send_header("Content-Type", "image/png")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def handle_bill_qr(self, cou_id):
        con = get_db()
        try:
            row = con.execute("SELECT * FROM bill WHERE cou_id=?", (cou_id,)).fetchone()
            if not row:
                self.send_error(404, "Bill not found")
                return
            pay_data = (
                f"WSP Water Bill Payment\n"
                f"Cou ID: {row['cou_id']}\n"
                f"Name: {row['name']}\n"
                f"Area: {row['area']}\n"
                f"Date: {row['date']}\n"
                f"Amount: Rs.{row['amount']}\n"
                f"UPI: wsp@upi"
            )
            self.send_qr_png(pay_data)
        finally:
            con.close()

    def handle_pay_bill(self, cou_id, b):
        mode = (b.get("mode") or "qr").strip().lower()
        con = get_db()
        try:
            row = con.execute("SELECT * FROM bill WHERE cou_id=?", (cou_id,)).fetchone()
            if not row:
                self.send_json({"error": "Bill not found"}, status=404)
                return
            if row["status"] == "Paid":
                self.send_json({"error": "This bill is already Paid"}, status=400)
                return
            if mode == "online":
                card_num = (b.get("card_number") or "").replace(" ", "")
                card_name = (b.get("card_name") or "").strip()
                expiry = (b.get("card_expiry") or "").strip()
                cvv = (b.get("card_cvv") or "").strip()
                upi = (b.get("upi_id") or "").strip()
                has_card = all([card_name, card_num, expiry, cvv])
                if not has_card and not upi:
                    self.send_json({"error": "Please fill Card details or UPI ID"}, status=400)
                    return
                if card_num and len(card_num) != 16:
                    self.send_json({"error": "Card Number must be 16 digits"}, status=400)
                    return
            con.execute("UPDATE bill SET status='Paid' WHERE cou_id=?", (cou_id,))
            con.commit()
            self.send_json({"ok": True, "message": "Bill Paid Successfully"})
        finally:
            con.close()


def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", port)) == 0


def run_server(port=8000, open_browser=True, route="/"):
    route = route if route.startswith("/") else "/" + route
    url = f"http://127.0.0.1:{port}{route}"
    lan_url = f"http://{get_lan_ip()}:{port}{route}"
    if is_port_in_use(port):
        print(f"Water Service Provider is already running at {url} (Mobile LAN: {lan_url})")
        if open_browser:
            webbrowser.open(url)
        return

    init_db()
    server = ThreadingHTTPServer(("0.0.0.0", port), WSPHandler)
    print(f"Water Service Provider website running at {url}")
    print(f"Mobile access on same Wi-Fi: {lan_url}")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()


def launch_web(route="/"):
    port = int(os.environ.get("PORT", "8000"))
    no_browser = ("--no-browser" in sys.argv) or (os.environ.get("WSP_NO_BROWSER") == "1")
    run_server(port, open_browser=not no_browser, route=route)


if __name__ == "__main__":
    launch_web("/")
