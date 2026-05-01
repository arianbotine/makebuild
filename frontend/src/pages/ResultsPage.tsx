import { useState } from "react";
import type { FloorPlan, GenerationResponse, FormState } from "../types";
import { FloorPlanCard } from "../components/FloorPlanCard";
import { DetailView } from "../components/DetailView";
import { useGeneratePlans } from "../hooks/useFloorPlan";
import { getDxfDownloadUrl } from "../api/client";

interface Props {
  response: GenerationResponse;
  formState: FormState;
  onBack: () => void;
  onRefine: (resp: GenerationResponse) => void;
}

export function ResultsPage({ response, formState, onBack, onRefine }: Props) {
  const [selected, setSelected] = useState<FloorPlan | null>(null);
  const [showDetail, setShowDetail] = useState(false);
  const { mutate, isPending } = useGeneratePlans();

  const handleSelect = (plan: FloorPlan) => {
    setSelected(plan);
    setShowDetail(true);
  };

  const handleRegenerate = () => {
    mutate(
      {
        terrain: formState.terrain,
        house: formState.house,
        setbacks: formState.setbacks,
      },
      { onSuccess: onRefine },
    );
  };

  if (showDetail && selected) {
    return (
      <DetailView
        plan={selected}
        onBack={() => setShowDetail(false)}
        onDownload={() => window.open(getDxfDownloadUrl(selected.id), "_blank")}
      />
    );
  }

  return (
    <div className="min-h-screen bg-(--color-bg) flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-sm">MB</span>
          </div>
          <div>
            <h1 className="font-bold text-gray-900 leading-tight">MakeBuild</h1>
            <p className="text-xs text-gray-400">Suas plantas geradas</p>
          </div>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={handleRegenerate}
            disabled={isPending}
            className="px-4 py-2 rounded-xl text-sm font-semibold border border-gray-200 text-gray-600 hover:bg-gray-50 disabled:opacity-50 transition-colors flex items-center gap-1.5"
          >
            {isPending ? "⏳" : "🔄"} Regenerar
          </button>
          <button
            type="button"
            onClick={onBack}
            className="px-4 py-2 rounded-xl text-sm font-semibold border border-gray-200 text-gray-600 hover:bg-gray-50 transition-colors"
          >
            ← Editar
          </button>
        </div>
      </header>

      <main className="flex-1 py-8 px-4">
        <div className="max-w-6xl mx-auto">
          {/* Summary bar */}
          <div className="mb-6 flex items-center justify-between">
            <div>
              <h2 className="text-xl font-bold text-gray-900">
                3 Variações Geradas
              </h2>
              <p className="text-sm text-gray-500 mt-0.5">
                Terreno {formState.terrain.width}×{formState.terrain.depth}m •
                Clique em uma planta para ver detalhes
              </p>
            </div>
          </div>

          {/* Plans grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {response.plans.map((plan) => (
              <FloorPlanCard
                key={plan.id}
                plan={plan}
                onSelect={handleSelect}
                isSelected={selected?.id === plan.id}
              />
            ))}
          </div>

          {/* Tips */}
          <div className="mt-8 p-4 bg-blue-50 border border-blue-200 rounded-xl text-sm text-blue-700">
            💡 <strong>Dica:</strong> Clique em "Selecionar" para ver a planta
            em tamanho completo e baixar o arquivo DXF para uso em AutoCAD,
            FreeCAD ou LibreCAD. Use o botão "Regenerar" para obter novas
            variações.
          </div>
        </div>
      </main>
    </div>
  );
}
