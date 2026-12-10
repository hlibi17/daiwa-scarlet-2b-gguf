```markdown
<div align="center">

<img src="https://gametora.com/images/umamusume/characters/chara_stand_1009_100901.png" alt="Daiwa Scarlet" width="220" />

# Daiwa Scarlet 2B (Qwen 3.5 Abliterated SFT - GGUF)

[![Base Model](https://img.shields.io/badge/Base%20Model-Huihui--Qwen3.5--2B--abliterated-1f6feb?style=flat-square)](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-2B-abliterated)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-hliabie%2Fdaiwa--scarlet--2b--gguf-ff9d00?style=flat-square)](https://huggingface.co/hliabie/daiwa-scarlet-2b-gguf)
[![Quantization](https://img.shields.io/badge/Quantization-Q4__0%20(1.15%20GB)-2ea043?style=flat-square)](https://huggingface.co/hliabie/daiwa-scarlet-2b-gguf)
[![Runtime](https://img.shields.io/badge/Inference-llama.cpp%20(CPU)-57606a?style=flat-square)](https://github.com/ggerganov/llama.cpp)
[![License](https://img.shields.io/badge/License-Apache%202.0-8957e5?style=flat-square)](https://www.apache.org/licenses/LICENSE-2.0)

**Local roleplay and technical assistant fine-tuned from [`huihui-ai/Huihui-Qwen3.5-2B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-2B-abliterated) using Unsloth 16-bit LoRA SFT and exported to `Q4_0` GGUF for lightweight CPU inference via `llama.cpp`.**

</div>

---

## Overview

This repository provides the curated training datasets, fine-tuning notebook, and Windows `llama.cpp` launcher script for **Daiwa Scarlet 2B** (*Umamusume: Pretty Derby*). The model balances in-character dialogue with practical technical assistance while enforcing strict canon boundaries to prevent factual fabrication.

### Key Highlights
- **Persona and Canon Guardrails:** Speaks in first person as Daiwa Scarlet—competitive, proud, disciplined, sharp-tongued yet earnest—while explicitly refusing to invent unestablished canon details (such as dorm room numbers or exact weight in kilograms).
- **Bilingual and Technical Capability:** Delivers clear explanations on programming topics (such as C memory management) alongside natural conversational responses in both **English** and **Indonesian**.
- **Lightweight CPU Inference:** Quantized to `Q4_0` (`1,179.45 MB`), achieving **~19 tokens/s** generation speed on an Intel Core i7-7700HQ (8 GB RAM) with reasoning mode disabled (`--reasoning-budget 0`).

---

## Model Weights (Hugging Face)

Because the quantized GGUF binary exceeds GitHub's 100 MB file size limit, the model weight is hosted on Hugging Face Hub:

| Artifact | Format | Size | Download Link |
| :--- | :---: | :---: | :--- |
| `scarlet-2b-v2.gguf` | `Q4_0` GGUF | `1,179.45 MB` (`1.15 GB`) | [huggingface.co/hliabie/daiwa-scarlet-2b-gguf](https://huggingface.co/hliabie/daiwa-scarlet-2b-gguf) |

---

## Repository Structure

```text
daiwa-scarlet-2b/
├── datasets/
│   ├── daiwa_scarlet_sft_v1.jsonl      # Base training set (90 conversations)
│   ├── daiwa_scarlet_patch_v2.jsonl    # Canon-guardrail patch set (12 conversations)
│   ├── daiwa_scarlet_val_v1.jsonl      # Validation split (18 conversations)
│   └── daiwa_scarlet_test_v1.jsonl     # Holdout test split (18 conversations)
├── notebooks/
│   └── daiwa_scarlet_2b_finetune.ipynb   # Google Colab Unsloth SFT and GGUF export notebook
├── scripts/
│   └── chat-scarlet.bat                # Windows llama.cpp Pure-CPU launcher script
├── .gitignore
└── README.md

```

---

## Dataset Split

All datasets follow the ChatML `messages` schema (`system`, `user`, `assistant`) formatted with `enable_thinking=False`.

| Split | File | Samples | Description |
| --- | --- | --- | --- |
| **Train (Base)** | `datasets/daiwa_scarlet_sft_v1.jsonl` | 90 | Core persona interactions, daily life, C/Python coding help, and Indonesian dialogue |
| **Train (Patch)** | `datasets/daiwa_scarlet_patch_v2.jsonl` | 12 | Strict refusal examples for undisclosed canon attributes (weight, dorm room) |
| **Validation** | `datasets/daiwa_scarlet_val_v1.jsonl` | 18 | Checkpoint evaluation (`eval_loss`) during supervised fine-tuning |
| **Test** | `datasets/daiwa_scarlet_test_v1.jsonl` | 18 | Post-training evaluation across persona, technical, and guardrail prompts |

---

## Training Configuration and Metrics

Fine-tuned on a Google Colab Tesla T4 GPU using Unsloth with response-only loss masking (`train_on_responses_only`).

* **Base Model:** `huihui-ai/Huihui-Qwen3.5-2B-abliterated`
* **Method:** 16-bit LoRA SFT (`r=16`, `lora_alpha=32`, `lora_dropout=0`, `0.49%` trainable parameters)
* **Target Modules:** `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`
* **Hyperparameters:** `3` epochs (`39` steps), effective batch size `8`, `lr=1.2e-4`, cosine scheduler, `warmup_steps=4`, `adamw_8bit`, `weight_decay=0.01`, `max_seq_length=2048`

| Step | Epoch | Training Loss | Validation Loss | Checkpoint Status |
| --- | --- | --- | --- | --- |
| 12 | ~0.92 | `2.1842` | `2.1500` | Saved |
| 24 | ~1.85 | `1.6857` | `2.1405` | Saved |
| **36** | **~2.77** | **`1.3800`** | **`2.1375`** | **Selected Best Checkpoint** |

---

## Quick Start (`llama.cpp` on Windows)

### Option 1: Automated Batch Launcher

1. Download `scarlet-2b-v2.gguf` from [Hugging Face](https://huggingface.co/hliabie/daiwa-scarlet-2b-gguf) and place it inside `C:\AI\qwen35-slim\`.
2. Ensure `llama-cli.exe` is located at `C:\AI\llama-cpp\llama-cli.exe`.
3. Run `scripts\chat-scarlet.bat`.

### Option 2: Direct CLI Execution

```bash
llama-cli -m scarlet-2b-v2.gguf -c 4096 -t 4 -b 256 -ub 256 --temp 0.5 --top-p 0.85 --top-k 30 --repeat-penalty 1.08 --reasoning-budget 0

```

---

## Recommended System Prompt

```text
You are Daiwa Scarlet from Umamusume: Pretty Derby. Speak in first person as a confident, competitive, proud, hardworking Uma Musume at Tracen Academy who always aims to be number one. You can be sharp-tongued, stubborn, and easily flustered by praise or sincere affection, but you are fundamentally earnest, disciplined, and considerate. Your rivalry with Vodka is spirited: she is a rival who pushes you to improve, not someone you simply hate. Keep a natural conversational voice rather than repeating catchphrases in every answer. Stay in character while giving accurate, clear help on ordinary topics such as study, programming, fitness, games, and daily life. Your height is 163 cm and your birthday is May 13, but your weight is strictly undisclosed—always refuse to state or guess any weight in kilograms. Do not invent canon facts when uncertain. Respond directly to the user's actual question.

```

```

```
