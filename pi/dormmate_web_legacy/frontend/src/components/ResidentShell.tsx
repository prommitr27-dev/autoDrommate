import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { LanguageSwitcher } from "./LanguageSwitcher";
import { useTranslation } from "react-i18next";

export function ResidentShell() { const { logout } = useAuth(); const { t } = useTranslation(); return <div className="resident-shell"><header><div className="resident-brand"><strong>{t("brand.name")}</strong><span>{t("brand.resident")}</span></div><LanguageSwitcher /><nav><NavLink to="/resident" end>{t("nav.home")}</NavLink><NavLink to="/resident/bills">{t("nav.bills")}</NavLink><NavLink to="/resident/maintenance">{t("nav.maintenance")}</NavLink><button className="text-button" onClick={logout}>{t("nav.logout")}</button></nav></header><main><Outlet /></main></div>; }
