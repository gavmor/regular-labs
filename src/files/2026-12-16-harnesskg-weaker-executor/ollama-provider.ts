// Throwaway: exposes two local Ollama models to Pi's model registry for this experiment only.
// Keeps ~/.pi/agent/models.json and the package untouched; pass with a second -e flag.
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

export default function (pi: ExtensionAPI) {
  const local = (id: string, name: string, contextWindow: number) => ({
    type: "chat" as const,
    id,
    name,
    reasoning: false,
    input: ["text" as const],
    cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
    contextWindow,
    maxTokens: 16384,
    // Ollama thinks by default on thinking-capable models; the kernel sends no reasoning option.
    samplingParams: { reasoning_effort: "none" },
  });
  pi.registerProvider("ollama", {
    name: "Ollama (local)",
    baseUrl: "http://localhost:11434/v1",
    apiKey: "ollama",
    api: "openai-completions",
    // contextWindow = the server's OLLAMA_CONTEXT_LENGTH, not the model's trained maximum.
    models: [
      local("pi-wiring-probe-cpu:latest", "llama 1.2B Q8 (CPU)", 65536),
      local("hf.co/ornith-ai/Ornith-1.5-9B-GGUF:Q8_0", "Ornith 1.5 9B Q8", 65536),
    ],
  });
}
