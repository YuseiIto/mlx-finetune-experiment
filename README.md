# MLX Fine-Tuning Workshop

This repository provides a simple workflow for fine-tuning Large Language Models (LLMs) on Apple Silicon using the [MLX](https://github.com/ml-explore/mlx) framework. It serves as a public archive of personal experiments for learning purposes.

## Prerequisites

- **Mac with Apple Silicon**
- **[uv](https://docs.astral.sh/uv/)** for Python package management

## Workflow

### 1. Install Dependencies

Set up the environment and install necessary packages using `uv`:

```bash
uv sync
```

### 2. Prepare the Dataset

This experiment uses a Twitter (X) archive to fine-tune the model on a specific writing style.

1. Export your data from Twitter and locate `tweets.js` in the archive.
2. Place `tweets.js` in the root of this repository.
3. Run the preprocessing script:

```bash
# Cleans and splits tweets into train.jsonl and valid.jsonl
python preprocess.py
```

### 3. Prepare the Base Model

Convert the base model from Hugging Face `safetensors` to the MLX format.
*Note: This step can be skipped if the model is already available in MLX format on the Hugging Face Hub.*

```bash
mlx_lm.convert \
    --hf-path Qwen/Qwen3.5-35B-A3B-Base \
    -q \
    --q-bits 4 \
    --mlx-path ./qwen3.5-35b-a3b-base-4bit-mlx
```

### 4. Fine-tune the Model

Run the fine-tuning process using LoRA (Low-Rank Adaptation) to generate adapters:

```bash
mlx_lm.lora \
    --model "./qwen3.5-35b-a3b-base-4bit-mlx" \
    --train \
    --data . \
    --iters 1000 \
    --batch-size 4
```

### 5. Verify the Results

Test the fine-tuned model by generating text. Setting the `--prompt` to a single space allows the model to generate text based on the learned distribution without additional context:

```bash
mlx_lm.generate \
    --model "./qwen3.5-35b-a3b-base-4bit-mlx" \
    --adapter-path ./adapters \
    --prompt " " \
    --max-tokens 100 \
    --temp 0.8
```
