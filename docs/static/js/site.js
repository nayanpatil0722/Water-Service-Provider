// Shared Water Service Provider (WSP) Header, Footer & Public Helpers

function renderShell(activePage) {
  const headerSlot = document.getElementById("site-header");
  const footerSlot = document.getElementById("site-footer");

  if (headerSlot) {
    headerSlot.innerHTML = `
      <div class="topbar">
        <div class="container topbar-inner">
          <div class="topbar-contact">
            <span class="topbar-item">
              <svg width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>
              water.service.provider.com
            </span>
            <span class="topbar-item">
              <svg width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.86 19.86 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.86 19.86 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.12.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.58 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
              9637381221
            </span>
          </div>
          <div class="topbar-welcome">Welcome to Water Service Provider Office</div>
          <div class="topbar-socials">
            <a class="social-box" href="#footer" title="Facebook">f</a>
            <a class="social-box" href="#footer" title="Twitter">t</a>
            <a class="social-box" href="#footer" title="LinkedIn">in</a>
            <a class="social-box" href="#footer" title="Instagram">ig</a>
          </div>
        </div>
      </div>
      <nav class="navbar">
        <div class="container navbar-inner">
          <a href="index.html" class="brand">
            <svg width="36" height="38" viewBox="0 0 36 38" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M18 2C18 2 6 15.2 6 23.5C6 30.1 11.4 35.5 18 35.5C24.6 35.5 30 30.1 30 23.5C30 15.2 18 2 18 2Z" stroke="#0077c8" stroke-width="2.5" fill="#e6f4fc"/>
              <path d="M9.5 24.5C12.5 22 15.5 27 18.5 24.5C21.5 22 24.5 26 26.5 24.5C26 29.3 22.3 32.5 18 32.5C13.7 32.5 10 29.3 9.5 24.5Z" fill="#0077c8"/>
            </svg>
            <div class="brand-text">
              <span class="brand-title">WATER SERVICE</span>
              <span class="brand-title">PROVIDER</span>
              <span class="brand-sub">WSP &bull; Pure Living</span>
            </div>
          </a>

          <button class="mobile-toggle" id="mobileMenuBtn" aria-label="Menu">&#9776;</button>

          <ul class="nav-links" id="navLinks">
            <li><a href="index.html" class="${activePage === 'home' ? 'active' : ''}">Home</a></li>
            <li><a href="about.html" class="${activePage === 'about' ? 'active' : ''}">About Us</a></li>
            <li><a href="services.html" class="${activePage === 'services' ? 'active' : ''}">Services</a></li>
            <li><a href="products.html" class="${activePage === 'products' ? 'active' : ''}">Products</a></li>
            <li><a href="contact.html" class="${activePage === 'contact' ? 'active' : ''}">Contact</a></li>
            <li><a href="login.html" id="navPortalLink" class="${activePage === 'dashboard' || activePage === 'login' ? 'active' : ''}">Portal</a></li>
          </ul>

          <div class="nav-actions">
            <a href="contact.html" class="btn btn-primary">Get A Quote &rarr;</a>
          </div>
        </div>
      </nav>
    `;

    const menuBtn = document.getElementById("mobileMenuBtn");
    const navLinks = document.getElementById("navLinks");
    if (menuBtn && navLinks) {
      menuBtn.addEventListener("click", () => navLinks.classList.toggle("open"));
    }

    fetch("/api/me")
      .then((r) => r.json())
      .then((data) => {
        const portalLink = document.getElementById("navPortalLink");
        if (portalLink && data.authenticated) {
          portalLink.href = "dashboard.html";
          portalLink.textContent = "Dashboard";
        }
      })
      .catch(() => {});
  }

  if (footerSlot) {
    footerSlot.innerHTML = `
      <footer class="footer" id="footer">
        <div class="container">
          <div class="footer-grid">
            <div>
              <div class="brand" style="margin-bottom:14px;">
                <svg width="32" height="34" viewBox="0 0 36 38" fill="none">
                  <path d="M18 2C18 2 6 15.2 6 23.5C6 30.1 11.4 35.5 18 35.5C24.6 35.5 30 30.1 30 23.5C30 15.2 18 2 18 2Z" stroke="#38bdf8" stroke-width="2.5" fill="#0b355c"/>
                  <path d="M9.5 24.5C12.5 22 15.5 27 18.5 24.5C21.5 22 24.5 26 26.5 24.5C26 29.3 22.3 32.5 18 32.5C13.7 32.5 10 29.3 9.5 24.5Z" fill="#38bdf8"/>
                </svg>
                <div class="brand-text">
                  <span class="brand-title" style="color:#fff;">WATER SERVICE PROVIDER</span>
                  <span class="brand-sub" style="color:#38bdf8;">Pure Water &amp; Digital Billing</span>
                </div>
              </div>
              <p style="font-size:0.9rem;color:#94a3b8;max-width:300px;">
                Delivering pure, mineral-balanced drinking water, RO purification plants, and digital billing solutions for homes, hospitals, and businesses since 2001.
              </p>
            </div>
            <div>
              <h4>Quick Links</h4>
              <ul>
                <li><a href="index.html">Home</a></li>
                <li><a href="about.html">About Us</a></li>
                <li><a href="services.html">Our Services</a></li>
                <li><a href="products.html">Water Products</a></li>
              </ul>
            </div>
            <div>
              <h4>Portal &amp; Billing</h4>
              <ul>
                <li><a href="login.html">Staff / Admin Login</a></li>
                <li><a href="dashboard.html">Management Dashboard</a></li>
                <li><a href="index.html#bill-pay">Quick Bill Payment</a></li>
                <li><a href="contact.html">Get A Quote</a></li>
              </ul>
            </div>
            <div>
              <h4>Contact Office</h4>
              <ul>
                <li>water.service.provider.com</li>
                <li>9637381221</li>
                <li>MIDC Water Plant, Jalgaon, MH</li>
                <li>Mon - Sat: 8:00 AM - 8:00 PM</li>
              </ul>
            </div>
          </div>
          <div class="footer-bottom">
            <span>&copy; 2026 Water Service Provider (WSP). All Rights Reserved.</span>
            <span>Pure Living &bull; Safe Drinking Water</span>
          </div>
        </div>
      </footer>
    `;
  }
}

function showAlert(el, msg, isError = false) {
  if (!el) return;
  el.textContent = msg;
  el.className = `alert show ${isError ? "alert-error" : "alert-success"}`;
}
