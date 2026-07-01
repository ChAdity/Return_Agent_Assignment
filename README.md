Browser Automation Agent for Multi-Item E-commerce Returns

A production-grade, state-driven automation system for processing e-commerce returns, featuring an enterprise React dashboard, Playwright browser automation, and robust job queuing.

Features
- Dynamic Excel Mapping: Maps columns dynamically on startup without modifying schema.
- State Machine: Clear transitions (`Reading -> Finding -> Processing -> Writing`).
- Job Queue Pattern: Decouples reading, processing, and writing.
- Browser Recovery: Resumes operations if the browser session crashes.
- Explicit Screenshots: Milestone-based screenshot capturing.
- Enterprise Dashboard: React/Vite/Tailwind UI for monitoring real-time logs and queue status via WebSockets.

Setup Instructions

Prerequisites
- Python 3.12+
- Node.js 18+

1. Backend Setup (FastAPI & Playwright)
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
playwright install
```

2. Frontend Setup (React Vite)
```bash
cd frontend
npm install
```

3. Configuration
Provide the test data files in the root or `backend` folder and adjust `backend/settings.yaml` accordingly:
```yaml
excel_file: "Faym Status Test Orders.xlsx"
headless: false
timeout_ms: 30000
```

4. Running the System

Start the backend:
```bash
cd backend
python main.py
```

Start the frontend dashboard:
```bash
cd frontend
npm run dev
```

Visit `http://localhost:5173` to access the Dashboard.
