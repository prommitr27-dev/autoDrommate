import { useState, type FormEvent } from "react";
import { Navigate, useNavigate, useSearchParams } from "react-router-dom";

import { ApiError } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import { Notice } from "../components/Notice";
import { LanguageSwitcher } from "../components/LanguageSwitcher";
import { useTranslation } from "react-i18next";

export function LoginPage() {
  const { login, user, passwordChangeRequired } = useAuth();
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  if (user) return <Navigate to={user.role === "admin" ? "/admin" : "/resident"} replace />;
  if (passwordChangeRequired) return <Navigate to="/change-password" replace />;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsSubmitting(true);
    try {
      await login(username, password);
      setPassword("");
      navigate("/", { replace: true });
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : t("error.signIn"));
    } finally {
      setIsSubmitting(false);
    }
  }

  return <div className="auth-page"><form className="auth-card" onSubmit={submit}><LanguageSwitcher /><div className="brand">{t("brand.name")}<span>{t("brand.portal")}</span></div><h1>{t("auth.signIn")}</h1><p>{t("auth.loginIntro")}</p>{searchParams.get("line") === "link" && <Notice tone="info">{t("auth.lineLinkRequired")}</Notice>}{searchParams.get("line") === "error" && <Notice>{t("auth.lineBootstrapError")}</Notice>}{error && <Notice>{error}</Notice>}<label>{t("auth.username")}<input autoComplete="username" value={username} onChange={(event) => setUsername(event.target.value)} required maxLength={100} /></label><label>{t("auth.password")}<input type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} required /></label><button className="button" disabled={isSubmitting}>{isSubmitting ? t("auth.signingIn") : t("auth.signIn")}</button></form></div>;
}
