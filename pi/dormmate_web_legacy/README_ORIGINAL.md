# Dormitory backend

Initial Python 3.12+ / FastAPI / PostgreSQL 17 backend with SQLAlchemy 2.x,
Alembic migrations, Argon2id password hashes, and JWT authentication.
Run commands from the repository root. The repository also contains a separate
React administrator and resident frontend. It includes billing review, resident bill
history, LINE Login/LIFF linking, optional LINE bill-ready notifications, and
administrator-confirmed PromptPay payments. Inbound LINE messages, maintenance reporting,
and robot functionality are not implemented.

## Production preparation

The repository includes a Cloud Run-compatible `Dockerfile`, private GCS meter-image
adapter, Cloud SQL socket configuration, and Cloudflare Pages SPA fallback. No cloud
resource has been provisioned by this repository work. Read [the controlled deployment
guide](docs/deployment.md) before creating infrastructure or configuring any live LINE
URLs.

## University showcase: local demo

For a zero-cost laptop demonstration, FastAPI can serve the built React SPA and API from
one local origin, then a manually started Cloudflare Quick Tunnel can expose it temporarily.
This mode uses local PostgreSQL and local meter-image storage; it does not provision cloud
resources. Follow [the local demo guide](docs/local-demo.md).

## Start locally

Install Python 3.12+ and Docker with the Compose plugin (Docker Desktop on Windows).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

On macOS/Linux, activate with `source .venv/bin/activate` and copy with
`cp .env.example .env`. The remaining commands are the same unless noted.

Edit `.env`: replace the database password in both `POSTGRES_PASSWORD` and
`DATABASE_URL`, and set a separate random `JWT_SECRET_KEY`. Generate each secret with:

```console
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Do not commit `.env`; it is ignored. URL-encode special password characters in
`DATABASE_URL`. When changing `POSTGRES_PORT`, also update the URL port. Compose
publishes PostgreSQL only on localhost and persists data in a named volume.
Changing the password in `.env` does not change credentials in an existing volume.

```console
docker compose up -d --wait db
alembic upgrade head
python -m app.bootstrap
uvicorn app.main:app --reload
```

Bootstrap prompts for the first administrator's credentials without displaying
the password and stores only its hash. It refuses to run if an admin already exists.
There are no default accounts or public registration endpoints.

API: <http://127.0.0.1:8000> · OpenAPI: <http://127.0.0.1:8000/docs>

`GET /health` returns `{"status":"ok"}`. It is a liveness check and does not query
the database. Startup validates configuration but does not create or migrate tables.

Stop PostgreSQL with `docker compose down`; data remains in the named volume.

## Admin frontend

The React + TypeScript + Vite frontend lives in `frontend/` and is intentionally a
separate application from the API. It provides administrator login, required password
change, dashboard, rooms, residents, room assignment, move-out, password reset,
deactivation, and resident history screens.

```powershell
Copy-Item frontend\.env.example frontend\.env
Set-Location frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL` in `frontend/.env` to the backend's URL. The default is
`http://127.0.0.1:8000`; Vite serves the frontend at <http://localhost:5173>.
Start the backend first using the commands above, then use the frontend sign-in page
with the administrator created by `python -m app.bootstrap`.

The API permits browser calls from `http://localhost:5173` and
`http://127.0.0.1:5173` by default. To use a different development frontend origin,
set `CORS_ALLOWED_ORIGINS` in the backend `.env` to a comma-separated allowlist and
restart the API. Do not use a wildcard allowlist for authenticated administration.

The existing JWT API returns a bearer token to the browser, so a JavaScript-accessible
token is unavoidable without changing the backend to cookie-based authentication. The
frontend stores it in `sessionStorage`, which clears when the browser session ends and
does not persist it across sessions. This still carries an XSS exposure risk; use HTTPS,
keep dependencies current, and avoid untrusted scripts. The temporary password itself is
never stored after submission. A future production authentication redesign could use
secure HttpOnly cookies and CSRF protection.

Basic workflow: sign in as an admin, complete the password-change screen if prompted,
create rooms, create residents with temporary passwords, and assign residents only to
active vacant rooms. Move a resident out before deactivation; the UI explains that this
retains history and makes the room available again.

## Schema

| Table | Columns |
| --- | --- |
| `users` | `id`, unique `username`, `full_name`, `password_hash`, enum `role` (`admin`/`resident`), `is_active`, `must_change_password`, nullable unique `line_user_id`, `created_at`, `updated_at` |
| `rooms` | `id`, unique `room_number`, integer `floor`, `is_active` |
| `room_assignment` | `id`, `room_id` → rooms, `resident_id` → users, `move_in_at`, nullable `move_out_at` |
| `audit_logs` | `id`, `actor_admin_id`, `action`, nullable `resident_id`, nullable `room_id`, `created_at` |

IDs are database-generated integers. Timestamps use PostgreSQL `TIMESTAMPTZ`.
`is_active` defaults to true; users default to requiring a password change.
`created_at`, `updated_at`, and `move_in_at` default to the database's current time.
SQLAlchemy updates `updated_at` on ORM updates; raw SQL writers must set it explicitly.

Rooms are permanent and contain no resident reference. Both assignment foreign
keys restrict deletion so history cannot accidentally cascade away. Move-out means
setting `move_out_at`; a later occupancy creates a new row. Deactivation is a separate
account state and does not automatically close an assignment.

Assumption: one current resident per room and one current room per resident.
PostgreSQL partial unique indexes enforce this for rows with no move-out timestamp.
A check constraint prevents move-out before move-in. Closed historical intervals
are not checked for overlap. Future assignment services must validate resident role,
active status, and business rules; the FK alone accepts any existing user ID.
Future meters and bills should reference rooms, not users.

## Authentication

- `POST /auth/login`: JSON `{"username":"...","password":"..."}` returns a
  bearer `access_token`, `token_type`, and `must_change_password`.
- `GET /auth/me`: send `Authorization: Bearer <token>`. Temporary-password users
  receive 403 until their password changes. No password hash is returned.
- `POST /auth/change-password`: authenticated JSON with `current_password` and
  `new_password` (12–1024 characters). This endpoint is accessible while a password
  change is required and returns a fresh token after success.

Passwords use salted Argon2id hashes. JWTs use HS256 with a configured expiration
(default 30 minutes), and are bound to the current password hash through an HMAC.
Password resets/changes invalidate previously issued tokens. Every authenticated
request checks the current account's active state. Future protected business
endpoints must use `require_password_changed` and enforce role permissions.

## Administration

Every `/admin/*` endpoint requires an authenticated, active administrator whose password
does not require changing. Resident JWTs receive `403`; unauthenticated requests receive
`401`. Administration responses omit password hashes and all JWT/security internals.

| Endpoint | Purpose |
| --- | --- |
| `GET /admin/residents?page=1&page_size=25` | Paginated residents with current room and move-in time |
| `POST /admin/residents` | Create an active resident with a required temporary password |
| `GET /admin/residents/{resident_id}` | Resident profile, current room, and complete assignment history |
| `PATCH /admin/residents/{resident_id}` | Update username, full name, or active status; role cannot change |
| `POST /admin/residents/{resident_id}/reset-password` | Set a new temporary password and revoke previous tokens |
| `POST /admin/residents/{resident_id}/deactivate` | Deactivate a moved-out resident |
| `POST /admin/residents/{resident_id}/move-in` | Add a new current assignment for an active resident and room |
| `POST /admin/residents/{resident_id}/move-out` | Close the current assignment without deleting it |
| `GET /admin/rooms` | Rooms with active status, occupancy status, and current resident |
| `POST /admin/rooms` | Create an active room (`floor` defaults to `1`) |
| `PATCH /admin/rooms/{room_id}` | Update room number, floor, or active status |

Create a resident:

```console
curl -X POST http://127.0.0.1:8000/admin/residents -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"username":"may","full_name":"May Example","temporary_password":"temporary-password"}'
```

Move them in, then move them out later:

```console
curl -X POST http://127.0.0.1:8000/admin/residents/RESIDENT_ID/move-in -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"room_id":ROOM_ID}'
curl -X POST http://127.0.0.1:8000/admin/residents/RESIDENT_ID/move-out -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}'
```

Move-in locks both the resident and room rows, checks their active/current state, and the
PostgreSQL partial unique indexes remain the final concurrency safeguard. A conflict returns
`409`; an invalid move-out time returns `422`. Input datetimes must include a timezone.
Deactivation deliberately returns `409` while the resident has a current room; move them out
explicitly first. This preserves history and prevents a silent administrative action from
changing occupancy. A former resident account is deactivated rather than reused.

Sensitive administration actions append an `audit_logs` row with the acting administrator,
action, affected resident/room, and timestamp. Passwords and JWTs are never recorded. Current
actions include resident/room creation and updates, resets, deactivation, move-in, and move-out.

Password reset sets **both** `password_hash = hash_password(temporary_password)` and
`must_change_password = True` in one transaction. Because existing JWTs are bound to the
password hash, reset invalidates them immediately. Never assign plaintext to `password_hash`
or log passwords/tokens. Refresh tokens, login rate limiting, and production deployment are
outside this foundation.

## Meters and readings

Meters belong permanently to rooms, never residents. A room may retain historical
meters and readings after a meter replacement or occupant change. The meter data
pipeline is shared conceptually by manual uploads now and a future robot source;
only the admin manual source is exposed in this release.

| Table | Purpose |
| --- | --- |
| `meters` | Room-owned electricity or water meters, including their lifecycle dates |
| `meter_readings` | Immutable captured reading records with image metadata and verification state |

One active electricity meter and one active water meter may exist per room. PostgreSQL
enforces this with a partial unique index. Retiring a meter sets it inactive and records
`retired_at`; no readings are deleted, and a replacement meter can then be created.
Meter values use PostgreSQL `NUMERIC(14,3)`, not binary floating point. API responses
represent values as decimal strings to preserve their exact value.

### Image storage and security

Set these backend `.env` values for local development:

```dotenv
METER_IMAGE_STORAGE_PATH=storage/meter-images
METER_IMAGE_MAX_UPLOAD_BYTES=10485760
```

The default limit is 10 MiB. Storage is behind the `MeterImageStorage` adapter, so an
S3, MinIO, or other object-storage implementation can replace it without changing meter
or reading services. The local directory is ignored by Git and must not be served as a
public static directory.

The upload endpoint reads and validates image content with Pillow, accepting only JPEG,
PNG, and WebP. It generates UUID-based keys rather than trusting original filenames,
which prevents path traversal, collisions, and arbitrary file placement. The database
stores only the opaque storage key and content type. API responses never reveal local
paths; authenticated admins retrieve images through an API endpoint. If database work
fails after a file write, the service removes the newly orphaned file.

### Meter APIs and workflow

| Endpoint | Purpose |
| --- | --- |
| `GET /admin/meters` | List meters; filter by `room_id`, `type`, or `is_active` |
| `POST /admin/meters` | Create an active electricity/water meter for an active room |
| `GET /admin/meters/{meter_id}` | Meter and recent reading metadata |
| `PATCH /admin/meters/{meter_id}` | Update serial number or retire/reactivate safely |
| `POST /admin/meters/{meter_id}/readings` | Multipart manual image upload; optional timezone-aware `captured_at` |
| `GET /admin/meter-readings` | Paginated readings; filter by room, meter, type, status, or date range |
| `GET /admin/meter-readings/{reading_id}` | Reading metadata and authenticated image endpoint reference |
| `GET /admin/meter-readings/{reading_id}/image/raw` | Admin-only image delivery |
| `POST /admin/meter-readings/{reading_id}/verify` | Record a manual decimal value and approve the reading |

Every manual upload starts with `source=manual`, `verification_status=pending`, and
all OCR/crop fields null. The admin then views the protected image and enters a decimal
value, which sets `verified_value`, `verified_by`, and `verified_at` with status
`approved`. OCR is intentionally not implemented; no OCR value or confidence is faked.
The enum also reserves `robot` as a future source and `corrected` for future OCR review.

Meter creation, retirement, image upload, and verification add safe audit events. Audit
records contain the acting admin, action, room, and timestamp; they never include image
bytes, storage keys, paths, passwords, or tokens.

The admin frontend adds **Meters** and **Reading review** navigation. It supports creating
and retiring meters, viewing a meter, uploading a JPEG/PNG/WebP photo, filtering readings,
loading protected thumbnails through bearer-authenticated blobs, and entering a manual
verified value. Blob object URLs are revoked when their image component unmounts.

### OCR assistance foundation

OCR is assistance only: every reading remains subject to administrator verification. The
pipeline is `MeterReader` → optional display detector → modular preprocessing → `OCRResult`
→ persisted reading metadata. OCR processing state (`not_processed`, `processing`,
`succeeded`, or `failed`) is separate from human verification (`pending`, `approved`, or
`corrected`). Revision `0004_ocr_processing` adds this state, engine/error metadata, and
protected crop metadata without changing historical raw images or verified values.

The current fallback detector creates a conservative center crop and preprocessing applies
EXIF orientation, grayscale, modest contrast enhancement, and resizing. The optional local
baseline is `TesseractMeterReader`; install it with `python -m pip install -e ".[ocr]"` and
install the Tesseract system binary separately. If either dependency is unavailable, OCR
returns a safe failed state while uploads, review, and manual verification continue to work.
No model is downloaded automatically.

`METER_DETECTOR_MODEL_PATH` is reserved for a future `YoloMeterDisplayDetector` implementation.
No YOLO model, weights, or fake detection/confidence is included. Tesseract confidence is saved
only when the engine returns one meaningful unambiguous candidate; otherwise it remains null.
`OCR_AUTO_REVIEW_THRESHOLD` and `OCR_LOW_CONFIDENCE_THRESHOLD` are configuration hooks only and
never bypass human verification.

Use `POST /admin/meter-readings/{reading_id}/process-ocr` to run or retry synchronous OCR and
`GET /admin/meter-readings/ocr-stats` to inspect processed/succeeded/failed counts, exact matches
against verified values, corrections, and comparable-reading accuracy. Admins can retrieve a
generated crop through the authenticated `/image/crop` endpoint. Raw image, crop, OCR result,
meter type, and human value remain available as a private evaluation/training dataset; nothing is
automatically exported or made public.

## Migrations

Revisions `0001_initial` through `0008_payment_records` define the schema. All schema creation is through Alembic;
there are no `Base.metadata.create_all()` calls. Alembic reads `DATABASE_URL` from
the environment or `.env`, imports all models, and uses named constraints.

```console
alembic upgrade head
alembic current
alembic check
alembic revision --autogenerate -m "describe change"
```

Review generated migrations before applying them. `alembic downgrade base` removes
all application tables and data; use only on a disposable development/test database.

## Billing

Admins create non-overlapping rates through `POST /admin/billing-rates` and list them
with `GET /admin/billing-rates`. A rate is selected at a billing cycle's end time and
its electricity, water, and fixed-fee values are copied onto each draft bill. Room rent
is stored on the room, then copied to the bill during generation, so later changes do
not alter issued bills.

Use `POST /admin/billing-cycles` to create a cycle, `POST /admin/billing-cycles/{id}/generate`
to create or refresh its idempotent draft bills, and `POST /admin/billing-cycles/{id}/finalize`
only after all bills are ready. List and inspect cycles or bills through `GET /admin/billing-cycles`,
`GET /admin/billing-cycles/{id}`, `GET /admin/billing-cycles/{id}/bills`, and `GET /admin/bills/{id}`.

Generation uses only `verified_value` readings whose verification status is `approved`
or `corrected`; it never reads `ocr_value`. For each utility it chooses the latest trusted
reading inside the cycle as current and the latest trusted reading before the cycle as its
baseline. Missing readings, no occupant, negative usage, missing rates, and a meter
replacement during a cycle create blocking issues. A finalized cycle and its issued bills
cannot be regenerated, preserving all room, resident, rate, reading, and amount snapshots.

The administrator frontend provides `/admin/billing` for rate configuration and
billing-cycle creation, `/admin/billing/:cycleId` for draft generation and review,
and `/admin/bills/:billId` for a bill's calculation breakdown. Start with a rate,
set each room's monthly rent in **Rooms**, create a cycle, generate drafts, resolve
the displayed blocking issues, then explicitly confirm finalization. Money is shown
as Thai Baht. Finalized cycles have their generation and finalization actions disabled.

Rent is not prorated. A meter replacement during a billing cycle is deliberately
blocked for manual resolution rather than being inferred from separate meter counters.

## Resident portal

Residents sign in through the same page and are routed to `/resident`; administrators
continue to `/admin`. The resident portal is mobile-focused and provides `/resident`,
`/resident/bills`, and `/resident/bills/:billId`. It shows only the resident's current
room, finalized issued bills, usage snapshots for up to six recent periods, and meter
evidence used by an owned finalized bill.

Resident APIs derive ownership from the authenticated token: `GET /resident/me`,
`/resident/room`, `/resident/bills`, `/resident/bills/{id}`, `/resident/usage-history`,
and `/resident/bills/{id}/meter-evidence`. A bill must be both issued/finalized and
have the authenticated resident as its snapshot owner. This prevents a past occupant
of a room from seeing a later occupant's bills or evidence. Meter images remain private
and can only be fetched through an evidence URL that validates both bill ownership and
the reading reference recorded on that bill.

## LINE Login / LINE MINI App

LINE is optional. Set `LINE_LOGIN_CHANNEL_ID` and `LINE_LOGIN_CHANNEL_SECRET` only in
the backend `.env`, and set the public LIFF or LINE MINI App identifier as `VITE_LIFF_ID`
in the frontend environment. Never commit channel secrets, LINE access tokens, or ID
tokens. The frontend sends a raw LINE ID token only to the backend; the backend verifies
it with LINE and uses only the verified subject to find a linked resident.

Linked residents receive the normal dorm JWT and enter the same resident portal. An
unlinked LINE identity must sign in with their dorm username/password and explicitly link
the verified identity. If that account has a temporary password, the verified LINE token
is retained only in React memory until the existing password-change flow succeeds, then
the link is completed. Residents can unlink their own LINE identity without ending their
password session; staff can use the admin recovery endpoint. Normal browser login works
without any LINE configuration. Real LINE testing requires an HTTPS-reachable frontend
registered in the LINE Developers Console.

## LINE bill-ready notifications

When an administrator finalizes a billing cycle, each issued bill creates one durable
`line` delivery record. Dispatch happens only after the billing transaction commits, so a
Messaging API timeout or rejection can never roll back a finalized cycle or change its
bill snapshots. The recipient comes from the historical `Bill.resident_id`, not current
room occupancy; a later room turnover cannot redirect an older bill notification.

An unlinked resident is marked **Skipped** with a safe `Resident has not connected LINE.`
message. A configured and accepted delivery becomes **Sent** with `sent_at`; a safe API
failure becomes **Failed**. Administrators see the per-room state and summary in the
finalized billing-cycle screen. Failed and skipped records can be retried after the
resident links LINE; sent deliveries cannot be retried. The database permits exactly one
delivery per bill and channel, and repeat dispatch of a sent record is a no-op.

Set `LINE_MESSAGING_CHANNEL_ACCESS_TOKEN`, `LINE_MINI_APP_URL`, and
`LINE_MINI_APP_LIFF_URL` in the backend `.env` to enable real delivery.
`LINE_MINI_APP_URL` remains the HTTPS endpoint URL registered with LINE, while
`LINE_MINI_APP_LIFF_URL` must be the permanent `https://miniapp.line.me/{liffId}` base.
The Flex message appends `/resident/bills/{bill_id}` to that permanent base so LINE opens
the specific bill in the MINI App and can complete LIFF authentication. The link carries
no JWT, LINE token, or secret. Local tests use a deterministic messaging stub and never
contact LINE. Real testing needs a Messaging API channel access token, an HTTPS-deployed
endpoint URL, and a permanent MINI App URL. Inbound LINE messages and maintenance-report
webhooks are still not implemented.

## PromptPay QR payments and confirmation

An issued bill receives one payment record at billing-cycle finalization. Its amount is a
`NUMERIC` snapshot copied from the issued bill total, and QR generation uses that record;
the browser cannot supply or alter an amount. Set `PROMPTPAY_PROXY_TYPE` to `phone`,
`national_id`, or `tax_id`, and set `PROMPTPAY_PROXY_VALUE` only in the backend `.env`.
Both values remain server-side and are never returned by the payment APIs, UI, or audit log.

Residents can view the state of their own historical bill and retrieve an authenticated,
in-memory PNG QR code while the bill is unpaid. Ownership always uses `Bill.resident_id`,
so moving rooms does not transfer access to an earlier bill or its QR. If PromptPay is not
configured, the bill remains usable and the portal explains that the QR is unavailable.

Displaying or scanning a QR does not change payment status. Only an administrator can
confirm an issued bill as paid through the admin payment workflow. Confirmation records the
paid time, confirmer, optional reference note, and an audit event; repeated confirmations
return the existing payment instead of creating another record. A confirmed paid bill hides
the QR in the resident portal. Automatic confirmation is intentionally deferred until a
trusted bank or payment-provider integration can verify an external transaction. This
project does not scrape banking screens, accept slip OCR as proof, or implement partial
payments, refunds, or chargebacks.

## English and Thai interface

The frontend uses `i18next` and `react-i18next` with translation resources in
`frontend/src/locales/en.json` and `frontend/src/locales/th.json`. The language switcher
is available on the sign-in screen and both authenticated shells. The non-sensitive
preference is saved as `dormitory.language` in local storage and is independent of JWT,
LINE, and LIFF state. English is the fallback for a new browser.

Dates and money are formatted through shared `Intl` helpers. English displays Gregorian
years, while Thai uses the Buddhist Era display calendar; all API and database dates remain
Gregorian. Meter readings, usernames, room numbers, serial numbers, and user-entered content
remain unchanged. Add future UI strings to both locale files using the same translation key;
the fallback language safely supplies a missing Thai key.

## Tests

```console
pytest -q
ruff check .
ruff format --check .
```

Frontend checks are run from `frontend/`:

```console
npm test
npm run lint
npm run build
```

Without `TEST_DATABASE_URL`, PostgreSQL integration tests are explicitly skipped.
To run the full suite, create a **separate empty** database ending in `_test`:

```console
docker compose exec db sh -c 'createdb -U "$POSTGRES_USER" dormitory_test'
```

Set its URL in the current shell (using the same real local password as `.env`):

```powershell
$env:TEST_DATABASE_URL = "postgresql+psycopg://dormitory:YOUR_URL_ENCODED_PASSWORD@localhost:5432/dormitory_test"
pytest -q
```

On macOS/Linux use `export TEST_DATABASE_URL='postgresql+psycopg://...'` instead.
The tests upgrade and downgrade this database, so never point them at a database
with data you want to keep. They run serially, apply actual migrations, compare ORM
metadata with the migrated schema, and roll back test records. No SQLite substitute
is used for PostgreSQL constraints.

Coverage includes health, hashing, JWT expiry/tampering, login, temporary-password enforcement,
reset revocation, password changes, administrator authorization, resident/room creation and
updates, audit records, occupancy conflicts, history preservation, deactivation safety, migration
upgrade/downgrade/re-upgrade, defaults, uniqueness, foreign keys, invalid occupancy dates, meter
lifecycles, manual JPEG/PNG uploads, invalid/oversize rejection, protected image delivery, manual
verification, reading history, meter audit records, billing snapshot generation, resident bill
privacy, LINE identity linking, and mocked LINE bill-notification delivery/retry behavior.

### Initial verification on this workspace

The project uses PostgreSQL through Docker Compose. The local development database should
be upgraded with Alembic before starting the API:

```powershell
.\.local\pgsql\bin\pg_ctl.exe -D .local\pgdata -l .local\postgres.log -o '-h 127.0.0.1 -p 55432' -w start
.\.venv\Scripts\python.exe -m app.bootstrap
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
# After stopping the API:
.\.local\pgsql\bin\pg_ctl.exe -D .local\pgdata -m fast -w stop
```

The optional LINE Messaging configuration is deliberately separate from LINE Login. Leave
`LINE_MESSAGING_CHANNEL_ACCESS_TOKEN`, `LINE_MINI_APP_URL`, and
`LINE_MINI_APP_LIFF_URL` empty until a Messaging API channel, deployed endpoint, and
permanent MINI App URL are available. Finalizing a cycle still succeeds if LINE is
unavailable; its delivery is recorded as failed and an administrator can retry it from the
billing-cycle page. Residents without a linked LINE identity are recorded as skipped.

## Project layout

```text
src/app/
  main.py          FastAPI app and health endpoint
  auth.py          JWT dependencies and authentication routes
  bootstrap.py     First-administrator setup
  db.py            Declarative base, engine, request sessions
  models.py        Users, rooms, assignments, billing, and notification delivery records
  admin.py         Administrator resident, room, and occupancy routes
  meters.py        Meter and manual reading administration routes
  meter_service.py Reusable reading-creation service for future robot ingestion
  ocr.py           Replaceable reader/detector/preprocessing interfaces and optional baseline
  ocr_service.py   Retry-safe OCR persistence service for future background workers
  storage.py       Private local/GCS MeterImageStorage adapters
  audit.py         Shared safe audit-event writer
  line_messaging.py Replaceable LINE Messaging API adapter
  notification_service.py Durable bill-ready delivery creation and dispatch
  core/
    config.py      Validated environment configuration
    security.py    Password hashing and JWT creation
alembic/           Migration environment, template, schema revisions
tests/             Unit and PostgreSQL integration tests
compose.yaml       PostgreSQL service and persistent volume
.env.example       Configuration placeholders only
pyproject.toml     Package dependencies and test/lint configuration
frontend/          React TypeScript Vite administrator application
  src/api/         Typed, centralized HTTP client
  src/auth/        Session-scoped bearer-token authentication state
  src/components/  Reusable layout, dialog, status, and state components
  src/pages/       Login, password change, dashboard, room, resident, meter, reading pages
  src/test/        Frontend critical-flow tests
```
