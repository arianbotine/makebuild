import type { FloorPlan } from "../types";
import { VARIATION_META } from "../constants";
import { countElements } from "../utils/floorPlan";
import { ValidationSection } from "./ValidationSection";

interface Props {
  plan: FloorPlan;
  onBack: () => void;
  onDownload: () => void;
}

export function DetailView({ plan, onBack, onDownload }: Props) {
  const meta = VARIATION_META[plan.variation] ?? {
    color: "#555",
    bg: "#F9F9F9",
    label: plan.variation,
  };
  const { doors, windows, furniture, technical } = countElements(plan);

  return (
    <div className="min-h-screen bg-(--color-bg) flex flex-col">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={onBack}
            className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
          >
            ←
          </button>
          <div>
            <h1 className="font-bold text-gray-900">Planta {meta.label}</h1>
            <p className="text-xs text-gray-400">
              {plan.total_area.toFixed(0)} m² construídos
            </p>
          </div>
        </div>
        <button
          type="button"
          onClick={onDownload}
          className="px-4 py-2 rounded-xl text-sm font-bold text-white transition-colors flex items-center gap-1.5"
          style={{ backgroundColor: meta.color }}
        >
          ⬇ Baixar DXF
        </button>
      </header>

      <main className="flex-1 py-6 px-4">
        <div className="max-w-5xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Large preview */}
          <div className="lg:col-span-2 bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
            <img
              src={`data:image/png;base64,${plan.png_base64}`}
              alt={`Planta ${meta.label}`}
              className="w-full h-auto"
            />
          </div>

          {/* Room list & stats */}
          <div className="bg-white rounded-2xl border border-gray-200 shadow-sm p-5">
            <h3 className="font-bold text-gray-800 mb-4">Cômodos</h3>
            <div className="space-y-2">
              {plan.rooms.map((room, i) => (
                <div
                  key={i}
                  className="flex items-center justify-between py-1.5 border-b border-gray-100 last:border-0"
                >
                  <span className="text-sm text-gray-700">{room.name}</span>
                  <span className="text-xs font-semibold text-gray-500">
                    {(room.width * room.height).toFixed(1)} m²
                  </span>
                </div>
              ))}
            </div>

            <div className="mt-4 pt-3 border-t border-gray-200">
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">Total construído</span>
                <span className="font-bold text-gray-800">
                  {plan.total_area.toFixed(1)} m²
                </span>
              </div>
              <div className="flex justify-between text-sm mt-1">
                <span className="text-gray-500">Área edificável</span>
                <span className="font-semibold text-gray-600">
                  {plan.usable_area.toFixed(1)} m²
                </span>
              </div>
              <div className="flex justify-between text-sm mt-1">
                <span className="text-gray-500">Portas / janelas</span>
                <span className="font-semibold text-gray-600">
                  {doors} / {windows}
                </span>
              </div>
              <div className="flex justify-between text-sm mt-1">
                <span className="text-gray-500">Mobiliário</span>
                <span className="font-semibold text-gray-600">{furniture}</span>
              </div>
              <div className="flex justify-between text-sm mt-1">
                <span className="text-gray-500">Louças / equipamentos</span>
                <span className="font-semibold text-gray-600">{technical}</span>
              </div>
            </div>

            {plan.warnings.length > 0 && (
              <div className="mt-4 p-3 bg-amber-50 border border-amber-200 rounded-lg">
                <p className="text-xs font-semibold text-amber-700 mb-1">
                  Avisos de geração
                </p>
                {plan.warnings.map((w, i) => (
                  <p key={i} className="text-xs text-amber-600 mb-0.5">
                    ⚠ {w}
                  </p>
                ))}
              </div>
            )}

            {plan.validation && (
              <ValidationSection checks={plan.validation.checks} />
            )}

            <button
              type="button"
              onClick={onDownload}
              className="mt-5 w-full py-3 rounded-xl text-sm font-bold text-white transition-colors"
              style={{ backgroundColor: meta.color }}
            >
              ⬇ Baixar arquivo DXF
            </button>
            <p className="text-xs text-gray-400 text-center mt-2">
              Compatível com AutoCAD, FreeCAD e LibreCAD
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
