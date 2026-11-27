import { useCallback, useEffect, useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";

import { adminApi } from "../api/client";
import type { MaintenanceRequest, MaintenanceStatus } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Dialog } from "../components/Dialog";
import { Notice } from "../components/Notice";
import { EmptyState, LoadingState } from "../components/PageState";
import { formatDate } from "../i18n";
import { PageTitle } from "./DashboardPage";

const statuses: MaintenanceStatus[] = ["open", "in_progress", "resolved", "cancelled"];

export function MaintenancePage() {
  const { t, i18n } = useTranslation();
  const { token } = useAuth();
  const [items, setItems] = useState<MaintenanceRequest[] | null>(null);
  const [filter, setFilter] = useState<MaintenanceStatus | "">("");
  const [selected, setSelected] = useState<MaintenanceRequest | null>(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busy, setBusy] = useState(false);
  const load = useCallback(async () => {
    if (!token) return;
    try { setError(""); setItems(await adminApi.maintenanceRequests(token, filter || undefined)); }
    catch { setError(t("maintenance.loadError")); }
  }, [filter, t, token]);
  useEffect(() => { void load(); }, [load]);
  async function update(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!token || !selected) return;
    const form = new FormData(event.currentTarget);
    setBusy(true); setError("");
    try {
      await adminApi.updateMaintenanceRequest(token, selected.id, { status: String(form.get("status")) as MaintenanceStatus, admin_note: String(form.get("admin_note") || "") || null });
      setSelected(null); setSuccess(t("maintenance.updated")); await load();
    } catch { setError(t("maintenance.updateError")); } finally { setBusy(false); }
  }
  const statusLabel = (value: MaintenanceStatus) => t(`maintenance.status.${value}`);
  return <>
    <PageTitle title={t("maintenance.adminTitle")} subtitle={t("maintenance.adminSubtitle")} />
    {error && <Notice>{error}</Notice>}{success && <Notice tone="success">{success}</Notice>}
    <section className="panel">
      <label>{t("maintenance.filterStatus")} <select value={filter} onChange={(event) => setFilter(event.target.value as MaintenanceStatus | "")}><option value="">{t("maintenance.allStatuses")}</option>{statuses.map((value) => <option key={value} value={value}>{statusLabel(value)}</option>)}</select></label>
    </section>
    {!items ? <LoadingState /> : items.length === 0 ? <EmptyState>{t("maintenance.noRequests")}</EmptyState> : <div className="table-wrap"><table><thead><tr><th>{t("maintenance.room")}</th><th>{t("maintenance.resident")}</th><th>{t("maintenance.category")}</th><th>{t("maintenance.request")}</th><th>{t("maintenance.created")}</th><th>{t("maintenance.statusLabel")}</th><th>{t("common.actions")}</th></tr></thead><tbody>{items.map((item) => <tr key={item.id}><td>{item.room_number}</td><td>{item.resident_name}</td><td>{t(`maintenance.category.${item.category}`)}</td><td>{item.title}</td><td>{formatDate(item.created_at, i18n.language, { dateStyle: "medium" })}</td><td><span className="badge">{statusLabel(item.status)}</span></td><td><button className="text-button" onClick={() => setSelected(item)}>{t("common.manage")}</button></td></tr>)}</tbody></table></div>}
    {selected && <Dialog title={t("maintenance.manageRequest")} onClose={() => setSelected(null)} onSubmit={update} submitLabel={busy ? t("common.saving") : t("common.save")}><p><strong>{selected.room_number}</strong> · {selected.title}</p><p>{selected.description}</p><label>{t("maintenance.statusLabel")}<select name="status" defaultValue={selected.status} disabled={selected.status === "resolved" || selected.status === "cancelled"}>{statuses.map((value) => <option key={value} value={value} disabled={value === selected.status || !allowed(selected.status, value)}>{statusLabel(value)}</option>)}</select></label><label>{t("maintenance.adminNote")}<textarea name="admin_note" defaultValue={selected.admin_note ?? ""} maxLength={2000} /></label></Dialog>}
  </>;
}

function allowed(current: MaintenanceStatus, next: MaintenanceStatus) {
  return (current === "open" && (next === "in_progress" || next === "cancelled")) || (current === "in_progress" && (next === "resolved" || next === "cancelled"));
}
