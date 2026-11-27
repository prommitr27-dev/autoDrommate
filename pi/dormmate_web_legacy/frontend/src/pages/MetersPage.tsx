import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";

import { adminApi } from "../api/client";
import type { Meter, Room } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Dialog } from "../components/Dialog";
import { EmptyState, LoadingState } from "../components/PageState";
import { Notice } from "../components/Notice";
import { StatusBadge } from "../components/StatusBadge";
import { formatDate } from "../i18n";
import { PageTitle } from "./DashboardPage";

export function MetersPage() {
  const { t, i18n } = useTranslation();
  const { token } = useAuth();
  const [meters, setMeters] = useState<Meter[] | null>(null);
  const [rooms, setRooms] = useState<Room[]>([]);
  const [dialog, setDialog] = useState<"create" | Meter | null>(null);
  const [retiring, setRetiring] = useState<Meter | null>(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const reload = useCallback(async () => {
    if (!token) return;
    try {
      setError("");
      const [meterData, roomData] = await Promise.all([adminApi.meters(token), adminApi.rooms(token)]);
      setMeters(meterData);
      setRooms(roomData);
    } catch {
      setError(t("admin.loadMetersError"));
    }
  }, [t, token]);

  useEffect(() => { void reload(); }, [reload]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || !dialog) return;
    const form = new FormData(event.currentTarget);
    setIsSubmitting(true);
    try {
      if (dialog === "create") {
        await adminApi.createMeter(token, {
          room_id: Number(form.get("room_id")),
          type: String(form.get("type")) as "electricity" | "water",
          serial_number: String(form.get("serial_number") || "") || undefined,
        });
      } else {
        await adminApi.updateMeter(token, dialog.id, {
          serial_number: String(form.get("serial_number") || "") || null,
        });
      }
      setSuccess(t(dialog === "create" ? "admin.meterCreated" : "admin.meterUpdated"));
      setDialog(null);
      await reload();
    } catch {
      setError(t("admin.saveMeterError"));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function retire() {
    if (!token || !retiring) return;
    setIsSubmitting(true);
    try {
      await adminApi.updateMeter(token, retiring.id, { is_active: false });
      setSuccess(t("admin.meterRetired"));
      setRetiring(null);
      await reload();
    } catch {
      setError(t("admin.retireMeterError"));
    } finally {
      setIsSubmitting(false);
    }
  }

  const availableRooms = rooms.filter((room) => room.is_active);
  return <>
    <PageTitle title={t("admin.meters")} action={<button className="button" onClick={() => setDialog("create")}>{t("admin.addMeter")}</button>} />
    {error && <Notice>{error}</Notice>}
    {success && <Notice tone="success">{success}</Notice>}
    {meters === null ? <LoadingState /> : meters.length === 0 ? <EmptyState>{t("admin.noMeters")}</EmptyState> : <>
      <div className="table-wrap"><table><thead><tr><th>{t("common.room")}</th><th>{t("admin.meterType")}</th><th>{t("admin.serialNumber")}</th><th>{t("billing.status")}</th><th>{t("admin.latestReading")}</th><th>{t("admin.lastCaptured")}</th><th /></tr></thead><tbody>{meters.map((meter) => {
        const latest = meter.recent_readings?.[0];
        return <tr key={meter.id}><td>{meter.room.room_number}</td><td>{t(`admin.${meter.type}`)}</td><td>{meter.serial_number ?? "—"}</td><td><StatusBadge active={meter.is_active} labels={[t("status.active"), t("status.retired")]} />{!meter.is_active && <small>{t("admin.retiredMeterHistoryPreserved")}</small>}</td><td>{latest?.verified_value ?? t("admin.noReading")}</td><td>{latest ? formatDate(latest.captured_at, i18n.language, { dateStyle: "medium", timeStyle: "short" }) : "—"}</td><td className="row-actions"><Link className="text-button" to={`/admin/meters/${meter.id}`}>{t("admin.view")}</Link><button className="text-button" onClick={() => setDialog(meter)}>{t("admin.edit")}</button>{meter.is_active && <button className="text-button danger-text" onClick={() => setRetiring(meter)}>{t("admin.retireMeter")}</button>}</td></tr>;
      })}</tbody></table></div>
      <p className="meter-retirement-helper">{t("admin.retireMeterHelper")}</p>
    </>}
    {dialog && <MeterDialog meter={dialog === "create" ? undefined : dialog} rooms={availableRooms} onClose={() => setDialog(null)} onSubmit={submit} isSubmitting={isSubmitting} />}
    {retiring && <Dialog title={t("admin.retireMeter")} onClose={() => setRetiring(null)} onSubmit={(event) => { event.preventDefault(); void retire(); }} submitLabel={t("admin.retireMeter")} isSubmitting={isSubmitting} destructive><Notice tone="info">{t("admin.retireMeterWarning")}</Notice></Dialog>}
  </>;
}

function MeterDialog({ meter, rooms, onClose, onSubmit, isSubmitting }: { meter?: Meter; rooms: Room[]; onClose: () => void; onSubmit: (event: FormEvent<HTMLFormElement>) => void; isSubmitting: boolean }) {
  const { t } = useTranslation();
  return <Dialog title={t(meter ? "admin.editMeter" : "admin.createMeter")} onClose={onClose} onSubmit={onSubmit} submitLabel={t(meter ? "admin.saveChanges" : "admin.createMeter")} isSubmitting={isSubmitting}><label>{t("common.room")}{meter ? <input value={meter.room.room_number} disabled /> : <select name="room_id" required defaultValue=""><option value="" disabled>{t("admin.selectRoom")}</option>{rooms.map((room) => <option key={room.id} value={room.id}>{room.room_number} · {t("admin.floor")} {room.floor}</option>)}</select>}</label>{!meter && <label>{t("admin.meterType")}<select name="type" defaultValue="electricity"><option value="electricity">{t("admin.electricity")}</option><option value="water">{t("admin.water")}</option></select></label>}<label>{t("admin.serialNumber")}<input name="serial_number" defaultValue={meter?.serial_number ?? ""} maxLength={100} /></label></Dialog>;
}
