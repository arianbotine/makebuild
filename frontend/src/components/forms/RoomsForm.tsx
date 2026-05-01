import type { HouseInput } from "../../types";
import { NumberInput } from "../FormControls";

interface Props {
  house: HouseInput;
  onChange: (h: HouseInput) => void;
}

export function RoomsForm({ house, onChange }: Props) {
  const set = <K extends keyof HouseInput>(key: K, value: HouseInput[K]) =>
    onChange({ ...house, [key]: value });

  const totalBedrooms = house.bedrooms + house.suites;
  const estimatedArea =
    house.bedrooms * 7.5 * 1.3 +
    house.suites * 9.0 * 1.3 +
    house.bathrooms * 2.5 * 1.3 +
    (house.has_living_room ? 10 * 1.3 : 0) +
    (house.has_dining_room ? 6 * 1.3 : 0) +
    (house.has_kitchen ? 5 * 1.3 : 0) +
    house.garage_spaces * 14;

  return (
    <div className="space-y-8">
      {/* Bedrooms */}
      <div>
        <h3 className="font-bold text-gray-800 mb-4 flex items-center gap-2">
          <span className="text-xl">🛏</span> Quartos
        </h3>
        <div className="grid grid-cols-2 gap-5">
          <NumberInput
            label="Quartos Simples"
            value={house.bedrooms}
            onChange={(v) => set("bedrooms", v)}
            min={0}
            max={10}
            hint="Quarto sem banheiro privativo"
          />
          <NumberInput
            label="Suítes"
            value={house.suites}
            onChange={(v) => set("suites", v)}
            min={0}
            max={5}
            hint="Quarto com banheiro privativo"
          />
        </div>
        {totalBedrooms === 0 && (
          <p className="text-xs text-amber-600 mt-2 bg-amber-50 p-2 rounded-lg border border-amber-200">
            ⚠ Inclua ao menos um quarto para um projeto residencial completo.
          </p>
        )}
      </div>

      {/* Bathrooms */}
      <div>
        <h3 className="font-bold text-gray-800 mb-4 flex items-center gap-2">
          <span className="text-xl">🚿</span> Banheiros
        </h3>
        <NumberInput
          label="Banheiros Sociais / Serviço"
          value={house.bathrooms}
          onChange={(v) => set("bathrooms", v)}
          min={1}
          max={10}
          hint="Banheiros não vinculados a suítes"
        />
      </div>

      {/* Social areas */}
      <div>
        <h3 className="font-bold text-gray-800 mb-4 flex items-center gap-2">
          <span className="text-xl">🛋</span> Áreas Sociais
        </h3>
        <div className="grid grid-cols-1 gap-3">
          <AreaToggle
            label="Sala de Estar"
            checked={house.has_living_room}
            onChange={(v) => set("has_living_room", v)}
            icon="🛋"
            area={10}
          />
          <AreaToggle
            label="Sala de Jantar"
            checked={house.has_dining_room}
            onChange={(v) => set("has_dining_room", v)}
            icon="🍽"
            area={6}
          />
          <AreaToggle
            label="Cozinha"
            checked={house.has_kitchen}
            onChange={(v) => set("has_kitchen", v)}
            icon="🍳"
            area={5}
          />
        </div>
      </div>

      {/* Garage */}
      <div>
        <h3 className="font-bold text-gray-800 mb-4 flex items-center gap-2">
          <span className="text-xl">🚗</span> Garagem
        </h3>
        <NumberInput
          label="Vagas de Garagem"
          value={house.garage_spaces}
          onChange={(v) => set("garage_spaces", v)}
          min={0}
          max={5}
          hint="Cada vaga ocupa aproximadamente 14 m²"
        />
      </div>

      {/* Summary estimate */}
      <div className="p-4 bg-blue-50 border border-blue-200 rounded-xl">
        <p className="text-xs font-semibold text-blue-700 mb-1 uppercase tracking-wide">
          Estimativa de Área (variação padrão)
        </p>
        <p className="text-2xl font-bold text-blue-800">
          {estimatedArea.toFixed(0)} m²
        </p>
        <p className="text-xs text-blue-500 mt-0.5">
          Será ajustada conforme a área edificável do terreno
        </p>
      </div>
    </div>
  );
}

function AreaToggle({
  label,
  checked,
  onChange,
  icon,
  area,
}: {
  label: string;
  checked: boolean;
  onChange: (v: boolean) => void;
  icon: string;
  area: number;
}) {
  return (
    <button
      type="button"
      onClick={() => onChange(!checked)}
      className={`flex items-center gap-3 p-3 rounded-xl border text-left transition-all w-full
        ${checked ? "border-blue-400 bg-blue-50" : "border-gray-200 bg-white hover:border-gray-300"}`}
    >
      <span className="text-xl">{icon}</span>
      <div className="flex-1">
        <span className="text-sm font-semibold text-gray-800">{label}</span>
        <p className="text-xs text-gray-400">Mínimo ABNT: {area} m²</p>
      </div>
      <div
        className={`w-5 h-5 rounded-full border-2 flex items-center justify-center flex-shrink-0 transition-colors
        ${checked ? "border-blue-500 bg-blue-500" : "border-gray-300"}`}
      >
        {checked && <span className="text-white text-xs">✓</span>}
      </div>
    </button>
  );
}
