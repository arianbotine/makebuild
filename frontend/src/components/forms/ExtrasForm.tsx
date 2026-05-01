import type { HouseInput } from "../../types";
import { Toggle } from "../FormControls";

interface Props {
  house: HouseInput;
  onChange: (h: HouseInput) => void;
}

const EXTRAS: Array<{
  key: keyof HouseInput;
  label: string;
  description: string;
  icon: string;
  area: number;
}> = [
  {
    key: "has_laundry",
    label: "Área de Serviço",
    description: "Lavanderia e tanque — mínimo 3 m²",
    icon: "🧺",
    area: 3,
  },
  {
    key: "has_office",
    label: "Escritório / Home Office",
    description: "Ambiente de trabalho — mínimo 6 m²",
    icon: "💻",
    area: 6,
  },
  {
    key: "has_balcony",
    label: "Varanda",
    description: "Varanda coberta — mínimo 2 m²",
    icon: "🌿",
    area: 2,
  },
  {
    key: "has_terrace",
    label: "Terraço",
    description: "Área externa — mínimo 4 m²",
    icon: "☀️",
    area: 4,
  },
  {
    key: "has_storage",
    label: "Depósito / Despensa",
    description: "Armazenamento — mínimo 1,5 m²",
    icon: "📦",
    area: 1.5,
  },
];

export function ExtrasForm({ house, onChange }: Props) {
  const set = <K extends keyof HouseInput>(key: K, value: HouseInput[K]) =>
    onChange({ ...house, [key]: value });

  const activeExtras = EXTRAS.filter((e) => house[e.key] === true);
  const extraArea = activeExtras.reduce((s, e) => s + e.area * 1.3, 0);

  return (
    <div className="space-y-8">
      <div>
        <h3 className="font-bold text-gray-800 mb-1 flex items-center gap-2">
          <span className="text-xl">✨</span> Ambientes Extras
        </h3>
        <p className="text-sm text-gray-400 mb-5">
          Selecione os espaços adicionais que deseja na sua casa
        </p>

        <div className="space-y-3">
          {EXTRAS.map((extra) => (
            <Toggle
              key={extra.key}
              label={extra.label}
              checked={house[extra.key] as boolean}
              onChange={(v) =>
                set(extra.key, v as HouseInput[typeof extra.key])
              }
              description={extra.description}
              icon={extra.icon}
            />
          ))}
        </div>
      </div>

      {/* Notes */}
      <div>
        <h3 className="font-bold text-gray-800 mb-3 flex items-center gap-2">
          <span className="text-xl">📝</span> Observações Adicionais
        </h3>
        <textarea
          value={house.extra_notes ?? ""}
          onChange={(e) => set("extra_notes", e.target.value || null)}
          placeholder="Ex: Prefiro quartos maiores, gosto de ambientes integrados, preciso de acessibilidade para cadeirante..."
          rows={4}
          maxLength={500}
          className="w-full bg-white border border-gray-200 rounded-xl p-3 text-sm text-gray-800 placeholder-gray-400 resize-none focus:outline-none focus:ring-2 focus:ring-blue-400"
        />
        <p className="text-xs text-gray-400 mt-1 text-right">
          {(house.extra_notes ?? "").length}/500
        </p>
      </div>

      {/* Summary */}
      {activeExtras.length > 0 && (
        <div className="p-4 bg-violet-50 border border-violet-200 rounded-xl">
          <p className="text-xs font-semibold text-violet-700 uppercase tracking-wide mb-2">
            Extras selecionados
          </p>
          <div className="flex flex-wrap gap-2">
            {activeExtras.map((e) => (
              <span
                key={e.key}
                className="px-2 py-1 bg-violet-100 text-violet-700 rounded-lg text-xs font-medium"
              >
                {e.icon} {e.label}
              </span>
            ))}
          </div>
          <p className="text-xs text-violet-500 mt-2">
            +{extraArea.toFixed(0)} m² estimados para extras
          </p>
        </div>
      )}
    </div>
  );
}
