import { useEffect, useState, type ReactNode } from "react";

import { useTranslation } from "react-i18next";

import { adminApi } from "../api/client";
import type { MaintenanceRequest, ResidentsPage, Room } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Notice } from "../components/Notice";
import { EmptyState, LoadingState } from "../components/PageState";

export function DashboardPage() {
  const { t } = useTranslation();
  const { token } = useAuth();
  const [rooms, setRooms] = useState<Room[] | null>(null);
  const [residents, setResidents] = useState<ResidentsPage | null>(null);
  const [maintenance, setMaintenance] = useState<MaintenanceRequest[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!token) return;
    void Promise.all([adminApi.rooms(token), adminApi.residents(token), adminApi.maintenanceRequests(token)])
      .then(([roomData, residentData, maintenanceData]) => {
        setRooms(roomData);
        setResidents(residentData);
        setMaintenance(maintenanceData);
      })
      .catch(() => setError(t("dashboard.loadError")));
  }, [t, token]);

  if (error) return <><PageTitle title={t("dashboard.title")} /><Notice>{error}</Notice></>;
  if (!rooms || !residents || !maintenance) return <LoadingState />;

  const activeRooms = rooms.filter((room) => room.is_active);
  const occupied = activeRooms.filter((room) => room.occupancy_status === "occupied");
  const inactive = rooms.filter((room) => !room.is_active);
  const activeResidents = residents.items.filter((resident) => resident.is_active).length;
  const occupancy = activeRooms.length ? Math.round((occupied.length / activeRooms.length) * 100) : 0;
  const maintenanceAttention = maintenance.filter((item) => item.status === "open" || item.status === "in_progress").reduce<Record<number, number>>((counts, item) => ({ ...counts, [item.room_id]: (counts[item.room_id] ?? 0) + 1 }), {});
  const needsAttention = inactive.length > 0 || Object.keys(maintenanceAttention).length > 0;

  return <>
    <section className="dashboard-hero">
      <div>
        <p className="eyebrow">{t("dashboard.overview")}</p>
        <h1>{t("dashboard.title")}</h1>
        <p>{t("dashboard.subtitle")}</p>
      </div>
      <div className="capacity-card">
        <span>{t("dashboard.capacity")}</span>
        <strong>{occupancy}%</strong>
        <small>{t("dashboard.capacityDetail", { occupied: occupied.length, total: activeRooms.length })}</small>
      </div>
    </section>
    <section className="stats">
      <Stat label={t("dashboard.activeRooms")} value={activeRooms.length} />
      <Stat label={t("dashboard.occupiedRooms")} value={occupied.length} />
      <Stat label={t("dashboard.vacantRooms")} value={activeRooms.length - occupied.length} />
      <Stat label={t("dashboard.activeResidents")} value={activeResidents} />
    </section>
    <section className="panel dashboard-attention">
      <div className="panel-heading"><div><p className="eyebrow">{t("dashboard.overview")}</p><h2>{t("dashboard.attention")}</h2></div></div>
      {needsAttention ? <ul className="attention-list">{inactive.map((room) => <li key={`inactive-${room.id}`}><strong>{t("resident.room", { number: room.room_number })}</strong><span>{t("dashboard.inactiveRoom")}</span></li>)}{rooms.filter((room) => maintenanceAttention[room.id]).map((room) => <li key={`maintenance-${room.id}`}><strong>{t("resident.room", { number: room.room_number })}</strong><span>{t("dashboard.maintenanceAttention", { count: maintenanceAttention[room.id] })}</span></li>)}</ul> : <EmptyState>{t("dashboard.noInactiveRooms")}</EmptyState>}
    </section>
  </>;
}

export function PageTitle({ title, subtitle, action }: { title: string; subtitle?: string; action?: ReactNode }) {
  return <header className="page-header"><div><h1>{title}</h1>{subtitle && <p>{subtitle}</p>}</div>{action}</header>;
}

function Stat({ label, value }: { label: string; value: number }) {
  return <article className="stat-card"><span>{label}</span><strong>{value}</strong><i aria-hidden="true" /></article>;
}
