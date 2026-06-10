# Setting Up a Python Virtual Environment (venv)

This guide explains how to create and activate a Python virtual environment (`venv`) inside the project root folder, and how to install the required dependencies.

---

## 1. Open Terminal/Command Line
Navigate to the root directory of this project in your terminal:
```bash
cd "c:\Users\maddi\OneDrive\Documents\my_projects\eventTicketBooking"
```

---

## 2. Create the Virtual Environment
Run the Python command to initialize a virtual environment named `venv` inside the project folder:

### Windows (PowerShell / Command Prompt)
```powershell
python -m venv venv
```

### macOS / Linux
```bash
python3 -m venv venv
```

---

## 3. Activate the Virtual Environment
You must activate the virtual environment before installing packages.

### Windows (PowerShell)
```powershell
.\venv\Scripts\Activate.ps1
```
*Note: If you get a policy execution error, run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process` first.*

### Windows (Command Prompt / CMD)
```cmd
.\venv\Scripts\activate.bat
```

### macOS / Linux (Terminal)
```bash
source venv/bin/activate
```

Once activated, your terminal prompt will show `(venv)` at the beginning.

---

## 4. Install Dependencies
Install all library requirements listed in the prerequisites using `pip`:
```bash
pip install -r prerequisites/requirements.txt
```

---

## 5. Deactivation (Optional)
When you are done developing and want to exit the virtual environment, simply run:
```bash
deactivate
```
