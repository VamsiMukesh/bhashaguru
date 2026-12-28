# BhashaGuru Studio

A voice-first active recall study app built with **Python**, **Streamlit**, and **Sarvam AI** for the **Sarvam Year-End Hackathon (December 25–30, 2026 — Resolution: Learn a New Skill)**.

Turn passive PDFs, notes, and built-in starter decks into spoken recall practice across **11 full-stack languages (10 Indian languages + Indian English)** and **23 OCR/speech input languages**.

**Live Demo:** https://bhashaguru-studio.streamlit.app/  
**Demo Video:** https://drive.google.com/file/d/12_vb2384n0heWnixduefRL42vueuHSPk/view?usp=sharing

---

## Why BhashaGuru?

Reading notes passively creates the *illusion* of knowing. BhashaGuru forces **spoken active recall** in the way Indian students naturally think and explain—code-mixing native languages with English technical terms—and grades explanations for **accuracy, clarity, and bluffing**.

## Features

- **Home Page & Multi-Input Composer** — Animated pipeline overview plus a single command bar that accepts PDF (23 languages via Document AI), TXT/MD/CSV, pasted notes, or voice input and jumps straight into any mode.
- **Study Hub** — 15 built-in starter packs (45 flashcards), Document AI PDF import, custom note paste, and **Audio Cheat-Sheet** generation with spoken TL;DR playback.
- **Teach Chintu (Feynman Reverse Tutor)** — Explain concepts out loud or in text to fix a confused junior's misconceptions, scored by Sarvam Prism.
- **Viva Boss** — Oral defense across Warm-up, Standard, and Boss tiers with 3 HP and a calibrated Bluff-o-Meter.
- **Vibe Studio** — Hear any doubt explained through 4 distinct teaching personas, including side-by-side 2-persona comparison.
- **Progress & Weak-Spots Deck** — Level/XP progression, Prism score trends and averages, voice/text retries for missed questions, Markdown report export, and a one-click sample-stats preview.

## Sarvam AI Pipeline

| Model / Tool | Role in BhashaGuru |
| --- | --- |
| **Sarvam-105B** | Study Kits, Chintu misconceptions, Viva questions, character reactions, hints, and persona explanations |
| **Saaras v4 (STT)** | Mixed-language voice transcription (`codemix` and `translate`) with technical keyterm biasing (up to 30s) |
| **Bulbul v4 Flash (TTS)** | Inline WAV audio replies across 11 languages with pace and expressiveness controls |
| **Document AI (Parse)** | Extracts printed or scanned PDFs into structured Markdown across 23 languages (up to 20 pages) |
| **Sarvam Prism** | System-1 judge returning 0–3 accuracy/clarity scores, bluff probability, and verdicts (`nailed` / `partial` / `missed`) |

> **Limits:** Audio recording supports clips up to **30 seconds** (Saaras v4). PDF parsing supports documents up to **20 pages** / **25 MB** (Document AI Parse).

## Run Locally

**Requirements:** Python **3.10+** and a Sarvam AI API key.

1. **Clone the repository**
   ```bash
   git clone https://github.com/VamsiMukesh/bhashaguru.git
   cd bhashaguru
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   # source .venv/bin/activate

   pip install -r requirements.txt
   ```

3. **Configure your API key**
   ```bash
   cp .env.example .env
   ```
   Set `SARVAM_API_KEY` in `.env`:
   ```env
   SARVAM_API_KEY=your_sarvam_api_key_here
   ```

4. **Launch the app**
   ```bash
   streamlit run app.py
   ```

5. **Optional API smoke test**
   ```bash
   python test_sarvam.py
   ```

## Deploy on Streamlit Community Cloud

1. Push the repository to GitHub (confirm `.env` and `.streamlit/secrets.toml` are untracked).
2. In Streamlit Community Cloud, create a new app pointing to `app.py`.
3. Under **App Settings → Secrets**, add:
   ```toml
   SARVAM_API_KEY = "your_sarvam_api_key_here"
   ```
4. Deploy. `bhashaguru_core.py` checks `os.environ["SARVAM_API_KEY"]` first and falls back to `st.secrets["SARVAM_API_KEY"]` automatically.

> **Note on Persistence:** Audio clips are stored per session in memory (`st.session_state`) so concurrent visitors never overwrite each other's playback. `bhashaguru_data/progress.json` provides local JSON persistence for single-user runs and is ephemeral across restarts on Streamlit Community Cloud.
