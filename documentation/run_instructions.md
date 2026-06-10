# Running Frontend & Backend Developers Servers

This guide details how to launch both the backend API server and the frontend web server in your terminal for development.

---

## 🚀 Running the Backend API

The backend is built with FastAPI and runs on port `8000`.

### 1. Open a Terminal
Navigate to the project root directory:
```bash
cd "c:\Users\maddi\OneDrive\Documents\my_projects\eventTicketBooking"
```

### 2. Activate Virtual Environment
Ensure your virtual environment is active:
- **Windows (PowerShell)**: `.\venv\Scripts\Activate.ps1`
- **Windows (CMD)**: `.\venv\Scripts\activate.bat`
- **macOS / Linux**: `source venv/bin/activate`

### 3. Launch Uvicorn Server
Run the FastAPI application with reload enabled for live development updates:
```bash
python -m uvicorn backend_mohan.main:app --host 127.0.0.1 --port 8000 --reload
```

- **API Access**: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive API Documentation (Swagger Docs)**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🌐 Serving the Frontend Web Pages

The frontend consists of vanilla HTML, CSS, and JS files located in the `frontend_shiva` directory. It runs on port `8080`.

### Option A: Using the Python Wrapper Script (Recommended)
This launches a development server and displays click-friendly URLs in the terminal:
```bash
python serve_frontend.py
```

### Option B: Using Python's Built-in HTTP Server directly
If you prefer running a direct module-based command:
```bash
python -m http.server 8080 --directory frontend_shiva
```

- **Frontend Access**: [http://localhost:8080](http://localhost:8080) (or [http://127.0.0.1:8080](http://127.0.0.1:8080))
- Open [index.html](http://127.0.0.1:8080/index.html) in your web browser.
