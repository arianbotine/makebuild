import type { FloorPlan } from "../types";
import { FURNITURE_TYPES } from "../constants";

export function getRoomSummary(plan: FloorPlan): string[] {
  const counts: Record<string, number> = {};
  for (const room of plan.rooms) {
    counts[room.room_type] = (counts[room.room_type] ?? 0) + 1;
  }
  const labels: string[] = [];
  if (counts["bedroom"])
    labels.push(
      `${counts["bedroom"]} quarto${counts["bedroom"] > 1 ? "s" : ""}`,
    );
  if (counts["suite"])
    labels.push(`${counts["suite"]} suíte${counts["suite"] > 1 ? "s" : ""}`);
  if (counts["bathroom"] || counts["bathroom_suite"]) {
    const total = (counts["bathroom"] ?? 0) + (counts["bathroom_suite"] ?? 0);
    labels.push(`${total} banheiro${total > 1 ? "s" : ""}`);
  }
  if (counts["garage"]) labels.push("garagem");
  if (counts["kitchen"]) labels.push("cozinha");
  return labels;
}

export function countElements(plan: FloorPlan) {
  const doors = plan.elements?.filter((e) => e.category === "door").length ?? 0;
  const windows =
    plan.elements?.filter((e) => e.category === "window").length ?? 0;
  const furniture =
    plan.elements?.filter(
      (e) => e.category === "fixture" && FURNITURE_TYPES.has(e.subtype),
    ).length ?? 0;
  const technical =
    plan.elements?.filter(
      (e) => e.category === "fixture" && !FURNITURE_TYPES.has(e.subtype),
    ).length ?? 0;
  return { doors, windows, furniture, technical };
}

export function getElementSummary(plan: FloorPlan): string[] {
  const { doors, windows, furniture, technical } = countElements(plan);
  return [
    `${doors} porta${doors === 1 ? "" : "s"}`,
    `${windows} janela${windows === 1 ? "" : "s"}`,
    `${furniture} mobília`,
    `${technical} louça/equip.`,
  ];
}
