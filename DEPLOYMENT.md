# Quick Commerce Platform deployment guide

This guide describes a single-origin deployment of the existing FastAPI backend and Vite-built marketplace. The project supplies the application and build commands. The host, process supervision, HTTPS, static file serving, and request forwarding require separate configuration.

## 1. Backend and PostgreSQL

Use Python 3.13, a reachable PostgreSQL database, and a PostgreSQL account with the permissions needed for the application. Apply migrations with an account that can create or alter the application tables. Keep the repository layout intact because FastAPI locates `frontend/comparison/` relative to its source file.

From `backend/`, prepare a Python environment and install `requirements.txt`. The commands below use PowerShell and the same virtual-environment convention as the [local setup guide](README.md).

```powershell
py -3.13 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Inject the following environment variables into both the migration process and the backend service through the hosting environment. The values shown here are placeholders.

| Setting | Use |
|---|---|
| `DATABASE_URL` | Set a SQLAlchemy PostgreSQL URL such as `postgresql+psycopg://APP_USER:ENCODED_PASSWORD@DB_HOST:5432/DB_NAME`. URL-encode reserved characters in the password. Follow the database provider's TLS configuration. |
| `SECRET_KEY` | Set a private, persistent random value for JWT signing. Use the host's secret store and keep the same value across application instances. |
| `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES` | Optional settings. The application defaults to `HS256` and 30 minutes. |

Generate a signing key in a private terminal with `.\venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"`. Store it as `SECRET_KEY` without copying it into source files, build artifacts, or logs. Replacing the key invalidates JWTs signed with the previous value.

With the target database already created and the environment configured, run Alembic from `backend/` as a separate migration step. Then start Uvicorn under your host's process supervisor:

```powershell
.\venv\Scripts\python.exe -B -m alembic upgrade head
.\venv\Scripts\python.exe -B -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The bind address shown assumes the reverse proxy is on the same machine. If it reaches FastAPI over a private network instead, configure an appropriate private listener and restrict access to that network. `GET /health` checks that FastAPI is responding. It does not check PostgreSQL connectivity.

## 2. Build and connect the frontend

Use a Node.js version supported by the pinned Vite version, such as Node.js 22.20. From `frontend/marketplace/`, install from the lockfile and build:

```powershell
npm.cmd ci
npm.cmd run build
```

Serve `frontend/marketplace/dist/` as the static site. Serve each built HTML entry at its directory URL, such as `/login/`, `/catalog/`, `/vendor/`, and `/admin/`. The marketplace makes relative requests to `/api/v1`. Vite's proxy is for development, so the production host must provide these same-origin routes:

| Public path | Production routing to configure |
|---|---|
| `/api/v1/*` | Forward to FastAPI without stripping the prefix. |
| `/comparison` and `/comparison-assets/*` | Forward to FastAPI, which serves the existing comparison page and assets. |
| `/health` | Forward to FastAPI if your service monitor uses this path. |
| Marketplace pages and their built assets | Serve from the Vite build output. |

**Additional configuration required:** The marketplace home page currently links to `http://127.0.0.1:8000/comparison`. The existing source has no environment setting for that link. A later frontend change is required to point it to the deployed `/comparison` route. Until then, open `/comparison` directly on the public host after configuring forwarding.

## 3. Production considerations

- **Configuration and debug mode.** Start Uvicorn without `--reload`. The backend settings do not expose a `DEBUG` environment switch. Set the supported backend variables in the service environment.
- **CORS.** FastAPI has no configured CORS middleware. Serve the marketplace and API under the same browser origin using the routing above. Separate browser and API origins would require additional configuration.
- **Secrets.** Keep `DATABASE_URL` credentials and `SECRET_KEY` on the backend. Since Vite serves client-side assets, keep these values out of frontend build settings.
- **HTTPS.** Terminate TLS at the public host or reverse proxy and use HTTPS for browser traffic. Forward requests from that layer to the private FastAPI listener.

After the hosting configuration is in place, verify the marketplace entry pages, `/health`, and `/comparison` on the public host. An anonymous request to `/api/v1/auth/me` should return `401`, which confirms that the request reaches the protected backend route.
