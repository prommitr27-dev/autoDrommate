import { afterEach, describe, expect, it, vi } from "vitest";

import { initializeLine, lineDiagnosticsAreVisible } from "../lineClient";

function sdk({ inClient, loggedIn, idToken }: { inClient: boolean; loggedIn: boolean; idToken: string | null }) {
  return {
    init: vi.fn().mockResolvedValue(undefined),
    isInClient: vi.fn().mockReturnValue(inClient),
    isLoggedIn: vi.fn().mockReturnValue(loggedIn),
    getIDToken: vi.fn().mockReturnValue(idToken),
    login: vi.fn(),
  };
}

describe("LIFF initialization", () => {
  afterEach(() => { sessionStorage.clear(); window.history.pushState({}, "", "/"); });

  it("keeps detailed diagnostics hidden until lineDebug is explicitly enabled", () => {
    expect(lineDiagnosticsAreVisible()).toBe(false);
    window.history.pushState({}, "", "/?lineDebug=1");
    expect(lineDiagnosticsAreVisible()).toBe(true);
  });

  it("never invokes external login inside the LINE client, even when isLoggedIn is temporarily false", async () => {
    const client = sdk({ inClient: true, loggedIn: false, idToken: "line-id-token" });
    const result = await initializeLine({ liffId: "test-liff-id", sdk: client, externalLoginRequested: true });
    expect(client.init).toHaveBeenCalledWith({ liffId: "test-liff-id" });
    expect(client.login).not.toHaveBeenCalled();
    expect(result).toMatchObject({ state: "ready", idToken: "line-id-token", diagnostics: { inClient: true, idTokenAvailable: true } });
  });

  it("requests external LINE login once and does not loop after its redirect", async () => {
    const client = sdk({ inClient: false, loggedIn: false, idToken: null });
    await initializeLine({ liffId: "external-liff-id", sdk: client, externalLoginRequested: true });
    await initializeLine({ liffId: "external-liff-id", sdk: client, externalLoginRequested: true });
    expect(client.login).toHaveBeenCalledTimes(1);
  });

  it("settles with a no-token state when the LINE client cannot provide an ID token", async () => {
    const client = sdk({ inClient: true, loggedIn: true, idToken: null });
    const result = await initializeLine({ liffId: "test-liff-id", sdk: client });
    expect(result).toMatchObject({ state: "no_token", idToken: null, diagnostics: { initCompleted: true, idTokenAvailable: false } });
  });
});
