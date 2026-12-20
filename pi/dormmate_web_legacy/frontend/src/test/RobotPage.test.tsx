import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { BrowserRouter } from "react-router-dom";

import App from "../App";
import { AuthProvider } from "../auth/AuthContext";
import i18n from "../i18n";
import { initializeLine } from "../lineClient";

vi.mock("../lineClient", () => ({ initializeLine: vi.fn(), lineDiagnostic: vi.fn(), lineDiagnosticsAreVisible: () => false, initialLineDiagnostics: { liffIdConfigured: false, initStarted: false, initCompleted: false, initFailed: false, inClient: null, loggedIn: null, idTokenAvailable: null, lineAuthAttempted: false, pendingResidentLink: false } }));

const diagnostics = { liffIdConfigured: true, initStarted: true, initCompleted: true, initFailed: false, inClient: false, loggedIn: false, idTokenAvailable: false, lineAuthAttempted: false, pendingResidentLink: false };
const empty = { state: null, current_meter: null, battery_v: null, fault: null, meters: [], updated_at: null, pi_connected: false };
const running = {
  state: "PERIMETER", current_meter: 4, battery_v: 11.8, fault: null, pi_connected: true, updated_at: new Date().toISOString(),
  meters: [
    { index: 1, kind: "water", value: "0482", image_url: "/robot/captures/11/image" },
    { index: 2, kind: "water", value: "1307", image_url: "/robot/captures/12/image" },
    { index: 3, kind: "water", value: "0095", image_url: null },
  ],
};

function response(body: unknown, status = 200) { return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } }); }
function renderRobot() { window.history.pushState({}, "", "/admin/robot"); return render(<BrowserRouter><AuthProvider><App /></AuthProvider></BrowserRouter>); }
function mockFetch(mission: unknown, stopStatus = 200) {
  return vi.fn((input: RequestInfo | URL) => {
    const url = String(input);
    if (url.endsWith("/auth/me")) return Promise.resolve(response({ id: 1, username: "admin", full_name: "Admin", role: "admin" }));
    if (url.endsWith("/robot/mission")) return Promise.resolve(response(mission));
    if (url.endsWith("/robot/mission/stop")) return Promise.resolve(response(stopStatus === 200 ? { accepted: true } : { detail: "pi is offline" }, stopStatus));
    if (url.endsWith("/robot/mission/start")) return Promise.resolve(response({ accepted: true }));
    if (url.includes("/robot/captures/")) return Promise.resolve(new Response(new Blob(["x"], { type: "image/jpeg" })));
    return Promise.resolve(response({}));
  });
}

describe("meter robot page", () => {
  beforeEach(() => { sessionStorage.setItem("dormitory.admin.access-token", "admin-token"); vi.restoreAllMocks(); void i18n.changeLanguage("en"); vi.mocked(initializeLine).mockResolvedValue({ state: "ready", idToken: null, diagnostics }); });
  afterEach(() => cleanup());

  it("explains how to connect when the robot has not reported yet", async () => {
    vi.stubGlobal("fetch", mockFetch(empty));
    renderRobot();
    expect(await screen.findByRole("heading", { name: "No data from the robot yet" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Start reading" })).toBeDisabled();
    expect(screen.queryByRole("button", { name: "Forward" })).not.toBeInTheDocument();
  });

  it("shows progress and readings and sends stop while running", async () => {
    const fetchMock = mockFetch(running);
    vi.stubGlobal("fetch", fetchMock);
    renderRobot();
    expect(await screen.findByRole("heading", { name: "Going to meter 4" })).toBeInTheDocument();
    expect(screen.getByText("3 read, 3 to go")).toBeInTheDocument();
    expect(screen.getByText("0482")).toBeInTheDocument();
    expect(screen.getByText("11.8 V")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Stop robot" }));
    await vi.waitFor(() => expect(fetchMock.mock.calls.map(([url]) => String(url))).toContain("/api/robot/mission/stop"));
  });

  it("points to the red button when stop cannot reach the robot", async () => {
    vi.stubGlobal("fetch", mockFetch(running, 409));
    renderRobot();
    fireEvent.click(await screen.findByRole("button", { name: "Stop robot" }));
    expect(await screen.findByText(/Could not send: the robot is not on Wi-Fi/)).toBeInTheDocument();
  });
});
