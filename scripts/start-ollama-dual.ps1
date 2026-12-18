# Dual-Instance Ollama Launcher (Windows: RTX 5060 CUDA + AMD iGPU Vulkan)
# Keeps Tier-1 micro-tasks off the RTX 5060 so Resolve / Remotion / TangoFlux keep full 8GB VRAM.

$ErrorActionPreference = "Stop"

Write-Host "Starting Tier-2 Ollama (RTX 5060 CUDA on 127.0.0.1:11434)..."
Start-Process -FilePath "powershell" -ArgumentList @(
  "-NoExit",
  "-Command",
  "`$env:OLLAMA_HOST='127.0.0.1:11434'; `$env:OLLAMA_FLASH_ATTENTION='1'; `$env:OLLAMA_KV_CACHE_TYPE='q8_0'; `$env:OLLAMA_KEEP_ALIVE='5m'; ollama serve"
)

Write-Host "Starting Tier-1 Ollama (AMD iGPU Vulkan on 127.0.0.1:11435, CUDA hidden)..."
Start-Process -FilePath "powershell" -ArgumentList @(
  "-NoExit",
  "-Command",
  "`$env:OLLAMA_HOST='127.0.0.1:11435'; `$env:OLLAMA_VULKAN='1'; `$env:OLLAMA_IGPU_ENABLE='1'; `$env:CUDA_VISIBLE_DEVICES='-1'; ollama serve"
)

Write-Host "Dual Ollama listeners launched:"
Write-Host "  Tier-2 (RTX 5060 8GB): http://127.0.0.1:11434"
Write-Host "  Tier-1 (AMD iGPU):     http://127.0.0.1:11435"
