# BhashaGuru Studio

A voice-first active recall study app built with **Python**, **Streamlit**, and **Sarvam AI** for the **Sarvam Year-End Hackathon (December 25–30, 2026 — Resolution: Learn a New Skill)**.

Hear a tough question, explain it out loud in your language, and get bluff-checked in seconds—across **11 full-stack languages (10 Indian languages + Indian English)** and **23 OCR/speech input languages**.

- **Live App:** https://bhashaguru-studio.streamlit.app/
- **Repository:** https://github.com/VamsiMukesh/bhashaguru
- **Demo Video:** https://drive.google.com/file/d/12_vb2384n0heWnixduefRL42vueuHSPk/view?usp=sharing

---

## Why BhashaGuru?

Reading notes passively creates the *illusion* of knowing. BhashaGuru turns passive PDFs, notes, and starter packs into the core spoken recall loop (**Listen → Explain → Bluff-check**), embracing how Indian learners naturally code-mix native languages with English technical terms.

## Core Flow & Features

- **Home Page & 60s Viva Demo** — One-click **`Try a 60s Viva Demo`** launches a starter deck straight into Viva Boss with no login required, paired with an animated pipeline overview and multi-input command bar (PDF, TXT/MD/CSV, pasted notes, or voice).
- **Study Hub** — 15 built-in starter packs (45 flashcards), Document AI PDF parsing (up to 20 pages / 25 MB), custom note paste, **Audio Cheat-Sheet** generation with Bulbul v4 Flash playback, and optional **Content Studio Dubbing** to localize the spoken TL;DR into another Indian language.
- **Multilingual Document Summarizer & Interactive Mind Maps** — Turn any PDF, note, or topic directly from the composer into a structured study summary (TL;DR, key points, glossary terms, recall prompts, optional TTS audio) or a self-contained obsidian-glass SVG mind map with collapsible mobile tree, outline view, and `.svg`/`.md` downloads across 23 languages.
- **Teach Chintu (Feynman Reverse Tutor)** — Explain concepts by text or voice to fix a confused junior's misconception, graded by Sarvam Prism.
- **Viva Boss** — Oral defense across Warm-up, Standard, and Boss tiers with 3 HP and a calibrated Bluff-o-Meter.
- **Vibe Studio** — Ask any doubt through 4 selectable teaching personas, including side-by-side 2-persona comparison.
- **Progress & Weak-Spots Deck** — XP & level progression, Prism accuracy/clarity/bluff averages and charts, voice/text retries for missed questions, Markdown report export, and sample-stats preview.

## Architecture & Verified Sarvam AI Stack

```text
PDF / Notes / Voice / Starter Pack
   │
   ├─ Document AI (Parse)      → Structured Markdown (23 languages, ≤20 pages)
   ├─ Saaras v4 (STT)          → Codemix or translate transcription (≤30s, keyterms)
   ├─ Sarvam-105B (LLM)        → Study Kits, Chintu doubts, Viva prompts, hints, personas
   ├─ Sarvam Prism (Decisions) → 0–3 accuracy & clarity, bluff probability, verdict
   ├─ Bulbul v4 Flash (TTS)    → Spoken replies & TL;DR WAV audio (11 languages)
   └─ Content Studio (Dubbing) → Localizes Audio Cheat-Sheet WAV across 12 languages
```

| Product / Model | Status in Code | Role in BhashaGuru |
| --- | --- | --- |
| **Sarvam-105B** | Active (`chat.completions`) | Study Kits, Chintu misconceptions, Viva prompts, reactions, hints, personas |
| **Saaras v4 (STT)** | Active (`speech_to_text.transcribe`) | `codemix` & `translate` transcription with technical keyterm biasing (≤30s) |
| **Bulbul v4 Flash (TTS)** | Active (`text_to_speech.convert`) | Per-session WAV synthesis with pace & expressiveness controls (11 languages) |
| **Document AI (Parse)** | Active (`doc_ai.parse`) | Printed/scanned PDFs → Markdown across 23 languages (≤20 pages / 25 MB) |
| **Sarvam Prism** | Active (`decisions.create`) | Calibrated 0–3 accuracy/clarity scores, bluff risk, and grading verdicts |
| **Content Studio (Dubbing)** | Active (`dubbing.*`) | Optional async localization of Audio Cheat-Sheet WAV clips (12 languages) |

> **Platform limits:** Saaras v4 recordings support up to **30 seconds**. Document AI Parse supports PDFs up to **20 pages** / **25 MB**. Voice playback uses in-memory per-session WAV bytes so concurrent visitors never overwrite each other's audio.

## Run Locally

**Requirements:** Python **3.10+** and a Sarvam AI API key.

```bash
git clone https://github.com/VamsiMukesh/bhashaguru.git
cd bhashaguru

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Add your key to .env: SARVAM_API_KEY=your_sarvam_api_key_here

streamlit run app.py
```

Optional API smoke test:
```bash
python test_sarvam.py
```

## Deploy on Streamlit Community Cloud

1. Push to GitHub (verify `.env` and `.streamlit/secrets.toml` are untracked).
2. Create an app pointing to `app.py`.
3. Under **App Settings → Secrets**, add:
   ```toml
   SARVAM_API_KEY = "your_sarvam_api_key_here"
   ```
4. Deploy. `bhashaguru_core.py` reads `os.environ["SARVAM_API_KEY"]` first and falls back to `st.secrets["SARVAM_API_KEY"]` automatically.

> **Persistence note:** `bhashaguru_data/progress.json` provides single-user JSON persistence locally and is ephemeral across restarts on Streamlit Community Cloud.
