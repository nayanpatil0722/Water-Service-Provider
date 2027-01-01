# Water Service Provider (WSP)

**🌐 Live Website:** [https://nayanpatil0722.github.io/Water-Service-Provider/](https://nayanpatil0722.github.io/Water-Service-Provider/)

A full-stack drinking water supply, RO purification, fleet delivery, smart billing, and QR/Online payment web application featuring an **Ocean-Blue & iOS Liquid Glass** UI.

## Features
- **Public Website:** Home, About Us (Est. 2001), Services, Live Products Catalog, Contact & Get A Quote, Request Status Tracker, Quick Bill Check & Pay, and 1–5 Star Customer Feedback.
- **Admin Management Dashboard (`/login` → `/dashboard`):**
  - Live KPI overview + Same-Wi-Fi Mobile QR Code
  - Full CRUD & Search for **Employees**, **Customers** (`Cus ID`), **Categories**, **Products**, **Vehicles**, and **Bills** (`Cou ID`)
  - **Payments:** Server-generated UPI QR Code (`wsp@upi`) and Card/UPI Online Payment
  - **Quote Requests:** Accept / Reject / Delete customer bookings
  - **Customer Feedback:** View & moderate customer ratings and reviews
- **Documentation Included:**
  - `Water_Service_Provider_Guide.pdf`
  - `Water_Service_Provider_Presentation.pptx`

## How To Run
- **VS Code:** Press `Ctrl+Shift+B` (Run Task) or `F5`
- **Windows:** Double-click `Run_Website.bat`
- **Terminal:**
  ```bash
  pip install -r requirements.txt
  python WSP/web_app.py
  ```
- **Default Admin Login:** `nayan` / `nayan`
