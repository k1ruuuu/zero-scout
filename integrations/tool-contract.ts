export type ToolStatus = "planned" | "contract-only" | "available";

export type ToolSlot = {
  id: string;
  name: string;
  status: ToolStatus;
  phase: string;
  language?: "python" | "typescript" | "go" | "bash";
};

export type IntegrationResult = {
  tool: string;
  raw: unknown;
  normalized: Record<string, unknown>;
};

export interface ToolAdapter {
  slot: ToolSlot;
  normalize(result: unknown): IntegrationResult;
}
