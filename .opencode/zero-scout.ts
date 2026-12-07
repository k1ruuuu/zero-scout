export type ZeroScoutAdapter = {
  id: "opencode";
  universalEntry: string;
  canonicalSkill: string;
  canonicalId: string;
  rules: Record<string, string>;
  outputSchema: string;
};

export const zeroScoutAdapter: ZeroScoutAdapter = {
  id: "opencode",
  universalEntry: ".agents/AGENTS.md",
  canonicalSkill: "skills/zero-scout/SKILL.md",
  canonicalId: "zs.core",
  rules: {
    authorization: "zs.rules.authorization",
    validation: "zs.rules.validation",
    evidence: "zs.rules.evidence",
  },
  outputSchema: "zs.schema.finding",
};

export default zeroScoutAdapter;
