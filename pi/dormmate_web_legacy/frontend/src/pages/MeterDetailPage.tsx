import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";

import { adminApi } from "../api/client";
import type { Meter } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Dialog } from "../components/Dialog";
import { EmptyState, LoadingState } from "../components/PageState";
import { Notice } from "../components/Notice";
import { StatusBadge } from "../components/StatusBadge";
import { formatDate } from "../i18n";
import { PageTitle } from "./DashboardPage";

export function MeterDetailPage() {
  const { t, i18n } = useTranslation();
  const { token } = useAuth(); const { id } = useParams(); const [meter, setMeter] = useState<Meter | null>(null); const [showUpload, setShowUpload] = useState(false); const [error, setError] = useState(""); const [success, setSuccess] = useState(""); const [isSubmitting, setIsSubmitting] = useState(false);
  const reload = useCallback(async () => { if (!token || !id) return; try { setMeter(await adminApi.meter(token, Number(id))); } catch { setError(t("admin.loadMeterError")); } }, [id, t, token]);
  useEffect(() => { void reload(); }, [reload]);
  async function upload(event: FormEvent<HTMLFormElement>) { event.preventDefault(); if (!token || !meter) return; const form = new FormData(event.currentTarget); const image = form.get("image"); if (!(image instanceof File) || image.size === 0) { setError(t("admin.selectMeterImage")); return; } const captured = String(form.get("captured_at") || ""); setIsSubmitting(true); try { await adminApi.uploadReading(token, meter.id, image, captured ? new Date(captured).toISOString() : undefined); setSuccess(t("admin.readingUploaded")); setShowUpload(false); await reload(); } catch { setError(t("admin.uploadReadingError")); } finally { setIsSubmitting(false); } }
  if (error && !meter) return <><PageTitle title={t("admin.meterDetails")} /><Notice>{error}</Notice></>; if (!meter) return <LoadingState />;
  const date = (value: string | null) => value ? formatDate(value, i18n.language, { dateStyle: "medium", timeStyle: "short" }) : "—";
  return <><PageTitle title={`${t("admin.meterDetails")} · ${meter.room.room_number}`} subtitle={meter.serial_number ? `${t("admin.serialNumber")}: ${meter.serial_number}` : t("admin.noSerialNumber")} action={<Link className="button secondary" to="/admin/meters">{t("admin.backMeters")}</Link>} />{error && <Notice>{error}</Notice>}{success && <Notice tone="success">{success}</Notice>}<section className="detail-grid"><article className="panel"><h2>{t("admin.meterStatus")}</h2><dl><dt>{t("common.room")}</dt><dd>{meter.room.room_number}</dd><dt>{t("admin.meterType")}</dt><dd>{t(`admin.${meter.type}`)}</dd><dt>{t("billing.status")}</dt><dd><StatusBadge active={meter.is_active} labels={[t("status.active"), t("status.retired")]} /></dd><dt>{t("admin.installed")}</dt><dd>{date(meter.installed_at)}</dd><dt>{t("admin.retired")}</dt><dd>{date(meter.retired_at)}</dd></dl></article><article className="panel"><h2>{t("admin.manualReading")}</h2>{meter.is_active ? <button className="button" onClick={() => setShowUpload(true)}>{t("admin.uploadReadingPhoto")}</button> : <><p>{t("admin.retiredMeterHistoryPreserved")}</p><p>{t("admin.retiredMeterNoReadings")}</p></>}</article></section><section className="panel"><h2>{t("admin.readingHistory")}</h2>{meter.recent_readings?.length ? <div className="table-wrap"><table><thead><tr><th>{t("admin.capturedAt")}</th><th>{t("admin.filterStatus")}</th><th>{t("admin.verifiedValue")}</th></tr></thead><tbody>{meter.recent_readings.map((reading) => <tr key={reading.id}><td>{date(reading.captured_at)}</td><td>{t(`status.${reading.verification_status}`)}</td><td>{reading.verified_value ?? t("admin.notEntered")}</td></tr>)}</tbody></table></div> : <EmptyState>{t("admin.noReadings")}</EmptyState>}</section>{showUpload && <Dialog title={t("admin.uploadMeterReading")} onClose={() => setShowUpload(false)} onSubmit={upload} submitLabel={t("admin.uploadForReview")} isSubmitting={isSubmitting}><label>{t("admin.selectImage")}<input name="image" type="file" accept="image/jpeg,image/png,image/webp" required /></label><label>{t("admin.captureDateTimeOptional")}<input name="captured_at" type="datetime-local" /></label><Notice tone="info">{t("admin.supportedImageFormats")}</Notice></Dialog>}</>;
}



