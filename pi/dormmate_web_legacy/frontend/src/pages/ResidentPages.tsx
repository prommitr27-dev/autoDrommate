import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";

import { residentApi } from "../api/client";
import type { EvidenceReading, MaintenanceCategory, MaintenanceRequest, MeterEvidence, ResidentBill, ResidentPayment, ResidentProfile, UsagePoint } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { ProtectedImage } from "../components/ProtectedImage";
import { Notice } from "../components/Notice";
import { EmptyState, LoadingState } from "../components/PageState";
import { Dialog } from "../components/Dialog";
import { formatDate, formatMoney } from "../i18n";

export function ResidentHomePage() {
  const { t, i18n } = useTranslation(); const { token, lineIdToken } = useAuth(); const [profile, setProfile] = useState<ResidentProfile | null>(null); const [bills, setBills] = useState<ResidentBill[] | null>(null); const [history, setHistory] = useState<UsagePoint[] | null>(null); const [error, setError] = useState(""); const [confirm, setConfirm] = useState(false); const [success, setSuccess] = useState("");
  useEffect(() => { if (!token) return; void Promise.all([residentApi.me(token), residentApi.bills(token), residentApi.usageHistory(token)]).then(([p, b, h]) => { setProfile(p); setBills(b); setHistory(h); }).catch(() => setError(t("resident.networkError"))); }, [t, token]);
  async function disconnect() { if (!token) return; try { await residentApi.unlinkLine(token); setProfile((current) => current ? { ...current, line_linked: false } : current); setConfirm(false); setSuccess(t("resident.disconnectSuccess")); } catch { setError(t("resident.disconnectError")); } }
  if (error) return <Notice>{error}</Notice>; if (!profile || !bills || !history) return <LoadingState />; const latest = bills[0]; const money = (value: string | null | undefined) => formatMoney(value, i18n.language); const label = (year: number, month: number) => formatDate(new Date(year, month - 1), i18n.language, { month: "long", year: "numeric" });
  return <><h1>{t("resident.hello", { name: profile.full_name })}</h1>{success && <Notice tone="success">{success}</Notice>}<section className="resident-card"><h2>{t("resident.myRoom")}</h2>{profile.current_room ? <><strong>{t("resident.room", { number: profile.current_room.room_number })}</strong><p>{t("resident.floor", { floor: profile.current_room.floor })}</p></> : <p>{t("resident.noRoom")}</p>}</section><section className="resident-card"><h2>{t("resident.lineAccount")}</h2>{profile.line_linked ? <><p>{t("resident.connected")}</p><button className="button secondary" onClick={() => setConfirm(true)}>{t("resident.disconnect")}</button></> : <p>{lineIdToken ? t("resident.connected") : t("resident.notConnected")}</p>}</section><section className="resident-card"><h2>{t("resident.latestBill")}</h2>{latest ? <><strong className="bill-total">{money(latest.total_amount)}</strong><p>{label(latest.year, latest.month)} · {t("resident.room", { number: latest.room_number })}</p><p>{t("resident.electricityUsage")}: {latest.electricity_usage ?? "—"} · {t("resident.waterUsage")}: {latest.water_usage ?? "—"}</p><Link className="button" to={`/resident/bills/${latest.id}`}>{t("resident.viewBill")}</Link></> : <EmptyState>{t("resident.noBills")}</EmptyState>}</section><section className="resident-card"><h2>{t("resident.usageHistory")}</h2><UsageChart data={history} /></section>{confirm && <Dialog title={t("resident.disconnect")} onClose={() => setConfirm(false)} onSubmit={(event) => { event.preventDefault(); void disconnect(); }} submitLabel={t("resident.disconnect")} destructive><Notice tone="info">{t("resident.disconnectWarning")}</Notice></Dialog>}</>;
}

export function ResidentBillsPage() { const { t, i18n } = useTranslation(); const { token } = useAuth(); const [bills, setBills] = useState<ResidentBill[] | null>(null); const [error, setError] = useState(""); useEffect(() => { if (token) void residentApi.bills(token).then(setBills).catch(() => setError(t("resident.loadBillsError"))); }, [t, token]); if (error) return <Notice>{error}</Notice>; if (!bills) return <LoadingState />; const label = (year: number, month: number) => formatDate(new Date(year, month - 1), i18n.language, { month: "long", year: "numeric" }); return <><h1>{t("resident.bills")}</h1>{bills.length === 0 ? <EmptyState>{t("resident.noBills")}</EmptyState> : <div className="resident-list">{bills.map((bill) => <Link className="resident-card" key={bill.id} to={`/resident/bills/${bill.id}`}><strong>{label(bill.year, bill.month)}</strong><span>{t("resident.room", { number: bill.room_number })}</span><span>{t("resident.electricityUsage")}: {bill.electricity_usage ?? "—"} · {t("resident.waterUsage")}: {bill.water_usage ?? "—"}</span><strong>{formatMoney(bill.total_amount, i18n.language)}</strong></Link>)}</div>}</>; }

export function ResidentBillDetailPage() { const { t, i18n } = useTranslation(); const { billId } = useParams(); const { token } = useAuth(); const [bill, setBill] = useState<ResidentBill | null>(null); const [payment, setPayment] = useState<ResidentPayment | null>(null); const [qrUrl, setQrUrl] = useState<string | null>(null); const [evidence, setEvidence] = useState<MeterEvidence | null>(null); const [error, setError] = useState(""); const money = (value: string | null | undefined) => formatMoney(value, i18n.language); const date = (value: string) => formatDate(value, i18n.language, { dateStyle: "medium", timeStyle: "short" }); useEffect(() => { if (!token || !Number(billId)) return; void Promise.all([residentApi.bill(token, Number(billId)), residentApi.payment(token, Number(billId))]).then(([loadedBill, loadedPayment]) => { setBill(loadedBill); setPayment(loadedPayment); }).catch(() => setError(t("resident.loadBillError"))); }, [billId, t, token]); async function loadQr() { if (!token || !bill) return; try { const image = await residentApi.promptpayQr(token, bill.id); setQrUrl(URL.createObjectURL(image)); } catch { setError(t("resident.loadQrError")); } } async function loadEvidence() { if (!token || !bill) return; try { setEvidence(await residentApi.meterEvidence(token, bill.id)); } catch { setError(t("resident.loadEvidenceError")); } } if (error) return <Notice>{error}</Notice>; if (!bill || !payment) return <LoadingState />; const period = formatDate(new Date(bill.year, bill.month - 1), i18n.language, { month: "long", year: "numeric" }); return <><Link to="/resident/bills">← {t("resident.bills")}</Link><h1>{t("resident.billDetails")}</h1><p>{t("resident.billingPeriod")}: {period}</p><p>{t("resident.room", { number: bill.room_number })}</p><section className="resident-card"><Utility title={t("billing.electricity")} value={bill.electricity} /><Utility title={t("billing.water")} value={bill.water} /><hr /><p>{t("billing.roomRent")} {money(bill.room_rent)} · {t("billing.fixedFees")} {money(bill.fixed_fees)}</p><strong className="bill-total">{money(bill.total_amount)}</strong></section><section className="resident-card"><h2>{t("billing.payment")}</h2>{payment.status === "paid" ? <><strong className="bill-total">{t("billing.paid")}</strong><p>{t("resident.amountPaid")}: {money(payment.total_amount)}</p><p>{t("resident.paidAt")}: {payment.paid_at ? date(payment.paid_at) : "—"}</p></> : <><p>{t("resident.totalDue")}</p><strong className="bill-total">{money(payment.total_amount)}</strong><p>{t("resident.status")}: <strong>{t("billing.unpaid")}</strong></p>{payment.qr_available ? <><p>{t("resident.scanPromptPay")}</p>{qrUrl ? <img className="promptpay-qr" src={qrUrl} alt={t("resident.promptPayQr")} /> : <button className="button" onClick={() => void loadQr()}>{t("resident.showQr")}</button>}</> : <p>{t("resident.promptPayUnavailable")}</p>}<p>{t("resident.paymentConfirmedByDorm")}</p></>}</section><button className="button secondary" onClick={() => void loadEvidence()}>{t("resident.viewEvidence")}</button>{evidence && <Evidence evidence={evidence} token={token ?? ""} date={date} />}</>; }
function Utility({ title, value }: { title: string; value: ResidentBill["electricity"] }) { const { t, i18n } = useTranslation(); const money = (amount: string | null | undefined) => formatMoney(amount, i18n.language); return <div className="utility"><h2>{title}</h2><p>{t("resident.previousReading")}: {value?.previous ?? "—"}<br />{t("resident.currentReading")}: {value?.current ?? "—"}<br />{t("billing.usage")}: {value?.usage ?? "—"} {t("resident.units")}</p><p>{t("billing.rate")}: {value?.rate ?? "—"}<br /><strong>{money(value?.amount)}</strong></p></div>; }
function Evidence({ evidence, token, date }: { evidence: MeterEvidence; token: string; date: (value: string) => string }) { const { t } = useTranslation(); return <section className="resident-card"><h2>{t("resident.meterEvidence")}</h2><EvidencePair title={t("resident.electricityMeter")} previous={evidence.electricity.previous} current={evidence.electricity.current} token={token} date={date} /><EvidencePair title={t("resident.waterMeter")} previous={evidence.water.previous} current={evidence.water.current} token={token} date={date} /></section>; }
function EvidencePair({ title, previous, current, token, date }: { title: string; previous: EvidenceReading | null; current: EvidenceReading | null; token: string; date: (value: string) => string }) { const { t } = useTranslation(); const readings: { name: string; reading: EvidenceReading | null }[] = [{ name: t("resident.previousReading"), reading: previous }, { name: t("resident.currentReading"), reading: current }]; return <div className="evidence"><h3>{title}</h3>{readings.map(({ name, reading }) => <div key={name}><strong>{name}</strong>{reading ? <><span>{t("resident.verifiedValue")}: {reading.verified_value} · {t("resident.capturedAt")}: {date(reading.captured_at)}</span>{reading.image_url ? <ProtectedImage path={reading.image_url} token={token} alt={`${title} ${name}`} unavailableLabel={t("resident.imageUnavailable")} /> : <span>{t("resident.imageUnavailable")}</span>}</> : <span>{t("resident.noEvidence")}</span>}</div>)}</div>; }
function UsageChart({ data }: { data: UsagePoint[] }) { const { t } = useTranslation(); if (data.length === 0) return <EmptyState>{t("resident.usageNoData")}</EmptyState>; const maximum = Math.max(1, ...data.flatMap((point) => [Number(point.electricity_usage ?? 0), Number(point.water_usage ?? 0)])); return <div className="usage-chart">{data.map((point) => <div key={`${point.year}-${point.month}`}><div className="bars"><i style={{ height: `${(Number(point.electricity_usage ?? 0) / maximum) * 100}%` }} title={t("billing.electricity")} /><i className="water" style={{ height: `${(Number(point.water_usage ?? 0) / maximum) * 100}%` }} title={t("billing.water")} /></div><small>{point.month}/{String(point.year).slice(-2)}</small></div>)}</div>; }

const categories: MaintenanceCategory[] = [
  "plumbing",
  "electrical",
  "air_conditioning",
  "furniture",
  "internet",
  "other",
];

export function ResidentMaintenancePage() {
  const { t, i18n } = useTranslation();
  const { token } = useAuth();
  const [items, setItems] = useState<MaintenanceRequest[] | null>(null);
  const [error, setError] = useState("");
  const [historyError, setHistoryError] = useState("");
  const [success, setSuccess] = useState("");
  const [busy, setBusy] = useState(false);
  const submitting = useRef(false);

  useEffect(() => {
    if (!token) return;
    void residentApi.maintenanceRequests(token)
      .then(setItems)
      .catch(() => setError(t("maintenance.loadError")));
  }, [t, token]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || submitting.current) return;
    const formElement = event.currentTarget;
    const form = new FormData(formElement);
    const image = form.get("image");
    submitting.current = true;
    setBusy(true);
    setError("");
    setHistoryError("");

    let created: MaintenanceRequest;
    try {
      created = await residentApi.createMaintenanceRequest(token, {
        category: String(form.get("category")),
        title: String(form.get("title")),
        description: String(form.get("description")),
        image: image instanceof File && image.size ? image : undefined,
      });
    } catch {
      setError(t("maintenance.createError"));
      submitting.current = false;
      setBusy(false);
      return;
    }

    formElement.reset();
    setSuccess(t("maintenance.createdSuccess"));
    setItems((current) => [created, ...(current ?? []).filter((item) => item.id !== created.id)]);

    try {
      setItems(await residentApi.maintenanceRequests(token));
    } catch {
      setHistoryError(t("maintenance.historyRefreshError"));
    } finally {
      submitting.current = false;
      setBusy(false);
    }
  }

  return <>
    <h1>{t("maintenance.residentTitle")}</h1>
    <p>{t("maintenance.residentSubtitle")}</p>
    {error && <Notice>{error}</Notice>}
    {success && <Notice tone="success">{success}</Notice>}
    {historyError && <Notice tone="info">{historyError}</Notice>}
    <form className="panel form-stack" onSubmit={submit}>
      <label>{t("maintenance.category")}<select name="category">{categories.map((value) => <option key={value} value={value}>{t(`maintenance.category.${value}`)}</option>)}</select></label>
      <label>{t("maintenance.title")}<input name="title" required maxLength={200} /></label>
      <label>{t("maintenance.description")}<textarea name="description" required maxLength={4000} /></label>
      <label>{t("maintenance.optionalImage")}<input name="image" type="file" accept="image/jpeg,image/png,image/webp" /></label>
      <p className="helper">{t("maintenance.currentRoomOnly")}</p>
      <button className="button" disabled={busy}>{busy ? t("common.saving") : t("maintenance.submit")}</button>
    </form>
    {!items ? <LoadingState /> : items.length === 0 ? <EmptyState>{t("maintenance.noResidentRequests")}</EmptyState> : <section className="resident-list">
      <h2>{t("maintenance.history")}</h2>
      {items.map((item) => <Link key={item.id} className="resident-card" to={`/resident/maintenance/${item.id}`}>
        <strong>{item.title}</strong>
        <span>{t(`maintenance.category.${item.category}`)} · {t(`maintenance.status.${item.status}`)}</span>
        <small>{formatDate(item.created_at, i18n.language, { dateStyle: "medium" })}</small>
      </Link>)}
    </section>}
  </>;
}
export function ResidentMaintenanceDetailPage() { const { t, i18n } = useTranslation(); const { token } = useAuth(); const { requestId } = useParams(); const [item, setItem] = useState<MaintenanceRequest | null>(null); const [error, setError] = useState(""); useEffect(() => { if (token && Number(requestId)) void residentApi.maintenanceRequest(token, Number(requestId)).then(setItem).catch(() => setError(t("maintenance.loadError"))); }, [requestId, t, token]); if (error) return <Notice>{error}</Notice>; if (!item) return <LoadingState />; return <><Link to="/resident/maintenance">← {t("maintenance.residentTitle")}</Link><h1>{item.title}</h1><section className="resident-card"><p>{t(`maintenance.category.${item.category}`)} · <strong>{t(`maintenance.status.${item.status}`)}</strong></p><p>{t("maintenance.room")}: {item.room_number}</p><p>{item.description}</p><p>{t("maintenance.created")}: {formatDate(item.created_at, i18n.language, { dateStyle: "medium", timeStyle: "short" })}</p>{item.admin_note && <><h2>{t("maintenance.adminNote")}</h2><p>{item.admin_note}</p></>}{item.image_url && <ProtectedImage path={item.image_url} token={token ?? ""} alt={t("maintenance.uploadedImage")} unavailableLabel={t("maintenance.imageUnavailable")} />}</section></>; }
