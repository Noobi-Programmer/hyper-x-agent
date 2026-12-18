/**
 * Multi-Provider Free-Tier & Local-Offline LLM Router (OpenAI-compatible).
 * Automatically fails over on HTTP 429 / 5xx / timeout across configured providers:
 *   - Local Ollama (OLLAMA_BASE_URL, optional OLLAMA_MODEL)
 *   - Groq (GROQ_API_KEY)
 *   - Cerebras (CEREBRAS_API_KEY)
 *   - OpenRouter free models (OPENROUTER_API_KEY)
 *   - NVIDIA NIM (NVIDIA_API_KEY)
 *   - Google Gemini OpenAI-compat (GEMINI_API_KEYS / GEMINI_API_KEY)
 */

export interface ChatMessage {
  role: "system" | "user" | "assistant";
  content: string;
}

export interface RouterOptions {
  messages: ChatMessage[];
  temperature?: number;
  maxTokens?: number;
  timeoutMs?: number;
  preferLocal?: boolean;
}

export interface RouterResult {
  text: string;
  provider: string;
  model: string;
  attempts: number;
}

interface ProviderConfig {
  name: string;
  endpoint: string;
  apiKey: string;
  model: string;
  isLocal: boolean;
}

interface OpenAiChatResponse {
  choices?: Array<{
    message?: {
      content?: string | null;
    };
  }>;
}

function readEnv(key: string): string | undefined {
  const proc = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process;
  return proc?.env?.[key];
}

class FreeLlmRouter {
  private cooldownUntil = new Map<string, number>();

  private getProviders(preferLocal: boolean): ProviderConfig[] {
    const candidates: ProviderConfig[] = [];

    const ollamaModel = readEnv("OLLAMA_MODEL");
    const ollamaBase = readEnv("OLLAMA_BASE_URL");
    if (ollamaModel || ollamaBase) {
      const base = (ollamaBase ?? "http://localhost:11434").replace(/\/+$/, "");
      candidates.push({
        name: "ollama",
        endpoint: `${base}/v1/chat/completions`,
        apiKey: "ollama",
        model: ollamaModel ?? "igorls/gemma-4-E4B-it-heretic-GGUF:Q4_K_M",
        isLocal: true,
      });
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
        "FREE_ROUTER_NO_PROVIDERS: Set at least one of OLLAMA_MODEL, GROQ_API_KEY, CEREBRAS_API_KEY, OPENROUTER_API_KEY, NVIDIA_API_KEY, or GEMINI_API_KEYS."
      );
    }

    const ordered = preferLocal
      ? [...candidates.filter((c) => c.isLocal), ...candidates.filter((c) => !c.isLocal)]
      : candidates;

    const now = Date.now();
    const ready = ordered.filter((p) => now >= (this.cooldownUntil.get(p.name) ?? 0));
    return ready.length > 0 ? ready : ordered;
  }

  public async chat(options: RouterOptions): Promise<RouterResult> {
    const providers = this.getProviders(options.preferLocal ?? true);
    const timeoutMs = Math.min(options.timeoutMs ?? 15_000, 15_000);
    let lastError: Error | null = null;
    let attempts = 0;

    for (const provider of providers) {
      attempts++;
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);

      try {
        const res = await fetch(provider.endpoint, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${provider.apiKey}`,
          },
          body: JSON.stringify({
            model: provider.model,
            messages: options.messages,
            temperature: options.temperature ?? 0.2,
            max_tokens: options.maxTokens ?? 2048,
          }),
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
