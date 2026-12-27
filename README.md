# BhashaGuru Studio

A voice-first active recall study app built with **Python**, **Streamlit**, and **Sarvam AI**. Turn passive PDFs, notes, and built-in starter decks into spoken recall practice across **11 full-stack Indian & English voices** and **23 input languages**.

## Features

- **Home Page & Multi-Input Composer** — Animated pipeline overview plus a command bar that accepts PDF (23 languages via Document AI), TXT/MD/CSV, pasted notes, or voice input and jumps straight into any mode.
- **Study Hub** — 15 built-in starter packs, quick flashcards, Document AI PDF import, custom note paste, and **Audio Cheat-Sheet** generation with spoken TL;DR playback.
- **Teach Chintu (Feynman Reverse Tutor)** — Explain concepts out loud to correct a confused junior's misconceptions, scored by Sarvam Prism.
- **Viva Boss** — Oral defense across Warm-up, Standard, and Boss tiers with 3 HP and a calibrated Bluff-o-Meter.
- **Vibe Studio** — Hear any doubt explained through selectable teaching personas, including side-by-side 2-persona comparison.
- **Progress & Weak-Spots Deck** — Level-to-level XP tracking, Prism averages and score charts, local JSON persistence, voice/text gap retries, Markdown report export, and a one-click sample-stats toggle.

## Sarvam AI Stack

| Model / Tool | Role in BhashaGuru |
| --- | --- |
| **Sarvam-105B** | Study Kits, misconceptions, viva questions, character replies, and persona explanations |
| **Saaras v4 (STT)** | Mixed-language voice transcription (`codemix` and `translate`) with technical keyterms |
| **Bulbul v4 Flash (TTS)** | Inline WAV audio replies with pace and expressiveness controls |
| **Document AI (Parse)** | Extracts printed or scanned PDFs into structured Markdown across 23 languages |
| **Sarvam Prism** | System-1 scoring returning 0–3 accuracy/clarity scores, bluff probability, and verdicts |

**Live Demo:** https://bhashaguru-studio.streamlit.app/
**Demo Video:** https://drive.google.com/file/d/12_vb2384n0heWnixduefRL42vueuHSPk/view?usp=sharing

## Setup & Run Locally

1. **Clone the repository**
   ```bash
   git clone [https://github.com/VamsiMukesh/bhashaguru.git](https://github.com/VamsiMukesh/bhashaguru.git)
   cd bhashaguru