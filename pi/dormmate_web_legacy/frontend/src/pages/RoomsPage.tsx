import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { adminApi } from "../api/client";
import type { Room } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Dialog } from "../components/Dialog";
import { Notice } from "../components/Notice";
import { EmptyState, LoadingState } from "../components/PageState";
import { StatusBadge } from "../components/StatusBadge";
import { PageTitle } from "./DashboardPage";
import { useTranslation } from "react-i18next";
import { formatMoney } from "../i18n";

type RoomDraft = { room_number: string; floor: string; monthly_rent: string };
const blankRoom: RoomDraft = { room_number: "", floor: "1", monthly_rent: "0.00" };

export function RoomsPage() {
  const { t, i18n } = useTranslation();
  const { token } = useAuth();
  const [rooms, setRooms] = useState<Room[] | null>(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [dialog, setDialog] = useState<"create" | Room | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const loadRooms = useCallback(async () => { if (!token) return; try { setError(""); setRooms(await adminApi.rooms(token)); } catch { setError(t("admin.loadRoomsError")); } }, [t, token]);
  useEffect(() => { void loadRooms(); }, [loadRooms]);
  async function saveRoom(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!token || !dialog) return;
    const form = new FormData(event.currentTarget); const input = { room_number: String(form.get("room_number") ?? ""), floor: Number(form.get("floor")), monthly_rent: String(form.get("monthly_rent") ?? "0") };
    setIsSubmitting(true); setError("");
    try { if (dialog === "create") await adminApi.createRoom(token, input); else await adminApi.updateRoom(token, dialog.id, input); setSuccess(t(dialog === "create" ? "admin.roomCreated" : "admin.roomUpdated")); setDialog(null); await loadRooms(); } catch { setError(t("admin.saveRoomError")); } finally { setIsSubmitting(false); }
  }
  async function toggle(room: Room) { if (!token) return; setError(""); try { await adminApi.updateRoom(token, room.id, { is_active: !room.is_active }); setSuccess(t(room.is_active ? "admin.roomDisabled" : "admin.roomEnabled", { room: room.room_number })); await loadRooms(); } catch { setError(t("admin.updateRoomError")); } }
  return <><PageTitle title={t("admin.rooms")} action={<button className="button" onClick={() => setDialog("create")}>{t("admin.addRoom")}</button>} />{error && <Notice>{error}</Notice>}{success && <Notice tone="success">{success}</Notice>}{!rooms ? <LoadingState /> : rooms.length === 0 ? <EmptyState>{t("admin.noRooms")}</EmptyState> : <div className="table-wrap"><table><thead><tr><th>{t("common.room")}</th><th>{t("admin.floor")}</th><th>{t("admin.monthlyRent")}</th><th>{t("billing.status")}</th><th>{t("admin.occupancy")}</th><th>{t("admin.currentResident")}</th><th /></tr></thead><tbody>{rooms.map((room) => <tr key={room.id}><td><strong>{room.room_number}</strong></td><td>{room.floor}</td><td>{formatMoney(room.monthly_rent, i18n.language)}</td><td><StatusBadge active={room.is_active} /></td><td><span className={`occupancy ${room.occupancy_status}`}>{t(`status.${room.occupancy_status}`)}</span></td><td>{room.current_resident ? <Link to={`/admin/residents/${room.current_resident.id}`}>{room.current_resident.full_name}</Link> : "—"}</td><td className="row-actions"><button className="text-button" onClick={() => setDialog(room)}>{t("admin.edit")}</button><button className="text-button" onClick={() => void toggle(room)}>{room.is_active ? t("admin.disable") : t("admin.enable")}</button></td></tr>)}</tbody></table></div>}{dialog && <RoomDialog room={dialog === "create" ? undefined : dialog} onClose={() => setDialog(null)} onSubmit={saveRoom} isSubmitting={isSubmitting} />}</>;
}

function RoomDialog({ room, onClose, onSubmit, isSubmitting }: { room?: Room; onClose: () => void; onSubmit: (event: FormEvent<HTMLFormElement>) => void; isSubmitting: boolean }) {
  const { t } = useTranslation();
  const draft = room ? { room_number: room.room_number, floor: String(room.floor), monthly_rent: room.monthly_rent } : blankRoom;
  return <Dialog title={room ? t("admin.editRoom") : t("admin.addRoom")} onClose={onClose} onSubmit={onSubmit} submitLabel={room ? t("admin.saveChanges") : t("admin.createRoom")} isSubmitting={isSubmitting}><label>{t("admin.roomNumber")}<input name="room_number" defaultValue={draft.room_number} required maxLength={50} /></label><label>{t("admin.floor")}<input name="floor" type="number" defaultValue={draft.floor} required /></label><label>{t("admin.monthlyRent")}<input name="monthly_rent" type="number" min="0" step="0.01" defaultValue={draft.monthly_rent} required /></label></Dialog>;
}



