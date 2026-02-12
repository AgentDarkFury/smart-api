# Helper: How to Run This Project on Any Windows PC

**Files to Copy:**
- Copy the entire folder containing this file.
- You can exclude the `venv`, `__pycache__` folders and `.db` files if you want a fresh start.

**Prerequisites:**
- **Python** (3.8 or newer) must be installed.
  - Download from: [python.org](https://www.python.org/downloads/)
  - **Important:** Check "Add Python to PATH" during installation.

**How to Run:**
1.  Open the folder.
2.  Double-click **`run_app.bat`**.
3.  Wait for the setup to complete (it will install everything for you).
4.  Two windows will open:
    - Backend Server
    - Frontend Dashboard (Browser will open automatically)

**Troubleshooting:**
- If the window closes immediately, open a terminal (cmd) in this folder and run `run_app.bat` manually to see the errors.
- Ensure no other services are using ports `8000` or `8501`.
