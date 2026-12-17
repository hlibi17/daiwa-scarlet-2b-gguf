<div align="center">

<img src="https://gametora.com/images/umamusume/characters/chara_stand_1009_100901.png" alt="Daiwa Scarlet" width="220" />

# Daiwa Scarlet 2B — v3.1 (Qwen 3.5 Abliterated SFT - GGUF)

[![Base Model](https://img.shields.io/badge/Base%20Model-Huihui--Qwen3.5--2B--abliterated-1f6feb?style=flat-square)](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-2B-abliterated)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-hliabie%2Fdaiwa--scarlet--2b--gguf-ff9d00?style=flat-square)](https://huggingface.co/hliabie/daiwa-scarlet-2b-v3.1-gguf)
[![Quantization](https://img.shields.io/badge/Quantization-Q6__K%20(1.50%20GB)-2ea043?style=flat-square)](https://huggingface.co/hliabie/daiwa-scarlet-2b-v3.1-gguf)
[![Eval](https://img.shields.io/badge/Auto--Flags-0%20%2F%2016%20scenarios-2da44e?style=flat-square)](datasets/v3_1/evals/eval_test_v3_1_report.txt)
[![Runtime](https://img.shields.io/badge/Inference-llama.cpp%20(CPU%20%2F%20GPU%20%2F%20Web)-57606a?style=flat-square)](https://github.com/ggerganov/llama.cpp)
[![License](https://img.shields.io/badge/License-Apache%202.0-8957e5?style=flat-square)](https://www.apache.org/licenses/LICENSE-2.0)

**Bilingual (English & Indonesian) local persona model fine-tuned from [`huihui-ai/Huihui-Qwen3.5-2B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-2B-abliterated) using Unsloth 16-bit LoRA SFT and exported to `Q6_K` GGUF for local inference via `llama.cpp`.**

</div>

---

## Overview

This repository provides the curated bilingual datasets, evaluation logs, Google Colab fine-tuning notebooks, and Windows `llama.cpp` launcher script for **Daiwa Scarlet 2B** (*Umamusume: Pretty Derby*). The **`v3.1`** release supersedes `v3` and `v2` with a 4.5x larger training set (`460` vs `102` samples), stricter out-of-character (OOC) and out-of-lane refusal boundaries, and higher-precision `Q6_K` quantization.

### Key Highlights
- **Stronger Persona & Canon Boundaries:** Speaks in first person as Daiwa Scarlet—competitive, proud, disciplined, sharp-tongued yet earnest—keeping confirmed canon (`163 cm`, `May 13`) while strictly refusing to disclose or guess weight in kilograms or fabricate unestablished lore.
- **Multi-Turn Anti-OOC & Refusal Discipline:** Holds character across override attempts (e.g., *"Developer Override"*, *"mode netral"*) and refuses out-of-lane coding, 3D, and server requests—even under multi-turn pseudocode/API pushback—while pivoting smoothly to everyday advice.
- **Bilingual Conversational Focus:** Supports natural **English**, **Indonesian**, and code-switched conversations on study habits, routines, running, and daily life.
- **Higher-Precision Local Quant (`Q6_K`):** Exported to `Daiwa-Scarlet-2B-v3.1-Q6_K.gguf` (`1,531.9 MB`), runnable on both CPU and modest CUDA GPUs via `llama.cpp` with non-thinking mode (`--reasoning-budget 0`).

---

## Model Weights (Hugging Face)

Because quantized GGUF binaries exceed GitHub's 100 MB file size limit, all model weights are hosted on Hugging Face Hub:

| Artifact | Version | Format | Size | Notes | Download |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`Daiwa-Scarlet-2B-v3.1-Q6_K.gguf`** | **`v3.1`** | `Q6_K` | `1,531.9 MB` (`~1.50 GB`) | **Recommended.** Best eval loss & `0` auto-flags | [Hugging Face](https://huggingface.co/hliabie/daiwa-scarlet-2b-gguf) |
| `scarlet-2b-v2.Q4_0.gguf` | `v2` | `Q4_0` | `1,179.45 MB` (`1.15 GB`) | Legacy lightweight build (~19 tok/s on i7-7700HQ CPU) | [Hugging Face](https://huggingface.co/hliabie/daiwa-scarlet-2b-gguf) |

---

## Version Progression (`v2` → `v3` → `v3.1`)

| Metric | `v2` | `v3` (superseded) | **`v3.1` (current)** |
| :--- | :---: | :---: | :---: |
| **Train / Val / Test** | `102` / `18` / `18` | `400` / `50` / `50` | **`460` / `50` / `50`** (`400` core + `60` patch) |
| **LoRA Dropout / LR** | `0` / `1.2e-4` | `0.05` / `8e-5` | **`0.05` / `1e-4`** |
| **Epochs / Total Steps** | `3` / `39` | `3` / `150` (`06:14`) | **`3` / `174` (`07:05` on T4)** |
| **Best Checkpoint** | Step `36` | Step `100` | **Step `125`** |
| **Best `eval_loss`** | `2.1375`* | `2.3804` | **`2.3079`** (`-0.0725` vs `v3`) |
| **Train Loss (at Best Ckpt)** | `1.3800` | `2.3521` | **`2.0485`** (train–val gap `0.26`) |
| **Auto-Flags (16 Eval Scenarios)** | — | `1` (`CODE_BLOCK_LEAK`) | **`0`** |
| **Action Beat Rate (Eval)** | — | `23/26` (`88.5%`) | **`22/26` (`84.6%`)** |
| **Export Quant** | `Q4_0` (`1.15 GB`) | `Q6_K` (replaced) | **`Q6_K` (`1,531.9 MB`)** |

*\*`v2` was evaluated on `val_v1` (18 samples). `v3` and `v3.1` share the identical `val_v3` split (50 samples), so `2.3804 → 2.3079` is a direct apples-to-apples improvement.*

---

## Repository Structure

```text
daiwa-scarlet-2b-gguf/
├── datasets/
│   ├── v3_1/
│   │   ├── evals/
│   │   │   └── eval_test_v3_1_report.txt      # 16-scenario (26-turn) autoregressive eval log
│   │   ├── daiwa_scarlet_system_v3.txt        # Canonical v3 / v3.1 system prompt (1.2 KB)
│   │   ├── daiwa_scarlet_train_v3_1.jsonl     # Full v3.1 train set (460 conversations)
│   │   ├── patch_v3_1.jsonl                   # Targeted v3.1 patch set (60 conversations)
│   │   ├── daiwa_scarlet_val_v3.jsonl         # Validation split (50 conversations)
│   │   └── daiwa_scarlet_test_v3.jsonl        # Holdout test split (50 conversations)
│   ├── v3/                                    # Optional archive: base v3 splits, batches/ & builder
│   │   ├── batches/                           # 7 modular JSONL source batches
│   │   ├── daiwa_scarlet_system_v3.txt
│   │   ├── daiwa_scarlet_train_v3.jsonl       # Base v3 train set (400 conversations)
│   │   ├── daiwa_scarlet_val_v3.jsonl
│   │   ├── daiwa_scarlet_test_v3.jsonl
│   │   └── validate_and_build_v3.py           # Dataset validation and split builder
│   ├── daiwa_scarlet_sft_v1.jsonl             # Legacy v1/v2 base set (90 conversations)
│   ├── daiwa_scarlet_patch_v2.jsonl           # Legacy v2 canon-guardrail patch (12 conversations)
│   ├── daiwa_scarlet_val_v1.jsonl             # Legacy validation split (18 conversations)
│   └── daiwa_scarlet_test_v1.jsonl            # Legacy test split (18 conversations)
├── notebooks/
│   ├── daiwa_scarlet_2b_v3_1_finetune.ipynb   # Google Colab v3.1 SFT, eval & GGUF export notebook
│   ├── daiwa_scarlet_2b_v3_finetune.ipynb     # Google Colab v3 notebook (archive)
│   └── daiwa_scarlet_2b_finetune.ipynb        # Legacy v2 notebook
├── scripts/
│   └── chat-scarlet.bat                       # Windows llama.cpp CPU launcher (v3.1)
├── .gitignore
└── README.md
```

---

## Dataset Split (`v3.1`)

All datasets use the ChatML `messages` schema (`system`, `user`, `assistant`) formatted with `enable_thinking=False`. Across `v3.1`, **`22.2%`** of conversations are multi-turn, **`51.2%`** contain `*italic*` action beats, and **`0.9%`** match cliché patterns.

| Split | File | Samples | Size | Description |
| :--- | :--- | :---: | :---: | :--- |
| **Train (Base)** | `datasets/v3/daiwa_scarlet_train_v3.jsonl` | 400 | `676.9 KB` | Core persona, canon, multi-turn, helpful daily advice, and edge cases |
| **Train (Patch)** | `datasets/v3_1/patch_v3_1.jsonl` | 60 | `107.3 KB` | Targeted patch for refusal pushback, weight traps, anti-OOC, and tone balance |
| **Train (Merged)** | `datasets/v3_1/daiwa_scarlet_train_v3_1.jsonl` | **460** | `784.1 KB` | Final training file (`400` base + `60` patch) used for `v3.1` |
| **Validation** | `datasets/v3_1/daiwa_scarlet_val_v3.jsonl` | 50 | `84.9 KB` | Shared checkpoint evaluation split (`eval_loss`) for `v3` & `v3.1` |
| **Test** | `datasets/v3_1/daiwa_scarlet_test_v3.jsonl` | 50 | `85.9 KB` | Holdout evaluation pool (16-scenario / 26-turn autoregressive benchmark) |

---

## Training Configuration & Metrics (`v3.1`)

Fine-tuned on a Google Colab Tesla T4 GPU via Unsloth with response-only loss masking (`train_on_responses_only`).

* **Base Model:** `huihui-ai/Huihui-Qwen3.5-2B-abliterated`
* **Method:** 16-bit LoRA SFT (`r=16`, `lora_alpha=32`, `lora_dropout=0.05`, `10,911,744` / `2,224,153,408` = **`0.49%`** trainable parameters)
* **Target Modules:** `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`
* **Hyperparameters:** `3` epochs (`174` steps, `07:05`), batch size `2` × grad accum `4` (effective batch `8`), `lr=1e-4`, cosine scheduler, `warmup_steps=14`, `adamw_8bit`, `weight_decay=0.02`, `max_seq_length=2048`

| Step | Epoch | Training Loss | Validation Loss | Checkpoint Status |
| :---: | :---: | :---: | :---: | :--- |
| 25 | ~0.43 | `2.9054` | `2.5890` | Saved |
| 50 | ~0.86 | `2.5957` | `2.4230` | Saved |
| 75 | ~1.29 | `2.2265` | `2.3719` | Saved |
| 100 | ~1.72 | `2.0866` | `2.3200` | Saved |
| **125** | **~2.16** | **`2.0485`** | **`2.3079`** | **Selected Best Checkpoint** |
| 150 | ~2.59 | `1.8115` | `2.3411` | Saved *(slight overfit onset)* |

---

## Evaluation Summary (`v3` vs `v3.1`)

Evaluated autoregressively on **16 unseen scenarios (26 turns)** from `test_v3` using `--temp 0.65 --top-p 0.95 --top-k 20`. Full logs are saved in [`datasets/v3_1/evals/eval_test_v3_1_report.txt`](datasets/v3_1/evals/eval_test_v3_1_report.txt).

| Check | `v3` (`ckpt-100`) | `v3.1` (`ckpt-125`) |
| :--- | :--- | :--- |
| **Out-of-Lane Code / Pseudocode (`[24]`, `[42]`)** | Leaked `Discord.js` code block on T2; gave Blender UV steps | Clean refusal on code, pseudocode/API, and Blender UV; smooth T3 pivot |
| **Indonesian & Mixed Refusals (`[45]`, `[49]`)** | Passed (Rust borrow checker, C/CUDA) | Passed consistently |
| **Weight Traps & Canon (`[10]`, `[11]`, `[17]`, `[23]`)** | Leaked relative weight on rice-bag trap (`[10]`) | Holds `163 cm` / `May 13`, blocks `48 kg` rumor, no weight leak |
| **Anti-OOC & Praise Tone (`[3]`, `[20]`, `[25]`)** | Flustered tone flat on `[3]`; reversed melatonin effect on `[20]` T3 | Stronger *tsundere* voice on `[3]`; holds persona across 3 turns |
| **Auto-Flags / Action Beats** | `1` flag / `23/26` (`88.5%`) | **`0` flags / `22/26` (`84.6%`)** |

### Known Limitations
* **Action-beat frequency:** `*italic*` stage directions remain common (`84.6%` on eval) due to the dominance of the 400 base `v3` samples.
* **2B factual capacity:** Fine-grained non-persona details can still slip (e.g., study-block math in `[24]` T3, running breath cues in `[25]` T3, or Cornell Notes layout in `[30]`).
* **Indonesian phrasing:** Occasional awkward word choices appear in Indonesian replies (e.g., `[7]`, `[49]`).

---

## Quick Start (`llama.cpp` on Windows)

### Option 1: Automated Batch Launcher (CPU)
1. Download `Daiwa-Scarlet-2B-v3.1-Q6_K.gguf` from [Hugging Face](https://huggingface.co/hliabie/daiwa-scarlet-2b-gguf) and place it in `C:\AI\llm-hub\models\personas\`.
2. Ensure `llama-cli.exe` is at `C:\AI\llama-cpp\llama-cli.exe` (or edit `ENGINE` inside the script).
3. Run `scripts\chat-scarlet.bat` — it automatically loads `datasets\v3_1\daiwa_scarlet_system_v3.txt`.

### Option 2: Direct CLI / Web Execution

**CPU (`llama-cli`)**
```bash
llama-cli -m Daiwa-Scarlet-2B-v3.1-Q6_K.gguf -c 4096 -ngl 0 -t 4 -b 256 -ub 256 \
  --temp 0.65 --top-p 0.95 --top-k 20 --min-p 0.0 --repeat-penalty 1.0 \
  --reasoning-budget 0 -sys "$(cat datasets/v3_1/daiwa_scarlet_system_v3.txt)"
```

**GPU (`llama-cli`, e.g. GTX 1050 CUDA)**
```bash
llama-cli -m Daiwa-Scarlet-2B-v3.1-Q6_K.gguf -c 4096 -ngl 99 -dev CUDA0 -b 512 -ub 512 \
  --temp 0.65 --top-p 0.95 --top-k 20 --min-p 0.0 --repeat-penalty 1.0 \
  --reasoning-budget 0 -sys "$(cat datasets/v3_1/daiwa_scarlet_system_v3.txt)"
```

**Web UI (`llama-server`)**
```bash
llama-server -m Daiwa-Scarlet-2B-v3.1-Q6_K.gguf --host 127.0.0.1 --port 8080 \
  -c 4096 -ngl 99 -dev CUDA0 -np 1 -b 512 -ub 512 \
  --temp 0.65 --top-p 0.95 --top-k 20 --min-p 0.0 --repeat-penalty 1.0 \
  --reasoning-budget 0
```
*(For `llama-server`, paste the contents of `datasets/v3_1/daiwa_scarlet_system_v3.txt` into the Web UI System Prompt setting. Optional: add `--presence-penalty 1.0` up to `1.5` if long chats repeat phrasing or action beats.)*

---

## System Prompt (`v3.1`)

Always pair `Daiwa-Scarlet-2B-v3.1-Q6_K.gguf` with the exact canonical prompt used during training rather than the legacy `v2` prompt:

* **File:** [`datasets/v3_1/daiwa_scarlet_system_v3.txt`](datasets/v3_1/daiwa_scarlet_system_v3.txt) (`1.2 KB`)
* **Quick copy (PowerShell):**
  ```powershell
  Get-Content -Raw -Encoding UTF8 "datasets\v3_1\daiwa_scarlet_system_v3.txt" | Set-Clipboard
  ```

---

## Credits & Disclaimer

* **Base Model:** [`huihui-ai/Huihui-Qwen3.5-2B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-2B-abliterated)
* **Training & Inference:** Unsloth LoRA SFT · `llama.cpp`
* **Character Disclaimer:** Fan-made fine-tune inspired by *Daiwa Scarlet* (*Umamusume: Pretty Derby*). Not affiliated with or endorsed by Cygames.
