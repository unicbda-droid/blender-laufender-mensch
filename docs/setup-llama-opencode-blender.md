# Setup-Doku: llama.cpp (Qwen4 35B A3B Q4_K_M) + OpenCode + Blender MCP

Vollständige Anleitung, wie dieses Projekt entstanden ist: Lokales LLM
(Qwen4 35B A3B Q4_K_M) via llama.cpp-Server, angebunden an OpenCode,
plus MCP-Server für Blender – inklusive aller Terminal-Befehle und
Prompts aus dieser Session.

**Umgebung (Original-Rechner):** CachyOS/Arch, NVIDIA RTX 4090 Laptop
(16 GB VRAM), 32 GB RAM, Blender 5.2.2 LTS.

---

## 1. llama.cpp installieren

`llama-server` liegt als Systempaket unter `/usr/bin/llama-server`
(Bibliotheken `/usr/lib/libllama*.so`). Auf einem Arch/CachyOS-System:

```bash
# Variante A: aus den Repo/Pacman (empfohlen)
sudo pacman -S llama.cpp

# Variante B: self-built
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp
cmake -B build -DGGML_CUDA=ON
cmake --build build --config Release -j
sudo cmake --install build
```

## 2. Modell herunterladen (GGUF)

Das Modell **Qwen4 35B A3B Q4_K_M** (MoE, 35B gesamt / ~3B aktiv) wurde
als 3-teiliger GGUF-Shard von Hugging Face geladen (Cache-Metadaten
liegen unter `models/qwen4-gguf/.cache/huggingface/`):

```bash
mkdir -p ~/models/qwen4-gguf && cd ~/models/qwen4-gguf

# hf-CLI (pip install -U huggingface_hub) – Repo des jeweiligen Q4_K_M-Uploads
hf download <user>/Qwen4-35B-A3B-GGUF \
  Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf \
  Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf \
  Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf \
  mmproj-Qwen4-35B-A3B-F16.gguf        # Vision-Projektor (Bilder verstehen)
```

Ergebnis (~33 GB gesamt):

| Datei | Größe | Zweck |
|---|---|---|
| `Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf` | ~10 MB | Shard-Anfang (Meta) |
| `Qwen4-35B-A3B-Q4_K_M-00002-of-00003.gguf` | ~28 GB | Hauptgewichte |
| `Qwen4-35B-A3B-Q4_K_M-00003-of-00003.gguf` | ~4,9 GB | Restgewichte |
| `mmproj-Qwen4-35B-A3B-F16.gguf` | ~0,9 GB | Multimodal-Projektor |

## 3. llama-server starten (exakte Startkommandos)

So lief der Server in dieser Session (aus `/proc/<pid>/cmdline`):

```bash
llama-server \
  -m ./models/qwen4-gguf/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf \
  --mmproj ./models/qwen4-gguf/mmproj-Qwen4-35B-A3B-F16.gguf \
  -c 256000 \
  --parallel 2 \
  -n 256000 \
  --cache-type-k f16 --cache-type-v f16 \
  --no-reasoning-preserve \
  --host 0.0.0.0 --port 8080 \
  --api-key-file ~/.config/opencode/llama-api-key \
  --image-min-tokens 1024 \
  --load-mode none
```

Flag-Erklärung:

| Flag | Bedeutung |
|---|---|
| `-m ...00001-of-00003.gguf` | Erster Shard; llama.cpp findet die übrigen automatisch |
| `--mmproj ...` | Vision-Fähigkeit (Bilder an den Chat) |
| `-c 256000` / `-n 256000` | Kontext- bzw. Max-Token-Fenster |
| `--parallel 2` | 2 parallele Slots (z. B. Agent + Nebenjob) |
| `--cache-type-k f16 --cache-type-v f16` | KV-Cache in halbem Float |
| `--no-reasoning-preserve` | Reasoning-Inhalte nicht dauerhaft speichern |
| `--host 0.0.0.0 --port 8080` | LAN-Erreichbarkeit, OpenAI-kompatibel unter `/v1` |
| `--api-key-file ...` | Bearer-Token; Datei enthält nur den Key |
| `--load-mode none` | Modell erst beim ersten Request laden (RAM sparen) |

API-Key erzeugen (einmalig):

```bash
openssl rand -hex 24 > ~/.config/opencode/llama-api-key
chmod 600 ~/.config/opencode/llama-api-key
```

Health-Check:

```bash
curl -s http://127.0.0.1:8080/health \
  -H "Authorization: Bearer $(cat ~/.config/opencode/llama-api-key)"
# -> {"status":"ok"}
```

> Tipp: Logs umleiten, damit sie nicht nur aufs Terminal gehen:
> `... >> /var/log/llama-server.log 2>&1 &`

## 4. OpenCode konfigurieren

`~/.config/opencode/opencode.jsonc` – Provider + Standardmodell:

```jsonc
{
  "model": "llama/qwen4-35b",
  "providers": {
    "llama": {
      "name": "llama.cpp (MMXXVI)",
      "package": "@opencode/ai/providers/openai-compatible",
      "settings": {
        "baseURL": "http://127.0.0.1:8080/v1",
        "apiKey": "{file:~/.config/opencode/llama-api-key}"
      },
      "models": {
        "qwen4-35b": {
          "name": "Qwen4 35B A3B Q4_K_M",
          "limit": { "context": 524288, "output": 32768 },
          "reasoningField": "reasoning_content"
        }
      }
    }
  }
}
```

Dann `opencode` starten; das Modell `llama/qwen4-35b` ist vorausgewählt.

## 5. MCP-Server für Blender

Zwei Seiten: der **MCP-Bridge-Prozess** (in OpenCode) und das
**Blender-Addon** (in Blender, lauscht auf `127.0.0.1:9876`).

### 5.1 Addon in Blender installieren + Server starten

```bash
# Addon-Datei blender_mcp.py nach:
#   ~/.config/blender/5.2/scripts/addons/
# Blender GUI starten und im 3D-Viewport:
#   Sidebar (N) -> "MCP for Blender" -> Connect to MCP server
# ODER headless aktivieren:
blender --python-expr "import bpy, addon_utils; addon_utils.enable('blender_mcp', default_set=True, persistent=True)"
```

Der MCP-Server startet automatisch auf Port **9876** (Einstellung
`auto_start_server` im Addon-Panel). Prüfen:

```bash
ss -tln | grep 9876
# LISTEN 127.0.0.1:9876
```

### 5.2 OpenCode-seitig registrieren (gleiche opencode.jsonc)

```jsonc
  "mcp": {
    "blender": {
      "type": "local",
      "command": ["/home/admin/.local/bin/uvx", "mcp-for-blender"],
      "enabled": true
    }
  }
```

`uvx mcp-for-blender` bzw. `uv tool install mcp-for-blender` zieht die
Bridge automatisch. Die Bridge redet mit Blender über Socket 9876.

> **Fehlerbild „Could not connect to Blender at localhost:9876“**
> heißt: Blender läuft nicht oder das Addon-Panel ist nicht verbunden.
> Blender starten, Addon verbinden – der MCP-Tool-Call danach funktioniert.

Wichtige MCP-Tools (werden im Code-Mode aufgerufen):
`get_addon_status`, `get_scene_info`, `execute_blender_code`, `look`.

## 6. Ablauf / Prompts dieser Session

1. **Prompt:** *„Lies die aktuelle Blender-Szene über MCP aus und erstelle
   einen Würfel mit 2 m Kantenlänge an (0, 0, 1).“*
   → `get_scene_info` (Szene war leer bis auf Startup-Cube), dann
   `primitive_cube_add(size=2.0, location=(0,0,1))` → `Wuerfel_2m`,
   Dimensionen 2×2×2 verifiziert.

2. **Prompt:** *„bau mir einen menschen mit einer lauf animation“*
   → 17-Knochen-Armatur `HumanRig` + 22 Primitiv-Körperteile
   (Bone-Parenting), Action `RunCycle` (24 Frames, Cycles-Loop).
   Siehe `build_figur.py` / `animiere_lauf.py`.

3. **Prompt:** *„und lösch alles andere“* → Cube + Würfel entfernt.

4. **Prompt:** *„nimm dafür makehuman / oder bau es schnell und einfach“*
   → MakeHuman nicht installiert;Primitive-Variante behalten.

5. **Prompt:** *„hoch auf GitHub mit Anleitung + Doku“* → dieses Repo.

## 7. Troubleshooting

| Symptom | Ursache / Lösung |
|---|---|
| `action.fcurves` AttributeError | Blender 4.4+ Slotted Actions → `action.layers[].strips[].channelbag(slot).fcurves` |
| Körperteile springen nach Bone-Parenting | `matrix_world` nach dem Parenting zurückschreiben |
| MCP: Connection refused :9876 | Blender-Addon nicht verbunden (Panel → Connect) |
| llama-server antwortet 401 | `--api-key-file` vergessen oder falscher Bearer-Token |
| Modell lädt langsam | `--load-mode none` lädt erst beim ersten Request – normal |