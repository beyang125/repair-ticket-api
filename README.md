# Repair Shop Ticket API

A REST API that records and tracks repair jobs.

## Tools
- **CI/CD platform:** GitHub Actions (`.github/workflows/ci-cd.yml`)
- **Artifact:** Docker image in GitHub Container Registry
- **Deployment target:** Render

## What the pipeline does
Push to `main` → Build Docker image → Run tests → Publish image → Deploy to Render → Health check

1. **Trigger:** runs on every push to `main` or `feature/*`.
2. **Build:** creates a Docker image of the API.
3. **Test:** runs unit and integration tests inside the image. A failure stops the pipeline.
4. **Artifact:** saves the tested image to GitHub Container Registry.
5. **Deploy:** only from `main`, tells Render to run that exact image.
6. **Verify:** calls `/health` until the new version answers.

## Run the pipeline manually
On GitHub, open **Actions → CI-CD → Run workflow**, choose `main`, then click **Run workflow**.

## Settings the pipeline needs
In GitHub, under **Settings → Secrets and variables → Actions**:
- Secret `RENDER_DEPLOY_HOOK_URL`: the deploy hook of the Render service
- Variable `RENDER_APP_URL`: the public address of the Render service

## Environment variables
- `TICKETS_DB`: database file path (default `tickets.db`)
- `PORT`: server port in Docker (default `8000`)
- `APP_VERSION`: set by the pipeline and shown by `/health`

## Run it on your computer (Windows)
```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```
Then open http://127.0.0.1:8000/docs.

## Run the tests
```
.venv\Scripts\python -m pytest -v
```

Note: on Render's free plan the SQLite data is reset when the service redeploys or restarts.
