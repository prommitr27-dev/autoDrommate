import { NavLink, Outlet } from "react-router-dom";
import { useTranslation } from "react-i18next";

import { useAuth } from "../auth/AuthContext";
import { LanguageSwitcher } from "./LanguageSwitcher";

export function AppShell() {
  const { t } = useTranslation();
  const { user, logout } = useAuth();

  return <div className="app-shell">
    <aside className="sidebar">
      <div>
        <div className="brand">{t("brand.name")}<span>{t("brand.admin")}</span></div>
        <LanguageSwitcher />
        <nav aria-label={t("nav.workspace")}>
          <p className="sidebar-label">{t("nav.workspace")}</p>
          <NavLink to="/admin" end>{t("nav.dashboard")}</NavLink>
          <NavLink to="/admin/rooms">{t("nav.rooms")}</NavLink>
          <NavLink to="/admin/residents">{t("nav.residents")}</NavLink>
          <NavLink to="/admin/meters">{t("nav.meters")}</NavLink>
          <NavLink to="/admin/meter-readings">{t("nav.readingReview")}</NavLink>
          <NavLink to="/admin/billing">{t("nav.billing")}</NavLink>
          <NavLink to="/admin/maintenance">{t("nav.maintenance")}</NavLink>
          <NavLink to="/admin/robot">{t("nav.robot")}</NavLink>
        </nav>
      </div>
      <div className="sidebar-footer"><span>{user?.full_name}</span><button className="text-button" onClick={logout}>{t("nav.logout")}</button></div>
    </aside>
    <main className="page-content"><Outlet /></main>
  </div>;
}
