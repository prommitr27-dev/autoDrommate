# Production deployment preparation

This repository is prepared for the following deployment shape. This document does
not provision any service or change any live configuration.

```text
Cloudflare Pages (React/Vite SPA)
             |
             v
Cloud Run (FastAPI) --> Cloud SQL for PostgreSQL
             |
             v
Google Cloud Storage (private meter images and OCR crops)
```

## Backend container and health check

Build the included `Dockerfile` from the repository root. Its production command is:

```console
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Cloud Run provides `PORT`; the image defaults it to `8080` only for container-local
use. The API does not create schema at startup and stores no application state on the
container filesystem. `/health` is a process liveness endpoint and is appropriate for
an initial Cloud Run health check.

Run database migrations as a controlled release step, using the same environment and
secret bindings as the service, before sending traffic to a version that needs them:

```console
alembic upgrade head
alembic current
```

Never run `alembic downgrade` against production as a deployment action. If a release
must be rolled back, first confirm that its database changes are backward compatible.

## Database configuration

Local development uses `DATABASE_URL` as before. Cloud Run may use the same variable,
or omit it and provide all of these values through its environment and secret bindings:

```text
INSTANCE_CONNECTION_NAME=PROJECT:REGION:INSTANCE
DATABASE_NAME=dormitory
DATABASE_USER=dormitory_application
DATABASE_PASSWORD=<Secret Manager binding>
```

The backend constructs a SQLAlchemy `psycopg` URL using the Cloud SQL Unix socket at
`/cloudsql/INSTANCE_CONNECTION_NAME`. Alembic uses exactly the same resolved URL. Do
not put database passwords in source control, container images, shell history, or a
Cloud Run non-secret environment variable.

Use a dedicated least-privilege application role. Schedule Cloud SQL automated backups,
set an appropriate retention policy, and rehearse restore to a non-production instance
before relying on the service. Export or retain an additional logical backup before a
schema-changing release when required by the operating policy.

## Private image storage

The default is local storage for development:

```text
METER_IMAGE_STORAGE_BACKEND=local
METER_IMAGE_STORAGE_PATH=storage/meter-images
```

For Cloud Run, select GCS and use a private bucket:

```text
METER_IMAGE_STORAGE_BACKEND=gcs
GCS_METER_IMAGE_BUCKET=<private-bucket-name>
GCS_METER_IMAGE_OBJECT_PREFIX=meter-images
```

The server uses Application Default Credentials, so attach a runtime service account
with only the necessary object read/write/delete permissions on that bucket. Do not
download or deploy a service-account JSON key. The API stores opaque `raw/...` and
`cropped/...` keys in PostgreSQL; it never returns bucket URLs. Existing authenticated
admin and resident evidence endpoints remain the only image-delivery layer.

## Settings and secret bindings

The following are public or non-secret configuration values:

| Name | Purpose |
| --- | --- |
| `VITE_API_BASE_URL` | Cloud Run API origin compiled into the SPA |
| `VITE_LIFF_ID` | Public LIFF / LINE MINI App identifier |
| `PUBLIC_FRONTEND_URL` | Canonical frontend origin for future generated browser links |
| `CORS_ALLOWED_ORIGINS` | Explicit comma-separated browser origins |
| `INSTANCE_CONNECTION_NAME` | Cloud SQL instance identifier |
| `GCS_METER_IMAGE_BUCKET` | Private bucket name |

Bind these values from Google Secret Manager (or an equivalent secret facility):

| Name | Purpose |
| --- | --- |
| `JWT_SECRET_KEY` | JWT signing key |
| `DATABASE_PASSWORD` / `DATABASE_URL` | Database credential |
| `LINE_LOGIN_CHANNEL_SECRET` | LINE Login verification secret |
| `LINE_MESSAGING_CHANNEL_ACCESS_TOKEN` | Messaging API credential |
| `PROMPTPAY_PROXY_VALUE` | PromptPay receiver identifier |

`PROMPTPAY_PROXY_TYPE` is configured only on the backend as well. No PromptPay receiver
setting is a Vite environment variable. QR amounts remain derived from finalized bill
snapshots on the server.

`.env` is ignored by Git; `.env.example` contains placeholders only. The application
does not log settings or secret values during startup.

## CORS, TLS, and proxy behavior

Set `CORS_ALLOWED_ORIGINS` to the final HTTPS Cloudflare Pages custom domain and, if
needed, the approved Pages preview origin. The setting rejects `*` and requires explicit
HTTP(S) origins. The API does not use credentialed cross-origin cookies; browser calls
carry the existing bearer token. Cloudflare and Cloud Run terminate HTTPS. The application
does not trust arbitrary forwarded headers to construct security-sensitive URLs.

## Cloudflare Pages frontend

Build from `frontend/` with:

```console
npm ci
npm run build
```

Configure the Pages project with build command `npm run build`, output directory `dist`,
and a production `VITE_API_BASE_URL` that contains the HTTPS Cloud Run origin without a
trailing slash. `frontend/public/_redirects` is copied into `dist` and provides a
catch-all SPA rewrite, preserving direct `/admin/...`, `/resident/...`,
`/change-password`, and LINE bill deep links. Cloudflare Pages also documents its
default SPA behavior for a site without a top-level `404.html`; the explicit rule makes
the intended behavior reviewable. Do not add a Cloudflare backend or proxy the FastAPI
API through a second application in this phase.

## LINE URLs to configure after deployment

After the final frontend origin exists, enter only the final HTTPS URL in the LINE
Developers Console as required by the selected LINE Login / MINI App configuration. Set
that endpoint origin as `LINE_MINI_APP_URL`, and set `LINE_MINI_APP_LIFF_URL` to the
permanent `https://miniapp.line.me/{liffId}` base so finalized bill notifications open
`/resident/bills/{id}` through LIFF. Do not set these values or alter the LINE Console
until the next controlled infrastructure step. The frontend retains raw LINE ID tokens
only in React memory; it does not persist them in browser storage.

## OCR

OCR remains optional. The API starts without Tesseract, detector weights, or other OCR
runtime dependencies; OCR attempts report a safe unavailable result when the selected
engine is absent. Do not add model files to the container image until real meter-photo
evaluation establishes a production model and resource profile.

## Release smoke test and rollback plan

After a future deployment, verify:

1. `GET /health` returns `{"status":"ok"}` through the Cloud Run API origin.
2. Browser login works from the final Cloudflare origin and CORS allows only approved origins.
3. `/admin/...` and `/resident/bills/{id}` direct links render the SPA.
4. An authenticated image request can retrieve authorized evidence while an unauthenticated request cannot.
5. A controlled meter upload and OCR crop are stored privately and remain visible only through API routes.
6. A migration reports the expected head revision before the application version receives traffic.

Keep the previous Cloud Run revision and previous Pages deployment available for rollback.
Use traffic rollback only when its application code is compatible with the already applied
schema; restore Cloud SQL only through a reviewed recovery process. Verify backups and
GCS retention/lifecycle rules before declaring production ready.
