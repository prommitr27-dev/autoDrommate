export type Role = "admin" | "resident";

export interface CurrentUser {
  id: number;
  username: string;
  full_name: string;
  role: Role;
}

export interface TokenResponse {
  access_token: string;
  token_type: "bearer";
  must_change_password: boolean;
}

export interface RoomReference {
  id: number;
  room_number: string;
}

export interface Resident {
  id: number;
  username: string;
  full_name: string;
  is_active: boolean;
  must_change_password: boolean;
  line_linked?: boolean;
  current_room: RoomReference | null;
  move_in_at: string | null;
}

export interface AssignmentHistory {
  id: number;
  room: RoomReference;
  move_in_at: string;
  move_out_at: string | null;
}

export interface ResidentDetail extends Resident {
  assignment_history: AssignmentHistory[];
}

export interface ResidentsPage {
  items: Resident[];
  page: number;
  page_size: number;
  total: number;
}

export interface Room {
  id: number;
  room_number: string;
  floor: number;
  is_active: boolean;
  monthly_rent: string;
  occupancy_status: "occupied" | "vacant";
  current_resident: Pick<Resident, "id" | "username" | "full_name"> | null;
}

export interface Assignment {
  id: number;
  room_id: number;
  resident_id: number;
  move_in_at: string;
  move_out_at: string | null;
}

export type MeterType = "electricity" | "water";
export type VerificationStatus = "pending" | "approved" | "corrected";

export interface Meter {
  id: number;
  room: { id: number; room_number: string; floor: number };
  type: MeterType;
  serial_number: string | null;
  is_active: boolean;
  installed_at: string | null;
  retired_at: string | null;
  recent_readings?: MeterReading[];
}

export interface MeterReading {
  id: number;
  meter: { id: number; type: MeterType; serial_number: string | null };
  room: { id: number; room_number: string };
  captured_at: string;
  source: "manual" | "robot";
  verification_status: VerificationStatus;
  ocr_value: string | null;
  ocr_confidence: string | null;
  ocr_processing_status: "not_processed" | "processing" | "succeeded" | "failed";
  ocr_engine: string | null;
  ocr_error: string | null;
  verified_value: string | null;
  verified_at: string | null;
  raw_image_available: boolean;
  raw_image_url: string | null;
  cropped_image_url: string | null;
}

export interface MeterReadingsPage { items: MeterReading[]; page: number; page_size: number; total: number; }

export interface BillingRate {
  id: number;
  electricity_rate: string;
  water_rate: string;
  fixed_fees: string;
  effective_from: string;
  effective_to: string | null;
  created_at: string;
}

export type BillingCycleStatus = "draft" | "review" | "finalized";
export type BillStatus = "draft" | "issued";
export type BillCalculationStatus = "ready" | "requires_review";

export interface BillIssue { code: string; message: string; is_blocking: boolean; }
export interface BillUtility { previous: string | null; current: string | null; usage: string | null; rate: string | null; amount: string | null; }
export interface Bill {
  id: number;
  billing_cycle_id: number;
  room_id: number;
  resident_id: number | null;
  room_number_snapshot: string;
  resident_name_snapshot: string | null;
  electricity: BillUtility;
  water: BillUtility;
  room_rent: string;
  fixed_fees: string;
  total_amount: string | null;
  status: BillStatus;
  calculation_status: BillCalculationStatus;
  created_at: string;
  finalized_at: string | null;
  issues: BillIssue[];
}

export interface BillingCycle {
  id: number;
  year: number;
  month: number;
  period_start: string;
  period_end: string;
  status: BillingCycleStatus;
  created_at: string;
  finalized_at: string | null;
  finalized_by: number | null;
  bills?: Bill[];
}

export interface ResidentRoom { room_number: string; floor: number; move_in_at: string; }
export interface ResidentProfile { id: number; username: string; full_name: string; must_change_password: boolean; line_linked: boolean; current_room: ResidentRoom | null; }
export interface ResidentBillUtility { previous: string | null; current: string | null; usage: string | null; rate: string | null; amount: string | null; }
export interface ResidentBill { id: number; year: number; month: number; period_start: string; period_end: string; room_number: string; total_amount: string; electricity_usage: string | null; water_usage: string | null; issued_at: string | null; resident_name?: string | null; electricity?: ResidentBillUtility; water?: ResidentBillUtility; room_rent?: string; fixed_fees?: string; }
export interface UsagePoint { year: number; month: number; period_start: string; electricity_usage: string | null; water_usage: string | null; }
export interface EvidenceReading { reading_id: number; meter_type: "electricity" | "water"; captured_at: string; verified_value: string; image_url: string | null; }
export interface MeterEvidence { electricity: { previous: EvidenceReading | null; current: EvidenceReading | null }; water: { previous: EvidenceReading | null; current: EvidenceReading | null }; }
export interface NotificationDelivery { id: number; bill_id: number; resident_id: number; room_number: string; status: "pending" | "sent" | "failed" | "skipped"; attempted_at: string | null; sent_at: string | null; attempt_count: number; resend_count: number; failure_message: string | null; }
export interface Payment { id: number; bill_id: number; room_number?: string; amount: string; status: "unpaid" | "paid"; method: "promptpay"; paid_at: string | null; confirmed_at: string | null; confirmed_by: number | null; reference_note: string | null; }
export interface ResidentPayment { bill_id: number; total_amount: string; status: "unpaid" | "paid"; paid_at: string | null; qr_available: boolean; }
export type MaintenanceCategory = "plumbing" | "electrical" | "air_conditioning" | "furniture" | "internet" | "other";
export type MaintenanceStatus = "open" | "in_progress" | "resolved" | "cancelled";
export interface MaintenanceRequest { id: number; room_id: number; room_number: string; resident_id: number; resident_name: string; category: MaintenanceCategory; title: string; description: string; status: MaintenanceStatus; admin_note: string | null; created_at: string; updated_at: string; resolved_at: string | null; image_url: string | null; }


export type RobotCaptureStatus = "unassigned" | "submitted" | "discarded";
export interface RobotDeviceStatus { connected: boolean; last_seen: string | null; }
export interface RobotStatus { esp32: RobotDeviceStatus; pi: RobotDeviceStatus; }
export interface RobotCapture {
  id: number;
  pi_ocr_value: string | null;
  pi_ocr_confidence: string | null;
  server_ocr_value: string | null;
  captured_at: string;
  received_at: string;
  status: RobotCaptureStatus;
  image_url: string;
  submitted_reading_id: number | null;
}

/** Pi mission state names from engineering_project/20_SOFTWARE_AGV_PLAN.md §4 (proposal: pi/REQUESTS.md). */
export type MissionState = "INIT" | "READY" | "PERIMETER" | "METER_STOP" | "SWEEP" | "ROW_END" | "OBSTACLE_WAIT" | "STOPPED" | "FAULT" | "DONE";
export interface MissionMeter { index: number; kind: "water" | "electricity"; value: string | null; image_url: string | null; }
export interface MissionStatus {
  state: MissionState | null;
  current_meter: number | null;
  battery_v: number | null;
  fault: string | null;
  meters: MissionMeter[];
  updated_at: string | null;
  pi_connected: boolean;
}
