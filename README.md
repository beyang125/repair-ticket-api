# Repair Shop Ticket API

## Run it (Windows)
```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```
Then open http://127.0.0.1:8000/docs (the Swagger page).

## Run the tests
```
.venv\Scripts\python -m pytest -v
```
