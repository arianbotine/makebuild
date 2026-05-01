import type { TerrainInput, SetbackInput } from "../../types";
import { NumberInput, Select } from "../FormControls";

interface Props {
  terrain: TerrainInput;
  setbacks: SetbackInput;
  onTerrainChange: (t: TerrainInput) => void;
  onSetbacksChange: (s: SetbackInput) => void;
}

export function TerrainForm({
  terrain,
  setbacks,
  onTerrainChange,
  onSetbacksChange,
}: Props) {
  const usableWidth = Math.max(
    0,
    terrain.width - setbacks.left - setbacks.right,
  );
  const usableDepth = Math.max(
    0,
    terrain.depth - setbacks.front - setbacks.back,
  );
  const usableArea = usableWidth * usableDepth;

  return (
    <div className="space-y-8">
      {/* Terrain dimensions */}
      <div>
        <h3 className="font-bold text-gray-800 mb-4 flex items-center gap-2">
          <span className="w-6 h-6 bg-blue-100 rounded text-blue-600 text-xs flex items-center justify-center font-bold">
            T
          </span>
          Dimensões do Terreno
        </h3>
        <div className="grid grid-cols-2 gap-4">
          <NumberInput
            label="Largura"
            value={terrain.width}
            onChange={(v) => onTerrainChange({ ...terrain, width: v })}
            min={4}
            max={200}
            step={0.5}
            unit="m"
            hint="Frente do terreno"
          />
          <NumberInput
            label="Profundidade"
            value={terrain.depth}
            onChange={(v) => onTerrainChange({ ...terrain, depth: v })}
            min={8}
            max={500}
            step={0.5}
            unit="m"
            hint="Comprimento lateral"
          />
        </div>

        <div className="mt-4">
          <Select
            label="Orientação solar da frente"
            value={terrain.orientation}
            onChange={(v) =>
              onTerrainChange({
                ...terrain,
                orientation: v as TerrainInput["orientation"],
              })
            }
            options={[
              { value: "north", label: "↑ Norte (frente voltada ao Norte)" },
              { value: "south", label: "↓ Sul" },
              { value: "east", label: "→ Leste" },
              { value: "west", label: "← Oeste" },
            ]}
          />
        </div>

        {/* Terrain preview */}
        <div className="mt-5 p-4 bg-gray-50 rounded-xl border border-gray-200">
          <p className="text-xs font-semibold text-gray-500 mb-3 uppercase tracking-wide">
            Preview do Terreno
          </p>
          <TerrainPreview
            width={terrain.width}
            depth={terrain.depth}
            usableWidth={usableWidth}
            usableDepth={usableDepth}
            setbacks={setbacks}
          />
          <div className="mt-3 flex gap-4 text-xs text-gray-600">
            <span>
              Área total:{" "}
              <strong>{(terrain.width * terrain.depth).toFixed(1)} m²</strong>
            </span>
            <span>
              Área edificável:{" "}
              <strong
                className={usableArea < 20 ? "text-red-500" : "text-green-600"}
              >
                {usableArea.toFixed(1)} m²
              </strong>
            </span>
          </div>
        </div>
      </div>

      {/* Setbacks */}
      <div>
        <h3 className="font-bold text-gray-800 mb-1 flex items-center gap-2">
          <span className="w-6 h-6 bg-orange-100 rounded text-orange-600 text-xs flex items-center justify-center font-bold">
            R
          </span>
          Recuos Obrigatórios
        </h3>
        <p className="text-xs text-gray-400 mb-4">
          Valores padrão baseados no código de obras municipal típico
        </p>
        <div className="grid grid-cols-2 gap-4">
          <NumberInput
            label="Recuo Frontal"
            value={setbacks.front}
            onChange={(v) => onSetbacksChange({ ...setbacks, front: v })}
            min={0}
            max={20}
            step={0.5}
            unit="m"
          />
          <NumberInput
            label="Recuo de Fundos"
            value={setbacks.back}
            onChange={(v) => onSetbacksChange({ ...setbacks, back: v })}
            min={0}
            max={20}
            step={0.5}
            unit="m"
          />
          <NumberInput
            label="Recuo Esquerdo"
            value={setbacks.left}
            onChange={(v) => onSetbacksChange({ ...setbacks, left: v })}
            min={0}
            max={10}
            step={0.5}
            unit="m"
          />
          <NumberInput
            label="Recuo Direito"
            value={setbacks.right}
            onChange={(v) => onSetbacksChange({ ...setbacks, right: v })}
            min={0}
            max={10}
            step={0.5}
            unit="m"
          />
        </div>
        {usableArea < 20 && (
          <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg text-xs text-red-600">
            ⚠️ Área edificável insuficiente. Reduza os recuos ou aumente as
            dimensões do terreno.
          </div>
        )}
      </div>
    </div>
  );
}

function TerrainPreview({
  width,
  depth,
  usableWidth,
  usableDepth,
  setbacks,
}: {
  width: number;
  depth: number;
  usableWidth: number;
  usableDepth: number;
  setbacks: SetbackInput;
}) {
  const maxDim = Math.max(width, depth);
  const svgW = 200;
  const svgH = 160;
  const scale = Math.min(svgW / maxDim, svgH / maxDim) * 0.75;

  const tw = width * scale;
  const td = depth * scale;
  const ox = (svgW - tw) / 2;
  const oy = (svgH - td) / 2;

  const fl = setbacks.left * scale;
  const fw = usableWidth * scale;
  const fh = usableDepth * scale;

  return (
    <svg width={svgW} height={svgH} className="mx-auto">
      {/* Terrain */}
      <rect
        x={ox}
        y={oy}
        width={tw}
        height={td}
        fill="#E8E8E0"
        stroke="#888"
        strokeWidth={1.5}
        strokeDasharray="4 2"
      />
      {/* Setback area */}
      {fw > 0 && fh > 0 && (
        <rect
          x={ox + fl}
          y={oy + setbacks.front * scale}
          width={fw}
          height={fh}
          fill="#DBEAFE"
          stroke="#2563EB"
          strokeWidth={1}
          strokeDasharray="3 2"
        />
      )}
      {/* Labels */}
      <text
        x={ox + tw / 2}
        y={oy - 4}
        textAnchor="middle"
        fontSize="9"
        fill="#555"
      >
        {width}m
      </text>
      <text
        x={ox + tw + 4}
        y={oy + td / 2}
        textAnchor="start"
        fontSize="9"
        fill="#555"
        transform={`rotate(90 ${ox + tw + 10} ${oy + td / 2})`}
      >
        {depth}m
      </text>
      {fw > 0 && fh > 0 && (
        <text
          x={ox + fl + fw / 2}
          y={oy + setbacks.front * scale + fh / 2}
          textAnchor="middle"
          fontSize="8"
          fill="#2563EB"
        >
          Edificável
        </text>
      )}
    </svg>
  );
}
