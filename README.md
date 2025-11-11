# Marketplace Auth Demo

This small demo implements separate local SQLite databases for Users, Vendors and Admins, a FastAPI backend with simple register/login flows, and a Streamlit client to exercise the API.

Quick start (Windows PowerShell):

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the FastAPI app:

```powershell
uvicorn app.main:app --reload
```

3. In another terminal run the Streamlit UI:

```powershell
streamlit run streamlit_app.py
```

Notes:
- By design the demo uses three separate SQLite files in the project folder: `users.db`, `vendors.db`, `admins.db`.
- Admin creation is protected by an environment variable `ADMIN_CODE` (defaults to `secret-admin-code` in the demo). For a real deployment, never store secrets in code.
