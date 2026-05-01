import type { FloorPlan } from "../types";
import { getDxfDownloadUrl as getUrl } from "../api/client";
import { VARIATION_META } from "../constants";
import { getRoomSummary, getElementSummary } from "../utils/floorPlan";

interface Props {
  plan: FloorPlan;
  onSelect: (plan: FloorPlan) => void;
  isSelected?: boolean;
}

export function FloorPlanCard({ plan, onSelect, isSelected }: Props) {
  const meta = VARIATION_META[plan.variation] ?? {
    color: "#555",
    bg: "#F9F9F9",
    label: plan.variation,
  };

  return (
    <div
      className={`rounded-2xl border-2 overflow-hidden bg-white shadow-sm transition-all cursor-pointer hover:shadow-md
        ${isSelected ? "border-blue-500 shadow-blue-100" : "border-gray-200 hover:border-gray-300"}`}
      onClick={() => onSelect(plan)}
    >
      {/* Header badge */}
      <div
        className="flex items-center justify-between px-4 py-3"
        style={{ backgroundColor: meta.bg }}
      >
        <div className="flex items-center gap-2">
          <span
            className="text-xs font-bold px-2.5 py-1 rounded-full text-white"
            style={{ backgroundColor: meta.color }}
          >
            {meta.label}
          </span>
          {isSelected && (
            <span className="text-xs font-semibold text-blue-600">
              ✓ Selecionado
            </span>
          )}
        </div>
        <span className="text-xs text-gray-500">
          {plan.total_area.toFixed(0)} m²
        </span>
      </div>

      {/* Floor plan image */}
      <div className="relative bg-gray-50">
        <img
          src={`data:image/png;base64,${plan.png_base64}`}
          alt={`Planta ${meta.label}`}
          className="w-full object-contain"
          style={{ maxHeight: "320px" }}
        />
      </div>

      {/* Description */}
      <div className="px-4 py-3">
        <p className="text-xs text-gray-500 mb-3">
          {plan.variation_description}
        </p>

        {/* Room count summary */}
        <div className="flex flex-wrap gap-1.5 mb-3">
          {getRoomSummary(plan).map((item) => (
            <span
              key={item}
              className="text-xs px-2 py-0.5 bg-gray-100 text-gray-600 rounded-full"
            >
              {item}
            </span>
          ))}
          {getElementSummary(plan).map((item) => (
            <span
              key={item}
              className="text-xs px-2 py-0.5 bg-slate-100 text-slate-600 rounded-full"
            >
              {item}
            </span>
          ))}
        </div>

        {/* Warnings */}
        {plan.warnings.length > 0 && (
          <div className="mb-3 p-2 bg-amber-50 border border-amber-200 rounded-lg">
            {plan.warnings.slice(0, 2).map((w, i) => (
              <p key={i} className="text-xs text-amber-700">
                ⚠ {w}
              </p>
            ))}
            {plan.warnings.length > 2 && (
              <p className="text-xs text-amber-500 mt-0.5">
                +{plan.warnings.length - 2} aviso(s)
              </p>
            )}
          </div>
        )}

        {/* Validation badge */}
        {plan.validation && (
          <div className="mb-3 flex items-center gap-1.5 flex-wrap">
            {plan.validation.fail_count > 0 && (
              <span className="text-xs px-2 py-0.5 bg-red-100 text-red-700 rounded-full font-semibold">
                {plan.validation.fail_count} FAIL
              </span>
            )}
            {plan.validation.warning_count > 0 && (
              <span className="text-xs px-2 py-0.5 bg-amber-100 text-amber-700 rounded-full font-semibold">
                {plan.validation.warning_count} WARN
              </span>
            )}
            {plan.validation.fail_count === 0 && (
              <span className="text-xs px-2 py-0.5 bg-green-100 text-green-700 rounded-full font-semibold">
                ✓ ABNT OK
              </span>
            )}
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-2">
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              onSelect(plan);
            }}
            className="flex-1 py-2 rounded-xl text-sm font-semibold text-white transition-colors"
            style={{ backgroundColor: meta.color }}
          >
            {isSelected ? "Selecionado ✓" : "Selecionar"}
          </button>
          <a
            href={getUrl(plan.id)}
            download={`planta_${plan.variation}.dxf`}
            onClick={(e) => e.stopPropagation()}
            className="px-3 py-2 rounded-xl text-sm font-semibold text-gray-600 border border-gray-200 hover:bg-gray-50 transition-colors flex items-center gap-1"
          >
            ⬇ DXF
          </a>
        </div>
      </div>
    </div>
  );
}
