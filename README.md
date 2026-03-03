# FastMCP - ACC minimal server

This repository contains a minimal FastAPI-based server to interact with Autodesk/ACC using two-legged OAuth.

Quick start

1. Create and activate a virtualenv (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and populate `ACC_CLIENT_ID` and `ACC_CLIENT_SECRET`.

3. Run the server:

```powershell
python -m uvicorn src.app:app --reload --host 127.0.0.1 --port 8000
```

4. Test endpoints:

- Health: `GET http://127.0.0.1:8000/`
-- Issues (example): `GET http://127.0.0.1:8000/issues/{project_id}`
-- RFIs (example): `GET http://127.0.0.1:8000/rfis/{project_id}`
-- Submittals (example): `GET http://127.0.0.1:8000/submittals/{project_id}`

Postman / testing notes

- To call endpoints from Postman, add a simple GET request to `http://127.0.0.1:8000/issues/{container_id}` (replace `{container_id}` with your ID).
- No Authorization header is required in Postman because the server obtains and attaches the ACC token automatically.
- If you want to inspect the token acquisition step in the server logs, run uvicorn without `--reload` or check the `.cache/acc_token.json` file after a successful call.

Example Postman steps:

1. Create a new GET request.
2. Set the URL to `http://127.0.0.1:8000/rfis/{container_id}` or `/submittals/{container_id}`.
3. Send the request. The server will call ACC, using the two-legged token stored in `.cache/acc_token.json`.


Notes

- The `TokenManager` stores a cached token at `.cache/acc_token.json` by default.
- Adjust `src/acc/client.py` endpoint paths to your ACC instance paths if needed.
