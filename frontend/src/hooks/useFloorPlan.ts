import { useMutation } from "@tanstack/react-query";
import { generatePlans } from "../api/client";
import type { GenerationRequest, GenerationResponse } from "../types";

export function useGeneratePlans() {
  return useMutation<GenerationResponse, Error, GenerationRequest>({
    mutationFn: generatePlans,
  });
}
