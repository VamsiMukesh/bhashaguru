import io
import json
import os
import re
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.play import save
from starter_packs import STARTER_PACKS

load_dotenv()

DATA_DIR = Path("bhashaguru_data")
DATA_DIR.mkdir(exist_ok=True)
PROGRESS_FILE = DATA_DIR / "progress.json"

MAX_PDF_DOWNLOAD_BYTES = 25 * 1024 * 1024  # 25 MB safety cap
MAX_MD_EXTRACT_BYTES = 10 * 1024 * 1024    # 10 MB decompressed Markdown cap
MAX_PERSISTED_NOTES_CHARS = 80_000
DOC_AI_POLL_TIMEOUT_SEC = 180
DOC_AI_POLL_INTERVAL_SEC = 3
DUBBING_POLL_TIMEOUT_SEC = 150
DUBBING_POLL_INTERVAL_SEC = 4
DUBBING_TARGET_LANGS = {
    "hi-IN": "Hindi · हिन्दी",
    "te-IN": "Telugu · తెలుగు",
    "ta-IN": "Tamil · தமிழ்",
    "kn-IN": "Kannada · ಕನ್ನಡ",
    "ml-IN": "Malayalam · മലയാളം",
    "bn-IN": "Bengali · বাংলা",
    "mr-IN": "Marathi · मराठी",
    "gu-IN": "Gujarati · ગુજરાતી",
    "pa-IN": "Punjabi · ਪੰਜਾਬੀ",
    "or-IN": "Odia · ଓଡ଼ିଆ",
    "as-IN": "Assamese · অসমীয়া",
    "en-IN": "English (India)",
}

_CLIENT_CACHE: dict[str, SarvamAI] = {}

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


# Unified output language registry for Summarize & Mind Map (11 full-stack + 12 Translate/OCR langs)
SUMMARY_LANGUAGE_CODES: list[str] = list(INPUT_LANGUAGES.keys())
TTS_SUPPORTED_CODES: set[str] = {v["code"] for v in TUTOR_LANGUAGES.values()}
_CODE_TO_TUTOR_KEY: dict[str, str] = {v["code"]: k for k, v in TUTOR_LANGUAGES.items()}


def get_output_lang_meta(code_or_key: str) -> dict:
    """Resolves a language code (e.g. 'te-IN') or tutor key (e.g. 'Telugu+English') into metadata."""
    if code_or_key in TUTOR_LANGUAGES:
        info = TUTOR_LANGUAGES[code_or_key]
        return {
            "code": info["code"],
            "label": INPUT_LANGUAGES.get(info["code"], info["label"]),
            "short": info["short"],
            "script_hint": info["script_hint"],
            "supports_tts": True,
            "tutor_key": code_or_key,
        }
    code = code_or_key if code_or_key in INPUT_LANGUAGES else "en-IN"
    tutor_key = _CODE_TO_TUTOR_KEY.get(code)
    if tutor_key:
        info = TUTOR_LANGUAGES[tutor_key]
        return {
            "code": code,
            "label": INPUT_LANGUAGES[code],
            "short": info["short"],
            "script_hint": info["script_hint"],
            "supports_tts": True,
            "tutor_key": tutor_key,
        }
    lang_label = INPUT_LANGUAGES[code]
    lang_name = lang_label.split("·")[0].split("(")[0].strip()
    return {
        "code": code,
        "label": lang_label,
        "short": lang_name,
        "script_hint": f"clear, natural {lang_name} using its native script (keep technical acronyms/code terms in English)",
        "supports_tts": False,
        "tutor_key": None,
    }


def translate_text(
    text: str,
    target_language_code: str,
    source_language_code: str = "en-IN",
    mode: str = "modern-colloquial",
) -> str:
    """Translates text using Sarvam Mayura v1 (11 core langs) or Sarvam Translate v1 (23 langs)."""
    cleaned = (text or "").strip()
    if not cleaned or target_language_code == source_language_code:
        return cleaned
    if target_language_code not in INPUT_LANGUAGES:
        return cleaned
    model = "mayura:v1" if target_language_code in TTS_SUPPORTED_CODES else "sarvam-translate:v1"

    def _call():
        client = get_client()
        kwargs: dict = {
            "input": cleaned[:1900],
            "source_language_code": source_language_code,
            "target_language_code": target_language_code,
            "model": model,
        }
        if model == "mayura:v1":
            kwargs["mode"] = mode
        resp = client.text.translate(**kwargs)
        return (getattr(resp, "translated_text", None) or "").strip() or cleaned

    try:
        return _retry(_call, attempts=2, base_delay=1.0)
    except Exception:
        return cleaned


MAX_SUMMARY_INPUT_CHARS = 10_000
MAX_MINDMAP_INPUT_CHARS = 9_000
MINDMAP_BRANCH_COLORS = ["orange", "cyan", "emerald", "amber", "violet", "rose"]


def _extract_json_object(raw: str) -> dict | None:
    """Strips markdown fences and parses the first JSON object found, returning None on failure."""
    cleaned = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", (raw or "").strip(), flags=re.IGNORECASE)
    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    candidate = match.group(0) if match else cleaned
    try:
        parsed = json.loads(candidate)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        return None


def _prepare_doc_excerpt(text: str, max_chars: int) -> tuple[str, bool]:
    """Safely truncates very long documents at a paragraph/sentence boundary."""
    src = (text or "").strip()
    if len(src) <= max_chars:
        return src, False
    head = src[:max_chars]
    cut = max(head.rfind("\n\n"), head.rfind(". "), head.rfind("\n"))
    if cut > int(max_chars * 0.7):
        head = head[: cut + 1]
    return head.strip(), True


def _build_fallback_summary(text: str, meta: dict, truncated: bool, raw: str = "") -> dict:
    """Deterministic fallback summary when model JSON cannot be parsed."""
    source_lines = [
        ln.strip(" #-*•\t")
        for ln in (raw or text).splitlines()
        if ln.strip() and len(ln.strip()) > 12
    ]
    title = (source_lines[0][:68] if source_lines else "Document Summary").strip()
    sentences = [
        s.strip()
        for s in re.split(r"(?<=[.!?।])\s+", (raw or text).replace("\n", " "))
        if len(s.strip()) > 15
    ]
    tldr = " ".join(sentences[:3])[:420] if sentences else (text[:300] or "Summary generated from notes.")
    key_points = [ln[:180] for ln in source_lines[:6]] or [tldr]
    raw_terms = [t.strip() for t in extract_quick_keyterms(text, limit=5).split(",") if t.strip()]
    key_terms = [{"term": t, "definition": "Key concept referenced in your notes."} for t in raw_terms]
    return {
        "title": title,
        "tldr": tldr,
        "key_points": key_points,
        "key_terms": key_terms,
        "revision_questions": [
            f"What is the main takeaway of {title}?",
            "Which key concept here is easiest to confuse with something else?",
        ],
        "language_code": meta["code"],
        "language_label": meta["label"],
        "language_short": meta["short"],
        "supports_tts": meta["supports_tts"],
        "truncated": truncated,
        "fallback_used": True,
    }


def summarize_content(
    text: str,
    target_language: str = "en-IN",
    style: str = "exam_notes",
    title_hint: str = "",
) -> dict:
    """Produces a structured multilingual study summary via Sarvam-105B (with safe truncation & fallback)."""
    if not (text or "").strip():
        raise ValueError("Provide text or attach a readable document before summarizing.")

    meta = get_output_lang_meta(target_language)
    excerpt, truncated = _prepare_doc_excerpt(text, MAX_SUMMARY_INPUT_CHARS)
    style_note = (
        "concise, high-yield exam revision notes"
        if style == "exam_notes"
        else "clear, structured executive study summary"
    )
    system_prompt = (
        f"You are BhashaGuru, a sovereign Indian-language study studio. "
        f"Return ONLY valid JSON (no markdown fences, no commentary) formatted as {style_note} "
        f"written in {meta['script_hint']}:\n"
        '{\n'
        '  "title": "concise heading (4-8 words)",\n'
        '  "tldr": "2-3 crisp sentences capturing the core message",\n'
        '  "key_points": ["5 to 8 scannable one-line takeaways"],\n'
        '  "key_terms": [{"term": "short term", "definition": "1-line plain definition"}],\n'
        '  "revision_questions": ["2 to 3 quick oral-recall prompts"]\n'
        '}\n'
        "Rules: 4-6 items in key_terms, keep English technical acronyms intact where natural, "
        "stay strictly faithful to the provided text."
    )
    title_prefix = f"Document title: {title_hint}\n\n" if title_hint else ""
    user_prompt = f"{title_prefix}Source text:\n{excerpt}"
    raw = _chat(system_prompt, user_prompt, temperature=0.4, max_tokens=1100)

    parsed = _extract_json_object(raw)
    if not parsed:
        return _build_fallback_summary(excerpt, meta, truncated, raw=raw)

    title = str(parsed.get("title") or title_hint or "Document Summary").strip()[:100]
    tldr = str(parsed.get("tldr") or "").strip()

    kp_raw = parsed.get("key_points", [])
    key_points = [str(p).strip(" -•") for p in kp_raw if str(p).strip()][:8] if isinstance(kp_raw, list) else []

    kt_raw = parsed.get("key_terms", [])
    key_terms: list[dict[str, str]] = []
    if isinstance(kt_raw, list):
        for item in kt_raw[:6]:
            if isinstance(item, dict):
                term = str(item.get("term", "")).strip()
                defn = str(item.get("definition", "")).strip()
                if term:
                    key_terms.append({"term": term[:60], "definition": defn[:220]})
            elif isinstance(item, str) and item.strip():
                key_terms.append({"term": item.strip()[:60], "definition": ""})

    rq_raw = parsed.get("revision_questions", [])
    rev_qs = [str(q).strip() for q in rq_raw if str(q).strip()][:3] if isinstance(rq_raw, list) else []

    if not tldr and not key_points:
        return _build_fallback_summary(excerpt, meta, truncated, raw=raw)

    return {
        "title": title,
        "tldr": tldr,
        "key_points": key_points,
        "key_terms": key_terms,
        "revision_questions": rev_qs,
        "language_code": meta["code"],
        "language_label": meta["label"],
        "language_short": meta["short"],
        "supports_tts": meta["supports_tts"],
        "truncated": truncated,
        "fallback_used": False,
    }


def _build_fallback_mindmap(text: str, meta: dict, title_hint: str = "", truncated: bool = False) -> dict:
    """Deterministic hierarchical mind map built from headings/sentences if LLM JSON fails."""
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    root_label = (title_hint or (lines[0].strip(" #-*") if lines else "Study Topic"))[:42].strip()
    branches: list[dict] = []
    cur_branch: dict | None = None

    for ln in lines:
        is_heading = ln.startswith("#") or (len(ln) < 55 and ln.endswith(":"))
        cleaned = re.sub(r"^[#*•\-\d.\)\s]+", "", ln).rstrip(":").strip()
        if not cleaned:
            continue
        if is_heading and len(branches) < 6:
            color = MINDMAP_BRANCH_COLORS[len(branches) % len(MINDMAP_BRANCH_COLORS)]
            cur_branch = {"label": " ".join(cleaned.split()[:5]), "note": cleaned[:110], "color": color, "children": []}
            branches.append(cur_branch)
        elif cur_branch is not None and len(cur_branch["children"]) < 4:
            cur_branch["children"].append({"label": " ".join(cleaned.split()[:5]), "note": cleaned[:120]})

    if len(branches) < 2:
        sentences = [
            s.strip()
            for s in re.split(r"(?<=[.!?।])\s+", (text or "").replace("\n", " "))
            if len(s.strip()) > 16
        ]
        branches = []
        chunk_size = max(1, min(3, max(1, len(sentences) // 4)))
        for idx in range(0, min(len(sentences), 12), chunk_size):
            if len(branches) >= 5:
                break
            group = sentences[idx : idx + chunk_size]
            color = MINDMAP_BRANCH_COLORS[len(branches) % len(MINDMAP_BRANCH_COLORS)]
            lead = " ".join(group[0].split()[:4]) or f"Concept {len(branches) + 1}"
            children = [
                {"label": " ".join(s.split()[:5]), "note": s[:120]}
                for s in group
            ]
            branches.append({"label": lead, "note": group[0][:110], "color": color, "children": children})

    if not branches:
        branches = [
            {
                "label": "Core Idea",
                "note": "Primary takeaway from your notes.",
                "color": "orange",
                "children": [{"label": "Review Notes", "note": (text or "No extra details found.")[:120]}],
            }
        ]

    return {
        "root": {"label": root_label, "note": f"Key structure in {meta['short']}"},
        "branches": branches[:6],
        "language_code": meta["code"],
        "language_label": meta["label"],
        "language_short": meta["short"],
        "supports_tts": meta["supports_tts"],
        "truncated": truncated,
        "fallback_used": True,
    }


def generate_mindmap(
    text: str,
    target_language: str = "en-IN",
    title_hint: str = "",
) -> dict:
    """Generates a strict JSON mind-map hierarchy via Sarvam-105B with deterministic fallback tree."""
    if not (text or "").strip():
        raise ValueError("Provide text or attach a readable document before building a mind map.")

    meta = get_output_lang_meta(target_language)
    excerpt, truncated = _prepare_doc_excerpt(text, MAX_MINDMAP_INPUT_CHARS)
    system_prompt = (
        f"You are BhashaGuru, creating a clean visual mind map in {meta['script_hint']}. "
        "Return ONLY valid JSON (no markdown fences, no prose) matching this exact schema:\n"
        '{\n'
        '  "root": {"label": "2-4 words", "note": "short 1-line summary"},\n'
        '  "branches": [\n'
        '    {\n'
        '      "label": "2-4 words",\n'
        '      "note": "short 1-line explanation",\n'
        '      "color": "orange|cyan|emerald|amber|violet|rose",\n'
        '      "children": [\n'
        '        {"label": "2-5 words", "note": "1-line concept explanation"}\n'
        '      ]\n'
        '    }\n'
        '  ]\n'
        '}\n'
        "Rules: 4 to 6 branches, 2 to 4 children per branch, distinct color per branch, "
        "keep every label ultra-short (2-5 words) so nodes never clip."
    )
    title_prefix = f"Topic title: {title_hint}\n\n" if title_hint else ""
    user_prompt = f"{title_prefix}Source text:\n{excerpt}"
    raw = _chat(system_prompt, user_prompt, temperature=0.35, max_tokens=1100)

    parsed = _extract_json_object(raw)
    if not parsed:
        return _build_fallback_mindmap(excerpt, meta, title_hint=title_hint, truncated=truncated)

    raw_root = parsed.get("root")
    if isinstance(raw_root, dict):
        root_label = str(raw_root.get("label") or title_hint or "Study Topic").strip()[:46]
        root_note = str(raw_root.get("note") or "").strip()[:160]
    else:
        root_label = str(raw_root or title_hint or "Study Topic").strip()[:46]
        root_note = ""

    raw_branches = parsed.get("branches")
    branches: list[dict] = []
    if isinstance(raw_branches, list):
        for idx, b in enumerate(raw_branches[:6]):
            if not isinstance(b, dict):
                continue
            b_label = str(b.get("label") or "").strip()[:40]
            if not b_label:
                continue
            b_note = str(b.get("note") or "").strip()[:160]
            raw_color = str(b.get("color") or "").strip().lower()
            color = raw_color if raw_color in MINDMAP_BRANCH_COLORS else MINDMAP_BRANCH_COLORS[idx % len(MINDMAP_BRANCH_COLORS)]
            children: list[dict] = []
            raw_children = b.get("children", [])
            if isinstance(raw_children, list):
                for ch in raw_children[:4]:
                    if isinstance(ch, dict):
                        c_lbl = str(ch.get("label") or "").strip()[:42]
                        if c_lbl:
                            children.append({"label": c_lbl, "note": str(ch.get("note") or "").strip()[:160]})
                    elif isinstance(ch, str) and ch.strip():
                        children.append({"label": ch.strip()[:42], "note": ""})
            branches.append({"label": b_label, "note": b_note, "color": color, "children": children})

    if not branches:
        return _build_fallback_mindmap(excerpt, meta, title_hint=title_hint, truncated=truncated)

    return {
        "root": {"label": root_label, "note": root_note},
        "branches": branches,
        "language_code": meta["code"],
        "language_label": meta["label"],
        "language_short": meta["short"],
        "supports_tts": meta["supports_tts"],
        "truncated": truncated,
        "fallback_used": False,
    }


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


def _resolve_api_key() -> str:
    """Reads SARVAM_API_KEY from environment (.env / host) with Streamlit secrets fallback."""
    api_key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not api_key:
        try:
            import streamlit as st

            secret_val = st.secrets.get("SARVAM_API_KEY", "")
            if secret_val:
                api_key = str(secret_val).strip()
        except Exception:
            pass
    if not api_key:
        raise RuntimeError(
            "SARVAM_API_KEY is not configured. Add it to your .env file locally "
            "or to Streamlit Cloud Secrets (.streamlit/secrets.toml)."
        )
    return api_key


def get_client() -> SarvamAI:
    api_key = _resolve_api_key()
    cached = _CLIENT_CACHE.get(api_key)
    if cached is not None:
        return cached
    client = SarvamAI(api_subscription_key=api_key, timeout=60.0)
    if len(_CLIENT_CACHE) >= 4:
        _CLIENT_CACHE.clear()
    _CLIENT_CACHE[api_key] = client
    return client


def _is_transient(exc: Exception) -> bool:
    status_code = getattr(exc, "status_code", None)
    if isinstance(status_code, int):
        if status_code in (429, 500, 502, 503, 504):
            return True
        if 400 <= status_code < 500:
            return False
    msg = str(exc).lower()
    non_transient = ("401", "403", "unauthorized", "forbidden", "invalid api key", "missing api key", "not configured")
    if any(m in msg for m in non_transient):
        return False
    markers = (
        "10054",
        "connection reset",
        "connection aborted",
        "connection error",
        "connect timeout",
        "read timeout",
        "timed out",
        "timeout",
        "temporarily unavailable",
        "unexpected eof",
        "rate limit",
        "too many requests",
        "429",
        "500",
        "502",
        "503",
        "504",
    )
    return any(m in msg for m in markers)


def _retry(fn, attempts: int = 3, base_delay: float = 1.5):
    for i in range(attempts):
        try:
            return fn()
        except Exception as exc:
            if i == attempts - 1 or not _is_transient(exc):
                raise
            time.sleep(min(8.0, base_delay * (i + 1)))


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
        choices = getattr(response, "choices", None) or []
        if not choices or getattr(choices[0], "message", None) is None:
            raise RuntimeError("Sarvam-105B returned an empty response. Please try again.")
        return (choices[0].message.content or "").strip()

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

    deadline = time.monotonic() + DOC_AI_POLL_TIMEOUT_SEC
    st = None
    while time.monotonic() < deadline:
        st = _retry(lambda: client.doc_ai.get_status(job_id=job.job_id), attempts=2, base_delay=1.0)
        if st.status in terminal:
            break
        time.sleep(DOC_AI_POLL_INTERVAL_SEC)
    else:
        raise TimeoutError(
            "Document AI Parse took too long (>3 minutes). Try a smaller PDF (under 20 pages)."
        )

    if st is None or st.status not in ("completed", "partially_completed"):
        status_val = getattr(st, "status", "unknown")
        raise RuntimeError(f"Document AI Parse failed with status: {status_val}")

    dl = _retry(lambda: client.doc_ai.get_download_url(job_id=job.job_id), attempts=2, base_delay=1.0)
    parsed_url = urllib.parse.urlparse(getattr(dl, "url", "") or "")
    if parsed_url.scheme != "https" or not parsed_url.netloc:
        raise RuntimeError("Document AI returned an invalid download URL.")

    def _download() -> bytes:
        with urllib.request.urlopen(dl.url, timeout=60) as resp:
            chunks = []
            total = 0
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_PDF_DOWNLOAD_BYTES:
                    raise RuntimeError("Parsed PDF output exceeded the 25 MB safety limit.")
                chunks.append(chunk)
            return b"".join(chunks)

    data = _retry(_download, attempts=2, base_delay=1.5)

    with zipfile.ZipFile(io.BytesIO(data)) as z:
        md_name = next((n for n in z.namelist() if n.endswith(".md")), None)
        if not md_name:
            raise RuntimeError("Document AI output archive did not contain a Markdown file.")
        info = z.getinfo(md_name)
        if info.file_size > MAX_MD_EXTRACT_BYTES:
            raise RuntimeError("Extracted Markdown exceeded the 10 MB safety limit.")
        with z.open(info, "r") as mf:
            return mf.read(MAX_MD_EXTRACT_BYTES + 1).decode("utf-8", errors="replace")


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
    json_match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    candidate = json_match.group(0) if json_match else cleaned
    try:
        parsed = json.loads(candidate)
        if not isinstance(parsed, dict):
            raise ValueError("Expected JSON object")
        raw_takeaways = parsed.get("takeaways", [])
        if isinstance(raw_takeaways, list):
            takeaways = [str(t).strip() for t in raw_takeaways if str(t).strip()][:5]
        elif isinstance(raw_takeaways, str) and raw_takeaways.strip():
            takeaways = [raw_takeaways.strip()]
        else:
            takeaways = []
        raw_terms = parsed.get("keyterms", [])
        keyterms = (
            [str(k).strip() for k in raw_terms if str(k).strip()][:12]
            if isinstance(raw_terms, list)
            else []
        )
        return {
            "takeaways": takeaways,
            "analogy": str(parsed.get("analogy", "") or "").strip(),
            "tldr_script": str(parsed.get("tldr_script", "") or "").strip(),
            "keyterms": keyterms,
        }
    except Exception:
        return {
            "takeaways": [line.strip("-• ").strip() for line in raw.splitlines() if line.strip()][:4],
            "analogy": "",
            "tldr_script": raw[:450].strip(),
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
        transcript = (getattr(resp, "transcript", None) or "").strip()
        return transcript, getattr(resp, "language_code", None)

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
    ans = getattr(resp, "answers", None) or {}
    missing = [k for k in ("accuracy", "clarity", "bluffing", "verdict") if k not in ans]
    if missing:
        raise RuntimeError(f"Sarvam Prism returned an incomplete evaluation (missing: {', '.join(missing)}).")

    acc = ans["accuracy"]
    clr = ans["clarity"]
    blf = ans["bluffing"]
    vrd = ans["verdict"]
    acc_legend = getattr(acc, "legend", {}) or {}
    clr_legend = getattr(clr, "legend", {}) or {}
    vrd_probs = getattr(vrd, "probabilities", {}) or {}

    acc_score = round(max(0.0, min(3.0, float(getattr(acc, "score", 0.0) or 0.0))), 2)
    clr_score = round(max(0.0, min(3.0, float(getattr(clr, "score", 0.0) or 0.0))), 2)
    bluff_prob = round(max(0.0, min(1.0, float(getattr(blf, "noul", 0.0) or 0.0))), 2)
    verdict_choice = str(getattr(vrd, "choice", "missed") or "missed")
    return {
        "accuracy_score": acc_score,
        "accuracy_label": str(acc_legend.get(str(round(acc_score)), "") or ""),
        "clarity_score": clr_score,
        "clarity_label": str(clr_legend.get(str(round(clr_score)), "") or ""),
        "bluff_prob": bluff_prob,
        "verdict": verdict_choice,
        "verdict_prob": round(max(0.0, min(1.0, float(vrd_probs.get(verdict_choice, 0.0) or 0.0))), 2),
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


def speak_reply_bytes(
    text: str,
    language_code: str = "te-IN",
    speaker: str | None = None,
    pace: float = 1.0,
    temperature: float = 0.6,
) -> bytes:
    """Converts text to WAV bytes via Bulbul v4 Flash (11 languages) using an isolated temp file."""
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            tmp_path = tf.name
        saved_path = speak_reply(
            text=text,
            filename=tmp_path,
            language_code=language_code,
            speaker=speaker,
            pace=pace,
            temperature=temperature,
            _raw_path=True,
        )
        return Path(saved_path).read_bytes()
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def speak_reply(
    text: str,
    filename: str = "reply.wav",
    language_code: str = "te-IN",
    speaker: str | None = None,
    pace: float = 1.0,
    temperature: float = 0.6,
    _raw_path: bool = False,
) -> str:
    """Converts text to WAV via Bulbul v4 Flash (11 languages)."""
    out_path = filename if _raw_path else str(DATA_DIR / os.path.basename(filename))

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


def dub_audio_clip(
    audio_bytes: bytes,
    target_language_code: str,
    source_language_code: str = "auto",
    job_name: str = "bhashaguru_cheat_sheet",
) -> bytes:
    """Localizes a WAV audio clip via Sarvam Content Studio (Dubbing API) and returns dubbed WAV bytes."""
    if not audio_bytes:
        raise ValueError("No audio clip available to dub. Generate an Audio Cheat-Sheet first.")

    # Normalize Odia code (Bulbul TTS uses od-IN, Dubbing API expects or-IN)
    norm_target = "or-IN" if target_language_code == "od-IN" else target_language_code
    if norm_target not in DUBBING_TARGET_LANGS:
        raise ValueError(f"Unsupported dubbing target language: {target_language_code}")
    norm_src = "or-IN" if source_language_code == "od-IN" else (source_language_code or "auto")

    client = get_client()
    created = client.dubbing.create(
        source_language_code=norm_src,
        target_language_codes=[norm_target],
        export_options=["audio"],
        job_name=job_name[:60],
    )
    job_data = getattr(created, "data", None)
    job_id = getattr(job_data, "job_id", None)
    upload_url = getattr(job_data, "upload_url", None)
    if not job_id or not upload_url:
        raise RuntimeError("Content Studio did not return a job ID and upload URL.")

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", prefix="bg_dub_", delete=False) as tf:
            tf.write(audio_bytes)
            tmp_path = tf.name
        up_resp = client.dubbing.upload(upload_url, tmp_path, content_type="audio/wav", timeout=120.0)
        if getattr(up_resp, "status_code", 200) >= 400:
            raise RuntimeError(f"Audio upload to Content Studio failed (HTTP {up_resp.status_code}).")
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

    # sarvamai 0.1.52 has a Pydantic mismatch on DubbingStartResponse (project_id vs job_id)
    # even when the server accepts the job with task_submitted=True.
    try:
        client.dubbing.start(job_id)
    except Exception as start_exc:
        if "task_submitted" in str(start_exc) and "True" in str(start_exc):
            pass
        else:
            raise

    terminal = {"completed", "failed", "error", "cancelled", "partially_completed"}
    deadline = time.monotonic() + DUBBING_POLL_TIMEOUT_SEC
    last_status = "queued"
    while time.monotonic() < deadline:
        live = _retry(lambda: client.dubbing.get_live_status(job_id), attempts=2, base_delay=1.0)
        ldata = getattr(live, "data", None)
        last_status = str(getattr(ldata, "status", "") or "").lower()
        if last_status in terminal:
            if last_status in ("failed", "error", "cancelled"):
                err_msg = getattr(ldata, "error_message", None) or f"status: {last_status}"
                raise RuntimeError(f"Content Studio dubbing failed ({err_msg}).")
            break
        time.sleep(DUBBING_POLL_INTERVAL_SEC)
    else:
        raise TimeoutError("Content Studio dubbing timed out (>2.5 minutes). Please try again.")

    # Export generation can trail job completion by a few seconds.
    export_deadline = time.monotonic() + 60
    dl_url = None
    while time.monotonic() < export_deadline:
        ex_resp = _retry(lambda: client.dubbing.get_export_status(job_id), attempts=2, base_delay=1.0)
        ex_items = getattr(getattr(ex_resp, "data", None), "exports", None) or []
        for item in ex_items:
            if (
                getattr(item, "export_type", "") == "audio"
                and getattr(item, "target_language", "") == norm_target
                and getattr(item, "download_url", None)
            ):
                dl_url = item.download_url
                break
        if dl_url:
            break
        time.sleep(3)

    if not dl_url:
        raise RuntimeError("Dubbed audio export did not produce a download link in time.")

    parsed_url = urllib.parse.urlparse(dl_url)
    if parsed_url.scheme != "https" or not parsed_url.netloc:
        raise RuntimeError("Content Studio returned an invalid download URL.")

    def _download() -> bytes:
        with urllib.request.urlopen(dl_url, timeout=60) as resp:
            chunks = []
            total = 0
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_PDF_DOWNLOAD_BYTES:
                    raise RuntimeError("Dubbed audio exceeded the 25 MB safety limit.")
                chunks.append(chunk)
            return b"".join(chunks)

    return _retry(_download, attempts=2, base_delay=1.5)


def load_progress() -> dict:
    if PROGRESS_FILE.exists():
        try:
            loaded = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
            return loaded if isinstance(loaded, dict) else {}
        except Exception:
            return {}
    return {}


def save_progress(state: dict) -> bool:
    tmp_path = None
    try:
        DATA_DIR.mkdir(exist_ok=True)
        payload = dict(state)
        if isinstance(payload.get("notes"), str) and len(payload["notes"]) > MAX_PERSISTED_NOTES_CHARS:
            payload["notes"] = payload["notes"][:MAX_PERSISTED_NOTES_CHARS]
        encoded = json.dumps(payload, ensure_ascii=False, indent=2)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=DATA_DIR,
            prefix=".progress_",
            suffix=".tmp",
            delete=False,
        ) as tf:
            tf.write(encoded)
            tmp_path = tf.name
        os.replace(tmp_path, PROGRESS_FILE)
        return True
    except Exception:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
        return False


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