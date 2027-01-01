/* ============================================================================
   Static Hosting Adapter (GitHub Pages / Vercel) for Water Service Provider
   Transparently emulates /api/* endpoints using browser localStorage so the
   entire website + Admin Dashboard + CRUD + Booking + Feedback + Billing
   works 100% live on static hosts with zero backend required.
   ============================================================================ */
(function () {
  const STORE_KEY = "wsp_static_db_v1";
  const SESSION_KEY = "wsp_static_session_v1";

  const DEFAULT_DB = {
    employees: [
      { eid: 1, name: "vishal", email: "vishal@gmail.com", gender: "Male", contact: "123456789", dob: "12-11-2004", doj: "111", pass: "123", utype: "Admin", city: "jalgaon", salary: "30000" },
      { eid: 2, name: "radhe", email: "radhe@gmail.com", gender: "Male", contact: "9876543210", dob: "10-01-2004", doj: "112", pass: "123", utype: "Admin", city: "chopada", salary: "25000" },
      { eid: 103, name: "manav", email: "manav@gmail.com", gender: "Other", contact: "9529678080", dob: "10-04-1980", doj: "11-02-2005", pass: "1234", utype: "Employee", city: "jamfay", salary: "18000" }
    ],
    customers: [
      { cid: 1, name: "harsh", email: "harsh@gmail.com", gender: "Male", contact: "123456789", area: "D-mart", city: "jalgaon" },
      { cid: 3, name: "mayur", email: "mayur@gmail.com", gender: "Male", contact: "9876543210", area: "mahadev galli", city: "kasoda" },
      { cid: 101, name: "manav", email: "manav@mail.com", gender: "Male", contact: "9874563214", area: "kasoda", city: "jamfay" }
    ],
    categories: [
      { cid: 7, name: "bisary" },
      { cid: 8, name: "bottel" }
    ],
    products: [
      { pid: 1, cat: "bisary", name: "20L Mineral Water Jar", price: "20", qty: "100", status: "Active" },
      { pid: 2, cat: "bottel", name: "1L Pure Water Box (12 pcs)", price: "150", qty: "50", status: "Active" }
    ],
    vehicles: [
      { vehicl_no: 1234, vehicl_name: "tata", driver_name: "ramakant" },
      { vehicl_no: 2124, vehicl_name: "suzuki", driver_name: "ram" },
      { vehicl_no: 4545, vehicl_name: "jp", driver_name: "mono" }
    ],
    bills: [
      { cou_id: 101, name: "jay", area: "nagar", date: "10-10-2024", amount: "150", status: "Paid" },
      { cou_id: 102, name: "manav", area: "kasoda", date: "05-12-2026", amount: "240", status: "Unpaid" }
    ],
    quotes: [
      { qid: 2, name: "Manav Chaudhari", email: "manavchaudhari@gmail.com", phone: "9529678080", service: "20L Mineral Water Supply", message: "central bank back side Kasoda, Erandol Maharashtra", status: "Accepted", created_at: "2026-12-03 12:58:19" }
    ],
    feedbacks: [
      { fid: 1, name: "Harsh Patil", area: "Jalgaon", rating: 5, message: "Always on-time 20L jar delivery and crystal clear water quality!", created_at: "2026-12-05 10:30:00" }
    ]
  };

  function getDB() {
    try {
      const raw = localStorage.getItem(STORE_KEY);
      if (raw) return JSON.parse(raw);
    } catch (_) {}
    const copy = JSON.parse(JSON.stringify(DEFAULT_DB));
    localStorage.setItem(STORE_KEY, JSON.stringify(copy));
    return copy;
  }

  function saveDB(db) {
    localStorage.setItem(STORE_KEY, JSON.stringify(db));
  }

  function getSession() {
    try {
      const raw = localStorage.getItem(SESSION_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (_) {
      return null;
    }
  }

  function setSession(user) {
    if (user) localStorage.setItem(SESSION_KEY, JSON.stringify(user));
    else localStorage.removeItem(SESSION_KEY);
  }

  function jsonResp(data, status = 200) {
    return Promise.resolve(
      new Response(JSON.stringify(data), {
        status,
        headers: { "Content-Type": "application/json" }
      })
    );
  }

  // Deterministic crisp SVG QR Data URI generator for static demo
  function makeQrDataUri(label, sub) {
    let hash = 2166136261;
    const str = label + "|" + sub;
    for (let i = 0; i < str.length; i++) {
      hash ^= str.charCodeAt(i);
      hash = Math.imul(hash, 16777619);
    }
    const n = 21;
    const cells = [];
    function isFinder(r, c) {
      return (r < 7 && c < 7) || (r < 7 && c >= n - 7) || (r >= n - 7 && c < 7);
    }
    function finderPixel(r, c) {
      const lr = r >= n - 7 ? r - (n - 7) : r;
      const lc = c >= n - 7 ? c - (n - 7) : c;
      if (lr === 0 || lr === 6 || lc === 0 || lc === 6) return true;
      if (lr >= 2 && lr <= 4 && lc >= 2 && lc <= 4) return true;
      return false;
    }
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        let on = false;
        if (isFinder(r, c)) {
          on = finderPixel(r, c);
        } else {
          const bit = ((hash >>> ((r * 7 + c * 13) % 24)) ^ (r * 31 + c * 17)) & 1;
          on = bit === 1;
        }
        if (on) cells.push(`<rect x="${c + 2}" y="${r + 2}" width="1" height="1" fill="#041630"/>`);
      }
    }
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${n + 4} ${n + 6}" width="220" height="240">` +
      `<rect width="100%" height="100%" fill="#ffffff"/>` +
      cells.join("") +
      `<text x="${(n + 4) / 2}" y="${n + 4.8}" font-family="Segoe UI, sans-serif" font-size="1.5" font-weight="700" fill="#0077c8" text-anchor="middle">${label.replace(/[<>&]/g, "")}</text>` +
      `</svg>`;
    return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
  }

  // Rewrite dynamic QR <img> src attributes (/api/bills/<id>/qr and /api/mobile-qr)
  function patchQrImages() {
    const imgs = document.querySelectorAll("img");
    imgs.forEach((img) => {
      const s = img.getAttribute("src") || "";
      if (s.includes("/api/bills/") && s.includes("/qr")) {
        const m = s.match(/\/api\/bills\/([^/]+)\/qr/);
        const id = m ? m[1] : "102";
        img.src = makeQrDataUri(`WSP Bill #${id} | wsp@upi`, s);
      } else if (s.includes("/api/mobile-qr")) {
        img.src = makeQrDataUri("Water Service Provider", window.location.href);
      }
    });
  }

  const origFetch = window.fetch.bind(window);
  window.fetch = function (input, init = {}) {
    const urlStr = typeof input === "string" ? input : input.url;
    const u = new URL(urlStr, window.location.href);
    const path = u.pathname.replace(/^.*?(\/api\/)/, "/api/");

    if (!path.startsWith("/api/")) {
      return origFetch(input, init);
    }

    const method = (init.method || "GET").toUpperCase();
    const body = init.body ? JSON.parse(init.body) : {};
    const db = getDB();
    const sess = getSession();

    // --- Public endpoints ---
    if (path === "/api/me") {
      return jsonResp({ authenticated: !!sess, user: sess });
    }

    if (path === "/api/login" && method === "POST") {
      const un = (body.username || "").trim();
      const pw = (body.password || "").trim();
      if (!un || !pw) return jsonResp({ error: "All fields are required" }, 400);
      let user = null;
      if (un === "nayan" && pw === "nayan") {
        user = { username: "Nayan (Admin)", role: "Admin" };
      } else {
        const emp = db.employees.find((e) => (e.email === un || e.name === un) && e.pass === pw);
        if (emp) user = { username: emp.name, role: emp.utype || "Employee" };
      }
      if (!user) return jsonResp({ error: "Username or Password Incorrect" }, 401);
      setSession(user);
      return jsonResp({ ok: true, user });
    }

    if (path === "/api/logout" && method === "POST") {
      setSession(null);
      return jsonResp({ ok: true });
    }

    if (path === "/api/public/products" && method === "GET") {
      return jsonResp({
        categories: db.categories,
        products: db.products,
        fleet_count: db.vehicles.length
      });
    }

    if (path === "/api/public/bill" && method === "GET") {
      const id = (u.searchParams.get("cou_id") || "").trim();
      if (!id) return jsonResp({ error: "Please enter a Bill / Customer ID" }, 400);
      const bill = db.bills.find((b) => String(b.cou_id) === id);
      if (!bill) return jsonResp({ error: "No bill found with that ID" }, 404);
      return jsonResp({ bill });
    }

    if (path === "/api/public/quote-status" && method === "GET") {
      const q = (u.searchParams.get("q") || "").trim();
      if (!q) return jsonResp({ error: "Enter your Phone Number or Request ID" }, 400);
      const matches = db.quotes.filter((r) => r.phone === q || String(r.qid) === q);
      if (!matches.length) return jsonResp({ error: "No request found for that Phone or ID" }, 404);
      return jsonResp({ requests: matches });
    }

    if (path === "/api/public/feedback" && method === "GET") {
      const cnt = db.feedbacks.length;
      const avg = cnt ? Math.round((db.feedbacks.reduce((s, f) => s + Number(f.rating || 5), 0) / cnt) * 10) / 10 : 0;
      return jsonResp({ items: db.feedbacks, count: cnt, avg_rating: avg });
    }

    if (path === "/api/feedback" && method === "POST") {
      if (!body.name || !body.message) return jsonResp({ error: "Please enter your Name and Feedback message" }, 400);
      const nextId = db.feedbacks.reduce((m, x) => Math.max(m, Number(x.fid)), 0) + 1;
      db.feedbacks.unshift({
        fid: nextId,
        name: body.name.trim(),
        area: (body.area || "Customer").trim(),
        rating: Math.max(1, Math.min(5, Number(body.rating || 5))),
        message: body.message.trim(),
        created_at: new Date().toISOString().slice(0, 19).replace("T", " ")
      });
      saveDB(db);
      return jsonResp({ ok: true, message: "Thank you for your valuable feedback!" });
    }

    if (path === "/api/quotes" && method === "POST") {
      if (!body.name || !body.phone) return jsonResp({ error: "Name and Phone number are required" }, 400);
      const nextId = db.quotes.reduce((m, x) => Math.max(m, Number(x.qid)), 0) + 1;
      db.quotes.unshift({
        qid: nextId,
        name: body.name.trim(),
        email: (body.email || "").trim(),
        phone: body.phone.trim(),
        service: (body.service || "Water Delivery").trim(),
        message: (body.message || "").trim(),
        status: "Pending",
        created_at: new Date().toISOString().slice(0, 19).replace("T", " ")
      });
      saveDB(db);
      return jsonResp({ ok: true, qid: nextId, message: `Thank you! Request #${nextId} submitted (Status: Pending).` });
    }

    const payMatch = path.match(/^\/api\/(?:public\/)?bills\/([^/]+)\/pay$/);
    if (payMatch && method === "POST") {
      const id = decodeURIComponent(payMatch[1]);
      const bill = db.bills.find((b) => String(b.cou_id) === id);
      if (!bill) return jsonResp({ error: "Bill not found" }, 404);
      if (bill.status === "Paid") return jsonResp({ error: "This bill is already Paid" }, 400);
      if ((body.mode || "qr") === "online") {
        const cn = (body.card_number || "").replace(/\s+/g, "");
        const hasCard = body.card_name && cn && body.card_expiry && body.card_cvv;
        if (!hasCard && !body.upi_id) return jsonResp({ error: "Please fill Card details or UPI ID" }, 400);
        if (cn && cn.length !== 16) return jsonResp({ error: "Card Number must be 16 digits" }, 400);
      }
      bill.status = "Paid";
      saveDB(db);
      return jsonResp({ ok: true, message: "Bill Paid Successfully" });
    }

    // --- Authenticated endpoints ---
    if (!sess) return jsonResp({ error: "Authentication required" }, 401);

    if (path === "/api/server-info") {
      const base = window.location.href.replace(/\/[^/]*$/, "/");
      return jsonResp({ lan_url: base, local_url: base });
    }

    if (path === "/api/stats") {
      return jsonResp({
        employees: db.employees.length,
        customers: db.customers.length,
        categories: db.categories.length,
        products: db.products.length,
        vehicles: db.vehicles.length,
        bills: db.bills.length,
        unpaid_bills: db.bills.filter((b) => b.status === "Unpaid").length,
        quotes: db.quotes.length,
        feedbacks: db.feedbacks.length
      });
    }

    function filterList(arr, map) {
      const sb = u.searchParams.get("search_by") || "";
      const q = (u.searchParams.get("q") || "").trim().toLowerCase();
      if (sb && q && map[sb]) {
        const k = map[sb];
        return arr.filter((r) => String(r[k] || "").toLowerCase().includes(q));
      }
      return arr;
    }

    // Employees
    if (path === "/api/employees" && method === "GET") {
      const items = filterList(db.employees, { Email: "email", Name: "name", Contact: "contact" })
        .map((e) => ({ ...e, pass: "" }));
      return jsonResp({ items });
    }
    if (path === "/api/employees" && method === "POST") {
      if (!body.eid) return jsonResp({ error: "Employee ID is required" }, 400);
      if (db.employees.some((e) => String(e.eid) === String(body.eid))) return jsonResp({ error: "This Employee ID is already assigned" }, 409);
      db.employees.unshift({ ...body });
      saveDB(db);
      return jsonResp({ ok: true });
    }
    if (path.startsWith("/api/employees/") && (method === "PUT" || method === "DELETE")) {
      const id = decodeURIComponent(path.split("/").pop());
      const idx = db.employees.findIndex((e) => String(e.eid) === id);
      if (idx < 0) return jsonResp({ error: "Invalid Employee ID" }, 404);
      if (method === "DELETE") { db.employees.splice(idx, 1); saveDB(db); return jsonResp({ ok: true }); }
      db.employees[idx] = { ...db.employees[idx], ...body, pass: body.pass || db.employees[idx].pass };
      saveDB(db);
      return jsonResp({ ok: true });
    }

    // Customers
    if (path === "/api/customers" && method === "GET") {
      return jsonResp({ items: filterList(db.customers, { Email: "email", Name: "name", Contact: "contact" }) });
    }
    if (path === "/api/customers" && method === "POST") {
      if (!body.cid) return jsonResp({ error: "Customer ID is required" }, 400);
      if (db.customers.some((c) => String(c.cid) === String(body.cid))) return jsonResp({ error: "This Customer ID is already assigned" }, 409);
      db.customers.unshift({ ...body });
      saveDB(db);
      return jsonResp({ ok: true });
    }
    if (path.startsWith("/api/customers/") && (method === "PUT" || method === "DELETE")) {
      const id = decodeURIComponent(path.split("/").pop());
      const idx = db.customers.findIndex((c) => String(c.cid) === id);
      if (idx < 0) return jsonResp({ error: "Invalid Customer ID" }, 404);
      if (method === "DELETE") db.customers.splice(idx, 1);
      else db.customers[idx] = { ...db.customers[idx], ...body };
      saveDB(db);
      return jsonResp({ ok: true });
    }

    // Categories
    if (path === "/api/categories" && method === "GET") return jsonResp({ items: db.categories });
    if (path === "/api/categories" && method === "POST") {
      if (!body.name) return jsonResp({ error: "Category Name is required" }, 400);
      if (db.categories.some((c) => c.name === body.name)) return jsonResp({ error: "Category already exists" }, 409);
      const cid = db.categories.reduce((m, c) => Math.max(m, Number(c.cid)), 0) + 1;
      db.categories.unshift({ cid, name: body.name });
      saveDB(db);
      return jsonResp({ ok: true });
    }
    if (path.startsWith("/api/categories/") && method === "DELETE") {
      const id = decodeURIComponent(path.split("/").pop());
      db.categories = db.categories.filter((c) => String(c.cid) !== id);
      saveDB(db);
      return jsonResp({ ok: true });
    }

    // Products
    if (path === "/api/products" && method === "GET") {
      return jsonResp({ items: filterList(db.products, { Category: "cat", Name: "name" }) });
    }
    if (path === "/api/products" && method === "POST") {
      if (!body.cat || !body.name || body.cat === "Select") return jsonResp({ error: "Category and Product Name are required" }, 400);
      const pid = db.products.reduce((m, p) => Math.max(m, Number(p.pid)), 0) + 1;
      db.products.unshift({ pid, ...body });
      saveDB(db);
      return jsonResp({ ok: true });
    }
    if (path.startsWith("/api/products/") && (method === "PUT" || method === "DELETE")) {
      const id = decodeURIComponent(path.split("/").pop());
      const idx = db.products.findIndex((p) => String(p.pid) === id);
      if (idx < 0) return jsonResp({ error: "Invalid Product ID" }, 404);
      if (method === "DELETE") db.products.splice(idx, 1);
      else db.products[idx] = { ...db.products[idx], ...body };
      saveDB(db);
      return jsonResp({ ok: true });
    }

    // Vehicles
    if (path === "/api/vehicles" && method === "GET") return jsonResp({ items: db.vehicles });
    if (path === "/api/vehicles" && method === "POST") {
      if (!body.vehicl_no) return jsonResp({ error: "Vehicle No is required" }, 400);
      if (db.vehicles.some((v) => String(v.vehicl_no) === String(body.vehicl_no))) return jsonResp({ error: "This Vehicle No is already assigned" }, 409);
      db.vehicles.unshift({ ...body });
      saveDB(db);
      return jsonResp({ ok: true });
    }
    if (path.startsWith("/api/vehicles/") && (method === "PUT" || method === "DELETE")) {
      const id = decodeURIComponent(path.split("/").pop());
      const idx = db.vehicles.findIndex((v) => String(v.vehicl_no) === id);
      if (idx < 0) return jsonResp({ error: "Invalid Vehicle No" }, 404);
      if (method === "DELETE") db.vehicles.splice(idx, 1);
      else db.vehicles[idx] = { ...db.vehicles[idx], ...body };
      saveDB(db);
      return jsonResp({ ok: true });
    }

    // Bills
    if (path === "/api/bills" && method === "GET") {
      const st = u.searchParams.get("status") || "";
      let items = st ? db.bills.filter((b) => b.status === st) : filterList(db.bills, { "Cou ID": "cou_id", Name: "name", Area: "area", Status: "status" });
      return jsonResp({ items });
    }
    if (path === "/api/bills" && method === "POST") {
      if (!body.cou_id) return jsonResp({ error: "Bill / Cou ID is required" }, 400);
      if (db.bills.some((b) => String(b.cou_id) === String(body.cou_id))) return jsonResp({ error: "This Bill ID is already assigned" }, 409);
      db.bills.unshift({ ...body });
      saveDB(db);
      return jsonResp({ ok: true });
    }
    if (path.startsWith("/api/bills/") && (method === "PUT" || method === "DELETE")) {
      const id = decodeURIComponent(path.split("/").pop());
      const idx = db.bills.findIndex((b) => String(b.cou_id) === id);
      if (idx < 0) return jsonResp({ error: "Invalid Bill ID" }, 404);
      if (method === "DELETE") db.bills.splice(idx, 1);
      else db.bills[idx] = { ...db.bills[idx], ...body };
      saveDB(db);
      return jsonResp({ ok: true });
    }

    // Quotes & Feedback admin
    if (path === "/api/quotes" && method === "GET") return jsonResp({ items: db.quotes });
    if (path.startsWith("/api/quotes/") && method === "PUT") {
      const id = decodeURIComponent(path.split("/").pop());
      const q = db.quotes.find((x) => String(x.qid) === id);
      if (!q) return jsonResp({ error: "Quote not found" }, 404);
      q.status = body.status;
      saveDB(db);
      return jsonResp({ ok: true, status: q.status });
    }
    if (path.startsWith("/api/quotes/") && method === "DELETE") {
      const id = decodeURIComponent(path.split("/").pop());
      db.quotes = db.quotes.filter((x) => String(x.qid) !== id);
      saveDB(db);
      return jsonResp({ ok: true });
    }

    if (path === "/api/feedback" && method === "GET") return jsonResp({ items: db.feedbacks });
    if (path.startsWith("/api/feedback/") && method === "DELETE") {
      const id = decodeURIComponent(path.split("/").pop());
      db.feedbacks = db.feedbacks.filter((x) => String(x.fid) !== id);
      saveDB(db);
      return jsonResp({ ok: true });
    }

    return jsonResp({ error: "Endpoint not found" }, 404);
  };

  window.addEventListener("DOMContentLoaded", () => {
    const obs = new MutationObserver(patchQrImages);
    obs.observe(document.documentElement, { subtree: true, attributes: true, attributeFilter: ["src"] });
    patchQrImages();
  });
})();
