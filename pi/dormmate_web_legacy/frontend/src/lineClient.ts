import liff from "@line/liff";

const diagnosticsEnabled = import.meta.env.DEV || import.meta.env.VITE_DEMO_DIAGNOSTICS === "true";
const externalLoginKeyPrefix = "dormitory.line.external-login.";

type LiffSdk = {
  init: (options: { liffId: string }) => Promise<void>;
  isInClient: () => boolean;
  isLoggedIn: () => boolean;
  getIDToken: () => string | null;
  login: (options?: { redirectUri?: string }) => void;
};

export type LineDiagnostics = {
  liffIdConfigured: boolean;
  initStarted: boolean;
  initCompleted: boolean;
  initFailed: boolean;
  inClient: boolean | null;
  loggedIn: boolean | null;
  idTokenAvailable: boolean | null;
  lineAuthAttempted: boolean;
  pendingResidentLink: boolean;
};

export const initialLineDiagnostics: LineDiagnostics = {
  liffIdConfigured: false,
  initStarted: false,
  initCompleted: false,
  initFailed: false,
  inClient: null,
  loggedIn: null,
  idTokenAvailable: null,
  lineAuthAttempted: false,
  pendingResidentLink: false,
};

export type LineInitialization =
  | { state: "ready"; idToken: string | null; diagnostics: LineDiagnostics }
  | { state: "redirecting"; idToken: null; diagnostics: LineDiagnostics }
  | { state: "no_token"; idToken: null; diagnostics: LineDiagnostics };

export function lineDiagnostic(event: string, details: Record<string, boolean> = {}) {
  if (diagnosticsEnabled) console.info(`[DormMate LINE] ${event}`, details);
}

export function lineDiagnosticsAreVisible() {
  return diagnosticsEnabled && new URLSearchParams(window.location.search).get("lineDebug") === "1";
}

/**
 * Completes LIFF's redirect handling before React is allowed to change routes.
 * It never logs ID tokens and never calls login from inside the LINE client.
 */
export async function initializeLine(options: {
  liffId?: string;
  sdk?: LiffSdk;
  externalLoginRequested?: boolean;
  onDiagnostics?: (update: Partial<LineDiagnostics>) => void;
} = {}): Promise<LineInitialization> {
  const liffId = options.liffId ?? (import.meta.env.VITE_LIFF_ID as string | undefined);
  const sdk = options.sdk ?? liff;
  const diagnostics: LineDiagnostics = { ...initialLineDiagnostics, liffIdConfigured: Boolean(liffId), initStarted: true };
  const report = (update: Partial<LineDiagnostics>) => {
    Object.assign(diagnostics, update);
    options.onDiagnostics?.(update);
  };
  lineDiagnostic("LIFF init started");
  lineDiagnostic("LIFF ID configured", { yes: Boolean(liffId) });
  options.onDiagnostics?.({ liffIdConfigured: Boolean(liffId), initStarted: true });
  if (!liffId) return { state: "ready", idToken: null, diagnostics };

  try {
    await sdk.init({ liffId });
  } catch (error) {
    report({ initFailed: true });
    throw error;
  }
  const inClient = sdk.isInClient();
  const loggedIn = sdk.isLoggedIn();
  const idToken = sdk.getIDToken();
  report({ initCompleted: true, inClient, loggedIn, idTokenAvailable: Boolean(idToken) });
  lineDiagnostic("LIFF init completed", { yes: true });
  lineDiagnostic("in client", { yes: inClient });
  lineDiagnostic("logged in", { yes: loggedIn });
  lineDiagnostic("ID token available", { yes: Boolean(idToken) });

  // LINE handles authentication inside its LIFF browser. Calling login here restarts its redirect.
  if (inClient) return idToken
    ? { state: "ready", idToken, diagnostics }
    : { state: "no_token", idToken: null, diagnostics };

  const externalLoginRequested = options.externalLoginRequested
    ?? new URLSearchParams(window.location.search).get("line") === "login";
  const externalLoginKey = `${externalLoginKeyPrefix}${liffId}`;
  if (externalLoginRequested && !loggedIn) {
    if (!sessionStorage.getItem(externalLoginKey)) {
      sessionStorage.setItem(externalLoginKey, "attempted");
      lineDiagnostic("external LIFF login redirecting", { yes: true });
      sdk.login({ redirectUri: window.location.href });
    }
    return { state: "redirecting", idToken: null, diagnostics };
  }
  sessionStorage.removeItem(externalLoginKey);
  return { state: "ready", idToken: loggedIn ? idToken : null, diagnostics };
}
