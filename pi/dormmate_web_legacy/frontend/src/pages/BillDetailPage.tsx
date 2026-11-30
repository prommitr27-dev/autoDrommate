import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";

import { adminApi } from "../api/client";
import type { Bill, BillingCycle } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Notice } from "../components/Notice";
import { LoadingState } from "../components/PageState";
import { formatDate, formatMoney } from "../i18n";
import { PageTitle } from "./DashboardPage";

const shown = (value: string | null) => value ?? "—";
const issueKeys: Record<string, string> = { missing_resident: "billing.issue.missing_resident", missing_rate: "billing.issue.missing_rate", missing_electricity_meter: "billing.issue.missing_electricity_meter", missing_water_meter: "billing.issue.missing_water_meter", missing_electricity_current_reading: "billing.issue.missing_electricity_current_reading", missing_water_current_reading: "billing.issue.missing_water_current_reading", missing_electricity_previous_reading: "billing.issue.missing_electricity_previous_reading", missing_water_previous_reading: "billing.issue.missing_water_previous_reading", negative_electricity_usage: "billing.issue.negative_electricity_usage", negative_water_usage: "billing.issue.negative_water_usage", electricity_meter_replaced_during_period: "billing.issue.electricity_meter_replaced_during_period", water_meter_replaced_during_period: "billing.issue.water_meter_replaced_during_period" };

export function BillDetailPage() {
  const { t, i18n } = useTranslation(); const { billId } = useParams(); const { token } = useAuth(); const [bill, setBill] = useState<Bill | null>(null); const [cycle, setCycle] = useState<BillingCycle | null>(null); const [error, setError] = useState("");
  useEffect(() => { if (!token || !Number(billId)) return; void adminApi.bill(token, Number(billId)).then(async (data) => { setBill(data); setCycle(await adminApi.billingCycle(token, data.billing_cycle_id)); }).catch(() => setError(t("billing.loadBillError"))); }, [billId, t, token]);
  const money = (value: string | null) => value === null ? "—" : formatMoney(value, i18n.language); const date = (value: string) => formatDate(value, i18n.language, { dateStyle: "medium", timeStyle: "short" });
  if (error) return <><PageTitle title={t("billing.billDetails")} /><Notice>{error}</Notice></>; if (!bill) return <LoadingState />;
  return <><PageTitle title={`${t("billing.billDetails")} · ${bill.room_number_snapshot}`} subtitle={cycle ? `${date(cycle.period_start)} – ${date(cycle.period_end)}` : t("common.loading")} action={<Link className="button secondary" to={`/admin/billing/${bill.billing_cycle_id}`}>{t("billing.backToCycle")}</Link>} /><div className="detail-grid"><section className="panel"><h2>{t("billing.snapshot")}</h2><dl><dt>{t("common.room")}</dt><dd>{bill.room_number_snapshot}</dd><dt>{t("admin.residents")}</dt><dd>{bill.resident_name_snapshot ?? "—"}</dd><dt>{t("billing.billStatus")}</dt><dd>{t(`status.${bill.status}`)}</dd><dt>{t("billing.calculation")}</dt><dd>{t(bill.calculation_status === "ready" ? "billing.ready" : "billing.requiresReview")}</dd></dl></section><section className="panel"><h2>{t("billing.total")}</h2><strong className="bill-total">{money(bill.total_amount)}</strong><dl><dt>{t("billing.roomRent")}</dt><dd>{money(bill.room_rent)}</dd><dt>{t("billing.fixedFees")}</dt><dd>{money(bill.fixed_fees)}</dd></dl></section></div><section className="detail-grid"><Utility title={t("billing.electricity")} data={bill.electricity} /><Utility title={t("billing.water")} data={bill.water} /></section>{bill.issues.length > 0 && <section className="panel"><h2>{t("billing.blockingIssues")}</h2><ul className="issue-list">{bill.issues.map((issue) => <li key={issue.code}>{t(issueKeys[issue.code] ?? "billing.issue.unknown")}</li>)}</ul></section>}</>;
}
function Utility({ title, data }: { title: string; data: Bill["electricity"] }) { const { t, i18n } = useTranslation(); const money = (value: string | null) => value === null ? "—" : formatMoney(value, i18n.language); return <section className="panel"><h2>{title}</h2><dl><dt>{t("billing.previous")}</dt><dd>{shown(data.previous)}</dd><dt>{t("billing.current")}</dt><dd>{shown(data.current)}</dd><dt>{t("billing.usage")}</dt><dd>{shown(data.usage)}</dd><dt>{t("billing.rate")}</dt><dd>{shown(data.rate)}</dd><dt>{t("billing.amount")}</dt><dd>{money(data.amount)}</dd></dl></section>; }
