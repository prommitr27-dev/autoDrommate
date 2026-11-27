import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { ApiError, adminApi } from "../api/client";
import type { Resident, Room } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Dialog } from "../components/Dialog";
import { Notice } from "../components/Notice";
import { EmptyState, LoadingState } from "../components/PageState";
import { StatusBadge } from "../components/StatusBadge";
import { PageTitle } from "./DashboardPage";
import { useTranslation } from "react-i18next";
import { formatDate as formatLocalizedDate } from "../i18n";

type Action = "create" | "edit" | "reset" | "moveIn" | "moveOut" | "deactivate" | "unlinkLine";
type DialogState = { action: Action; resident: Resident | null };

export function ResidentsPage() {
  const { t, i18n } = useTranslation();
  const { token } = useAuth();
  const [residents, setResidents] = useState<Resident[] | null>(null);
  const [rooms, setRooms] = useState<Room[]>([]);
  const [query, setQuery] = useState("");
  const [dialog, setDialog] = useState<DialogState | null>(null);
  const [error, setError] = useState(""); const [success, setSuccess] = useState(""); const [isSubmitting, setIsSubmitting] = useState(false);
  const reload = useCallback(async () => { if (!token) return; try { setError(""); const [residentData, roomData] = await Promise.all([adminApi.residents(token), adminApi.rooms(token)]); setResidents(residentData.items); setRooms(roomData); } catch (caught) { setError(caught instanceof ApiError ? caught.message : t("admin.loadResidentsError")); } }, [t, token]);
  useEffect(() => { void reload(); }, [reload]);
  const filtered = useMemo(() => (residents ?? []).filter((resident) => `${resident.full_name} ${resident.username} ${resident.current_room?.room_number ?? ""}`.toLowerCase().includes(query.toLowerCase())), [query, residents]);
  async function perform(action: Action, resident: Resident | null, form?: HTMLFormElement) {
    if (!token) return; setIsSubmitting(true); setError("");
    try {
      const data = form ? new FormData(form) : undefined;
      if (action === "create" && data) await adminApi.createResident(token, { username: String(data.get("username")), full_name: String(data.get("full_name")), temporary_password: String(data.get("temporary_password")) });
      if (action === "edit" && resident && data) await adminApi.updateResident(token, resident.id, { username: String(data.get("username")), full_name: String(data.get("full_name")) });
      if (action === "reset" && resident && data) await adminApi.resetPassword(token, resident.id, String(data.get("temporary_password")));
      if (action === "moveIn" && resident && data) await adminApi.moveIn(token, resident.id, Number(data.get("room_id")));
      if (action === "moveOut" && resident) await adminApi.moveOut(token, resident.id);
      if (action === "deactivate" && resident) await adminApi.deactivate(token, resident.id);
      if (action === "unlinkLine" && resident) await adminApi.unlinkResidentLine(token, resident.id);
      setSuccess(successMessage(action, t)); setDialog(null); await reload();
    } catch (caught) { setError(caught instanceof ApiError ? caught.message : t("admin.actionError")); } finally { setIsSubmitting(false); }
  }
  const vacantRooms = rooms.filter((room) => room.is_active && room.occupancy_status === "vacant");
  return <><PageTitle title={t("admin.residents")} action={<button className="button" onClick={() => setDialog({ action: "create", resident: null })}>{t("admin.addResident")}</button>} />{error && <Notice>{error}</Notice>}{success && <Notice tone="success">{success}</Notice>}<input className="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder={t("admin.searchResidents")} aria-label={t("admin.searchResidents")} />{residents === null ? <LoadingState /> : filtered.length === 0 ? <EmptyState>{query ? t("admin.noMatches") : t("admin.noResidents")}</EmptyState> : <div className="table-wrap"><table><thead><tr><th>{t("admin.residents")}</th><th>{t("billing.status")}</th><th>{t("common.room")}</th><th>{t("admin.moveInDate")}</th><th>{t("auth.password")}</th><th>LINE</th><th /></tr></thead><tbody>{filtered.map((resident) => <tr key={resident.id}><td><Link to={`/admin/residents/${resident.id}`}><strong>{resident.full_name}</strong></Link><small>{resident.username}</small></td><td><StatusBadge active={resident.is_active} /></td><td>{resident.current_room?.room_number ?? t("status.vacant")}</td><td>{formatDate(resident.move_in_at, i18n.language)}</td><td>{resident.must_change_password ? <span className="badge warning">{t("admin.changeRequired")}</span> : t("admin.current")}</td><td>{resident.line_linked ? <button className="text-button" onClick={() => setDialog({ action: "unlinkLine", resident })}>{t("admin.disconnect")}</button> : t("admin.notConnected")}</td><td className="row-actions"><button className="text-button" onClick={() => setDialog({ action: "edit", resident })}>{t("admin.edit")}</button><button className="text-button" onClick={() => setDialog({ action: "reset", resident })}>{t("admin.resetPassword")}</button>{resident.current_room ? <button className="text-button" onClick={() => setDialog({ action: "moveOut", resident })}>{t("admin.moveOut")}</button> : resident.is_active && <button className="text-button" onClick={() => setDialog({ action: "moveIn", resident })}>{t("admin.moveIn")}</button>}{resident.is_active && <button className="text-button danger-text" onClick={() => setDialog({ action: "deactivate", resident })}>{t("admin.deactivate")}</button>}</td></tr>)}</tbody></table></div>}{dialog && <ResidentDialog state={dialog} vacantRooms={vacantRooms} onClose={() => setDialog(null)} onConfirm={(form) => void perform(dialog.action, dialog.resident, form)} isSubmitting={isSubmitting} />}</>;
}

function ResidentDialog({ state, vacantRooms, onClose, onConfirm, isSubmitting }: { state: DialogState; vacantRooms: Room[]; onClose: () => void; onConfirm: (form?: HTMLFormElement) => void; isSubmitting: boolean }) {
  const { t } = useTranslation();
  const { action, resident } = state;
  const submit = (event: FormEvent<HTMLFormElement>) => { event.preventDefault(); onConfirm(event.currentTarget); };
  if (action === "create") return <Dialog title={t("admin.createResident")} onClose={onClose} onSubmit={submit} submitLabel={t("admin.createResident")} isSubmitting={isSubmitting}><label>{t("admin.fullName")}<input name="full_name" required maxLength={200} /></label><label>{t("auth.username")}<input name="username" required maxLength={100} /></label><label>{t("admin.temporaryPassword")}<input name="temporary_password" type="password" minLength={12} autoComplete="new-password" required /></label></Dialog>;
  if (!resident) return null;
  if (action === "edit") return <Dialog title={t("admin.editResident")} onClose={onClose} onSubmit={submit} submitLabel={t("admin.saveChanges")} isSubmitting={isSubmitting}><label>{t("admin.fullName")}<input name="full_name" defaultValue={resident.full_name} required /></label><label>{t("auth.username")}<input name="username" defaultValue={resident.username} required /></label></Dialog>;
  if (action === "reset") return <Dialog title={t("admin.resetPassword")} onClose={onClose} onSubmit={submit} submitLabel={t("admin.resetPassword")} isSubmitting={isSubmitting} destructive><Notice tone="info">{t("admin.resetPasswordWarning")}</Notice><label>{t("admin.temporaryPassword")}<input name="temporary_password" type="password" minLength={12} autoComplete="new-password" required /></label></Dialog>;
  if (action === "moveIn") return <Dialog title={t("admin.moveIn")} onClose={onClose} onSubmit={submit} submitLabel={t("admin.moveIn")} isSubmitting={isSubmitting}><Notice tone="info">{t("admin.moveInDate")}</Notice><label>{t("admin.selectRoom")}<select name="room_id" required defaultValue=""><option value="" disabled>{t("admin.selectRoom")}</option>{vacantRooms.map((room) => <option key={room.id} value={room.id}>{room.room_number} ({t("status.vacant")})</option>)}</select></label>{vacantRooms.length === 0 && <Notice>{t("admin.noVacantRooms")}</Notice>}</Dialog>;
  if (action === "unlinkLine") return <Dialog title={`LINE ${t("admin.disconnect")}`} onClose={onClose} onSubmit={submit} submitLabel={t("admin.disconnect")} isSubmitting={isSubmitting} destructive><Notice tone="info">{t("admin.lineDisconnectWarning")}</Notice></Dialog>;
  const isMoveOut = action === "moveOut";
  return <Dialog title={isMoveOut ? t("admin.moveOut") : t("admin.deactivate")} onClose={onClose} onSubmit={submit} submitLabel={isMoveOut ? t("admin.moveOut") : t("admin.deactivate")} isSubmitting={isSubmitting} destructive><Notice tone="info">{isMoveOut ? t("admin.moveOutWarning") : t("admin.deactivateWarning")}</Notice></Dialog>;
}

function successMessage(action: Action, t: (key: string) => string) { return t(`admin.residentAction.${action}`); }
export function formatDate(value: string | null, language = "en") { return value ? formatLocalizedDate(value, language, { dateStyle: "medium", timeStyle: "short" }) : "—"; }
