/**
 * Master-Slave Multi-Provider LLM Router (OpenAI-compatible).
 * Reads local model tags & num_ctx dynamically from C:\Users\abini\Assets\hyperx-vault\local-models.json
 * (override via LOCAL_MODELS_PATH) with env var and hardcoded fallbacks:
 *   - Tier 1 (fast, port 11435 AMD iGPU Vulkan): tier1_igpu
 *   - Tier 2 (smart, port 11434 RTX 5060 8GB CUDA): tier2_dgpu
 *   - Cloud Free-Tier Failover: Groq, Cerebras, OpenRouter :free, NVIDIA NIM, Gemini
 */

export interface ChatMessage {
  role: "system" | "user" | "assistant";
  content: string;
}

export type LocalTier = "fast" | "smart";

export interface RouterOptions {
  messages: ChatMessage[];
  temperature?: number;
  maxTokens?: number;
  timeoutMs?: number;
  preferLocal?: boolean;
  localTier?: LocalTier;
  numCtx?: number;
}

export interface RouterResult {
  text: string;
  provider: string;
  model: string;
  attempts: number;
}

interface LocalTierConfig {
  host?: string;
  primary?: string;
  fast?: string;
  vision?: string;
  num_ctx?: number;
}

interface LocalModelsFile {
  tier1_igpu?: LocalTierConfig;
  tier2_dgpu?: LocalTierConfig;
}

interface ProviderConfig {
  name: string;
  endpoint: string;
  apiKey: string;
  model: string;
  isLocal: boolean;
  numCtx?: number;
}

interface OpenAiChatResponse {
  choices?: Array<{
    message?: {
      content?: string | null;
    };
  }>;
}

const DEFAULT_LOCAL_MODELS_PATH = "C:\\Users\\abini\\Assets\\hyperx-vault\\local-models.json";

interface NodeProcLike {
  env?: Record<string, string | undefined>;
  getBuiltinModule?: (id: string) => {
    existsSync: (p: string) => boolean;
    readFileSync: (p: string, enc: string) => string;
  } | undefined;
}

function getProc(): NodeProcLike | undefined {
  return (globalThis as { process?: NodeProcLike }).process;
}

function readEnv(key: string): string | undefined {
  return getProc()?.env?.[key];
}

function loadLocalModelsConfig(): LocalModelsFile {
  const configPath = readEnv("LOCAL_MODELS_PATH") ?? DEFAULT_LOCAL_MODELS_PATH;
  try {
    const fsMod = getProc()?.getBuiltinModule?.("node:fs");
    if (!fsMod || !fsMod.existsSync(configPath)) return {};
    return JSON.parse(fsMod.readFileSync(configPath, "utf8")) as LocalModelsFile;
  } catch {
    return {};
  }
}

class FreeLlmRouter {
  private cooldownUntil = new Map<string, number>();

  private getProviders(preferLocal: boolean, localTier: LocalTier, numCtxOverride?: number): ProviderConfig[] {
    const candidates: ProviderConfig[] = [];
    const cfg = loadLocalModelsConfig();

    const fastBase = (readEnv("OLLAMA_FAST_URL") ?? cfg.tier1_igpu?.host ?? "http://127.0.0.1:11435").replace(/\/+$/, "");
    const fastModel =
      readEnv("OLLAMA_FAST_MODEL") ??
      cfg.tier1_igpu?.primary ??
      "qwen3.5:4b";
    const fastCtx = numCtxOverride ?? cfg.tier1_igpu?.num_ctx ?? 8192;

    const smartBase = (readEnv("OLLAMA_BASE_URL") ?? cfg.tier2_dgpu?.host ?? "http://127.0.0.1:11434").replace(/\/+$/, "");
    const smartModel =
      readEnv("OLLAMA_SMART_MODEL") ??
      readEnv("OLLAMA_MODEL") ??
      cfg.tier2_dgpu?.primary ??
      "hf.co/mradermacher/Qwen3.5-9B-heretic-v2-GGUF:Q4_K_M";
    const smartCtx = numCtxOverride ?? cfg.tier2_dgpu?.num_ctx ?? 16_384;

    const tier1: ProviderConfig = {
      name: "ollama-tier1-igpu",
      endpoint: `${fastBase}/v1/chat/completions`,
      apiKey: "ollama",
      model: fastModel,
      isLocal: true,
      numCtx: fastCtx,
    };
    const tier2: ProviderConfig = {
      name: "ollama-tier2-rtx",
      endpoint: `${smartBase}/v1/chat/completions`,
      apiKey: "ollama",
      model: smartModel,
      isLocal: true,
      numCtx: smartCtx,
    };

    if (preferLocal) {
      if (localTier === "fast") {
        candidates.push(tier1, tier2);
      } else {
        candidates.push(tier2, tier1);
      }
    }

    const groqKey = readEnv("GROQ_API_KEY");
    if (groqKey) {
      candidates.push({
        name: "groq",
        endpoint: "https://api.groq.com/openai/v1/chat/completions",
        apiKey: groqKey,
        model: "llama-3.3-70b-versatile",
        isLocal: false,
      });
    }

    const cerebrasKey = readEnv("CEREBRAS_API_KEY");
    if (cerebrasKey) {
      candidates.push({
        name: "cerebras",
        endpoint: "https://api.cerebras.ai/v1/chat/completions",
        apiKey: cerebrasKey,
        model: "llama-3.3-70b",
        isLocal: false,
      });
    }

    const openrouterKey = readEnv("OPENROUTER_API_KEY");
    if (openrouterKey) {
      candidates.push({
        name: "openrouter",
        endpoint: "https://openrouter.ai/api/v1/chat/completions",
        apiKey: openrouterKey,
        model: "meta-llama/llama-3.3-70b-instruct:free",
        isLocal: false,
      });
    }

    const nvidiaKey = readEnv("NVIDIA_API_KEY");
    if (nvidiaKey) {
      candidates.push({
        name: "nvidia-nim",
        endpoint: "https://integrate.api.nvidia.com/v1/chat/completions",
        apiKey: nvidiaKey,
        model: "meta/llama-3.3-70b-instruct",
        isLocal: false,
      });
    }

    const rawGemini = readEnv("GEMINI_API_KEYS") ?? readEnv("GEMINI_API_KEY") ?? "";
    const firstGeminiKey = rawGemini
      .split(",")
      .map((k: string) => k.trim())
      .find(Boolean);
    if (firstGeminiKey) {
      candidates.push({
        name: "gemini",
        endpoint: "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        apiKey: firstGeminiKey,
        model: "gemini-2.5-flash",
        isLocal: false,
      });
    }

    if (candidates.length === 0) {
      throw new Error(
        "FREE_ROUTER_NO_PROVIDERS: Enable preferLocal or set GROQ_API_KEY, CEREBRAS_API_KEY, OPENROUTER_API_KEY, NVIDIA_API_KEY, or GEMINI_API_KEYS."
      );
    }

    const now = Date.now();
    const ready = candidates.filter((p) => now >= (this.cooldownUntil.get(p.name) ?? 0));
    return ready.length > 0 ? ready : candidates;
  }

  public async chat(options: RouterOptions): Promise<RouterResult> {
    const preferLocal = options.preferLocal ?? true;
    const localTier = options.localTier ?? "fast";
    const providers = this.getProviders(preferLocal, localTier, options.numCtx);
    const timeoutMs = Math.min(options.timeoutMs ?? 15_000, 15_000);
    let lastError: Error | null = null;
    let attempts = 0;

    for (const provider of providers) {
      attempts++;
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);

      try {
        const bodyPayload: Record<string, unknown> = {
          model: provider.model,
          messages: options.messages,
          temperature: options.temperature ?? 0.2,
          max_tokens: options.maxTokens ?? 2048,
        };
        if (provider.isLocal && provider.numCtx) {
          bodyPayload.options = { num_ctx: provider.numCtx };
        }

        const res = await fetch(provider.endpoint, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${provider.apiKey}`,
          },
          body: JSON.stringify(bodyPayload),
          signal: controller.signal,
        });

        clearTimeout(timer);

        if (res.status === 429 || res.status >= 500) {
          this.cooldownUntil.set(provider.name, Date.now() + 15_000);
          lastError = new Error(`${provider.name} HTTP ${res.status}`);
          continue;
        }

        if (!res.ok) {
          const body = await res.text().catch(() => "");
          lastError = new Error(`${provider.name} HTTP ${res.status}: ${body.slice(0, 180)}`);
          continue;
        }

        const data = (await res.json()) as OpenAiChatResponse;
        const text = data.choices?.[0]?.message?.content?.trim() ?? "";
        if (!text) {
          lastError = new Error(`${provider.name} returned empty content`);
          continue;
        }

        return { text, provider: provider.name, model: provider.model, attempts };
      } catch (err) {
        clearTimeout(timer);
        lastError = err instanceof Error ? err : new Error(String(err));
        this.cooldownUntil.set(provider.name, Date.now() + 15_000);
      }
    }

    throw lastError ?? new Error("FREE_ROUTER_EXHAUSTED: All providers failed.");
  }
}

export const freeLlmRouter = new FreeLlmRouter();
