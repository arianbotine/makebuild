import { useState } from "react";
import type { FormState, GenerationResponse } from "../types";
import { DEFAULT_FORM_STATE } from "../constants";
import { Stepper } from "../components/Stepper";
import { TerrainForm } from "../components/forms/TerrainForm";
import { RoomsForm } from "../components/forms/RoomsForm";
import { ExtrasForm } from "../components/forms/ExtrasForm";
import { useGeneratePlans } from "../hooks/useFloorPlan";
import { AppHeader } from "../components/AppHeader";
import { Spinner } from "../components/Spinner";

const STEPS = [
  { id: "terrain", label: "Terreno" },
  { id: "rooms", label: "Cômodos" },
  { id: "extras", label: "Extras" },
];

interface Props {
  onResults: (resp: GenerationResponse, formState: FormState) => void;
}

export function InputPage({ onResults }: Props) {
  const [step, setStep] = useState<"terrain" | "rooms" | "extras">("terrain");
  const [form, setForm] = useState<FormState>(DEFAULT_FORM_STATE);
  const { mutate, isPending, error } = useGeneratePlans();

  const handleSubmit = () => {
    mutate(
      {
        terrain: form.terrain,
        house: form.house,
        setbacks: form.setbacks,
      },
      {
        onSuccess: (resp) => onResults(resp, form),
      },
    );
  };

  return (
    <div className="min-h-screen bg-[var(--color-bg)] flex flex-col">
      <AppHeader />

      <main className="flex-1 flex flex-col items-center py-10 px-4">
        <div className="w-full max-w-xl">
          {/* Hero */}
          <div className="text-center mb-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-2">
              Projete a casa dos seus sonhos
            </h2>
            <p className="text-gray-500 text-sm">
              Informe as dimensões e requisitos, e a IA gerará 3 variações de
              planta baixa para você escolher.
            </p>
          </div>

          {/* Stepper */}
          <Stepper steps={STEPS} currentStep={step} />

          {/* Form card */}
          <div className="bg-white rounded-2xl border border-gray-200 shadow-sm p-6">
            {step === "terrain" && (
              <TerrainForm
                terrain={form.terrain}
                setbacks={form.setbacks}
                onTerrainChange={(terrain) =>
                  setForm((f) => ({ ...f, terrain }))
                }
                onSetbacksChange={(setbacks) =>
                  setForm((f) => ({ ...f, setbacks }))
                }
              />
            )}
            {step === "rooms" && (
              <RoomsForm
                house={form.house}
                onChange={(house) => setForm((f) => ({ ...f, house }))}
              />
            )}
            {step === "extras" && (
              <ExtrasForm
                house={form.house}
                onChange={(house) => setForm((f) => ({ ...f, house }))}
              />
            )}
          </div>

          {/* Error */}
          {error && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-600">
              ❌{" "}
              {error.message ||
                "Erro ao gerar plantas. Verifique se o servidor está rodando."}
            </div>
          )}

          {/* Navigation */}
          <div className="mt-5 flex gap-3">
            {step !== "terrain" && (
              <button
                type="button"
                onClick={() => setStep(step === "extras" ? "rooms" : "terrain")}
                className="flex-none px-5 py-3 rounded-xl border border-gray-200 text-sm font-semibold text-gray-600 hover:bg-gray-50 transition-colors"
              >
                ← Voltar
              </button>
            )}
            {step !== "extras" ? (
              <button
                type="button"
                onClick={() => setStep(step === "terrain" ? "rooms" : "extras")}
                className="flex-1 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-bold transition-colors"
              >
                Próximo →
              </button>
            ) : (
              <button
                type="button"
                onClick={handleSubmit}
                disabled={isPending}
                className="flex-1 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white text-sm font-bold transition-colors flex items-center justify-center gap-2"
              >
                {isPending ? (
                  <>
                    <Spinner /> Gerando plantas...
                  </>
                ) : (
                  "✨ Gerar Plantas"
                )}
              </button>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
