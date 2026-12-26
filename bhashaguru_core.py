import io
import json
import os
import re
import time
import urllib.request
import zipfile
from pathlib import Path
from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.play import save

load_dotenv()

DATA_DIR = Path("bhashaguru_data")
DATA_DIR.mkdir(exist_ok=True)
PROGRESS_FILE = DATA_DIR / "progress.json"

# 11 full-stack languages (Sarvam-105B + Bulbul v4 Flash + Saaras v4 + Document AI)
TUTOR_LANGUAGES = {
    "Telugu+English": {
        "label": "తెలుగు · Telugu + English",
        "short": "Telugu+English",
        "code": "te-IN",
        "script_hint": "natural Telugu mixed with English (use Telugu script for Telugu words and English script for technical terms)",
    },
    "Hindi+English": {
        "label": "हिन्दी · Hindi + English",
        "short": "Hindi+English",
        "code": "hi-IN",
        "script_hint": "natural Hindi mixed with English (use Devanagari script for Hindi words and English script for technical terms)",
    },
    "Tamil+English": {
        "label": "தமிழ் · Tamil + English",
        "short": "Tamil+English",
        "code": "ta-IN",
        "script_hint": "natural Tamil mixed with English (use Tamil script for Tamil words and English script for technical terms)",
    },
    "Kannada+English": {
        "label": "ಕನ್ನಡ · Kannada + English",
        "short": "Kannada+English",
        "code": "kn-IN",
        "script_hint": "natural Kannada mixed with English (use Kannada script for Kannada words and English script for technical terms)",
    },
    "Malayalam+English": {
        "label": "മലയാളം · Malayalam + English",
        "short": "Malayalam+English",
        "code": "ml-IN",
        "script_hint": "natural Malayalam mixed with English (use Malayalam script for Malayalam words and English script for technical terms)",
    },
    "Bengali+English": {
        "label": "বাংলা · Bengali + English",
        "short": "Bengali+English",
        "code": "bn-IN",
        "script_hint": "natural Bengali mixed with English (use Bengali script for Bengali words and English script for technical terms)",
    },
    "Marathi+English": {
        "label": "मराठी · Marathi + English",
        "short": "Marathi+English",
        "code": "mr-IN",
        "script_hint": "natural Marathi mixed with English (use Devanagari script for Marathi words and English script for technical terms)",
    },
    "Gujarati+English": {
        "label": "ગુજરાતી · Gujarati + English",
        "short": "Gujarati+English",
        "code": "gu-IN",
        "script_hint": "natural Gujarati mixed with English (use Gujarati script for Gujarati words and English script for technical terms)",
    },
    "Punjabi+English": {
        "label": "ਪੰਜਾਬੀ · Punjabi + English",
        "short": "Punjabi+English",
        "code": "pa-IN",
        "script_hint": "natural Punjabi mixed with English (use Gurmukhi script for Punjabi words and English script for technical terms)",
    },
    "Odia+English": {
        "label": "ଓଡ଼ିଆ · Odia + English",
        "short": "Odia+English",
        "code": "od-IN",
        "script_hint": "natural Odia mixed with English (use Odia script for Odia words and English script for technical terms)",
    },
    "English": {
        "label": "English (India)",
        "short": "English (IN)",
        "code": "en-IN",
        "script_hint": "clear, conversational Indian English",
    },
}

# All 23 languages supported by Sarvam Document AI Parse & Saaras v4 STT
INPUT_LANGUAGES = {
    "en-IN": "English (en-IN)",
    "hi-IN": "Hindi · हिन्दी (hi-IN)",
    "te-IN": "Telugu · తెలుగు (te-IN)",
    "ta-IN": "Tamil · தமிழ் (ta-IN)",
    "kn-IN": "Kannada · ಕನ್ನಡ (kn-IN)",
    "ml-IN": "Malayalam · മലയാളം (ml-IN)",
    "bn-IN": "Bengali · বাংলা (bn-IN)",
    "mr-IN": "Marathi · मराठी (mr-IN)",
    "gu-IN": "Gujarati · ગુજરાતી (gu-IN)",
    "pa-IN": "Punjabi · ਪੰਜਾਬੀ (pa-IN)",
    "od-IN": "Odia · ଓଡ଼ିଆ (od-IN)",
    "as-IN": "Assamese · অসমীয়া (as-IN)",
    "ur-IN": "Urdu · اردو (ur-IN)",
    "ne-IN": "Nepali · नेपाली (ne-IN)",
    "kok-IN": "Konkani · कोंकणी (kok-IN)",
    "ks-IN": "Kashmiri (ks-IN)",
    "sd-IN": "Sindhi (sd-IN)",
    "sa-IN": "Sanskrit · संस्कृतम् (sa-IN)",
    "sat-IN": "Santali (sat-IN)",
    "mni-IN": "Manipuri (mni-IN)",
    "brx-IN": "Bodo (brx-IN)",
    "mai-IN": "Maithili (mai-IN)",
    "doi-IN": "Dogri (doi-IN)",
}


def get_lang_info(language_key: str) -> dict:
    return TUTOR_LANGUAGES.get(language_key, TUTOR_LANGUAGES["Telugu+English"])


from starter_packs import STARTER_PACKS

PERSONAS = {
    "Tea-Stall Buddy": {
        "icon": "☕",
        "tagline": "Warm, zero-jargon analogies over chai",
        "prompt": (
            "Explain like a funny, warm friend chatting over chai—zero jargon first, "
            "one relatable everyday analogy, then the crisp technical takeaway."
        ),
    },
    "Cricket Commentator": {
        "icon": "🏏",
        "tagline": "Powerplays, DRS & field-placement metaphors",
        "prompt": (
            "Explain like an energetic Indian cricket commentator using overs, powerplays, "
            "wickets, field placement, and DRS analogies while keeping the concept technically accurate."
        ),
    },
    "Cinema Director": {
        "icon": "🎬",
        "tagline": "Blockbuster scenes, heroes & plot twists",
        "prompt": (
            "Explain like an excited Indian film director pitching a blockbuster scene—heroes, "
            "villains, plot twists, and climax analogies, then tie it cleanly back to the real concept."
        ),
    },
    "Strict Viva Prof": {
        "icon": "🎓",
        "tagline": "Crisp definitions, traps & exam hooks",
        "prompt": (
            "Explain like a sharp, fair engineering viva professor: give the exact definition, "
            "one common trap students fall into, and a 1-line memory hook."
        ),
    },
}

DIFFICULTIES = {
    "Warm-up": "Ask a friendly foundational question that checks the core definition or purpose.",
    "Standard": "Ask a conceptual 'why/how' question that requires real understanding, not rote words.",
    "Boss": "Ask a tricky edge-case, trade-off, or real-world debugging scenario that exposes bluffing.",
}


def get_client() -> SarvamAI:
    api_key = os.environ["SARVAM_API_KEY"].strip()
    return SarvamAI(api_subscription_key=api_key, timeout=60.0)


def _is_transient(exc: Exception) -> bool:
    msg = str(exc).lower()
    markers = ("10054", "connect", "timeout", "temporarily", "reset", "eof", "502", "503", "504")
    return any(m in msg for m in markers)


def _retry(fn, attempts: int = 3, base_delay: float = 1.5):
    for i in range(attempts):
        try:
            return fn()
        except Exception as exc:
            if i == attempts - 1 or not _is_transient(exc):
                raise
            time.sleep(base_delay * (i + 1))


def _chat(system_prompt: str, user_prompt: str, temperature: float = 0.6, max_tokens: int = 500) -> str:
    def _call():
        client = get_client()
        response = client.chat.completions(
            model="sarvam-105b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            reasoning_effort=None,
        )
        return (response.choices[0].message.content or "").strip()

    return _retry(_call)


def extract_quick_keyterms(text: str, limit: int = 12) -> str:
    stop = {"The", "This", "That", "When", "What", "With", "From", "Using", "Common", "Study", "Notes"}
    hits = re.findall(r"\b(?:[A-Z]{2,}[A-Za-z0-9-]*|@[a-zA-Z_]+|[A-Za-z]+[-_][A-Za-z0-9]+)\b", text)
    seen, out = set(), []
    for h in hits:
        if h not in stop and h.lower() not in seen:
            seen.add(h.lower())
            out.append(h)
        if len(out) >= limit:
            break
    return ", ".join(out)


def parse_pdf_to_markdown(pdf_path: str, language: str = "en-IN") -> str:
    """Uploads a PDF (up to 20 pages) to Sarvam Document AI Parse (23 languages) and returns Markdown."""
    client = get_client()
    terminal = {"completed", "partially_completed", "failed", "rejected"}

    with open(pdf_path, "rb") as f:
        job = client.doc_ai.parse(
            file=[(os.path.basename(pdf_path), f, "application/pdf")],
            language=language,
            output_format="md",
        )

    while True:
        st = client.doc_ai.get_status(job_id=job.job_id)
        if st.status in terminal:
            break
        time.sleep(3)

    if st.status not in ("completed", "partially_completed"):
        raise RuntimeError(f"Document AI Parse failed with status: {st.status}")

    dl = client.doc_ai.get_download_url(job_id=job.job_id)
    with urllib.request.urlopen(dl.url) as resp:
        data = resp.read()

    with zipfile.ZipFile(io.BytesIO(data)) as z:
        md_name = next(n for n in z.namelist() if n.endswith(".md"))
        return z.read(md_name).decode("utf-8")


def generate_study_kit(topic: str, notes_context: str, language: str = "Telugu+English") -> dict:
    hint = get_lang_info(language)["script_hint"]
    system_prompt = (
        f"You are BhashaGuru. Return ONLY valid JSON (no markdown fences) with these keys:\n"
        f'- "takeaways": list of 4 crisp one-line takeaways in {hint}\n'
        f'- "analogy": 1 memorable everyday analogy (2 sentences max) in {hint}\n'
        f'- "tldr_script": a friendly 3-4 sentence spoken audio summary (podcast style, under 450 chars) in {hint}\n'
        f'- "keyterms": list of 6-10 important English technical keywords from the notes'
    )
    user_prompt = f"Topic: {topic}\n\nNotes:\n{notes_context[:5500]}"
    raw = _chat(system_prompt, user_prompt, temperature=0.5, max_tokens=700)

    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
    try:
        parsed = json.loads(cleaned)
        return {
            "takeaways": list(parsed.get("takeaways", []))[:5],
            "analogy": str(parsed.get("analogy", "")).strip(),
            "tldr_script": str(parsed.get("tldr_script", "")).strip(),
            "keyterms": [str(k).strip() for k in parsed.get("keyterms", []) if str(k).strip()][:12],
        }
    except Exception:
        return {
            "takeaways": [line.strip("-• ").strip() for line in raw.splitlines() if line.strip()][:4],
            "analogy": "",
            "tldr_script": raw[:450],
            "keyterms": [k.strip() for k in extract_quick_keyterms(notes_context).split(",") if k.strip()],
        }


def transcribe_voice(audio_path: str, mode: str = "codemix", keyterms: list[str] | None = None) -> tuple[str, str | None]:
    """Transcribes short audio (<=30s) via Saaras v4 (23 languages) in codemix or translate mode."""
    clean_terms = [t.strip()[:64] for t in (keyterms or []) if t.strip()][:50]

    def _call():
        client = get_client()
        with open(audio_path, "rb") as f:
            kwargs = {"file": f, "model": "saaras:v4", "mode": mode}
            if clean_terms:
                kwargs["keyterms"] = clean_terms
            try:
                resp = client.speech_to_text.transcribe(**kwargs)
            except TypeError as te:
                if "keyterms" in str(te):
                    f.seek(0)
                    kwargs.pop("keyterms", None)
                    resp = client.speech_to_text.transcribe(**kwargs)
                else:
                    raise
        return resp.transcript.strip(), getattr(resp, "language_code", None)

    return _retry(_call)


def ask_persona_tutor(
    question: str,
    notes_context: str = "",
    persona: str = "Tea-Stall Buddy",
    language: str = "Telugu+English",
) -> str:
    style = PERSONAS.get(persona, PERSONAS["Tea-Stall Buddy"])["prompt"]
    hint = get_lang_info(language)["script_hint"]
    system_prompt = (
        f"You are BhashaGuru, a fun voice-first skill tutor. Speak in {hint}. "
        f"{style} Keep it tight (3-5 sentences, spoken-friendly, no markdown bullet dumps)."
    )
    user_prompt = question
    if notes_context:
        user_prompt = f"Study Notes:\n{notes_context[:6000]}\n\nLearner Question:\n{question}"
    return _chat(system_prompt, user_prompt, temperature=0.7, max_tokens=450)


def generate_challenge(
    topic: str,
    notes_context: str = "",
    challenge_type: str = "viva",
    difficulty: str = "Standard",
    language: str = "Telugu+English",
    past_prompts: list[str] | None = None,
) -> str:
    hint = get_lang_info(language)["script_hint"]
    avoid = ""
    if past_prompts:
        avoid = "\nDo NOT repeat any of these previous questions:\n- " + "\n- ".join(past_prompts[-6:])

    if challenge_type == "chintu":
        system_prompt = (
            f"You are Chintu, a funny, slightly confused college junior talking in {hint}. "
            "State ONE hilarious misconception or confused doubt about the topic in 2 short sentences, "
            "and beg the learner warmly to teach you properly."
        )
    else:
        diff_guide = DIFFICULTIES.get(difficulty, DIFFICULTIES["Standard"])
        system_prompt = (
            f"You are a dramatic Viva Boss examiner talking in {hint}. "
            f"{diff_guide} Ask ONE punchy oral-viva question (1-2 sentences). Do NOT give the answer."
        )

    user_prompt = f"Topic: {topic}\nStudy Notes:\n{notes_context[:5000] if notes_context else topic}{avoid}"
    return _chat(system_prompt, user_prompt, temperature=0.8, max_tokens=260)


def generate_hint(question: str, notes_context: str = "", language: str = "Telugu+English") -> str:
    hint = get_lang_info(language)["script_hint"]
    system_prompt = (
        f"Give ONE tiny, helpful hint (1 short sentence) in {hint} that nudges the learner "
        "toward the answer without revealing the full answer."
    )
    user_prompt = f"Notes:\n{notes_context[:3500]}\n\nQuestion / Misconception:\n{question}"
    return _chat(system_prompt, user_prompt, temperature=0.4, max_tokens=140)


def evaluate_with_prism(question: str, learner_answer: str, notes_context: str = "") -> dict:
    """Uses Sarvam Prism (System-1 Decision API) to score accuracy, clarity, bluffing & verdict."""
    def _call():
        client = get_client()
        state = (
            f"Study Context:\n{notes_context[:4000]}\n\n"
            f"Tutor Prompt / Misconception:\n{question}\n\n"
            f"Learner Spoken/Typed Answer:\n{learner_answer}"
        )
        return client.decisions.create(
            model="sarvam-prism",
            state=state,
            questions={
                "accuracy": {
                    "type": "score",
                    "instructions": "How technically accurate is the learner's answer relative to the study context?",
                    "criteria": [
                        "completely wrong or off-topic",
                        "vague buzzwords with major gaps",
                        "mostly right with minor missing details",
                        "accurate and clear explanation",
                    ],
                },
                "clarity": {
                    "type": "score",
                    "instructions": "How clear and beginner-friendly is the explanation?",
                    "criteria": [
                        "hard to follow or incoherent",
                        "choppy but somewhat understandable",
                        "clear everyday explanation",
                        "super clear with a great analogy or example",
                    ],
                },
                "bluffing": {
                    "type": "noul",
                    "instructions": (
                        "Is the learner bluffing, guessing vaguely, or dropping buzzwords "
                        "without actually explaining how the concept works?"
                    ),
                },
                "verdict": {
                    "type": "choice",
                    "instructions": "Pick the single fairest grading outcome for this oral response.",
                    "criteria": {
                        "nailed": "Accurate and shows genuine understanding of the core mechanism",
                        "partial": "Right general direction but misses an important detail or nuance",
                        "missed": "Wrong, too vague, empty, or purely guessing",
                    },
                },
            },
        )

    resp = _retry(_call)
    ans = resp.answers
    acc = ans["accuracy"]
    clr = ans["clarity"]
    blf = ans["bluffing"]
    vrd = ans["verdict"]
    acc_legend = getattr(acc, "legend", {}) or {}
    clr_legend = getattr(clr, "legend", {}) or {}
    vrd_probs = getattr(vrd, "probabilities", {}) or {}

    acc_score = round(float(acc.score), 2)
    clr_score = round(float(clr.score), 2)
    return {
        "accuracy_score": acc_score,
        "accuracy_label": acc_legend.get(str(round(acc_score)), ""),
        "clarity_score": clr_score,
        "clarity_label": clr_legend.get(str(round(clr_score)), ""),
        "bluff_prob": round(float(blf.noul), 2),
        "verdict": vrd.choice,
        "verdict_prob": round(float(vrd_probs.get(vrd.choice, 0.0)), 2),
    }


def react_as_character(
    character: str,
    question: str,
    learner_answer: str,
    prism_eval: dict,
    notes_context: str = "",
    language: str = "Telugu+English",
) -> str:
    hint = get_lang_info(language)["script_hint"]
    if character == "chintu":
        role_desc = (
            "You are Chintu, the junior who was confused. React warmly and dramatically to how the learner taught you: "
            "if 'nailed', hype them up like a movie hero and repeat the takeaway in 1 line; "
            "if 'partial', thank them and name the exact 1 gap you are still confused about; "
            "if 'missed', stay playfully confused and drop 1 tiny hint from the study notes."
        )
    else:
        role_desc = (
            "You are the Viva Boss examiner. React in character with humor and warmth: "
            "if 'nailed', concede the round respectfully; "
            "if 'partial', give 1 crisp tip to sharpen their answer; "
            "if 'missed' or bluff_prob >= 0.55, playfully call out the bluff and teach the right idea in 2 lines."
        )

    system_prompt = f"{role_desc} Speak in {hint}. Keep it to 2-3 punchy spoken sentences. No markdown lists."
    user_prompt = (
        f"Context: {notes_context[:3000]}\n"
        f"Prompt: {question}\n"
        f"Learner Answer: {learner_answer}\n"
        f"Prism Evaluation: verdict={prism_eval['verdict']} ({prism_eval['verdict_prob']}), "
        f"accuracy={prism_eval['accuracy_score']}/3, clarity={prism_eval['clarity_score']}/3, "
        f"bluff_prob={prism_eval['bluff_prob']}"
    )
    return _chat(system_prompt, user_prompt, temperature=0.7, max_tokens=260)


def speak_reply(
    text: str,
    filename: str = "reply.wav",
    language_code: str = "te-IN",
    speaker: str | None = None,
    pace: float = 1.0,
    temperature: float = 0.6,
) -> str:
    """Converts text to WAV via Bulbul v4 Flash (11 languages) inside bhashaguru_data/."""
    out_path = str(DATA_DIR / os.path.basename(filename))

    def _call():
        client = get_client()
        kwargs = {
            "text": text[:2400],
            "language_code": language_code,
            "model": "bulbul:v4-flash",
            "pace": max(0.5, min(2.0, float(pace))),
            "temperature": max(0.01, min(1.0, float(temperature))),
            "enable_preprocessing": True,
        }
        if speaker and speaker.strip():
            kwargs["speaker"] = speaker.strip()
        try:
            audio = client.text_to_speech.convert(**kwargs)
        except TypeError as te:
            if any(k in str(te) for k in ("pace", "temperature", "enable_preprocessing")):
                for opt in ("pace", "temperature", "enable_preprocessing"):
                    if opt in str(te):
                        kwargs.pop(opt, None)
                audio = client.text_to_speech.convert(**kwargs)
            else:
                raise
        save(audio, out_path)
        return out_path

    return _retry(_call)


def load_progress() -> dict:
    if PROGRESS_FILE.exists():
        try:
            return json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_progress(state: dict) -> None:
    try:
        PROGRESS_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def build_markdown_export(topic: str, study_kit: dict | None, weak_spots: list[dict], xp: int, rounds: int) -> str:
    lines = [
        f"# BhashaGuru Study Report — {topic}",
        "",
        f"- **XP Earned:** {xp}",
        f"- **Practice Rounds Completed:** {rounds}",
        f"- **Weak Spots Logged:** {len(weak_spots)}",
        "",
    ]
    if study_kit:
        lines.append("## Cheat-Sheet Takeaways")
        for t in study_kit.get("takeaways", []):
            lines.append(f"- {t}")
        if study_kit.get("analogy"):
            lines.extend(["", "## Memorable Analogy", study_kit["analogy"]])
        if study_kit.get("tldr_script"):
            lines.extend(["", "## Audio TL;DR Script", study_kit["tldr_script"]])
        lines.append("")
    if weak_spots:
        lines.append("## Weak-Spots Review Deck")
        for i, c in enumerate(weak_spots, 1):
            status = "Mastered" if c.get("mastered") else "Needs Retry"
            lines.extend([
                f"### {i}. [{status}] ({c['source']})",
                f"- **Prompt:** {c['question']}",
                f"- **Your Answer:** {c['your_answer']}",
                f"- **Prism Accuracy:** {c['accuracy']}/3 | **Bluff:** {int(c['bluff'] * 100)}%",
                f"- **Coach Feedback:** {c['feedback']}",
                "",
            ])
    return "\n".join(lines)