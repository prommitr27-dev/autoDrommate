import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { BrowserRouter } from "react-router-dom";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import App from "../App";
import { authApi, residentApi } from "../api/client";
import { AuthProvider } from "../auth/AuthContext";
import { initializeLine } from "../lineClient";
import i18n, { formatDate, LANGUAGE_STORAGE_KEY } from "../i18n";

vi.mock("../lineClient", () => ({ initializeLine: vi.fn(), lineDiagnostic: vi.fn(), lineDiagnosticsAreVisible: () => new URLSearchParams(window.location.search).get("lineDebug") === "1", initialLineDiagnostics: { liffIdConfigured: false, initStarted: false, initCompleted: false, initFailed: false, inClient: null, loggedIn: null, idTokenAvailable: null, lineAuthAttempted: false, pendingResidentLink: false } }));

const lineDiagnostics = { liffIdConfigured: true, initStarted: true, initCompleted: true, initFailed: false, inClient: true, loggedIn: true, idTokenAvailable: false, lineAuthAttempted: false, pendingResidentLink: false };

function response(body: unknown, status = 200) {
  return new Response(status === 204 ? null : JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
}

function renderApp(path = "/login") {
  window.history.pushState({}, "", path);
  return render(<BrowserRouter><AuthProvider><App /></AuthProvider></BrowserRouter>);
}

describe("admin frontend", () => {
  afterEach(() => cleanup());
  beforeEach(() => { sessionStorage.clear(); localStorage.removeItem(LANGUAGE_STORAGE_KEY); void i18n.changeLanguage("en"); vi.restoreAllMocks(); vi.mocked(initializeLine).mockResolvedValue({ state: "ready", idToken: null, diagnostics: lineDiagnostics }); });

  it("uses the same-origin /api base for login, LINE auth, and maintenance", async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(response({ access_token: "token", token_type: "bearer", must_change_password: false }))
      .mockResolvedValueOnce(response({ link_required: true }))
      .mockResolvedValueOnce(response([]));
    vi.stubGlobal("fetch", fetchMock);
    await authApi.login("may", "resident-password");
    await authApi.lineLogin("line-id-token");
    await residentApi.maintenanceRequests("token");
    expect(fetchMock.mock.calls.map(([url]) => String(url))).toEqual([
      "/api/auth/login",
      "/api/auth/line",
      "/api/resident/maintenance",
    ]);
  });

  it("switches English and Thai, persists the preference, and formats Thai dates in the Buddhist Era", async () => {
    renderApp();
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "ไทย" }));
    expect(await screen.findByRole("heading", { name: "เข้าสู่ระบบ" })).toBeInTheDocument();
    expect(localStorage.getItem(LANGUAGE_STORAGE_KEY)).toBe("th");
    expect(formatDate("2026-09-01T00:00:00Z", "th")).toContain("2569");
    cleanup(); renderApp();
    expect(await screen.findByRole("heading", { name: "เข้าสู่ระบบ" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "English" }));
    expect(await screen.findByRole("heading", { name: "Sign in" })).toBeInTheDocument();
    expect(formatDate("2026-09-01T00:00:00Z", "en")).toContain("2026");
  });

  it("shows an invalid-login API error", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response({ detail: "Invalid credentials" }, 401)));
    const user = userEvent.setup(); renderApp();
    await user.type(await screen.findByLabelText("Username"), "wrong"); await user.type(screen.getByLabelText("Password"), "wrong-password"); await user.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Invalid credentials");
  });

  it("redirects an unverified session away from protected routes", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "expired");
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response({ detail: "Invalid credentials" }, 401)));
    renderApp("/admin");
    expect(await screen.findByRole("heading", { name: "Sign in" })).toBeInTheDocument();
  });

  it("blocks route redirects until LIFF initialization settles", async () => {
    let finishInitialization: (value: { state: "ready"; idToken: null; diagnostics: typeof lineDiagnostics }) => void = () => undefined;
    vi.mocked(initializeLine).mockReturnValue(new Promise((resolve) => { finishInitialization = resolve; }));
    renderApp("/");
    expect(window.location.pathname).toBe("/");
    expect(screen.queryByRole("heading", { name: "Sign in" })).not.toBeInTheDocument();
    finishInitialization({ state: "ready", idToken: null, diagnostics: lineDiagnostics });
    expect(await screen.findByRole("heading", { name: "Sign in" })).toBeInTheDocument();
    expect(window.location.pathname).toBe("/login");
  });

  it("keeps routes blocked while an external LIFF login redirect is in progress", async () => {
    vi.mocked(initializeLine).mockResolvedValue({ state: "redirecting", idToken: null, diagnostics: lineDiagnostics });
    renderApp("/");
    expect(await screen.findByRole("heading", { name: "Starting LINE…" })).toBeInTheDocument();
    await Promise.resolve();
    expect(window.location.pathname).toBe("/");
    expect(screen.queryByRole("heading", { name: "Sign in" })).not.toBeInTheDocument();
  });

  it("shows a settled diagnostic error when LIFF provides no ID token in the LINE client", async () => {
    vi.mocked(initializeLine).mockResolvedValue({ state: "no_token", idToken: null, diagnostics: { ...lineDiagnostics, idTokenAvailable: false, loggedIn: false } });
    renderApp("/");
    expect(await screen.findByText("LINE did not provide an ID token. Close this MINI App and open it again from LINE.")).toBeInTheDocument();
    expect(screen.queryByText("Loading…")).not.toBeInTheDocument();
  });

  it("shows detailed safe LIFF diagnostics only when lineDebug is enabled", async () => {
    vi.mocked(initializeLine).mockResolvedValue({ state: "no_token", idToken: null, diagnostics: { ...lineDiagnostics, idTokenAvailable: false, loggedIn: false } });
    renderApp("/?lineDebug=1");
    expect(await screen.findByText("LIFF ID configured")).toBeInTheDocument();
    expect(screen.getByText("ID token available")).toBeInTheDocument();
    expect(screen.queryByText("pending-line-token")).not.toBeInTheDocument();
  });

  it("renders room and resident lists after an admin session is verified", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "valid");
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" }));
      if (url.includes("/admin/rooms")) return Promise.resolve(response([{ id: 1, room_number: "101", floor: 1, is_active: true, occupancy_status: "vacant", current_resident: null }]));
      if (url.includes("/admin/residents")) return Promise.resolve(response({ items: [{ id: 2, username: "may", full_name: "May Example", is_active: true, must_change_password: true, current_room: null, move_in_at: null }], page: 1, page_size: 100, total: 1 }));
      return Promise.reject(new Error(`Unexpected ${url}`));
    }));
    renderApp("/admin/rooms");
    expect(await screen.findByText("101")).toBeInTheDocument();
    expect(screen.getByText("DormMate")).toBeInTheDocument();
    expect(screen.getByText("Admin Portal")).toBeInTheDocument();
    expect(document.title).toBe("DormMate");
    await userEvent.setup().click(screen.getByRole("link", { name: "Residents" }));
    expect(await screen.findByText("May Example")).toBeInTheDocument();
    expect(screen.getByText("Change required")).toBeInTheDocument();
  });

  it("submits the resident creation form through the API client", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "valid");
    const fetchMock = vi.fn((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" }));
      if (url.includes("/admin/rooms")) return Promise.resolve(response([]));
      if (url.includes("/admin/residents") && init?.method === "POST") return Promise.resolve(response({ id: 2, username: "may", full_name: "May Example", is_active: true, must_change_password: true, current_room: null, move_in_at: null }, 201));
      if (url.includes("/admin/residents")) return Promise.resolve(response({ items: [], page: 1, page_size: 100, total: 0 }));
      return Promise.reject(new Error(`Unexpected ${url}`));
    });
    vi.stubGlobal("fetch", fetchMock);
    renderApp("/admin/residents");
    const user = userEvent.setup(); await user.click(await screen.findByRole("button", { name: "Add resident" }));
    expect(screen.getByRole("dialog", { name: "Create resident" })).toBeInTheDocument();
    expect(screen.getByLabelText("Temporary password")).toHaveAttribute("type", "password");
    await user.type(screen.getByLabelText("Full name"), "May Example"); await user.type(screen.getByLabelText("Username"), "may"); await user.type(screen.getByLabelText("Temporary password"), "temporary-password"); await user.click(screen.getByRole("button", { name: "Create resident" }));
    expect(await screen.findByText("Resident created with a temporary password.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(expect.stringContaining("/admin/residents"), expect.objectContaining({ method: "POST" }));
  });

  it("renders the meter list for an authenticated administrator", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "valid");
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" }));
      if (url.includes("/admin/meters")) return Promise.resolve(response([{ id: 3, room: { id: 1, room_number: "305", floor: 3 }, type: "electricity", serial_number: "E-305", is_active: true, installed_at: null, retired_at: null, recent_readings: [] }]));
      if (url.includes("/admin/rooms")) return Promise.resolve(response([]));
      return Promise.reject(new Error(`Unexpected ${url}`));
    }));
    renderApp("/admin/meters");
    expect(await screen.findByText("305")).toBeInTheDocument();
    expect(screen.getByText("E-305")).toBeInTheDocument();
    expect(screen.getByText("Electricity")).toBeInTheDocument();
  });

  it("explains that retiring a meter preserves history and requires a replacement for future billing", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "valid");
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" }));
      if (url.includes("/admin/meters")) return Promise.resolve(response([
        { id: 3, room: { id: 1, room_number: "305", floor: 3 }, type: "electricity", serial_number: "E-305", is_active: true, installed_at: null, retired_at: null, recent_readings: [] },
        { id: 4, room: { id: 2, room_number: "306", floor: 3 }, type: "water", serial_number: "W-306", is_active: false, installed_at: null, retired_at: "2026-09-01T00:00:00Z", recent_readings: [] },
      ]));
      if (url.includes("/admin/rooms")) return Promise.resolve(response([]));
      return Promise.reject(new Error(`Unexpected ${url}`));
    }));
    renderApp("/admin/meters");
    expect(await screen.findByText("Retired meter — historical readings preserved.")).toBeInTheDocument();
    expect(screen.getByText("Retire only when replacing or removing the physical meter.")).toBeInTheDocument();
    await userEvent.setup().click(screen.getByRole("button", { name: "Retire / Replace Meter" }));
    const dialog = screen.getByRole("dialog", { name: "Retire / Replace Meter" });
    expect(dialog).toHaveTextContent("Use this only when the meter has been removed, broken, or replaced.");
    expect(dialog).toHaveTextContent("This does not close or finish a billing period.");
    expect(dialog).toHaveTextContent("A new active meter of the same type will be required for future readings and billing.");
  });

  it("renders billing cycles and submits a new cycle", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "valid");
    const fetchMock = vi.fn((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" }));
      if (url.endsWith("/admin/billing-rates")) return Promise.resolve(response([{ id: 1, electricity_rate: "5.0000", water_rate: "7.0000", fixed_fees: "30.00", effective_from: "2026-01-01T00:00:00Z", effective_to: null, created_at: "2026-01-01T00:00:00Z" }]));
      if (url.endsWith("/admin/billing-cycles") && init?.method === "POST") return Promise.resolve(response({ id: 2, year: 2026, month: 2, period_start: "2026-02-01T00:00:00Z", period_end: "2026-02-28T23:59:00Z", status: "draft", created_at: "2026-01-01T00:00:00Z", finalized_at: null, finalized_by: null }, 201));
      if (url.endsWith("/admin/billing-cycles")) return Promise.resolve(response([{ id: 1, year: 2026, month: 1, period_start: "2026-01-01T00:00:00Z", period_end: "2026-01-31T23:59:00Z", status: "review", created_at: "2026-01-01T00:00:00Z", finalized_at: null, finalized_by: null }]));
      return Promise.reject(new Error(`Unexpected ${url}`));
    });
    vi.stubGlobal("fetch", fetchMock); renderApp("/admin/billing");
    expect(await screen.findByText("01/2026")).toBeInTheDocument();
    const user = userEvent.setup(); await user.click(screen.getByRole("button", { name: "Create billing cycle" }));
    await user.clear(screen.getByLabelText("Year")); await user.type(screen.getByLabelText("Year"), "2026"); await user.clear(screen.getByLabelText("Month")); await user.type(screen.getByLabelText("Month"), "2"); fireEvent.change(screen.getByLabelText("Period start"), { target: { value: "2026-02-01T00:00" } }); fireEvent.change(screen.getByLabelText("Period end"), { target: { value: "2026-02-28T23:59" } }); await user.click(screen.getByRole("button", { name: "Create cycle" }));
    expect(await screen.findByText("Billing cycle created.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(expect.stringContaining("/admin/billing-cycles"), expect.objectContaining({ method: "POST" }));
  });

  it("shows blocking bill issues and requires confirmation before finalizing", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "valid");
    const cycle = { id: 1, year: 2026, month: 1, period_start: "2026-01-01T00:00:00Z", period_end: "2026-01-31T23:59:00Z", status: "review", created_at: "2026-01-01T00:00:00Z", finalized_at: null, finalized_by: null, bills: [{ id: 8, billing_cycle_id: 1, room_id: 1, resident_id: null, room_number_snapshot: "101", resident_name_snapshot: null, electricity: { previous: null, current: null, usage: null, rate: null, amount: null }, water: { previous: null, current: null, usage: null, rate: null, amount: null }, room_rent: "1000.00", fixed_fees: "0.00", total_amount: null, status: "draft", calculation_status: "requires_review", created_at: "2026-01-01T00:00:00Z", finalized_at: null, issues: [{ code: "missing_water_current_reading", message: "No verified water reading exists in this billing period.", is_blocking: true }] }] };
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" })); if (url.endsWith("/admin/billing-cycles/1")) return Promise.resolve(response(cycle)); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    renderApp("/admin/billing/1");
    expect(await screen.findByText("Missing verified water reading")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Finalize cycle" })).toBeDisabled();
  });

  it("shows LINE delivery states and retries a failed notification", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "valid");
    let notificationStatus = "failed";
    const cycle = { id: 1, year: 2026, month: 1, period_start: "2026-01-01T00:00:00Z", period_end: "2026-01-31T23:59:00Z", status: "finalized", created_at: "2026-01-01T00:00:00Z", finalized_at: "2026-02-01T00:00:00Z", finalized_by: 1, bills: [] };
    const fetchMock = vi.fn((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" }));
      if (url.endsWith("/admin/billing-cycles/1")) return Promise.resolve(response(cycle));
      if (url.includes("/admin/notifications/9/retry") && init?.method === "POST") { notificationStatus = "sent"; return Promise.resolve(response({ id: 9, status: "sent", failure_message: null })); }
      if (url.includes("/admin/notifications/10/resend") && init?.method === "POST") return Promise.resolve(response({ id: 10, status: "sent", attempted_at: "2026-02-02T00:00:00Z", sent_at: "2026-02-01T00:01:00Z", attempt_count: 2, resend_count: 1 }));
      if (url.includes("/admin/notifications/11/retry") && init?.method === "POST") return Promise.resolve(response({ detail: "LINE delivery network failure" }, 503));
      if (url.includes("/admin/notifications?billing_cycle_id=1")) return Promise.resolve(response([
        { id: 9, bill_id: 8, resident_id: 2, room_number: "101", status: notificationStatus, attempted_at: "2026-02-01T00:00:00Z", sent_at: notificationStatus === "sent" ? "2026-02-01T00:01:00Z" : null, attempt_count: 1, resend_count: 0, failure_message: notificationStatus === "failed" ? "LINE delivery network failure" : null },
        { id: 10, bill_id: 9, resident_id: 3, room_number: "102", status: "sent", attempted_at: "2026-02-01T00:00:00Z", sent_at: "2026-02-01T00:01:00Z", attempt_count: 1, resend_count: 0, failure_message: null },
        { id: 11, bill_id: 10, resident_id: 4, room_number: "103", status: "skipped", attempted_at: "2026-02-01T00:00:00Z", sent_at: null, attempt_count: 1, resend_count: 0, failure_message: "Resident has not connected LINE." },
      ]));
      return Promise.reject(new Error(`Unexpected ${url}`));
    });
    vi.stubGlobal("fetch", fetchMock);
    renderApp("/admin/billing/1");
    expect(await screen.findByRole("heading", { name: "LINE Notification summary" })).toBeInTheDocument();
    expect(screen.getByText(/Sent: 1.*Failed: 1.*Not connected: 1/)).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: "Retry" })).toHaveLength(2);
    expect(screen.getByRole("button", { name: "Resend notification" })).toBeInTheDocument();
    await userEvent.setup().click(screen.getByRole("button", { name: "Resend notification" }));
    expect(screen.getByText("Send this bill notification to the resident again? This may create another message in the resident’s LINE chat.")).toBeInTheDocument();
    await userEvent.setup().click(screen.getByRole("dialog").querySelector("button[type=submit]") as HTMLButtonElement);
    expect(await screen.findByText("Bill notification resent.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(expect.stringContaining("/admin/notifications/10/resend"), expect.objectContaining({ method: "POST" }));
    await userEvent.setup().click(screen.getAllByRole("button", { name: "Retry" })[0]);
    expect(await screen.findByText("Notification retry completed.")).toBeInTheDocument();
    expect(await screen.findByText(/Sent: 2.*Failed: 0.*Not connected: 1/)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(expect.stringContaining("/admin/notifications/9/retry"), expect.objectContaining({ method: "POST" }));
    await userEvent.setup().click(screen.getByRole("button", { name: "Retry" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Unable to retry notification.");
    expect(screen.queryByText(/U[0-9a-z-]{6,}/)).not.toBeInTheDocument();
  });

  it("shows payment summary and confirms an unpaid bill from the admin cycle", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "valid");
    let status = "unpaid";
    const fetchMock = vi.fn((input: RequestInfo | URL, init?: RequestInit) => { const url = String(input); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" })); if (url.endsWith("/admin/billing-cycles/1")) return Promise.resolve(response({ id: 1, year: 2026, month: 1, period_start: "2026-01-01T00:00:00Z", period_end: "2026-01-31T23:59:00Z", status: "finalized", created_at: "2026-01-01T00:00:00Z", finalized_at: "2026-02-01T00:00:00Z", finalized_by: 1, bills: [] })); if (url.includes("/admin/notifications")) return Promise.resolve(response([])); if (url.includes("/admin/payments") && init?.method !== "POST") return Promise.resolve(response([{ id: 3, bill_id: 8, room_number: "305", amount: "4580.00", status, method: "promptpay", paid_at: status === "paid" ? "2026-02-01T00:00:00Z" : null, confirmed_at: status === "paid" ? "2026-02-01T00:00:00Z" : null, confirmed_by: status === "paid" ? 1 : null, reference_note: null }])); if (url.includes("/admin/bills/8/mark-paid") && init?.method === "POST") { status = "paid"; return Promise.resolve(response({ id: 3, bill_id: 8, room_number: "305", amount: "4580.00", status, method: "promptpay", paid_at: "2026-02-01T00:00:00Z", confirmed_at: "2026-02-01T00:00:00Z", confirmed_by: 1, reference_note: null })); } return Promise.reject(new Error(`Unexpected ${url}`)); });
    vi.stubGlobal("fetch", fetchMock); renderApp("/admin/billing/1");
    expect(await screen.findByText("Payment summary")).toBeInTheDocument();
    expect(screen.getByText(/Paid: 0.*Unpaid: 1/)).toBeInTheDocument();
    await userEvent.setup().click(screen.getByRole("button", { name: "Mark paid" }));
    await userEvent.setup().click(screen.getByRole("dialog").querySelector("button[type=submit]") as HTMLButtonElement);
    expect(await screen.findByText("Payment confirmed.")).toBeInTheDocument();
    expect(await screen.findByText(/Paid: 1.*Unpaid: 0/)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(expect.stringContaining("/admin/bills/8/mark-paid"), expect.objectContaining({ method: "POST" }));
  });

  it("renders a finalized bill calculation breakdown", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "valid");
    const bill = { id: 8, billing_cycle_id: 1, room_id: 1, resident_id: 2, room_number_snapshot: "101", resident_name_snapshot: "May", electricity: { previous: "10.000", current: "20.000", usage: "10.000", rate: "5.0000", amount: "50.00" }, water: { previous: "2.000", current: "5.000", usage: "3.000", rate: "7.0000", amount: "21.00" }, room_rent: "1000.00", fixed_fees: "30.00", total_amount: "1101.00", status: "issued", calculation_status: "ready", created_at: "2026-01-01T00:00:00Z", finalized_at: "2026-02-01T00:00:00Z", issues: [] };
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" })); if (url.endsWith("/admin/bills/8")) return Promise.resolve(response(bill)); if (url.endsWith("/admin/billing-cycles/1")) return Promise.resolve(response({ id: 1, year: 2026, month: 1, period_start: "2026-01-01T00:00:00Z", period_end: "2026-01-31T23:59:00Z", status: "finalized", created_at: "2026-01-01T00:00:00Z", finalized_at: "2026-02-01T00:00:00Z", finalized_by: 1 })); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    renderApp("/admin/bills/8");
    expect(await screen.findByText("฿1,101.00")).toBeInTheDocument();
    expect(screen.getByText("Electricity")).toBeInTheDocument();
    expect(screen.getByText("฿50.00")).toBeInTheDocument();
  });

  it("renders the resident dashboard, bills, and usage history without admin navigation", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "resident-token");
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", role: "resident" })); if (url.endsWith("/resident/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", must_change_password: false, current_room: { room_number: "305", floor: 3, move_in_at: "2026-01-01T00:00:00Z" } })); if (url.endsWith("/resident/bills")) return Promise.resolve(response([{ id: 8, year: 2026, month: 9, period_start: "2026-09-01T00:00:00Z", period_end: "2026-09-30T00:00:00Z", room_number: "305", total_amount: "4580.00", electricity_usage: "125.000", water_usage: "4.000", issued_at: "2026-10-01T00:00:00Z" }])); if (url.endsWith("/resident/usage-history")) return Promise.resolve(response([{ year: 2026, month: 9, period_start: "2026-09-01T00:00:00Z", electricity_usage: "125.000", water_usage: "4.000" }])); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    renderApp("/resident"); expect(await screen.findByText("Room 305")).toBeInTheDocument(); expect(screen.getByText("DormMate")).toBeInTheDocument(); expect(screen.getByText("Resident Portal")).toBeInTheDocument(); expect(screen.getByText("฿4,580.00")).toBeInTheDocument(); expect(screen.getByText("Usage history")).toBeInTheDocument(); expect(screen.queryByText("Dashboard")).not.toBeInTheDocument();
    await userEvent.setup().click(screen.getByRole("button", { name: "ไทย" }));
    expect(await screen.findByText("ห้องพักของฉัน")).toBeInTheDocument(); expect(window.location.pathname).toBe("/resident"); expect(sessionStorage.getItem("dormitory.admin.access-token")).toBe("resident-token");
  });

  it("shows resident empty states and redirects residents away from admin pages", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "resident-token");
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", role: "resident" })); if (url.endsWith("/resident/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", must_change_password: false, current_room: null })); if (url.endsWith("/resident/bills")) return Promise.resolve(response([])); if (url.endsWith("/resident/usage-history")) return Promise.resolve(response([])); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    renderApp("/admin"); expect(await screen.findByText("You do not have a current room assignment.")).toBeInTheDocument(); expect(screen.getByText("No finalized bills are available yet.")).toBeInTheDocument();
  });

  it("renders a resident bill breakdown and authorized meter evidence", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "resident-token");
    const bill = { id: 8, year: 2026, month: 9, period_start: "2026-09-01T00:00:00Z", period_end: "2026-09-30T00:00:00Z", room_number: "305", total_amount: "4580.00", electricity_usage: "125.000", water_usage: "4.000", issued_at: "2026-10-01T00:00:00Z", electricity: { previous: "4692.000", current: "4817.000", usage: "125.000", rate: "8.0000", amount: "1000.00" }, water: { previous: "125.000", current: "129.000", usage: "4.000", rate: "20.0000", amount: "80.00" }, room_rent: "3500.00", fixed_fees: "0.00" };
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", role: "resident" })); if (url.endsWith("/resident/bills/8/payment")) return Promise.resolve(response({ bill_id: 8, total_amount: "4580.00", status: "unpaid", paid_at: null, qr_available: false })); if (url.endsWith("/resident/bills/8")) return Promise.resolve(response(bill)); if (url.endsWith("/meter-evidence")) return Promise.resolve(response({ electricity: { previous: null, current: { reading_id: 3, meter_type: "electricity", captured_at: "2026-09-30T00:00:00Z", verified_value: "4817.000", image_url: null } }, water: { previous: null, current: null } })); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    renderApp("/resident/bills/8"); expect((await screen.findAllByText("฿4,580.00")).length).toBeGreaterThan(1); expect(screen.getByText(/Previous reading: 4692.000/)).toBeInTheDocument(); const user = userEvent.setup(); await user.click(screen.getByRole("button", { name: "View meter evidence" })); expect((await screen.findAllByText(/4817.000/)).length).toBeGreaterThan(1);
  });

  it("shows unpaid PromptPay and confirmed paid states without resident payment controls", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "resident-token");
    const bill = { id: 9, year: 2026, month: 10, period_start: "2026-10-01T00:00:00Z", period_end: "2026-10-31T00:00:00Z", room_number: "305", total_amount: "4580.00", electricity_usage: "125.000", water_usage: "4.000", issued_at: "2026-11-01T00:00:00Z", electricity: null, water: null, room_rent: "3500.00", fixed_fees: "0.00" };
    const paid = false;
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", role: "resident" })); if (url.endsWith("/resident/bills/9/payment")) return Promise.resolve(response({ bill_id: 9, total_amount: "4580.00", status: paid ? "paid" : "unpaid", paid_at: paid ? "2026-11-01T01:00:00Z" : null, qr_available: !paid })); if (url.endsWith("/resident/bills/9")) return Promise.resolve(response(bill)); if (url.endsWith("/promptpay-qr")) return Promise.resolve(new Response(new Blob(["qr"]), { headers: { "Content-Type": "image/png" } })); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    vi.spyOn(URL, "createObjectURL").mockReturnValue("blob:promptpay-test");
    renderApp("/resident/bills/9");
    expect(await screen.findByText("Total due")).toBeInTheDocument();
    expect(screen.getByText("Payment status is confirmed by the dormitory.")).toBeInTheDocument();
    await userEvent.setup().click(screen.getByRole("button", { name: "Show QR code" }));
    expect(await screen.findByRole("img", { name: "PromptPay QR" })).toHaveAttribute("src", "blob:promptpay-test");
    expect(screen.queryByRole("button", { name: "Mark paid" })).not.toBeInTheDocument();
  });

  it("de-emphasizes PromptPay after a payment is confirmed", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "resident-token");
    const bill = { id: 10, year: 2026, month: 11, period_start: "2026-11-01T00:00:00Z", period_end: "2026-11-30T00:00:00Z", room_number: "306", total_amount: "100.00", electricity_usage: null, water_usage: null, issued_at: "2026-12-01T00:00:00Z", electricity: null, water: null, room_rent: "100.00", fixed_fees: "0.00" };
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", role: "resident" })); if (url.endsWith("/resident/bills/10/payment")) return Promise.resolve(response({ bill_id: 10, total_amount: "100.00", status: "paid", paid_at: "2026-12-01T01:00:00Z", qr_available: false })); if (url.endsWith("/resident/bills/10")) return Promise.resolve(response(bill)); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    renderApp("/resident/bills/10");
    expect(await screen.findByText("Paid")).toBeInTheDocument();
    expect(screen.getByText(/Paid at:/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Show QR code" })).not.toBeInTheDocument();
  });

  it("links an unlinked LINE identity after normal resident sign-in", async () => {
    vi.mocked(initializeLine).mockResolvedValue({ state: "ready", idToken: "pending-line-token", diagnostics: { ...lineDiagnostics, idTokenAvailable: true } });
    const fetchMock = vi.fn((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.endsWith("/auth/line")) return Promise.resolve(response({ link_required: true }));
      if (url.endsWith("/auth/login")) return Promise.resolve(response({ access_token: "resident-jwt", token_type: "bearer", must_change_password: false }));
      if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", role: "resident" }));
      if (url.endsWith("/resident/line/link") && init?.method === "POST") return Promise.resolve(response(undefined, 204));
      if (url.endsWith("/resident/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", must_change_password: false, line_linked: true, current_room: null }));
      if (url.endsWith("/resident/bills") || url.endsWith("/resident/usage-history")) return Promise.resolve(response([]));
      return Promise.reject(new Error(`Unexpected ${url}`));
    });
    vi.stubGlobal("fetch", fetchMock);
    renderApp("/login");
    expect(await screen.findByText("Sign in with your resident account to connect it to LINE.")).toBeInTheDocument();
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Username"), "may"); await user.type(screen.getByLabelText("Password"), "resident-password"); await user.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByText("Connected")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(expect.stringContaining("/resident/line/link"), expect.objectContaining({ method: "POST" }));
  });

  it("keeps the pending LINE identity through a required password change and then links it", async () => {
    vi.mocked(initializeLine).mockResolvedValue({ state: "ready", idToken: "pending-line-token", diagnostics: { ...lineDiagnostics, idTokenAvailable: true } });
    let authMeCalls = 0;
    const fetchMock = vi.fn((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.endsWith("/auth/line")) return Promise.resolve(response({ link_required: true }));
      if (url.endsWith("/auth/login")) return Promise.resolve(response({ access_token: "temporary-jwt", token_type: "bearer", must_change_password: true }));
      if (url.endsWith("/auth/change-password")) return Promise.resolve(response({ access_token: "resident-jwt", token_type: "bearer", must_change_password: false }));
      if (url.endsWith("/auth/me")) { authMeCalls += 1; return Promise.resolve(authMeCalls === 1 ? response({ detail: "Password change required" }, 403) : response({ id: 2, username: "may", full_name: "May", role: "resident" })); }
      if (url.endsWith("/resident/line/link") && init?.method === "POST") return Promise.resolve(response(undefined, 204));
      if (url.endsWith("/resident/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", must_change_password: false, line_linked: true, current_room: null }));
      if (url.endsWith("/resident/bills") || url.endsWith("/resident/usage-history")) return Promise.resolve(response([]));
      return Promise.reject(new Error(`Unexpected ${url}`));
    });
    vi.stubGlobal("fetch", fetchMock);
    renderApp("/login");
    await screen.findByText("Sign in with your resident account to connect it to LINE.");
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("Username"), "may"); await user.type(screen.getByLabelText("Password"), "temporary-password"); await user.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByRole("heading", { name: "Set a new password" })).toBeInTheDocument();
    await user.type(screen.getByLabelText("Current temporary password"), "temporary-password"); await user.type(screen.getByLabelText("New password"), "resident-new-password"); await user.type(screen.getByLabelText("Confirm new password"), "resident-new-password"); await user.click(screen.getByRole("button", { name: "Change password" }));
    expect(await screen.findByText("Connected")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(expect.stringContaining("/resident/line/link"), expect.objectContaining({ method: "POST" }));
  });

  it("automatically signs in an already-linked LINE resident without persisting the raw token", async () => {
    vi.mocked(initializeLine).mockResolvedValue({ state: "ready", idToken: "raw-line-token", diagnostics: { ...lineDiagnostics, idTokenAvailable: true } });
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/line")) return Promise.resolve(response({ access_token: "dorm-jwt", token_type: "bearer", must_change_password: false })); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", role: "resident" })); if (url.endsWith("/resident/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", must_change_password: false, line_linked: true, current_room: null })); if (url.endsWith("/resident/bills")) return Promise.resolve(response([])); if (url.endsWith("/resident/usage-history")) return Promise.resolve(response([])); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    renderApp("/login"); expect(await screen.findByText("Hello, May")).toBeInTheDocument(); expect(sessionStorage.getItem("raw-line-token")).toBeNull(); expect(sessionStorage.getItem("dormitory.admin.access-token")).toBe("dorm-jwt"); expect(vi.mocked(initializeLine)).toHaveBeenCalledTimes(1);
  });

  it("keeps normal login available when LIFF fails or is unavailable", async () => {
    vi.mocked(initializeLine).mockRejectedValue(new Error("LIFF unavailable"));
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/login")) return Promise.resolve(response({ access_token: "resident-jwt", token_type: "bearer", must_change_password: false })); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", role: "resident" })); if (url.endsWith("/resident/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", must_change_password: false, line_linked: false, current_room: null })); if (url.endsWith("/resident/bills")) return Promise.resolve(response([])); if (url.endsWith("/resident/usage-history")) return Promise.resolve(response([])); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    renderApp("/login"); const user = userEvent.setup(); expect(await screen.findByText("LIFF initialization failed.")).toBeInTheDocument(); await user.click(screen.getByRole("button", { name: "Continue to dorm sign-in" })); await user.type(await screen.findByLabelText("Username"), "may"); await user.type(screen.getByLabelText("Password"), "resident-secure-password"); await user.click(screen.getByRole("button", { name: "Sign in" })); expect(await screen.findByText("Hello, May")).toBeInTheDocument();
  });

  it("renders maintenance history on the resident MINI App route", async () => {
    sessionStorage.setItem("dormitory.admin.access-token", "resident-token");
    vi.stubGlobal("fetch", vi.fn((input: RequestInfo | URL) => { const url = String(input); if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 2, username: "may", full_name: "May", role: "resident" })); if (url.endsWith("/resident/maintenance")) return Promise.resolve(response([{ id: 3, room_id: 1, room_number: "305", resident_id: 2, resident_name: "May", category: "plumbing", title: "Leaking tap", description: "Water drips", status: "open", admin_note: null, created_at: "2026-09-01T00:00:00Z", updated_at: "2026-09-01T00:00:00Z", resolved_at: null, image_url: null }])); return Promise.reject(new Error(`Unexpected ${url}`)); }));
    renderApp("/resident/maintenance");
    expect(await screen.findByText("Leaking tap")).toBeInTheDocument();
    expect(screen.getByText("This request will be assigned to your current room automatically.")).toBeInTheDocument();
  });
});


