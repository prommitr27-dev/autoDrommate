import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { ApiError, adminApi } from "../api/client";
import type { ResidentDetail } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Notice } from "../components/Notice";
import { LoadingState } from "../components/PageState";
import { StatusBadge } from "../components/StatusBadge";
import { PageTitle } from "./DashboardPage";
import { formatDate } from "./ResidentsPage";
import { useTranslation } from "react-i18next";

export function ResidentDetailPage() {
  const { t, i18n } = useTranslation();
  const { token } = useAuth(); const { id } = useParams(); const [resident, setResident] = useState<ResidentDetail | null>(null); const [error, setError] = useState("");
  const load = useCallback(async () => { if (!token || !id) return; try { setResident(await adminApi.resident(token, Number(id))); } catch (caught) { setError(caught instanceof ApiError ? caught.message : t("admin.loadResidentsError")); } }, [id, t, token]);
  useEffect(() => { void load(); }, [load]);
  if (error) return <><PageTitle title={t("admin.residentDetails")} /><Notice>{error}</Notice><Link className="text-button" to="/admin/residents">{t("admin.backResidents")}</Link></>;
  if (!resident) return <LoadingState />;
  return <><PageTitle title={resident.full_name} subtitle={`@${resident.username}`} action={<Link className="button secondary" to="/admin/residents">{t("admin.backResidents")}</Link>} /><section className="detail-grid"><article className="panel"><h2>{t("admin.accountInformation")}</h2><dl><dt>{t("admin.accountStatus")}</dt><dd><StatusBadge active={resident.is_active} /></dd><dt>{t("auth.password")}</dt><dd>{resident.must_change_password ? t("admin.changeRequired") : t("admin.current")}</dd><dt>{t("admin.lineAccount")}</dt><dd>{resident.line_linked ? t("admin.connected") : t("admin.notConnected")}</dd></dl></article><article className="panel"><h2>{t("admin.currentRoom")}</h2>{resident.current_room ? <dl><dt>{t("common.room")}</dt><dd>{resident.current_room.room_number}</dd><dt>{t("admin.moveInDate")}</dt><dd>{formatDate(resident.move_in_at, i18n.language)}</dd></dl> : <p>{t("admin.noCurrentRoom")}</p>}</article></section><section className="panel"><h2>{t("admin.occupancyHistory")}</h2>{resident.assignment_history.length ? <div className="table-wrap"><table><thead><tr><th>{t("common.room")}</th><th>{t("admin.moveIn")}</th><th>{t("admin.moveOut")}</th></tr></thead><tbody>{[...resident.assignment_history].reverse().map((assignment) => <tr key={assignment.id}><td>{assignment.room.room_number}</td><td>{formatDate(assignment.move_in_at, i18n.language)}</td><td>{formatDate(assignment.move_out_at, i18n.language)}</td></tr>)}</tbody></table></div> : <p>{t("admin.noOccupancyHistory")}</p>}</section></>;
}
