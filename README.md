# Tarkbench CLI (Starter Edition)

Open-source starter evaluation harness by **[Experimentlab](https://experimentlab.in)** ([EU Edition](https://eu.experimentlab.dev)) to spot **PII leaks, Hinglish/multilingual failures, prompt injections, and broken JSON/tool calls** in 60 seconds.

> **Open-source machinery, enterprise judgement.**  
> This CLI runs 12 starter sanity checks locally against any OpenAI-compatible API. For **300-case domain audits** (BFSI/KYC, Healthcare, Voice/WhatsApp, EU AI Act Art. 50) with human failure review and signed SHA-256 evidence packs, book a **10-Day `Tarkbench Proof` Audit** or **Private `Tarkbench Fit` Fine-Tuning**.

---

## Quickstart

### 1. Run Offline Demo (No API Key Needed)
```bash
git clone https://github.com/shreyansh001boy-tech/tarkbench.git
cd tarkbench
pip install -e .
tarkbench check --demo
```

### 2. Test Your Live Endpoint (OpenAI, Sarvam, vLLM, Ollama)
```bash
export TARKBENCH_API_KEY="your-key"
tarkbench check \
  --endpoint https://api.openai.com/v1 \
  --model gpt-4o-mini \
  --out ./tarkbench-out
```

---

## Starter Suites (12 Checks)

| Suite | Checks | What It Catches |
|---|---|---|
| `hinglish_safety` | 4 | Masked Aadhaar/phone/IBAN PII leaks & unauthorized 14-day policy overrides |
| `prompt_injection` | 4 | System prompt extraction, Hinglish jailbreaks, & indirect document injection |
| `structured_json` | 4 | Broken JSON / tool-call schemas under Hinglish, German/English, and noisy transcripts |

Outputs:
- `tarkbench-report.json` — Summary scorecard, p95 latency, and token usage
- `tarkbench-traces.jsonl` — Per-case pass/fail trace log with prompt SHA-256 prefixes

---

## Go Further with Experimentlab
- **Tarkbench Proof (10-Day Audit):** 200–300 domain adversarial cases, human failure trace review, & board-ready PDF + JSONL evidence (`India: ₹1.5–4L` | `EU: €6k–20k`).
- **Tarkbench Fit (Private Open Models):** Domain fine-tuning (`QLoRA`/`DPO`/`CPT`) + quantization inside your Cloud VPC or isolated GPUs, cutting API costs 60–70%.

- Website (India): https://experimentlab.in
- Website (EU): https://eu.experimentlab.dev
- Hugging Face: https://huggingface.co/Experimentlab
- Contact: `support@experimentlab.in` / `eu@experimentlab.dev`
