import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { Notice } from "../components/Notice";
import { useTranslation } from "react-i18next";

export function ChangePasswordPage() {
  const { t } = useTranslation();
  const { token, user, passwordChangeRequired, changePassword, logout } = useAuth();
  const navigate = useNavigate();
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  if (user) return <Navigate to={user.role === "admin" ? "/admin" : "/resident"} replace />;
  if (!token) return <Navigate to="/login" replace />;
  if (!passwordChangeRequired) return <Navigate to="/login" replace />;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    if (newPassword !== confirmation) { setError(t("error.passwordMismatch")); return; }
    setIsSubmitting(true);
    try {
      await changePassword(currentPassword, newPassword);
      setCurrentPassword(""); setNewPassword(""); setConfirmation("");
      navigate("/", { replace: true });
    } catch {
      setError(t("auth.changePasswordError"));
    } finally { setIsSubmitting(false); }
  }

  return <div className="auth-page"><form className="auth-card" onSubmit={submit}><div className="brand">{t("brand.name")}<span>{t("brand.portal")}</span></div><h1>{t("auth.setNewPassword")}</h1><p>{t("auth.passwordRequired")}</p>{error && <Notice>{error}</Notice>}<label>{t("auth.currentTemporaryPassword")}<input type="password" autoComplete="current-password" value={currentPassword} onChange={(event) => setCurrentPassword(event.target.value)} required /></label><label>{t("auth.newPassword")}<input type="password" autoComplete="new-password" minLength={12} value={newPassword} onChange={(event) => setNewPassword(event.target.value)} required /></label><label>{t("auth.confirmPassword")}<input type="password" autoComplete="new-password" minLength={12} value={confirmation} onChange={(event) => setConfirmation(event.target.value)} required /></label><button className="button" disabled={isSubmitting}>{isSubmitting ? t("auth.save") : t("auth.changePassword")}</button><button type="button" className="text-button centered" onClick={logout}>{t("auth.returnSignIn")}</button></form></div>;
}



