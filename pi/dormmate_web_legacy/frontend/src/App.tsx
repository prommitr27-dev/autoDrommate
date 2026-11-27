import { useEffect } from "react";
import { Navigate, Outlet, Route, Routes } from "react-router-dom";

import { useAuth } from "./auth/AuthContext";
import { AppShell } from "./components/AppShell";
import { LoadingState } from "./components/PageState";
import { ChangePasswordPage } from "./pages/ChangePasswordPage";
import { DashboardPage } from "./pages/DashboardPage";
import { LoginPage } from "./pages/LoginPage";
import { ResidentDetailPage } from "./pages/ResidentDetailPage";
import { ResidentsPage } from "./pages/ResidentsPage";
import { RoomsPage } from "./pages/RoomsPage";
import { MeterDetailPage } from "./pages/MeterDetailPage";
import { MeterReadingsPage } from "./pages/MeterReadingsPage";
import { MetersPage } from "./pages/MetersPage";
import { BillingPage } from "./pages/BillingPage";
import { BillingCycleDetailPage } from "./pages/BillingCycleDetailPage";
import { BillDetailPage } from "./pages/BillDetailPage";
import { ResidentShell } from "./components/ResidentShell";
import { ResidentBillDetailPage, ResidentBillsPage, ResidentHomePage, ResidentMaintenanceDetailPage, ResidentMaintenancePage } from "./pages/ResidentPages";
import { MaintenancePage } from "./pages/MaintenancePage";
import { LineBootstrap } from "./components/LineBootstrap";
import { RobotPage } from "./pages/RobotPage";

function ProtectedAdmin() {
  const { token, user, isLoading, passwordChangeRequired } = useAuth();
  if (isLoading) return <LoadingState />;
  if (!token) return <Navigate to="/login" replace />;
  if (passwordChangeRequired) return <Navigate to="/change-password" replace />;
  if (!user || user.role !== "admin") return <Navigate to="/login" replace />;
  return <Outlet />;
}

function ProtectedResident() {
  const { token, user, isLoading, passwordChangeRequired } = useAuth();
  if (isLoading) return <LoadingState />;
  if (!token) return <Navigate to="/login" replace />;
  if (passwordChangeRequired) return <Navigate to="/change-password" replace />;
  if (!user || user.role !== "resident") return <Navigate to="/admin" replace />;
  return <Outlet />;
}

function RoleHome() { const { user } = useAuth(); return <Navigate to={user?.role === "resident" ? "/resident" : "/admin"} replace />; }

export default function App() {
  useEffect(() => { document.title = "DormMate"; }, []);
  return <LineBootstrap><Routes><Route path="/login" element={<LoginPage />} /><Route path="/change-password" element={<ChangePasswordPage />} /><Route element={<ProtectedAdmin />}><Route path="/admin" element={<AppShell />}><Route index element={<DashboardPage />} /><Route path="rooms" element={<RoomsPage />} /><Route path="residents" element={<ResidentsPage />} /><Route path="residents/:id" element={<ResidentDetailPage />} /><Route path="meters" element={<MetersPage />} /><Route path="meters/:id" element={<MeterDetailPage />} /><Route path="meter-readings" element={<MeterReadingsPage />} /><Route path="billing" element={<BillingPage />} /><Route path="billing/:cycleId" element={<BillingCycleDetailPage />} /><Route path="bills/:billId" element={<BillDetailPage />} /><Route path="maintenance" element={<MaintenancePage />} /><Route path="robot" element={<RobotPage />} /></Route></Route><Route element={<ProtectedResident />}><Route path="/resident" element={<ResidentShell />}><Route index element={<ResidentHomePage />} /><Route path="bills" element={<ResidentBillsPage />} /><Route path="bills/:billId" element={<ResidentBillDetailPage />} /><Route path="maintenance" element={<ResidentMaintenancePage />} /><Route path="maintenance/:requestId" element={<ResidentMaintenanceDetailPage />} /></Route></Route><Route path="/" element={<RoleHome />} /><Route path="*" element={<RoleHome />} /></Routes></LineBootstrap>;
}
