// Types mirroring the backend Pydantic models

export type Orientation = "north" | "south" | "east" | "west";

export interface TerrainInput {
  width: number;
  depth: number;
  orientation: Orientation;
}

export interface HouseInput {
  bedrooms: number;
  suites: number;
  bathrooms: number;
  has_living_room: boolean;
  has_dining_room: boolean;
  has_kitchen: boolean;
  has_laundry: boolean;
  has_office: boolean;
  has_balcony: boolean;
  has_terrace: boolean;
  has_storage: boolean;
  garage_spaces: number;
  extra_notes: string | null;
}

export interface SetbackInput {
  front: number;
  back: number;
  left: number;
  right: number;
}

export interface GenerationRequest {
  terrain: TerrainInput;
  house: HouseInput;
  setbacks: SetbackInput;
  base_plan_id?: string | null;
}

export interface Room {
  name: string;
  room_type: string;
  x: number;
  y: number;
  width: number;
  height: number;
  area?: number; // computed on frontend if needed
}

export interface ArchitecturalElement {
  id: string;
  category: "door" | "window" | "fixture";
  subtype: string;
  room_name: string;
  x: number;
  y: number;
  width: number;
  height: number;
  wall?: "north" | "south" | "east" | "west" | null;
  rotation?: number;
  swing?: "cw" | "ccw" | null;
  opens_inward?: boolean | null;
}

export type ValidationSeverity = "PASS" | "WARN" | "FAIL";

export interface ValidationCheck {
  check_id: string;
  category: string;
  description: string;
  severity: ValidationSeverity;
  detail?: string | null;
}

export interface ValidationReport {
  checks: ValidationCheck[];
  has_blockers: boolean;
  fail_count: number;
  warning_count: number;
  pass_count: number;
}

export interface FloorPlan {
  id: string;
  variation: "compact" | "standard" | "spacious";
  variation_description: string;
  rooms: Room[];
  elements: ArchitecturalElement[];
  total_area: number;
  usable_area: number;
  terrain_width: number;
  terrain_depth: number;
  png_base64: string;
  warnings: string[];
  validation?: ValidationReport | null;
}

export interface GenerationResponse {
  plans: FloorPlan[];
  request_id: string;
}

// UI state types
export type Step = "terrain" | "rooms" | "extras" | "results";

export interface FormState {
  terrain: TerrainInput;
  house: HouseInput;
  setbacks: SetbackInput;
}
