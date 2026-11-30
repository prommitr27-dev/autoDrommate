import type { Assignment, Bill, BillingCycle, BillingRate, CurrentUser, MaintenanceRequest, MaintenanceStatus, Meter, MeterEvidence, MeterReading, MeterReadingsPage, MeterType, NotificationDelivery, Payment, Resident, ResidentBill, ResidentDetail, ResidentPayment, ResidentProfile, ResidentRoom, ResidentsPage, RobotCapture, RobotStatus, Room, TokenResponse, UsagePoint, VerificationStatus } from "./types";

const configuredBaseUrl = import.meta.env.VITE_API_BASE_URL;
// The production/demo SPA is served by FastAPI, whose APIs are mounted under
// /api. Local Vite development can still opt into another base through VITE_API_BASE_URL.
const baseUrl = (configuredBaseUrl || "/api").replace(/\/$/, "");

export class ApiError extends Error {
  constructor(public readonly status: number, message: string) {
    super(message);
    this.name = "ApiError";
  }
}

let onUnauthorized: (() => void) | undefined;

export function setUnauthorizedHandler(handler: (() => void) | undefined) {
  onUnauthorized = handler;
}

function messageFor(payload: unknown, fallback: string) {
  if (typeof payload === "object" && payload !== null && "detail" in payload) {
    const detail = payload.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return detail.map((item) => item.msg ?? "Invalid input").join(". ");
  }
  return fallback;
}

async function request<T>(path: string, options: RequestInit = {}, token?: string): Promise<T> {
  try {
    const response = await fetch(`${baseUrl}${path}`, {
      ...options,
      headers: {
        ...(options.body && !(options.body instanceof FormData) ? { "Content-Type": "application/json" } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...options.headers,
      },
    });
    if (response.status === 204) return undefined as T;
    const payload: unknown = await response.json().catch(() => undefined);
    if (!response.ok) {
      if (response.status === 401) onUnauthorized?.();
      throw new ApiError(response.status, messageFor(payload, `Request failed (${response.status})`));
    }
    return payload as T;
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError(0, "Cannot reach the backend. Check that it is running and the API URL is correct.");
  }
}

export async function authenticatedImage(path: string, token: string): Promise<Blob> {
  try {
    const response = await fetch(`${baseUrl}${path}`, { headers: { Authorization: `Bearer ${token}` } });
    if (!response.ok) {
      if (response.status === 401) onUnauthorized?.();
      throw new ApiError(response.status, "Unable to load meter image.");
    }
    return response.blob();
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError(0, "Unable to load meter image.");
  }
}

export async function authenticatedBlob(path: string, token: string, failureMessage: string): Promise<Blob> {
  try {
    const response = await fetch(`${baseUrl}${path}`, { headers: { Authorization: `Bearer ${token}` } });
    if (!response.ok) {
      if (response.status === 401) onUnauthorized?.();
      const payload: unknown = await response.json().catch(() => undefined);
      throw new ApiError(response.status, messageFor(payload, failureMessage));
    }
    return response.blob();
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError(0, failureMessage);
  }
}

export const authApi = {
  login: (username: string, password: string) =>
    request<TokenResponse>("/auth/login", { method: "POST", body: JSON.stringify({ username, password }) }),
  me: (token: string) => request<CurrentUser>("/auth/me", {}, token),
  changePassword: (token: string, currentPassword: string, newPassword: string) =>
    request<TokenResponse>("/auth/change-password", {
      method: "POST",
      body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
    }, token),
  lineLogin: (idToken: string) => request<TokenResponse | { link_required: true }>("/auth/line", { method: "POST", body: JSON.stringify({ id_token: idToken }) }),
};

export const adminApi = {
  residents: (token: string, page = 1, pageSize = 100) =>
    request<ResidentsPage>(`/admin/residents?page=${page}&page_size=${pageSize}`, {}, token),
  resident: (token: string, id: number) => request<ResidentDetail>(`/admin/residents/${id}`, {}, token),
  createResident: (token: string, input: { username: string; full_name: string; temporary_password: string }) =>
    request<Resident>("/admin/residents", { method: "POST", body: JSON.stringify(input) }, token),
  updateResident: (token: string, id: number, input: Partial<Pick<Resident, "username" | "full_name" | "is_active">>) =>
    request<Resident>(`/admin/residents/${id}`, { method: "PATCH", body: JSON.stringify(input) }, token),
  resetPassword: (token: string, id: number, temporaryPassword: string) =>
    request<void>(`/admin/residents/${id}/reset-password`, { method: "POST", body: JSON.stringify({ temporary_password: temporaryPassword }) }, token),
  deactivate: (token: string, id: number) => request<void>(`/admin/residents/${id}/deactivate`, { method: "POST" }, token),
  unlinkResidentLine: (token: string, id: number) => request<void>(`/admin/residents/${id}/line`, { method: "DELETE" }, token),
  moveIn: (token: string, id: number, roomId: number) =>
    request<Assignment>(`/admin/residents/${id}/move-in`, { method: "POST", body: JSON.stringify({ room_id: roomId }) }, token),
  moveOut: (token: string, id: number) => request<Assignment>(`/admin/residents/${id}/move-out`, { method: "POST", body: "{}" }, token),
  rooms: (token: string) => request<Room[]>("/admin/rooms", {}, token),
  createRoom: (token: string, input: { room_number: string; floor: number; monthly_rent?: string }) =>
    request<Room>("/admin/rooms", { method: "POST", body: JSON.stringify(input) }, token),
  updateRoom: (token: string, id: number, input: Partial<Pick<Room, "room_number" | "floor" | "is_active" | "monthly_rent">>) =>
    request<Room>(`/admin/rooms/${id}`, { method: "PATCH", body: JSON.stringify(input) }, token),
  meters: (token: string, filters: { room_id?: number; type?: MeterType; is_active?: boolean } = {}) => {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => { if (value !== undefined) params.set(key, String(value)); });
    return request<Meter[]>(`/admin/meters${params.size ? `?${params}` : ""}`, {}, token);
  },
  meter: (token: string, id: number) => request<Meter>(`/admin/meters/${id}`, {}, token),
  createMeter: (token: string, input: { room_id: number; type: MeterType; serial_number?: string; installed_at?: string }) =>
    request<Meter>("/admin/meters", { method: "POST", body: JSON.stringify(input) }, token),
  updateMeter: (token: string, id: number, input: { serial_number?: string | null; is_active?: boolean }) =>
    request<Meter>(`/admin/meters/${id}`, { method: "PATCH", body: JSON.stringify(input) }, token),
  uploadReading: (token: string, meterId: number, image: File, capturedAt?: string) => {
    const form = new FormData(); form.set("image", image); if (capturedAt) form.set("captured_at", capturedAt);
    return request<MeterReading>(`/admin/meters/${meterId}/readings`, { method: "POST", body: form }, token);
  },
  readings: (token: string, filters: { room_id?: number; meter_id?: number; meter_type?: MeterType; verification_status?: VerificationStatus } = {}) => {
    const params = new URLSearchParams(); Object.entries(filters).forEach(([key, value]) => { if (value !== undefined) params.set(key, String(value)); });
    return request<MeterReadingsPage>(`/admin/meter-readings${params.size ? `?${params}` : ""}`, {}, token);
  },
  verifyReading: (token: string, id: number, value: string) => request<MeterReading>(`/admin/meter-readings/${id}/verify`, { method: "POST", body: JSON.stringify({ value }) }, token),
  processOcr: (token: string, id: number) => request<MeterReading>(`/admin/meter-readings/${id}/process-ocr`, { method: "POST" }, token),
  ocrStats: (token: string) => request<{ total_processed: number; ocr_succeeded: number; ocr_failed: number; verified_comparable: number; exact_matches: number; corrections_required: number; accuracy_percentage: string | null }>("/admin/meter-readings/ocr-stats", {}, token),
  billingRates: (token: string) => request<BillingRate[]>("/admin/billing-rates", {}, token),
  createBillingRate: (token: string, input: { electricity_rate: string; water_rate: string; fixed_fees: string; effective_from: string; effective_to?: string }) => request<BillingRate>("/admin/billing-rates", { method: "POST", body: JSON.stringify(input) }, token),
  billingCycles: (token: string) => request<BillingCycle[]>("/admin/billing-cycles", {}, token),
  createBillingCycle: (token: string, input: { year: number; month: number; period_start: string; period_end: string }) => request<BillingCycle>("/admin/billing-cycles", { method: "POST", body: JSON.stringify(input) }, token),
  billingCycle: (token: string, id: number) => request<BillingCycle>(`/admin/billing-cycles/${id}`, {}, token),
  generateBillingCycle: (token: string, id: number) => request<BillingCycle>(`/admin/billing-cycles/${id}/generate`, { method: "POST" }, token),
  finalizeBillingCycle: (token: string, id: number) => request<BillingCycle>(`/admin/billing-cycles/${id}/finalize`, { method: "POST" }, token),
  billingCycleBills: (token: string, id: number) => request<Bill[]>(`/admin/billing-cycles/${id}/bills`, {}, token),
  bill: (token: string, id: number) => request<Bill>(`/admin/bills/${id}`, {}, token),
  notifications: (token: string, billingCycleId?: number) => request<NotificationDelivery[]>(`/admin/notifications${billingCycleId ? `?billing_cycle_id=${billingCycleId}` : ""}`, {}, token),
  retryNotification: (token: string, id: number) => request<{ id: number; status: string; failure_message: string | null }>(`/admin/notifications/${id}/retry`, { method: "POST" }, token),
  resendNotification: (token: string, id: number) => request<{ id: number; status: string; attempted_at: string; sent_at: string; attempt_count: number; resend_count: number }>(`/admin/notifications/${id}/resend`, { method: "POST" }, token),
  payments: (token: string, billingCycleId?: number) => request<Payment[]>(`/admin/payments${billingCycleId ? `?billing_cycle_id=${billingCycleId}` : ""}`, {}, token),
  markPaid: (token: string, billId: number, input: { paid_at?: string; reference_note?: string } = {}) => request<Payment>(`/admin/bills/${billId}/mark-paid`, { method: "POST", body: JSON.stringify(input) }, token),
  maintenanceRequests: (token: string, status?: MaintenanceStatus) => request<MaintenanceRequest[]>(`/admin/maintenance${status ? `?status=${status}` : ""}`, {}, token),
  updateMaintenanceRequest: (token: string, id: number, input: { status: MaintenanceStatus; admin_note?: string | null }) => request<MaintenanceRequest>(`/admin/maintenance/${id}`, { method: "PATCH", body: JSON.stringify(input) }, token),
};

export const residentApi = {
  me: (token: string) => request<ResidentProfile>("/resident/me", {}, token),
  room: (token: string) => request<ResidentRoom | null>("/resident/room", {}, token),
  bills: (token: string) => request<ResidentBill[]>("/resident/bills", {}, token),
  bill: (token: string, id: number) => request<ResidentBill>(`/resident/bills/${id}`, {}, token),
  usageHistory: (token: string) => request<UsagePoint[]>("/resident/usage-history", {}, token),
  meterEvidence: (token: string, id: number) => request<MeterEvidence>(`/resident/bills/${id}/meter-evidence`, {}, token),
  payment: (token: string, id: number) => request<ResidentPayment>(`/resident/bills/${id}/payment`, {}, token),
  promptpayQr: (token: string, id: number) => authenticatedBlob(`/resident/bills/${id}/promptpay-qr`, token, "Unable to load the PromptPay QR code."),
  linkLine: (token: string, idToken: string) => request<void>("/resident/line/link", { method: "POST", body: JSON.stringify({ id_token: idToken }) }, token),
  unlinkLine: (token: string) => request<void>("/resident/line", { method: "DELETE" }, token),
  maintenanceRequests: (token: string) => request<MaintenanceRequest[]>("/resident/maintenance", {}, token),
  maintenanceRequest: (token: string, id: number) => request<MaintenanceRequest>(`/resident/maintenance/${id}`, {}, token),
  createMaintenanceRequest: (token: string, input: { category: string; title: string; description: string; image?: File }) => {
    const form = new FormData();
    form.set("category", input.category); form.set("title", input.title); form.set("description", input.description);
    if (input.image) form.set("image", input.image);
    return request<MaintenanceRequest>("/resident/maintenance", { method: "POST", body: form }, token);
  },
};


export const robotApi = {
  status: (token: string) => request<RobotStatus>("/robot/status", {}, token),
  captures: (token: string) => request<RobotCapture[]>("/robot/captures", {}, token),
  command: (token: string, command: string) => request<{ accepted: boolean }>("/robot/esp32/command", { method: "POST", body: JSON.stringify({ command }) }, token),
  takePicture: (token: string) => request<{ accepted: boolean }>("/robot/pi/capture", { method: "POST" }, token),
  submitCapture: (token: string, id: number, room_number: string, meter_type: MeterType) => request<{ capture: RobotCapture; reading_id: number }>(`/robot/captures/${id}/submit`, { method: "POST", body: JSON.stringify({ room_number, meter_type }) }, token),
  discardCapture: (token: string, id: number) => request<RobotCapture>(`/robot/captures/${id}/discard`, { method: "POST" }, token),
  serverOcr: (token: string, id: number) => request<RobotCapture>(`/robot/captures/${id}/server-ocr`, { method: "POST" }, token),
};
