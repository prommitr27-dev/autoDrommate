# Zero-cost local showcase

```text
Browser / LINE MINI App -> https://random.trycloudflare.com
                             Cloudflare Quick Tunnel
                                      |
                                      v
                         FastAPI + built React SPA (localhost:8000)
                                      |
                 local PostgreSQL + local meter-image storage + optional OCR
```

This does not create Google Cloud, Cloudflare Pages, Workers, named tunnels, domains, or
other paid infrastructure. Future production remains Cloudflare + Cloud Run + Cloud SQL
+ GCS; see [deployment.md](deployment.md).

## Prepare the laptop

1. Copy `.env.demo.example` to `.env.demo`. Use a local `DATABASE_URL`, a random
   `JWT_SECRET_KEY`, `METER_IMAGE_STORAGE_BACKEND=local`, and
   `DEMO_SERVE_FRONTEND=true`. The ignored local storage directory defaults to
   `storage/meter-images`.
2. Ensure PostgreSQL is running locally. Docker is optional; a project-local or normally
   installed PostgreSQL server works as long as the database URL points to it.
3. From PowerShell at the repository root, run:

   ```powershell
   .\scripts\prepare-demo.ps1
   .\scripts\start-demo.ps1
   ```

`prepare-demo.ps1` builds `frontend/dist` with `VITE_API_BASE_URL=/api`, upgrades the
local database through Alembic, and checks database connectivity. It does not reset or
seed the database. `start-demo.ps1` serves the SPA and API at
`http://127.0.0.1:8000`; it does not start a tunnel.

In demo mode, API endpoints are intentionally under `/api` so browser routes such as
`/admin/rooms` and `/resident/bills/{id}` can be served by React without colliding with
the existing production API paths. When `DEMO_SERVE_FRONTEND=false`, the original API
route layout is unchanged.

## Fictional billing walkthrough data

After preparation and before starting the server, seed the optional showcase scenario once:

```powershell
.\scripts\seed-demo-data.ps1
```

The command is explicit, requires `DEMO_SERVE_FRONTEND=true`, and refuses without writing
if Room 201, the demo resident, demo meter serials, or the September 2026 rate already
exist. It creates no billing cycle and does not generate or finalize a bill.

It creates these fictional records:

- Room 201 on floor 2 with monthly rent ฿2,500.00.
- `Demo Resident 201 (Fictional)`, assigned from August 1, 2026. Its generated password is
  never displayed and it is required to change it before sign-in.
- Active electricity and water meters, each with approved readings on August 31 and
  September 13, 2026: electricity 50.000 → 66.000 and water 100.000 → 106.000.
- A September 2026 rate: electricity ฿5.0000 per unit, water ฿7.0000 per unit, and no
  fixed fee.

In the admin UI, create a September 2026 cycle with period start `2026-09-01T00:00:00Z`
and end `2026-09-30T23:59:59Z`, then generate/recalculate. The unchanged billing service
will select the seeded baselines and current readings, calculate 16.000 electricity units
and 6.000 water units, and leave the draft bill for manual review and finalization.

## Presentation-day tunnel

With FastAPI still running, intentionally start a Quick Tunnel in another terminal:

```powershell
cloudflared tunnel --url http://localhost:8000
```

Cloudflare prints a temporary HTTPS address like `https://random.trycloudflare.com`.
Use that one origin for the administrator site, resident site, FastAPI, and the LINE MINI
App. The URL changes every time the Quick Tunnel restarts. Keep the laptop, FastAPI
process, tunnel process, PostgreSQL, and internet connection running for the presentation.
This is development/demo hosting only and is not a production service.

## LINE workflow

After receiving the temporary URL, set the ignored local `.env.demo` value:

```text
LINE_MINI_APP_URL=https://random.trycloudflare.com
LINE_MINI_APP_LIFF_URL=https://miniapp.line.me/{liffId}
```

Restart `start-demo.ps1` so the backend reads it. Update the LINE MINI App / LIFF endpoint
manually in the LINE Developers Console to the same HTTPS URL, following the console's
normal validation requirements. Repeat those endpoint updates whenever the Quick Tunnel
URL changes. Set `LINE_MINI_APP_LIFF_URL` once to the permanent MINI App base from the
LINE Console; it does not change with the tunnel. Never put JWTs, LINE tokens, or secrets
in a bill URL; notifications use the permanent MINI App URL plus `/resident/bills/{id}`.

## Safety and smoke checklist

- Use fictional residents, rooms, usernames, and non-sensitive meter photos.
- Confirm `http://127.0.0.1:8000/health` returns `{"status":"ok"}`.
- Open `/`, `/admin/rooms`, and `/resident/bills/1` directly; each should load the SPA.
- Confirm login requests use `/api/auth/login` and protected image URLs stay under `/api`.
- Confirm `storage/meter-images` is writable before uploading any harmless test image.
- PromptPay remains manual: scanning a QR never marks a bill paid. Set a real receiver only
  if an actual payment test is intentional.
- Do not delete or overwrite existing development data for the presentation.

## Robot development controls and simulators

The administrator-only Robot Control page is available at `/admin/robot`. It polls the
existing device relay every five seconds; browser controls never receive robot tokens.
Movement supports pointer hold and keyboard controls while this page is active: `W`, `S`,
`A`, and `D` start a direction, releasing the key/button sends `STOP`, and Space sends
`STOP`. Window blur, hidden pages, and page exit also attempt `STOP`.

Install optional simulator support and run the demo server first:

```powershell
python -m pip install -e ".[dev,robot]"
.\scripts\prepare-demo.ps1
.\scripts\start-demo.ps1
```

In separate PowerShell windows, set the same device tokens configured in `.env.demo`:

```powershell
$env:DORMMATE_ROBOT_BASE_URL="http://127.0.0.1:8000"
$env:DORMMATE_ROBOT_API_PREFIX="/api"
$env:ROBOT_ESP32_TOKEN="..."
python .\scripts\robot\esp32_simulator.py

$env:DORMMATE_ROBOT_BASE_URL="http://127.0.0.1:8000"
$env:DORMMATE_ROBOT_API_PREFIX="/api"
$env:ROBOT_PI_TOKEN="..."
$env:ROBOT_PI_SAMPLE_IMAGE="C:\path\to\harmless-meter-test.jpg"
$env:ROBOT_PI_FAKE_OCR_VALUE="126.7"
$env:ROBOT_PI_FAKE_CONFIDENCE="0.91"
python .\scripts\robot\pi_simulator.py
```

For LAN testing, set `DEMO_BIND_HOST=0.0.0.0` in the ignored `.env.demo`, then run
`ipconfig` and use the laptop IPv4 address, for example
`http://192.168.1.50:8000`, as `DORMMATE_ROBOT_BASE_URL` on the device/simulator.
Allow local network access through Windows Firewall manually if required; these scripts do
not change firewall rules. Cloudflare Quick Tunnel remains a separate LINE-facing path.
