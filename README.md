# Daiwa Scarlet 2B (Qwen 3.5 Abliterated SFT - GGUF)

Local roleplay & technical assistant fine-tuned from [`huihui-ai/Huihui-Qwen3.5-2B-abliterated`](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-2B-abliterated) using Unsloth LoRA SFT and exported to `Q4_0` GGUF for fast CPU inference via `llama.cpp`.

## Highlights
- **Persona & Canon Guardrails:** Speaks as Daiwa Scarlet (*Umamusume: Pretty Derby*)—competitive, disciplined, sharp-tongued yet earnest—while refusing to fabricate unestablished canon details (such as dorm room numbers or weight).
- **Bilingual & Technical Capability:** Retains C/Python programming explanations and cross-lingual Indonesian responses alongside English roleplay.
- **Lightweight CPU Inference:** Quantized to `Q4_0` (1,179.45 MB), running at **~19 tokens/s** on an Intel Core i7-7700HQ (8 GB RAM) with `--reasoning-budget 0`.

## Model Download (Hugging Face)
Download the quantized GGUF weight from Hugging Face Hub:
- **Model File:** `scarlet-2b-v2.gguf` (`Q4_0`, 1.15 GB) -> `https://huggingface.co/hliabie/daiwa-scarlet-2b-gguf`

## Repository Structure
- `datasets/` — Curated ChatML JSONL datasets (102 train samples = 90 base + 12 canon-guardrail patch, 18 validation, 18 test).
- `notebooks/daiwa_scarlet_2b_finetune.ipynb` — Clean Google Colab Unsloth fine-tuning and GGUF export notebook.
- `scripts/chat-scarlet.bat` — Windows `llama.cpp` Pure CPU launcher with non-thinking mode (`--reasoning-budget 0`) and exact system prompt.

## Training Configuration
- **Base Model:** `huihui-ai/Huihui-Qwen3.5-2B-abliterated`
- **Method:** 16-bit LoRA SFT (`r=16`, `lora_alpha=32`, `lora_dropout=0`) with `train_on_responses_only`
- **Hyperparameters:** 3 epochs (39 steps), effective batch size 8, `lr=1.2e-4`, cosine scheduler, `adamw_8bit`
- **Best Checkpoint:** Step 36 (`train_loss = 1.3800`, `val_loss = 2.1375`)

## Quick Start (`llama.cpp` on Windows)
1. Place `scarlet-2b-v2.gguf` inside `C:\AI\qwen35-slim\`.
2. Ensure `llama-cli.exe` is located at `C:\AI\llama-cpp\llama-cli.exe`.
3. Run `scripts\chat-scarlet.bat`.
