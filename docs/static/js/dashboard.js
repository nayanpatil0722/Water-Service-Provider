renderShell("dashboard");

const dashAlert = document.getElementById("dashAlert");
function toast(msg, isError = false) {
  showAlert(dashAlert, msg, isError);
  if (!isError) {
    setTimeout(() => { dashAlert.className = "alert"; }, 3500);
  }
}

async function api(url, opts = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...opts
  });
  if (res.status === 401) {
    window.location.href = "login.html";
    return null;
  }
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

// Init user info
fetch("/api/me").then(r => r.json()).then(d => {
  if (!d.authenticated) { window.location.href = "login.html"; return; }
  document.getElementById("dashUserName").textContent = d.user.username;
  document.getElementById("dashRole").textContent = d.user.role;
});

document.getElementById("logoutBtn").addEventListener("click", async () => {
  await fetch("/api/logout", { method: "POST" });
  window.location.href = "login.html";
});

// Tab switching
function switchTab(name) {
  document.querySelectorAll(".dash-tab").forEach(b => b.classList.toggle("active", b.dataset.tab === name));
  document.querySelectorAll(".tab-panel").forEach(p => p.style.display = p.id === `tab-${name}` ? "block" : "none");
  dashAlert.className = "alert";
  if (name === "overview") loadStats();
  if (name === "employees") loadEmployees();
  if (name === "customers") loadCustomers();
  if (name === "categories") loadCategories();
  if (name === "products") { loadCategoriesDropdown(); loadProducts(); }
  if (name === "vehicles") loadVehicles();
  if (name === "bills") loadBills();
  if (name === "payments") loadUnpaidBills();
  if (name === "quotes") loadQuotes();
  if (name === "feedback") loadAdminFeedback();
}

document.getElementById("dashMenu").addEventListener("click", e => {
  const btn = e.target.closest(".dash-tab");
  if (btn) switchTab(btn.dataset.tab);
});

async function loadStats() {
  try {
    const s = await api("/api/stats");
    if (!s) return;
    document.getElementById("kpi-emp").textContent = s.employees;
    document.getElementById("kpi-cus").textContent = s.customers;
    document.getElementById("kpi-cat").textContent = s.categories;
    document.getElementById("kpi-prod").textContent = s.products;
    document.getElementById("kpi-veh").textContent = s.vehicles;
    document.getElementById("kpi-bill").textContent = s.bills;
    document.getElementById("kpi-unpaid").textContent = s.unpaid_bills;

    document.getElementById("badge-emp").textContent = s.employees;
    document.getElementById("badge-cus").textContent = s.customers;
    document.getElementById("badge-cat").textContent = s.categories;
    document.getElementById("badge-prod").textContent = s.products;
    document.getElementById("badge-veh").textContent = s.vehicles;
    document.getElementById("badge-bill").textContent = s.bills;
    document.getElementById("badge-unpaid").textContent = s.unpaid_bills;
    document.getElementById("badge-quote").textContent = s.quotes;
    document.getElementById("badge-fb").textContent = s.feedbacks || 0;
  } catch (err) { toast(err.message, true); }
}

function loadMobileInfo() {
  api("/api/server-info").then(info => {
    if (!info) return;
    document.getElementById("lanUrlText").textContent = info.lan_url;
    document.getElementById("mobileLanQr").src = `/api/mobile-qr?t=${Date.now()}`;
  }).catch(() => {});
}

async function deleteItem(resource, id, reloadFn, clearFn) {
  if (!id) { toast("Please select a record or enter its ID first", true); return; }
  if (!confirm(`Delete record #${id}?`)) return;
  try {
    await api(`/api/${resource}/${encodeURIComponent(id)}`, { method: "DELETE" });
    toast("Record deleted successfully");
    if (clearFn) clearFn();
    reloadFn();
    loadStats();
  } catch (err) { toast(err.message, true); }
}

let _empRows = [], _cusRows = [], _catRows = [], _prodRows = [], _vehRows = [], _billRows = [], _unpaidRows = [];

// ---------- Employees ----------
function clearEmpForm() {
  ["emp_eid","emp_name","emp_email","emp_contact","emp_dob","emp_doj","emp_pass","emp_city","emp_salary"].forEach(id => document.getElementById(id).value = "");
  document.getElementById("emp_gender").value = "Male";
  document.getElementById("emp_utype").value = "Employee";
}
async function loadEmployees() {
  const by = document.getElementById("empSearchBy").value;
  const q = document.getElementById("empSearchTxt").value.trim();
  const data = await api(`/api/employees?search_by=${encodeURIComponent(by)}&q=${encodeURIComponent(q)}`);
  _empRows = data.items;
  const tbody = document.getElementById("empTableBody");
  tbody.innerHTML = _empRows.map((r, i) => `
    <tr onclick="fillEmp(${i})">
      <td>${r.eid}</td><td>${r.name}</td><td>${r.email}</td><td>${r.gender}</td><td>${r.contact}</td>
      <td>${r.dob}</td><td>${r.doj}</td><td><span class="pill pill-blue">${r.utype}</span></td><td>${r.city}</td><td>&#8377;${r.salary}</td>
    </tr>
  `).join("") || `<tr><td colspan="10">No employee records found</td></tr>`;
}
function fillEmp(i) {
  const r = _empRows[i];
  emp_eid.value = r.eid; emp_name.value = r.name; emp_email.value = r.email; emp_gender.value = r.gender || "Male";
  emp_contact.value = r.contact; emp_dob.value = r.dob; emp_doj.value = r.doj; emp_pass.value = r.pass;
  emp_utype.value = r.utype || "Employee"; emp_city.value = r.city; emp_salary.value = r.salary;
}
async function saveEmployee(isUpdate) {
  const body = {
    eid: emp_eid.value.trim(), name: emp_name.value, email: emp_email.value, gender: emp_gender.value,
    contact: emp_contact.value, dob: emp_dob.value, doj: emp_doj.value, pass: emp_pass.value,
    utype: emp_utype.value, city: emp_city.value, salary: emp_salary.value
  };
  try {
    await api(isUpdate ? `/api/employees/${encodeURIComponent(body.eid)}` : "/api/employees", {
      method: isUpdate ? "PUT" : "POST", body: JSON.stringify(body)
    });
    toast(isUpdate ? "Employee updated successfully" : "Employee added successfully");
    loadEmployees(); loadStats();
  } catch (err) { toast(err.message, true); }
}

// ---------- Customers ----------
function clearCusForm() {
  ["cus_cid","cus_name","cus_email","cus_contact","cus_area","cus_city"].forEach(id => document.getElementById(id).value = "");
  cus_gender.value = "Male";
}
async function loadCustomers() {
  const by = cusSearchBy.value; const q = cusSearchTxt.value.trim();
  const data = await api(`/api/customers?search_by=${encodeURIComponent(by)}&q=${encodeURIComponent(q)}`);
  _cusRows = data.items;
  cusTableBody.innerHTML = _cusRows.map((r, i) => `
    <tr onclick="fillCus(${i})">
      <td>${r.cid}</td><td>${r.name}</td><td>${r.email}</td><td>${r.gender}</td><td>${r.contact}</td><td>${r.area}</td><td>${r.city}</td>
    </tr>
  `).join("") || `<tr><td colspan="7">No customer records found</td></tr>`;
}
function fillCus(i) {
  const r = _cusRows[i];
  cus_cid.value = r.cid; cus_name.value = r.name; cus_email.value = r.email; cus_gender.value = r.gender || "Male";
  cus_contact.value = r.contact; cus_area.value = r.area; cus_city.value = r.city;
}
async function saveCustomer(isUpdate) {
  const body = {
    cid: cus_cid.value.trim(), name: cus_name.value, email: cus_email.value, gender: cus_gender.value,
    contact: cus_contact.value, area: cus_area.value, city: cus_city.value
  };
  try {
    await api(isUpdate ? `/api/customers/${encodeURIComponent(body.cid)}` : "/api/customers", {
      method: isUpdate ? "PUT" : "POST", body: JSON.stringify(body)
    });
    toast(isUpdate ? "Customer updated successfully" : "Customer added successfully");
    loadCustomers(); loadStats();
  } catch (err) { toast(err.message, true); }
}

// ---------- Categories ----------
async function loadCategories() {
  const data = await api("/api/categories");
  _catRows = data.items;
  catTableBody.innerHTML = _catRows.map((r, i) => `
    <tr onclick="cat_cid.value=_catRows[${i}].cid;cat_name.value=_catRows[${i}].name">
      <td>${r.cid}</td><td>${r.name}</td>
    </tr>
  `).join("") || `<tr><td colspan="2">No categories found</td></tr>`;
}
async function addCategory() {
  try {
    await api("/api/categories", { method: "POST", body: JSON.stringify({ name: cat_name.value.trim() }) });
    toast("Category added successfully");
    cat_name.value = "";
    loadCategories(); loadStats();
  } catch (err) { toast(err.message, true); }
}

// ---------- Products ----------
async function loadCategoriesDropdown() {
  const data = await api("/api/categories");
  const sel = document.getElementById("prod_cat");
  sel.innerHTML = `<option value="Select">Select Category</option>` + data.items.map(c => `<option value="${c.name}">${c.name}</option>`).join("");
}
function clearProdForm() {
  prod_pid.value = ""; prod_name.value = ""; prod_price.value = ""; prod_qty.value = ""; prod_status.value = "Active";
}
async function loadProducts() {
  const by = prodSearchBy.value; const q = prodSearchTxt.value.trim();
  const data = await api(`/api/products?search_by=${encodeURIComponent(by)}&q=${encodeURIComponent(q)}`);
  _prodRows = data.items;
  prodTableBody.innerHTML = _prodRows.map((r, i) => `
    <tr onclick="fillProd(${i})">
      <td>${r.pid}</td><td>${r.cat}</td><td>${r.name}</td><td>&#8377;${r.price}</td><td>${r.qty}</td>
      <td><span class="pill ${r.status === 'Active' ? 'pill-green' : 'pill-orange'}">${r.status}</span></td>
    </tr>
  `).join("") || `<tr><td colspan="6">No products found</td></tr>`;
}
function fillProd(i) {
  const r = _prodRows[i];
  prod_pid.value = r.pid; prod_cat.value = r.cat; prod_name.value = r.name; prod_price.value = r.price; prod_qty.value = r.qty; prod_status.value = r.status;
}
async function saveProduct(isUpdate) {
  const pid = prod_pid.value.trim();
  if (isUpdate && !pid) { toast("Select a product row first to update", true); return; }
  const body = { cat: prod_cat.value, name: prod_name.value, price: prod_price.value, qty: prod_qty.value, status: prod_status.value };
  try {
    await api(isUpdate ? `/api/products/${encodeURIComponent(pid)}` : "/api/products", {
      method: isUpdate ? "PUT" : "POST", body: JSON.stringify(body)
    });
    toast(isUpdate ? "Product updated successfully" : "Product added successfully");
    loadProducts(); loadStats();
  } catch (err) { toast(err.message, true); }
}

// ---------- Vehicles ----------
function clearVehForm() { veh_no.value = ""; veh_name.value = ""; veh_driver.value = ""; }
async function loadVehicles() {
  const data = await api("/api/vehicles");
  _vehRows = data.items;
  vehTableBody.innerHTML = _vehRows.map((r, i) => `
    <tr onclick="veh_no.value=_vehRows[${i}].vehicl_no;veh_name.value=_vehRows[${i}].vehicl_name;veh_driver.value=_vehRows[${i}].driver_name">
      <td>${r.vehicl_no}</td><td>${r.vehicl_name}</td><td>${r.driver_name}</td>
    </tr>
  `).join("") || `<tr><td colspan="3">No vehicles found</td></tr>`;
}
async function saveVehicle(isUpdate) {
  const body = { vehicl_no: veh_no.value.trim(), vehicl_name: veh_name.value, driver_name: veh_driver.value };
  try {
    await api(isUpdate ? `/api/vehicles/${encodeURIComponent(body.vehicl_no)}` : "/api/vehicles", {
      method: isUpdate ? "PUT" : "POST", body: JSON.stringify(body)
    });
    toast(isUpdate ? "Vehicle updated successfully" : "Vehicle added successfully");
    loadVehicles(); loadStats();
  } catch (err) { toast(err.message, true); }
}

// ---------- Bills ----------
function clearBillForm() {
  bill_id.value = ""; bill_name.value = ""; bill_area.value = ""; bill_date.value = ""; bill_amount.value = ""; bill_status.value = "Unpaid";
}
async function loadBills() {
  const by = billSearchBy.value; const q = billSearchTxt.value.trim();
  const data = await api(`/api/bills?search_by=${encodeURIComponent(by)}&q=${encodeURIComponent(q)}`);
  _billRows = data.items;
  billTableBody.innerHTML = _billRows.map((r, i) => `
    <tr onclick="fillBill(${i})">
      <td>${r.cou_id}</td><td>${r.name}</td><td>${r.area}</td><td>${r.date}</td><td>&#8377;${r.amount}</td>
      <td><span class="pill ${r.status === 'Paid' ? 'pill-green' : 'pill-red'}">${r.status}</span></td>
      <td>${r.status === 'Unpaid' ? `<button class="btn btn-primary btn-sm" onclick="event.stopPropagation();openDashPay(_billRows[${i}].cou_id, _billRows[${i}].name, _billRows[${i}].amount, 'qr')">QR Pay</button>` : 'Cleared'}</td>
    </tr>
  `).join("") || `<tr><td colspan="7">No bills found</td></tr>`;
}
function fillBill(i) {
  const r = _billRows[i];
  bill_id.value = r.cou_id; bill_name.value = r.name; bill_area.value = r.area; bill_date.value = r.date; bill_amount.value = r.amount; bill_status.value = r.status;
}
async function saveBill(isUpdate) {
  const body = { cou_id: bill_id.value.trim(), name: bill_name.value, area: bill_area.value, date: bill_date.value, amount: bill_amount.value, status: bill_status.value };
  try {
    await api(isUpdate ? `/api/bills/${encodeURIComponent(body.cou_id)}` : "/api/bills", {
      method: isUpdate ? "PUT" : "POST", body: JSON.stringify(body)
    });
    toast(isUpdate ? "Bill updated successfully" : "Bill added successfully");
    loadBills(); loadStats();
  } catch (err) { toast(err.message, true); }
}

// ---------- Payments (QR & Online) ----------
let activePayBillId = null;
async function loadUnpaidBills() {
  const data = await api("/api/bills?status=Unpaid");
  _unpaidRows = data.items;
  unpaidTableBody.innerHTML = _unpaidRows.map((r, i) => `
    <tr>
      <td>${r.cou_id}</td><td>${r.name}</td><td>${r.area}</td><td>${r.date}</td><td><strong>&#8377;${r.amount}</strong></td>
      <td><span class="pill pill-red">${r.status}</span></td>
      <td style="display:flex;gap:8px;">
        <button class="btn btn-primary btn-sm" onclick="openDashPay(_unpaidRows[${i}].cou_id, _unpaidRows[${i}].name, _unpaidRows[${i}].amount, 'qr')">QR Code</button>
        <button class="btn btn-success btn-sm" onclick="openDashPay(_unpaidRows[${i}].cou_id, _unpaidRows[${i}].name, _unpaidRows[${i}].amount, 'online')">Online Pay</button>
      </td>
    </tr>
  `).join("") || `<tr><td colspan="7">All bills are Paid!</td></tr>`;
}

function openDashPay(id, name, amount, mode) {
  activePayBillId = id;
  dpAlert.className = "alert";
  dpTitle.textContent = mode === "qr" ? "Scan QR Code to Pay" : "Online Card / UPI Payment";
  dpSub.textContent = `Bill #${id} (${name}) • Amount: ₹${amount}`;
  dpQrBox.style.display = mode === "qr" ? "block" : "none";
  dpOnlineForm.style.display = mode === "online" ? "block" : "none";
  if (mode === "qr") {
    dpQrImg.src = `/api/bills/${id}/qr?t=${Date.now()}`;
  }
  dashPayModal.classList.add("open");
}

dpConfirmQrBtn.addEventListener("click", async () => {
  try {
    await api(`/api/bills/${activePayBillId}/pay`, { method: "POST", body: JSON.stringify({ mode: "qr" }) });
    dashPayModal.classList.remove("open");
    toast("Bill Paid Successfully via QR!");
    loadUnpaidBills(); loadBills(); loadStats();
  } catch (err) { showAlert(dpAlert, err.message, true); }
});

dpOnlineForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await api(`/api/bills/${activePayBillId}/pay`, {
      method: "POST",
      body: JSON.stringify({
        mode: "online",
        card_name: dpCardName.value, card_number: dpCardNum.value,
        card_expiry: dpExpiry.value, card_cvv: dpCvv.value, upi_id: dpUpi.value
      })
    });
    dashPayModal.classList.remove("open");
    dpOnlineForm.reset();
    toast("Bill Paid Successfully Online!");
    loadUnpaidBills(); loadBills(); loadStats();
  } catch (err) { showAlert(dpAlert, err.message, true); }
});

// ---------- Quotes ----------
async function setQuoteStatus(qid, status) {
  try {
    await api(`/api/quotes/${qid}`, { method: "PUT", body: JSON.stringify({ status }) });
    toast(`Request #${qid} marked as ${status}`);
    loadQuotes();
    loadStats();
  } catch (err) { toast(err.message, true); }
}

async function loadQuotes() {
  const data = await api("/api/quotes");
  quoteTableBody.innerHTML = data.items.map(q => {
    const st = q.status || "Pending";
    const cls = st === "Accepted" ? "pill-green" : (st === "Rejected" ? "pill-red" : "pill-orange");
    return `
      <tr>
        <td>${q.qid}</td><td>${q.name}</td><td>${q.phone}</td><td>${q.email}</td>
        <td><span class="pill pill-blue">${q.service}</span></td><td>${q.message}</td>
        <td><span class="pill ${cls}">${st}</span></td><td>${q.created_at}</td>
        <td style="display:flex;gap:6px;flex-wrap:wrap;">
          ${st !== "Accepted" ? `<button class="btn btn-success btn-sm" onclick="setQuoteStatus(${q.qid}, 'Accepted')">Accept</button>` : ""}
          ${st !== "Rejected" ? `<button class="btn btn-warning btn-sm" onclick="setQuoteStatus(${q.qid}, 'Rejected')">Reject</button>` : ""}
          <button class="btn btn-danger btn-sm" onclick="deleteItem('quotes', ${q.qid}, loadQuotes)">Delete</button>
        </td>
      </tr>
    `;
  }).join("") || `<tr><td colspan="9">No quote inquiries yet</td></tr>`;
}

// ---------- Customer Feedback ----------
async function loadAdminFeedback() {
  const data = await api("/api/feedback");
  fbTableBody.innerHTML = data.items.map(f => `
    <tr>
      <td>${f.fid}</td><td>${f.name}</td><td>${f.area}</td>
      <td><span class="feedback-stars">${"&#9733;".repeat(f.rating)}${"&#9734;".repeat(5 - f.rating)}</span></td>
      <td>${f.message}</td><td>${f.created_at}</td>
      <td><button class="btn btn-danger btn-sm" onclick="deleteItem('feedback', ${f.fid}, loadAdminFeedback)">Delete</button></td>
    </tr>
  `).join("") || `<tr><td colspan="7">No customer feedback submitted yet</td></tr>`;
}

// Initial load (supports /dashboard#bills, /dashboard#employees, etc.)
const initialHash = (window.location.hash || "").replace("#", "");
const validTabs = ["overview", "employees", "customers", "categories", "products", "vehicles", "bills", "payments", "quotes", "feedback"];
if (validTabs.includes(initialHash) && initialHash !== "overview") {
  switchTab(initialHash);
} else {
  loadStats();
}
loadMobileInfo();
