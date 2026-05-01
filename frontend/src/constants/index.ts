import type { FormState } from "../types";

export const VARIATION_META: Record<
  string,
  { color: string; bg: string; label: string }
> = {
  compact: { color: "#10B981", bg: "#ECFDF5", label: "Compacta" },
  standard: { color: "#2563EB", bg: "#EFF6FF", label: "Padrão" },
  spacious: { color: "#7C3AED", bg: "#F5F3FF", label: "Ampla" },
};

export const FURNITURE_TYPES = new Set([
  "sofa",
  "tv_panel",
  "coffee_table",
  "dining_table",
  "bed",
  "wardrobe",
  "desk",
]);

export const DEFAULT_FORM_STATE: FormState = {
  terrain: {
    width: 10,
    depth: 20,
    orientation: "north",
  },
  house: {
    bedrooms: 2,
    suites: 1,
    bathrooms: 1,
    has_living_room: true,
    has_dining_room: true,
    has_kitchen: true,
    has_laundry: false,
    has_office: false,
    has_balcony: false,
    has_terrace: false,
    has_storage: false,
    garage_spaces: 1,
    extra_notes: null,
  },
  setbacks: {
    front: 5,
    back: 1.5,
    left: 1.5,
    right: 1.5,
  },
};
