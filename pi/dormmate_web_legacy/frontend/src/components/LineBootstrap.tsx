import { useEffect, useRef, useState, type ReactNode } from "react";
import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router-dom";

import { ApiError, authApi } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import {
  initialLineDiagnostics,
  initializeLine,
  lineDiagnostic,
  lineDiagnosticsAreVisible,
  type LineDiagnostics,
} from "../lineClient";

const yesNo = (value: boolean | null) => value === null ? "unknown" : value ? "yes" : "no";

function LineBootstrapScreen({ diagnostics, failure, onContinue }: {
  diagnostics: LineDiagnostics;
  failure: string | null;
  onContinue: () => void;
}) {
  const { t } = useTranslation();
  return <div className="auth-page"><section className="auth-card line-bootstrap-status"><div className="brand">{t("brand.name")}<span>{t("brand.resident")}</span></div><h1>{failure ? "LINE sign-in needs attention" : "Starting LINE…"}</h1>{failure ? <><p>{failure}</p><button className="button" onClick={onContinue}>Continue to dorm sign-in</button></> : <p>Preparing your secure LINE sign-in.</p>}{lineDiagnosticsAreVisible() && <dl><dt>LIFF ID configured</dt><dd>{yesNo(diagnostics.liffIdConfigured)}</dd><dt>LIFF init started</dt><dd>{yesNo(diagnostics.initStarted)}</dd><dt>LIFF init completed</dt><dd>{yesNo(diagnostics.initCompleted)}</dd><dt>LIFF init failed</dt><dd>{yesNo(diagnostics.initFailed)}</dd><dt>In LINE client</dt><dd>{yesNo(diagnostics.inClient)}</dd><dt>LINE logged in</dt><dd>{yesNo(diagnostics.loggedIn)}</dd><dt>ID token available</dt><dd>{yesNo(diagnostics.idTokenAvailable)}</dd><dt>LINE auth attempted</dt><dd>{yesNo(diagnostics.lineAuthAttempted)}</dd><dt>Pending resident link</dt><dd>{yesNo(diagnostics.pendingResidentLink)}</dd></dl>}</section></div>;
}

export function LineBootstrap({ children }: { children: ReactNode }) {
  const { completeExternalLogin, setLineIdToken, token } = useAuth();
  const navigate = useNavigate();
  const started = useRef(false);
  const authAttempted = useRef(false);
  const [settled, setSettled] = useState(false);
  const [destination, setDestination] = useState<string | null>(null);
  const [failure, setFailure] = useState<string | null>(null);
  const [diagnostics, setDiagnostics] = useState<LineDiagnostics>(initialLineDiagnostics);

  useEffect(() => {
    if (token) { setSettled(true); return; }
    if (started.current) return;
    started.current = true;
    void initializeLine({ onDiagnostics: (update) => setDiagnostics((current) => ({ ...current, ...update })) }).then(async (result) => {
      setDiagnostics(result.diagnostics);
      if (result.state === "redirecting") return false;
      if (result.state === "no_token") {
        setFailure("LINE did not provide an ID token. Close this MINI App and open it again from LINE.");
        return true;
      }
      if (!result.idToken || authAttempted.current) return true;
      authAttempted.current = true;
      setLineIdToken(result.idToken);
      setDiagnostics((current) => ({ ...current, lineAuthAttempted: true, pendingResidentLink: true }));
      lineDiagnostic("pending LINE link", { yes: true });
      lineDiagnostic("LINE auth attempted", { yes: true });
      const response = await authApi.lineLogin(result.idToken);
      if ("link_required" in response) { setDestination("/login?line=link"); return true; }
      await completeExternalLogin(response);
      setDestination(response.must_change_password ? "/change-password" : "/resident");
      return true;
    }).catch((error) => {
      lineDiagnostic("LIFF bootstrap failed", { apiError: error instanceof ApiError });
      setFailure(error instanceof ApiError ? "LINE authentication could not be completed." : "LIFF initialization failed.");
      return true;
    }).then((shouldSettle) => { if (shouldSettle !== false) setSettled(true); });
  }, [completeExternalLogin, setLineIdToken, token]);

  useEffect(() => {
    if (!destination) return;
    navigate(destination, { replace: true });
    setDestination(null);
  }, [destination, navigate]);

  if (!settled || destination || failure) return <LineBootstrapScreen diagnostics={diagnostics} failure={failure} onContinue={() => { setFailure(null); setDestination("/login"); }} />;
  return <>{children}</>;
}
