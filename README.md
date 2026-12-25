# TZR PAPA API

A small Flask API starter project for deployment on Render.

## Endpoints

- `GET /` — API name and status
- `GET /health` — health check
- `GET /profile` — protected example endpoint

## Run locally

```bash
python -m pip install -r requirements.txt
export API_KEY="replace-with-a-long-random-secret"
python main.py
```

Open `http://127.0.0.1:8000/`.

## Deploy on Render

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn main:app`
- Add an environment variable named `API_KEY` in Render.
- Do not upload `.env` files or secret keys to GitHub.

The `/profile` route is only an authenticated example endpoint; it does not fetch game data.
