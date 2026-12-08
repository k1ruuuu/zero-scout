import type { Plugin } from "@opencode-ai/plugin";

const zeroScoutPlugin: Plugin = async () => ({
  config: async (config) => {
    const pointer =
      "Zero-Scout: read .agents/manifest.yaml and skills/zero-scout/SKILL.md. " +
      "Apply zs.rules.authorization before any active testing.";
    const current = (config as { instruction?: string }).instruction;
    (config as { instruction?: string }).instruction = current
      ? `${current}\n${pointer}`
      : pointer;
  },
});

export default zeroScoutPlugin;
