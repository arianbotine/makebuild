import axios from "axios";
import type { GenerationRequest, GenerationResponse } from "../types";

const api = axios.create({
  baseURL: "/",
  headers: { "Content-Type": "application/json" },
  timeout: 60_000, // generation can take a few seconds
});

export async function generatePlans(
  request: GenerationRequest,
): Promise<GenerationResponse> {
  const { data } = await api.post<GenerationResponse>(
    "/plans/generate",
    request,
  );
  return data;
}

export function getDxfDownloadUrl(planId: string): string {
  return `/plans/${planId}/dxf`;
}

export async function checkHealth(): Promise<boolean> {
  try {
    await api.get("/health");
    return true;
  } catch {
    return false;
  }
}
