# Deploy QUANT ENGINE v0.5

## Recommended: Streamlit Community Cloud

1. Push the project folder contents to a private or public GitHub repository.
2. In Streamlit Community Cloud, create a new app from that repository.
3. Choose the correct branch and set the app file to `app.py`.
4. Deploy and use the URL supplied by Streamlit.

Keep the repository private if it contains non-public datasets or custom research code. Never commit credentials, API tokens, or personal data.

## Docker

```bash
docker build -t quant-engine .
docker run --rm -p 8501:8501 quant-engine
```

Then open `http://localhost:8501`.

## Hosted persistence and access

The default SQLite file is stored at `results/quant_engine.sqlite3`. Ephemeral hosts may erase it during restarts or redeployments. A durable hosted deployment should use managed PostgreSQL, access control, backups, and private storage for uploaded datasets. The current v0.5 app is a single-user research prototype and should not be advertised as a secure multi-user service.

## Optional single-password gate

Set `QUANT_APP_PASSWORD` in the hosting provider's environment/secrets settings before sharing the URL. The app will require that password at entry. This is a basic personal-use gate, not enterprise authentication or per-user access control. If no password is configured, the app is accessible to anyone who can reach its URL.
