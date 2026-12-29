import html
import os
import tempfile
import uuid
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from bhashaguru_core import (
    DUBBING_TARGET_LANGS,
    INPUT_LANGUAGES,
    PERSONAS,
    STARTER_PACKS,
    SUMMARY_LANGUAGE_CODES,
    TUTOR_LANGUAGES,
    ask_persona_tutor,
    build_markdown_export,
    dub_audio_clip,
    evaluate_with_prism,
    extract_quick_keyterms,
    generate_challenge,
    generate_hint,
    generate_mindmap,
    generate_study_kit,
    get_lang_info,
    get_output_lang_meta,
    load_progress,
    parse_pdf_to_markdown,
    react_as_character,
    save_progress,
    speak_reply_bytes,
    summarize_content,
    transcribe_voice,
)
from mindmap_view import mindmap_to_markdown, mindmap_to_svg, render_mindmap_html
from starter_packs import get_categories
from hero_pipeline import render_hero_pipeline

NAV_GROUPS = [
    ("Explore", [
        ("showcase", "Home Page", ":material/home:"),
        ("hub", "Study Hub", ":material/menu_book:"),
    ]),
    ("Practice", [
        ("chintu", "Teach Chintu", ":material/record_voice_over:"),
        ("viva", "Viva Boss", ":material/shield:"),
        ("vibe", "Vibe Studio", ":material/palette:"),
    ]),
    ("Review", [
        ("deck", "Progress & Deck", ":material/insights:"),
    ]),
]
NAV_ITEMS = [item for _, items in NAV_GROUPS for item in items]
FLOW_ORDER = [pid for pid, _, _ in NAV_ITEMS]
FLOW_META = {pid: (label, icon) for pid, label, icon in NAV_ITEMS}
NEXT_CTA = {
    "showcase": ("hub", "Open Study Hub"),
    "hub": ("chintu", "Next: Teach Chintu"),
    "chintu": ("viva", "Next: Viva Boss"),
    "viva": ("vibe", "Next: Vibe Studio"),
    "vibe": ("deck", "Next: Progress & Deck"),
    "deck": ("showcase", "Back to Home Page"),
}
OUTPUT_MODES = [
    "Audio Cheat-Sheet",
    "Summarize",
    "Mind Map",
    "Teach Chintu",
    "Viva Boss",
    "Vibe Studio",
    "Flashcards",
    "Progress & Deck",
]
LIVE_FEATURE_CHIPS = [
    "Teach Chintu",
    "Viva Boss Fight",
    "Audio Cheat-Sheet",
    "Multilingual Summarize",
    "Interactive Mind Maps",
    "Vibe Studio",
    "Weak-Spots Deck",
    "Flashcards",
    "Content Studio Dubbing",
]
PLANNED_FEATURE_CHIPS = [
    "Quiz Arena",
    "YouTube Links",
    "Web Article URLs",
    "Handwritten Images",
]
LANG_KEYS = list(TUTOR_LANGUAGES.keys())
INPUT_CODES = list(INPUT_LANGUAGES.keys())
PACK_CATEGORIES = get_categories()

st.set_page_config(
    page_title="BhashaGuru",
    page_icon=":material/graphic_eq:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Minimal Obsidian-Slate Glass Design System ───────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

    :root {
        --bg: #0d0e12;
        --bg-hero: #0b0c10;
        --sidebar-bg: #111318;
        --surface: rgba(255, 255, 255, 0.04);
        --glass-border: rgba(255, 255, 255, 0.14);
        --glass-border-strong: rgba(255, 255, 255, 0.28);
        --glass-shine: inset 0 1px 0 rgba(255, 255, 255, 0.10);
        --text: #f4f5f7;
        --text-2: #c4c8d4;
        --text-3: #8f96a6;
        --accent: #f07845;
        --live: #34d399;
        --warn: #f59e0b;
        --danger: #f87171;
    }

    html, body, .stApp {
        overflow-x: hidden !important;
        overflow-y: auto !important;
    }

    .stApp {
        background: var(--bg) !important;
        font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI",
            "Noto Sans Telugu", "Noto Sans Devanagari", "Noto Sans Tamil",
            "Noto Sans Kannada", "Noto Sans Malayalam", "Noto Sans Bengali",
            "Noto Sans Gujarati", "Noto Sans Gurmukhi", "Noto Sans Oriya", system-ui, sans-serif;
        color: var(--text);
        -webkit-font-smoothing: antialiased;
    }

    /* Hide CSS-only markdown wrappers so they add zero phantom height */
    [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"] > style:only-child) {
        display: none !important;
    }

    /* Keep Streamlit header strictly in top-left corner and vertically aligned with top bar */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 56px !important;
        width: 58px !important;
        max-width: 58px !important;
        right: auto !important;
        display: flex !important;
        align-items: center !important;
        pointer-events: none !important;
        z-index: 1200 !important;
    }
    header[data-testid="stHeader"] [data-testid="stToolbar"] {
        pointer-events: none !important;
        background: transparent !important;
        width: auto !important;
        max-width: 58px !important;
        right: auto !important;
    }
    header[data-testid="stHeader"] [data-testid="stToolbarActions"],
    header[data-testid="stHeader"] [data-testid="stDecoration"],
    header[data-testid="stHeader"] [data-testid="stAppDeployButton"],
    header[data-testid="stHeader"] [data-testid="stMainMenu"] {
        display: none !important;
        pointer-events: none !important;
    }
    header[data-testid="stHeader"] [data-testid="stSidebarCollapsedControl"],
    header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"],
    [data-testid="collapsedControl"] {
        pointer-events: auto !important;
        display: flex !important;
        align-items: center !important;
        width: auto !important;
        max-width: 44px !important;
        top: 0 !important;
        margin-top: 0 !important;
    }
    header[data-testid="stHeader"] [data-testid="stSidebarCollapsedControl"] button,
    header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"],
    [data-testid="collapsedControl"] button {
        pointer-events: auto !important;
        cursor: pointer !important;
        background: rgba(24, 27, 35, 0.90) !important;
        border: 1px solid var(--glass-border) !important;
        box-shadow: var(--glass-shine) !important;
        border-radius: 7px !important;
        color: #f4f5f7 !important;
        transition: background 0.14s ease, border-color 0.14s ease !important;
    }
    header[data-testid="stHeader"] [data-testid="stSidebarCollapsedControl"] button:hover,
    header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"]:hover,
    [data-testid="collapsedControl"] button:hover {
        background: rgba(255, 255, 255, 0.12) !important;
        border-color: var(--glass-border-strong) !important;
        color: #ffffff !important;
    }

    [data-testid="stAppDeployButton"],
    .stAppDeployButton,
    [data-testid="stMainMenu"],
    footer {
        display: none !important;
        visibility: hidden !important;
    }

    .block-container {
        padding: 0.75rem 2.2rem 2.4rem 2.2rem !important;
        max-width: 1040px;
        transition: padding 0.24s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }

    h1 { font-weight: 600 !important; letter-spacing: -0.032em !important; color: var(--text) !important; }
    h2, h3, h4 { font-weight: 600 !important; letter-spacing: -0.02em !important; color: var(--text) !important; }
    p, li, label { color: var(--text-2); }

    @keyframes bgFadeIn {
        from { opacity: 0.4; transform: translateY(4px); }
        to   { opacity: 1.0; transform: translateY(0); }
    }

    /* ── Compact Glass-Bordered Sidebar (256px) ───────────────────────────── */
    section[data-testid="stSidebar"] {
        background: var(--sidebar-bg) !important;
        transition:
            min-width 0.24s cubic-bezier(0.22, 1, 0.36, 1),
            max-width 0.24s cubic-bezier(0.22, 1, 0.36, 1),
            width 0.24s cubic-bezier(0.22, 1, 0.36, 1),
            transform 0.24s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }
    section[data-testid="stSidebar"][aria-expanded="true"] {
        min-width: 256px !important;
        max-width: 256px !important;
        width: 256px !important;
        border-right: 1px solid var(--glass-border) !important;
        box-shadow: 12px 0 36px rgba(0, 0, 0, 0.42);
    }
    section[data-testid="stSidebar"][aria-expanded="false"] {
        min-width: 0 !important;
        max-width: 0 !important;
        width: 0 !important;
        overflow: hidden !important;
        border-right: none !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
        height: 1.9rem !important;
        min-height: 1.9rem !important;
        padding: 0.2rem 0.6rem 0 0.6rem !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        padding: 0.05rem 0.8rem 0.65rem 0.8rem !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding: 0 !important; height: 100%; }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"],
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > [data-testid="stVerticalBlock"] {
        min-height: calc(100dvh - 2.6rem) !important;
        display: flex !important;
        flex-direction: column !important;
        gap: 0.2rem !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button {
        border-radius: 7px !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        background: rgba(255, 255, 255, 0.04) !important;
        color: #c4c8d4 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button:hover {
        background: rgba(255, 255, 255, 0.11) !important;
        border-color: var(--glass-border-strong) !important;
        color: #ffffff !important;
    }

    section[data-testid="stMain"],
    section.main {
        flex: 1 1 0 !important;
        min-width: 0 !important;
        overflow-x: hidden !important;
        overflow-y: auto !important;
    }

    .bg-brand-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 0.28rem 0.52rem 0.28rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.13);
        margin-bottom: 0.22rem;
    }
    .bg-brand-left { display: flex; align-items: center; gap: 0.48rem; }
    .bg-brand-mark { width: 8px; height: 8px; border-radius: 2px; background: var(--accent); flex-shrink: 0; }
    .bg-brand-title { font-size: 0.94rem; font-weight: 600; letter-spacing: -0.025em; color: #f7f7f9; }
    .bg-brand-tag {
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
        font-size: 0.625rem;
        font-weight: 500;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #d4d7e0;
        padding: 0.08rem 0.38rem;
        border-radius: 4px;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.15);
    }
    .bg-nav-label {
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
        font-size: 0.57rem;
        font-weight: 500;
        letter-spacing: 0.11em;
        text-transform: uppercase;
        color: #9ba1b0;
        padding: 0 0.44rem;
        margin: 0.34rem 0 0.1rem 0;
    }
    .bg-nav-label-first { margin-top: 0.08rem; }

    /* Sidebar Nav Buttons (matching both kind= and data-testid=stBaseButton-*) */
    .st-key-nav_rail [data-testid="stVerticalBlock"] { gap: 0.1rem !important; }
    .st-key-nav_rail button,
    .st-key-nav_rail button[data-testid^="stBaseButton"] {
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        text-align: left !important;
        width: 100% !important;
        border-radius: 7px !important;
        padding: 0.3rem 0.6rem !important;
        min-height: 1.94rem !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        gap: 0.5rem !important;
        box-shadow: none !important;
        transition: background 0.14s ease, border-color 0.14s ease !important;
    }
    .st-key-nav_rail button > div { display: flex !important; justify-content: flex-start !important; align-items: center !important; width: auto !important; margin: 0 !important; }
    .st-key-nav_rail button p { margin: 0 !important; font-size: 0.82rem !important; text-align: left !important; }

    .st-key-nav_rail button[kind="secondary"],
    .st-key-nav_rail button[data-testid="stBaseButton-secondary"] {
        background: transparent !important;
        border: 1px solid transparent !important;
    }
    .st-key-nav_rail button[kind="secondary"],
    .st-key-nav_rail button[kind="secondary"] p,
    .st-key-nav_rail button[kind="secondary"] span,
    .st-key-nav_rail button[kind="secondary"] svg,
    .st-key-nav_rail button[data-testid="stBaseButton-secondary"],
    .st-key-nav_rail button[data-testid="stBaseButton-secondary"] p,
    .st-key-nav_rail button[data-testid="stBaseButton-secondary"] span,
    .st-key-nav_rail button[data-testid="stBaseButton-secondary"] svg {
        color: #c4c8d4 !important;
        fill: #c4c8d4 !important;
    }
    .st-key-nav_rail button[kind="secondary"]:hover,
    .st-key-nav_rail button[data-testid="stBaseButton-secondary"]:hover {
        background: rgba(255, 255, 255, 0.065) !important;
        border-color: rgba(255, 255, 255, 0.14) !important;
    }
    .st-key-nav_rail button[kind="secondary"]:hover p,
    .st-key-nav_rail button[data-testid="stBaseButton-secondary"]:hover p,
    .st-key-nav_rail button[kind="secondary"]:hover svg,
    .st-key-nav_rail button[data-testid="stBaseButton-secondary"]:hover svg {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    .st-key-nav_rail button[kind="primary"],
    .st-key-nav_rail button[data-testid="stBaseButton-primary"] {
        background: rgba(255, 255, 255, 0.095) !important;
        border: 1px solid rgba(255, 255, 255, 0.22) !important;
        box-shadow: inset 3px 0 0 var(--accent), inset 0 1px 0 rgba(255, 255, 255, 0.16) !important;
        font-weight: 600 !important;
    }
    .st-key-nav_rail button[kind="primary"],
    .st-key-nav_rail button[kind="primary"] p,
    .st-key-nav_rail button[kind="primary"] span,
    .st-key-nav_rail button[kind="primary"] svg,
    .st-key-nav_rail button[data-testid="stBaseButton-primary"],
    .st-key-nav_rail button[data-testid="stBaseButton-primary"] p,
    .st-key-nav_rail button[data-testid="stBaseButton-primary"] span,
    .st-key-nav_rail button[data-testid="stBaseButton-primary"] svg {
        color: #f7f7f9 !important;
        fill: #f7f7f9 !important;
    }

    .st-key-side_pipeline { margin-top: 0.3rem; padding-top: 0.36rem; border-top: 1px solid rgba(255, 255, 255, 0.11); }
    .st-key-side_pipeline [data-testid="stVerticalBlock"] { gap: 0.22rem !important; }
    .st-key-side_pipeline [data-testid="stButtonGroup"] button {
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace !important;
        font-size: 0.64rem !important;
        min-height: 1.72rem !important;
        padding: 0.1rem 0.28rem !important;
    }
    .st-key-side_meta_btns button {
        background: rgba(255, 255, 255, 0.045) !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 6px !important;
        min-height: 1.78rem !important;
        padding: 0.12rem 0.2rem !important;
        box-shadow: none !important;
    }
    .st-key-side_meta_btns button,
    .st-key-side_meta_btns button p {
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace !important;
        font-size: 0.63rem !important;
        color: #d4d7e0 !important;
        margin: 0 !important;
        white-space: nowrap !important;
    }
    .st-key-side_meta_btns button:hover {
        background: rgba(255, 255, 255, 0.11) !important;
        border-color: rgba(255, 255, 255, 0.28) !important;
        color: #ffffff !important;
    }

    .st-key-side_footer,
    [data-testid="stElementContainer"]:has(.st-key-side_footer) {
        margin-top: auto !important;
        padding-top: 0.45rem !important;
    }
    .st-key-side_footer [data-testid="stVerticalBlock"] { gap: 0.32rem !important; }

    .bg-side-ctx {
        background: rgba(255, 255, 255, 0.045);
        border: 1px solid var(--glass-border);
        box-shadow: var(--glass-shine);
        border-radius: 8px;
        padding: 0.44rem 0.6rem;
    }
    .bg-ctx-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.14rem; }
    .bg-ctx-lbl { font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.54rem; font-weight: 500; letter-spacing: 0.1em; text-transform: uppercase; color: #9ba1b0; }
    .bg-ctx-lang { font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.55rem; font-weight: 500; color: #f4f5f7; border: 1px solid rgba(255, 255, 255, 0.20); background: rgba(255, 255, 255, 0.08); border-radius: 4px; padding: 0.03rem 0.34rem; text-transform: uppercase; }
    .bg-ctx-topic { font-size: 0.76rem; font-weight: 500; color: #f7f7f9; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

    .st-key-side_next_wrap button {
        background: rgba(255, 255, 255, 0.065) !important;
        border: 1px solid var(--glass-border) !important;
        box-shadow: var(--glass-shine) !important;
        border-radius: 7px !important;
        min-height: 1.92rem !important;
        font-size: 0.75rem !important;
        font-weight: 500 !important;
    }
    .st-key-side_next_wrap button,
    .st-key-side_next_wrap button p,
    .st-key-side_next_wrap button span { color: #f4f5f7 !important; }
    .st-key-side_next_wrap button:hover { background: rgba(255, 255, 255, 0.12) !important; border-color: var(--glass-border-strong) !important; }

    .bg-side-stats {
        background: rgba(255, 255, 255, 0.045);
        border: 1px solid var(--glass-border);
        box-shadow: var(--glass-shine);
        border-radius: 8px;
        padding: 0.5rem 0.62rem;
    }
    .bg-lvl-row { display: flex; justify-content: space-between; align-items: baseline; }
    .bg-lvl-main { font-size: 0.76rem; font-weight: 600; color: #f7f7f9; }
    .bg-lvl-arrow { color: #9ba1b0; font-weight: 400; margin: 0 0.14rem; }
    .bg-lvl-xp { font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.63rem; font-weight: 500; color: #f07845; }
    .bg-xp-bar-bg { height: 4px; width: 100%; border-radius: 3px; background: rgba(255, 255, 255, 0.12); overflow: hidden; margin: 0.28rem 0 0.18rem 0; }
    .bg-xp-bar-fill { height: 100%; background: var(--accent); border-radius: 3px; }
    .bg-xp-sub { font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.56rem; color: #c4c8d4; margin-bottom: 0.36rem; display: flex; justify-content: space-between; }
    .bg-stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.26rem; margin-bottom: 0.34rem; }
    .bg-stat-cell { background: rgba(255, 255, 255, 0.04); border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 5px; padding: 0.22rem 0.36rem; }
    .bg-stat-k { font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.6rem; letter-spacing: 0.05em; text-transform: uppercase; color: #9ba1b0; }
    .bg-stat-v { font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.7rem; font-weight: 600; color: #f4f5f7; }
    .bg-foot-meta { display: flex; justify-content: space-between; align-items: center; padding-top: 0.3rem; border-top: 1px solid rgba(255, 255, 255, 0.11); font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.58rem; color: #c4c8d4; }
    .bg-saved-dot { display: inline-block; width: 5px; height: 5px; border-radius: 50%; background: var(--live); margin-right: 0.25rem; vertical-align: middle; }

    /* ── Workspace Top Bar ────────────────────────────────────────────────── */
    .st-key-ws_topbar {
        position: relative !important;
        z-index: 1000 !important;
        pointer-events: auto !important;
        min-height: 44px !important;
        padding-bottom: 0.65rem;
        margin-bottom: 0.85rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.11);
        transition: padding-left 0.24s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }
    .st-key-ws_topbar [data-testid="stHorizontalBlock"] { align-items: center !important; }
    .stApp:has(section[data-testid="stSidebar"][aria-expanded="false"]) .st-key-ws_topbar {
        padding-left: 2.6rem !important;
    }
    .bg-topbar-meta {
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
        font-size: 0.72rem;
        color: #9ba1b0;
        letter-spacing: 0.02em;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .bg-topbar-meta strong { color: #f4f5f7; font-weight: 500; }
    .st-key-ws_home_btn button {
        white-space: nowrap !important;
        border-radius: 7px !important;
        min-height: 2.08rem !important;
        background: rgba(255, 255, 255, 0.045) !important;
        border: 1px solid var(--glass-border) !important;
        box-shadow: var(--glass-shine) !important;
    }
    .st-key-ws_home_btn button:hover {
        background: rgba(255, 255, 255, 0.10) !important;
        border-color: var(--glass-border-strong) !important;
    }
    .st-key-ws_home_btn button p { white-space: nowrap !important; font-size: 0.8rem !important; font-weight: 500 !important; margin: 0 !important; }

    /* ── Guided 3-Step Flow Strip ─────────────────────────────────────────── */
    .bg-flow-strip {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.45rem;
        padding: 0.5rem 0.75rem;
        margin: 0.55rem 0 1.05rem 0;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.025);
        border: 1px solid rgba(255, 255, 255, 0.09);
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
        font-size: 0.69rem;
    }
    .bg-flow-item { display: inline-flex; align-items: center; gap: 0.36rem; color: #8f96a6; }
    .bg-flow-item.active { color: #f7f7f9; font-weight: 500; }
    .bg-flow-item.done { color: #a7f3d0; }
    .bg-flow-num {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 17px;
        height: 17px;
        border-radius: 4px;
        font-size: 0.6rem;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.14);
        color: #8f96a6;
    }
    .bg-flow-item.active .bg-flow-num {
        background: rgba(240, 120, 69, 0.16);
        border-color: rgba(240, 120, 69, 0.55);
        color: #fdba74;
    }
    .bg-flow-item.done .bg-flow-num {
        background: rgba(52, 211, 153, 0.14);
        border-color: rgba(52, 211, 153, 0.4);
        color: #6ee7b7;
    }
    .bg-flow-sep { color: #464b57; margin: 0 0.1rem; }

    /* ── Quiet Hairline Bottom Stepper Bar ────────────────────────────────── */
    .st-key-page_stepper {
        margin-top: 2.0rem;
        padding-top: 0.9rem;
        border-top: 1px solid rgba(255, 255, 255, 0.10);
    }
    .st-key-page_stepper button,
    .st-key-page_stepper button[kind="primary"],
    .st-key-page_stepper button[kind="secondary"],
    .st-key-page_stepper button[data-testid="stBaseButton-primary"],
    .st-key-page_stepper button[data-testid="stBaseButton-secondary"] {
        background: transparent !important;
        border: 1px solid rgba(255, 255, 255, 0.13) !important;
        box-shadow: none !important;
        border-radius: 7px !important;
        min-height: 2.15rem !important;
        font-size: 0.78rem !important;
    }
    .st-key-page_stepper button p,
    .st-key-page_stepper button span {
        color: #c4c8d4 !important;
        font-weight: 500 !important;
        font-size: 0.78rem !important;
    }
    .st-key-page_stepper button:hover {
        background: rgba(255, 255, 255, 0.07) !important;
        border-color: rgba(255, 255, 255, 0.28) !important;
    }
    .st-key-page_stepper button:hover p { color: #f7f7f9 !important; }
    .bg-step-dots {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 0.36rem;
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
        font-size: 0.68rem;
        color: #8f96a6;
    }
    .bg-dot { width: 6px; height: 6px; border-radius: 2px; background: rgba(255, 255, 255, 0.16); }
    .bg-dot-active { width: 18px; background: var(--accent); }
    .bg-dot-done { background: #8f96a6; }

    /* ── Glass-Bordered Workspace Cards & Library Grid ────────────────────── */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--surface) !important;
        border: 1px solid var(--glass-border) !important;
        box-shadow: var(--glass-shine) !important;
        border-radius: 11px !important;
        padding: 0.85rem 1.05rem;
    }
    [class*="st-key-lib_row_"] [data-testid="stHorizontalBlock"] { align-items: stretch !important; }
    [class*="st-key-lib_row_"] [data-testid="stColumn"] > div,
    [class*="st-key-lib_row_"] [data-testid="stVerticalBlockBorderWrapper"] {
        height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
    }
    [class*="st-key-lib_row_"] [data-testid="stVerticalBlockBorderWrapper"] > div {
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
    }
    [class*="st-key-lib_cta_"] { margin-top: auto !important; padding-top: 0.72rem; }

    /* ── Single-Accent Primary Buttons (bone white, overrides orange fallback) ── */
    section[data-testid="stMain"] button[kind="primary"],
    section[data-testid="stMain"] button[data-testid="stBaseButton-primary"],
    section[data-testid="stMain"] [data-testid="stDownloadButton"] button[kind="primary"],
    section[data-testid="stMain"] [data-testid="stDownloadButton"] button[data-testid="stBaseButton-primary"] {
        background: #f4f5f7 !important;
        border: 1px solid #f4f5f7 !important;
        border-radius: 7px !important;
        color: #0d0e12 !important;
        font-weight: 600 !important;
        box-shadow: none !important;
        transition: background 0.12s ease !important;
    }
    section[data-testid="stMain"] button[kind="primary"] p,
    section[data-testid="stMain"] button[kind="primary"] span,
    section[data-testid="stMain"] button[kind="primary"] svg,
    section[data-testid="stMain"] button[data-testid="stBaseButton-primary"] p,
    section[data-testid="stMain"] button[data-testid="stBaseButton-primary"] span,
    section[data-testid="stMain"] button[data-testid="stBaseButton-primary"] svg {
        color: #0d0e12 !important;
        fill: #0d0e12 !important;
    }
    section[data-testid="stMain"] button[kind="primary"]:hover,
    section[data-testid="stMain"] button[data-testid="stBaseButton-primary"]:hover {
        background: #e4e7ee !important;
        border-color: #e4e7ee !important;
    }
    section[data-testid="stMain"] button[kind="primary"]:disabled,
    section[data-testid="stMain"] button[data-testid="stBaseButton-primary"]:disabled {
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        opacity: 1 !important;
    }
    section[data-testid="stMain"] button[kind="primary"]:disabled p,
    section[data-testid="stMain"] button[data-testid="stBaseButton-primary"]:disabled p,
    section[data-testid="stMain"] button[data-testid="stBaseButton-primary"]:disabled svg {
        color: #7c8394 !important;
        fill: #7c8394 !important;
    }

    section[data-testid="stMain"] button[kind="secondary"],
    section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] {
        background: rgba(255, 255, 255, 0.048) !important;
        border: 1px solid var(--glass-border) !important;
        box-shadow: var(--glass-shine) !important;
        border-radius: 7px !important;
        color: #e4e7ee !important;
        transition: background 0.12s ease, border-color 0.12s ease !important;
    }
    section[data-testid="stMain"] button[kind="secondary"] p,
    section[data-testid="stMain"] button[kind="secondary"] span,
    section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] p,
    section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] span {
        color: #e4e7ee !important;
    }
    section[data-testid="stMain"] button[kind="secondary"]:hover,
    section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover {
        background: rgba(255, 255, 255, 0.10) !important;
        border-color: var(--glass-border-strong) !important;
    }
    section[data-testid="stMain"] button[kind="secondary"]:disabled,
    section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:disabled {
        background: rgba(52, 211, 153, 0.10) !important;
        border: 1px solid rgba(52, 211, 153, 0.34) !important;
        opacity: 1 !important;
    }
    section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:disabled p,
    section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:disabled span {
        color: #a7f3d0 !important;
    }

    /* Segmented controls (neutral monochrome instead of screaming orange) */
    button[data-testid="stBaseButton-segmented_control"] {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        color: #a9b0be !important;
        font-size: 0.78rem !important;
    }
    button[data-testid="stBaseButton-segmented_controlActive"] {
        background: rgba(255, 255, 255, 0.14) !important;
        border: 1px solid rgba(255, 255, 255, 0.28) !important;
        color: #f7f7f9 !important;
        font-weight: 600 !important;
    }
    button[data-testid="stBaseButton-segmented_controlActive"] p { color: #f7f7f9 !important; }

    /* Prompt chips: crisp wrapping, never truncated mid-word */
    .st-key-vibe_chips button {
        min-height: 2.1rem !important;
        padding: 0.28rem 0.55rem !important;
        background: rgba(255, 255, 255, 0.035) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        box-shadow: none !important;
    }
    .st-key-vibe_chips button p {
        font-size: 0.76rem !important;
        color: #d4d7e0 !important;
        white-space: normal !important;
        line-height: 1.25 !important;
        margin: 0 !important;
    }
    .st-key-vibe_chips button:hover {
        background: rgba(255, 255, 255, 0.09) !important;
        border-color: rgba(255, 255, 255, 0.24) !important;
    }

    /* Empty output guide card */
    .bg-empty-state {
        min-height: 250px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 1.2rem 0.5rem;
        color: #9ba1b0;
    }
    .bg-empty-title { font-size: 1rem; font-weight: 600; color: #e4e7ee; margin-bottom: 0.35rem; }
    .bg-empty-body { font-size: 0.86rem; line-height: 1.55; color: #9ba1b0; max-width: 38ch; }
    .bg-empty-meta {
        margin-top: 0.9rem;
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
        font-size: 0.68rem;
        color: #c4c8d4;
        padding: 0.35rem 0.6rem;
        border-radius: 6px;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.11);
        width: fit-content;
    }

    /* Tabs, Pills, Expanders, Inputs, Alerts, Metrics */
    div[data-baseweb="tab-list"] { border-bottom: 1px solid rgba(255, 255, 255, 0.14) !important; gap: 0.45rem !important; }
    button[data-baseweb="tab"] { padding: 0.5rem 0.8rem !important; font-size: 0.86rem !important; font-weight: 500 !important; color: #a9b0be !important; }
    button[data-baseweb="tab"][aria-selected="true"] { color: #f7f7f9 !important; }
    div[data-baseweb="tab-highlight"] { background-color: var(--accent) !important; height: 2px !important; }
    div[data-baseweb="tab-panel"] { padding-top: 1.15rem !important; }

    button[data-testid^="stBaseButton-pills"] {
        border-radius: 6px !important;
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace !important;
        font-size: 0.72rem !important;
        border: 1px solid var(--glass-border) !important;
        background: rgba(255, 255, 255, 0.04) !important;
        color: #d4d7e0 !important;
    }
    button[data-testid="stBaseButton-pillsActive"] {
        background: #f4f5f7 !important;
        color: #0d0e12 !important;
        border-color: #f4f5f7 !important;
    }

    textarea, input[type="text"] {
        border-radius: 8px !important;
        background: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid var(--glass-border) !important;
        color: #f4f5f7 !important;
    }
    textarea:focus, input[type="text"]:focus { border-color: var(--glass-border-strong) !important; }
    button:focus-visible,
    [data-baseweb="tab"]:focus-visible,
    [role="button"]:focus-visible {
        outline: 2px solid var(--accent) !important;
        outline-offset: 2px !important;
    }
    section[data-testid="stFileUploaderDropzone"] {
        padding: 1.1rem 1rem !important;
        border-radius: 9px !important;
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px dashed rgba(255, 255, 255, 0.28) !important;
    }
    div[data-testid="stExpander"] details {
        background: rgba(255, 255, 255, 0.035) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 9px !important;
    }
    div[data-testid="stMetric"] {
        background: var(--surface) !important;
        border: 1px solid var(--glass-border) !important;
        box-shadow: var(--glass-shine) !important;
        border-radius: 10px !important;
        padding: 0.85rem 1rem !important;
    }
    div[data-testid="stMetricLabel"] {
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace !important;
        font-size: 0.68rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.08em !important;
        color: #a9b0be !important;
    }
    div[data-testid="stMetricValue"] { font-weight: 600 !important; letter-spacing: -0.02em !important; color: #f7f7f9 !important; }
    div[data-testid="stProgress"] > div > div > div { background: var(--accent) !important; border-radius: 3px !important; }
    div[data-testid="stProgress"] > div > div { background: rgba(255, 255, 255, 0.14) !important; height: 6px !important; border-radius: 3px !important; }
    div[data-testid="stAlert"] {
        background: rgba(255, 255, 255, 0.045) !important;
        border: 1px solid var(--glass-border) !important;
        border-left: 3px solid #9ba1b0 !important;
        border-radius: 8px !important;
        color: #f4f5f7 !important;
    }
    div[data-testid="stAlert"]:has(div[data-testid="stAlertContentSuccess"]) { border-left-color: var(--live) !important; }
    div[data-testid="stAlert"]:has(div[data-testid="stAlertContentInfo"])    { border-left-color: var(--accent) !important; }
    div[data-testid="stAlert"]:has(div[data-testid="stAlertContentError"])   { border-left-color: var(--danger) !important; }
    div[data-testid="stAlert"]:has(div[data-testid="stAlertContentWarning"]) { border-left-color: var(--warn) !important; }

    /* Typography, demo badge & Prism bar chart styles */
    .bg-step {
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
        font-size: 0.66rem;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        color: var(--accent);
        font-weight: 500;
        margin-bottom: 0.24rem;
    }
    .bg-deck-title { font-size: 1.45rem; font-weight: 600; letter-spacing: -0.028em; color: #f7f7f9; margin: 0.06rem 0 0.24rem 0; line-height: 1.18; }
    .bg-sub { font-size: 0.87rem; color: #c4c8d4; line-height: 1.52; margin: 0; }
    .bg-lib-title { font-size: 0.95rem; font-weight: 600; color: #f7f7f9; margin: 0.14rem 0 0.22rem 0; line-height: 1.3; letter-spacing: -0.015em; }
    .bg-lib-meta { font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.67rem; color: #a9b0be; margin-bottom: 0.42rem; }
    .bg-lib-desc {
        font-size: 0.81rem;
        line-height: 1.46;
        color: #c4c8d4;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        min-height: 2.4em;
    }
    .bg-quote { font-size: 1.06rem; line-height: 1.65; color: #f7f7f9; margin: 0.38rem 0 0.72rem 0; }
    .bg-quest-row { display: flex; align-items: center; font-size: 0.85rem; padding: 0.28rem 0; color: #e4e7ee; }
    .bg-quest-done { color: #8b92a2; text-decoration: line-through; }

    .bg-demo-pill {
        display: inline-block;
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
        font-size: 0.6rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #fde68a;
        background: rgba(245, 158, 11, 0.14);
        border: 1px solid rgba(245, 158, 11, 0.42);
        border-radius: 5px;
        padding: 0.1rem 0.44rem;
        margin-left: 0.55rem;
        vertical-align: middle;
    }
    .bg-chart-wrap {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 0.45rem;
        height: 112px;
        padding: 0.75rem 0.25rem 0.2rem 0.25rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    }
    .bg-bar-col { flex: 1 1 0; display: flex; flex-direction: column; align-items: center; height: 100%; justify-content: flex-end; gap: 0.35rem; }
    .bg-bar-pair { display: flex; align-items: flex-end; gap: 3px; height: 82px; width: 100%; justify-content: center; }
    .bg-bar-acc { width: 8px; border-radius: 3px 3px 1px 1px; background: #34d399; min-height: 4px; }
    .bg-bar-bluff { width: 8px; border-radius: 3px 3px 1px 1px; background: #f07845; min-height: 4px; }
    .bg-bar-lbl { font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.6rem; color: #9ba1b0; }
    .bg-legend { display: flex; gap: 1rem; margin-top: 0.55rem; font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.64rem; color: #c4c8d4; }
    .bg-sw { display: inline-block; width: 8px; height: 8px; border-radius: 2px; margin-right: 0.32rem; vertical-align: middle; }
    .bg-split-track { display: flex; width: 100%; height: 10px; border-radius: 5px; overflow: hidden; background: rgba(255, 255, 255, 0.08); margin: 0.55rem 0 0.7rem 0; }
    .bg-split-row { display: flex; justify-content: space-between; align-items: center; font-family: "IBM Plex Mono", "Cascadia Mono", monospace; font-size: 0.7rem; color: #c4c8d4; padding: 0.22rem 0; border-bottom: 1px solid rgba(255, 255, 255, 0.07); }
    .bg-split-row:last-child { border-bottom: none; }
    .bg-split-val { color: #f4f5f7; font-weight: 600; }

    .bg-chip-row { display: flex; flex-wrap: wrap; gap: 0.38rem; margin: 0.4rem 0 0.2rem 0; }
    .bg-chip {
        font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
        font-size: 0.7rem;
        color: #f4f5f7;
        padding: 0.22rem 0.56rem;
        border-radius: 5px;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.16);
    }

    /* ── Responsive Mobile Layout (<= 768px & <= 480px) ───────────────────── */
    @media (max-width: 768px) {
        html,
        body,
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"],
        section[data-testid="stMain"],
        section.main {
            overflow-x: clip !important;
            max-width: 100vw !important;
            box-sizing: border-box !important;
        }

        /* Compact main container side padding, bottom clearance & tighter vertical rhythm */
        .block-container,
        [data-testid="stMainBlockContainer"] {
            padding: 0.65rem 0.95rem 5rem 0.95rem !important;
            max-width: 100vw !important;
            box-sizing: border-box !important;
            overflow-x: clip !important;
        }
        [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {
            gap: 0.62rem !important;
        }

        /* Keep sidebar as a bounded drawer on mobile */
        section[data-testid="stSidebar"][aria-expanded="true"] {
            min-width: min(268px, 85vw) !important;
            max-width: 85vw !important;
            width: min(268px, 85vw) !important;
            z-index: 1500 !important;
        }
        header[data-testid="stHeader"] {
            height: 52px !important;
            width: 54px !important;
            max-width: 54px !important;
        }
        header[data-testid="stHeader"] [data-testid="stSidebarCollapsedControl"] button,
        header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"],
        [data-testid="collapsedControl"] button,
        section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button {
            min-width: 44px !important;
            min-height: 44px !important;
        }

        /* Overflow guards on containers, custom cards, pills & media */
        div[data-testid="stVerticalBlockBorderWrapper"],
        div[data-testid="stMetric"],
        div[data-testid="stExpander"],
        div[data-testid="stAlert"],
        .bg-flow-strip,
        .bg-empty-state,
        .bg-chip-row,
        .bg-chip,
        .bg-side-ctx,
        .bg-side-stats {
            max-width: 100% !important;
            box-sizing: border-box !important;
            overflow-x: clip !important;
        }
        audio,
        [data-testid="stAudio"],
        [data-testid="stAudio"] audio,
        [data-testid="stAudioInput"] {
            width: 100% !important;
            max-width: 100% !important;
            box-sizing: border-box !important;
        }

        /* Reduce heavy card padding for mobile */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            padding: 0.9rem 0.92rem !important;
            border-radius: 10px !important;
        }
        div[data-testid="stMetric"] {
            padding: 0.78rem 0.9rem !important;
        }
        section[data-testid="stFileUploaderDropzone"] {
            padding: 0.9rem 0.8rem !important;
            max-width: 100% !important;
            box-sizing: border-box !important;
        }
        .bg-empty-state {
            min-height: 150px !important;
            padding: 0.9rem 0.25rem !important;
        }
        .bg-empty-body { max-width: 100% !important; }
        .bg-empty-meta {
            max-width: 100% !important;
            width: auto !important;
            white-space: normal !important;
            word-break: break-word !important;
        }

        /* Fluid heading & prose scaling */
        section[data-testid="stMain"] h1 {
            font-size: clamp(1.38rem, 5.2vw, 1.85rem) !important;
            line-height: 1.18 !important;
            word-break: break-word !important;
        }
        section[data-testid="stMain"] h2 {
            font-size: clamp(1.18rem, 4.4vw, 1.45rem) !important;
            line-height: 1.22 !important;
        }
        section[data-testid="stMain"] h3,
        section[data-testid="stMain"] h4 {
            font-size: clamp(1.02rem, 3.6vw, 1.2rem) !important;
            line-height: 1.28 !important;
        }
        .bg-deck-title {
            font-size: clamp(1.16rem, 4.6vw, 1.45rem) !important;
            line-height: 1.22 !important;
            word-break: break-word !important;
        }
        .bg-quote {
            font-size: clamp(0.95rem, 3.8vw, 1.06rem) !important;
            line-height: 1.56 !important;
            word-break: break-word !important;
        }
        .bg-demo-pill {
            margin-left: 0.35rem !important;
            margin-top: 0.25rem !important;
        }
        .bg-lib-desc {
            min-height: 0 !important;
            -webkit-line-clamp: 3;
        }

        /* Stack multi-column card/form grids cleanly at full width */
        section[data-testid="stMain"] [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 0.65rem !important;
        }
        section[data-testid="stMain"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            min-width: 100% !important;
            flex: 1 1 100% !important;
            width: 100% !important;
            max-width: 100% !important;
            box-sizing: border-box !important;
        }

        /* Workspace top bar: row 1 [Home][Voice & Language], row 2 meta text */
        .st-key-ws_topbar {
            padding-left: 0 !important;
            padding-bottom: 0.55rem !important;
            margin-bottom: 0.65rem !important;
        }
        .stApp:has(section[data-testid="stSidebar"][aria-expanded="false"]) .st-key-ws_topbar {
            padding-left: 0 !important;
        }
        .st-key-ws_topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(.st-key-ws_home_btn) {
            order: 1 !important;
            flex: 1 1 calc(50% - 0.35rem) !important;
            min-width: 0 !important;
            width: auto !important;
            box-sizing: border-box !important;
        }
        .stApp:has(section[data-testid="stSidebar"][aria-expanded="false"]) .st-key-ws_topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(.st-key-ws_home_btn) {
            padding-left: 3.35rem !important;
        }
        .st-key-ws_topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has([data-testid="stPopover"]) {
            order: 2 !important;
            flex: 1 1 calc(50% - 0.35rem) !important;
            min-width: 0 !important;
            width: auto !important;
        }
        .st-key-ws_topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(.bg-topbar-meta) {
            order: 3 !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
            width: 100% !important;
        }
        .bg-topbar-meta {
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: clip !important;
            font-size: 0.68rem !important;
            line-height: 1.42 !important;
        }

        /* Keep 1-2-3 guided strip readable & wrapped cleanly */
        .bg-flow-strip {
            flex-wrap: wrap !important;
            row-gap: 0.35rem !important;
            column-gap: 0.45rem !important;
            padding: 0.5rem 0.68rem !important;
            margin: 0.45rem 0 0.8rem 0 !important;
            font-size: 0.67rem !important;
            line-height: 1.35 !important;
        }
        .bg-flow-item { white-space: normal !important; }

        /* Quiet bottom stepper: dots on top, Prev/Next side-by-side */
        .st-key-page_stepper {
            margin-top: 1.4rem !important;
            padding-top: 0.8rem !important;
        }
        .st-key-page_stepper [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(.bg-step-dots) {
            order: 1 !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
            margin-bottom: 0.15rem !important;
        }
        .st-key-page_stepper [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has([class*="st-key-step_prev_"]) {
            order: 2 !important;
            flex: 1 1 calc(50% - 0.35rem) !important;
            min-width: 0 !important;
            width: auto !important;
        }
        .st-key-page_stepper [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has([class*="st-key-step_next_"]) {
            order: 3 !important;
            flex: 1 1 calc(50% - 0.35rem) !important;
            min-width: 0 !important;
            width: auto !important;
        }
        .st-key-page_stepper button p {
            white-space: normal !important;
            line-height: 1.2 !important;
            font-size: 0.76rem !important;
        }

        /* Compact 2-up prompt chips in Vibe Studio */
        section[data-testid="stMain"] .st-key-vibe_chips [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 1 1 calc(50% - 0.35rem) !important;
            min-width: min(140px, 100%) !important;
            width: auto !important;
        }

        /* Horizontal touch-scroll tabs & wrapping pill strips */
        div[data-baseweb="tab-list"] {
            overflow-x: auto !important;
            overflow-y: hidden !important;
            -webkit-overflow-scrolling: touch !important;
            scrollbar-width: none !important;
            flex-wrap: nowrap !important;
            max-width: 100% !important;
            gap: 0.25rem !important;
        }
        div[data-baseweb="tab-list"]::-webkit-scrollbar { display: none; }
        button[data-baseweb="tab"] {
            flex: 0 0 auto !important;
            white-space: nowrap !important;
            min-height: 44px !important;
            padding: 0.5rem 0.75rem !important;
            font-size: 0.84rem !important;
        }
        div[data-baseweb="tab-panel"] { padding-top: 0.9rem !important; }
        [data-testid="stButtonGroup"] {
            flex-wrap: wrap !important;
            max-width: 100% !important;
            gap: 0.35rem !important;
        }

        /* Touch-friendly controls (44px min tap height) */
        section[data-testid="stMain"] button[data-testid^="stBaseButton"],
        section[data-testid="stMain"] button[kind="primary"],
        section[data-testid="stMain"] button[kind="secondary"],
        section[data-testid="stMain"] [data-testid="stPopover"] > div > button,
        section[data-testid="stMain"] [data-testid="stDownloadButton"] button,
        .st-key-nav_rail button,
        .st-key-side_meta_btns button,
        .st-key-side_next_wrap button,
        button[data-testid^="stBaseButton-segmented_control"],
        button[data-testid^="stBaseButton-pills"] {
            min-height: 44px !important;
            box-sizing: border-box !important;
        }
        [data-testid="stRadio"] > div {
            flex-wrap: wrap !important;
            gap: 0.45rem !important;
        }
        [data-testid="stRadio"] label {
            min-height: 44px !important;
            display: inline-flex !important;
            align-items: center !important;
        }

        /* Prevent mobile browser auto-zoom on input focus */
        textarea,
        input[type="text"],
        input[type="search"],
        input[type="email"],
        input[type="number"],
        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-testid="stSelectbox"] input {
            font-size: 16px !important;
            max-width: 100% !important;
            box-sizing: border-box !important;
        }
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
            min-height: 44px !important;
            font-size: 16px !important;
        }

        /* Mobile dialogs & charts */
        div[data-testid="stDialog"] [role="dialog"] {
            width: calc(100vw - 1.25rem) !important;
            max-width: calc(100vw - 1.25rem) !important;
            margin: 0.65rem auto !important;
            padding: 1rem !important;
            box-sizing: border-box !important;
        }
        .bg-chart-wrap {
            gap: 0.25rem !important;
            overflow-x: auto !important;
            -webkit-overflow-scrolling: touch !important;
        }
        .bg-legend {
            flex-wrap: wrap !important;
            gap: 0.65rem !important;
        }
        .bg-split-row {
            gap: 0.5rem !important;
            flex-wrap: wrap !important;
        }
    }

    @media (max-width: 480px) {
        .block-container,
        [data-testid="stMainBlockContainer"] {
            padding: 0.55rem 0.85rem 5rem 0.85rem !important;
        }
        [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {
            gap: 0.52rem !important;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            padding: 0.82rem 0.85rem !important;
        }
        .bg-bar-acc,
        .bg-bar-bluff {
            width: 6px !important;
        }
        .bg-bar-lbl {
            font-size: 0.56rem !important;
        }
        section[data-testid="stMain"] .st-key-vibe_chips [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 1 1 100% !important;
            min-width: 100% !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── State initialization + local persistence ─────────────────────────────────
def _safe_int(value, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _safe_list(value) -> list:
    return list(value) if isinstance(value, list) else []


def _ensure_card_ids(cards: list) -> list:
    out = []
    for c in cards:
        if not isinstance(c, dict):
            continue
        item = dict(c)
        if not item.get("id"):
            item["id"] = uuid.uuid4().hex[:10]
        out.append(item)
    return out


if "booted" not in st.session_state:
    saved = load_progress()
    if not isinstance(saved, dict):
        saved = {}
    default_topic = "Python Decorators & Closures"
    saved_lang = saved.get("language", "Telugu+English")
    if saved_lang not in TUTOR_LANGUAGES:
        saved_lang = "Telugu+English"
    saved_doc_lang = saved.get("doc_lang", TUTOR_LANGUAGES[saved_lang]["code"])
    if saved_doc_lang not in INPUT_LANGUAGES:
        saved_doc_lang = "en-IN"
    saved_stt_mode = saved.get("stt_mode", "codemix")
    if saved_stt_mode not in ("codemix", "translate"):
        saved_stt_mode = "codemix"
    saved_topic = saved.get("topic_name")
    if not isinstance(saved_topic, str) or not saved_topic.strip():
        saved_topic = default_topic
    saved_notes = saved.get("notes")
    if not isinstance(saved_notes, str):
        saved_notes = STARTER_PACKS[default_topic]["notes"]
    saved_keyterms = saved.get("keyterms_str")
    if not isinstance(saved_keyterms, str):
        saved_keyterms = STARTER_PACKS[default_topic]["keyterms"]
    saved_kit = saved.get("study_kit")
    if saved_kit is not None and not isinstance(saved_kit, dict):
        saved_kit = None

    st.session_state.xp = max(0, _safe_int(saved.get("xp", 0), 0))
    st.session_state.streak = max(0, _safe_int(saved.get("streak", 0), 0))
    st.session_state.hearts = max(0, min(3, _safe_int(saved.get("hearts", 3), 3)))
    st.session_state.rounds = max(0, _safe_int(saved.get("rounds", 0), 0))
    st.session_state.weak_spots = _ensure_card_ids(_safe_list(saved.get("weak_spots", [])))
    st.session_state.topic_name = saved_topic
    st.session_state.notes = saved_notes
    st.session_state.keyterms_str = saved_keyterms
    st.session_state.study_kit = saved_kit
    st.session_state.language = saved_lang
    st.session_state.doc_lang = saved_doc_lang
    st.session_state.stt_mode = saved_stt_mode
    st.session_state.chintu_log = _safe_list(saved.get("chintu_log", []))
    st.session_state.viva_log = _safe_list(saved.get("viva_log", []))
    st.session_state.vibe_log = _safe_list(saved.get("vibe_log", []))
    st.session_state.booted = True

ephemeral_defaults = {
    "nav_id": "showcase",
    "pipeline_filter": "all",
    "flow_speed": "1x",
    "enable_audio": True,
    "pace": 1.0,
    "voice_temp": 0.6,
    "speaker_id": "",
    "last_save_ok": True,
    "pending_warning": "",
    "pending_toast": "",
    "pending_balloons": False,
    "pending_open_dialog": "",
    "tldr_audio": None,
    "dubbed_audio": None,
    "dubbed_lang": "",
    "chintu_q_audio": None,
    "viva_q_audio": None,
    "hub_upload_nonce": 0,
    "composer_mode": "Audio Cheat-Sheet",
    "composer_out_lang": "",
    "composer_title": "",
    "composer_detected": "",
    "composer_upload_nonce": 0,
    "summary_result": None,
    "summary_audio": None,
    "mindmap_result": None,
    "chintu_prompt": "",
    "chintu_hint": "",
    "chintu_ans_box": "",
    "chintu_last": None,
    "chintu_detected": "",
    "chintu_input_mode": "Type",
    "chintu_stt_issue": "",
    "viva_prompt": "",
    "viva_hint": "",
    "viva_ans_box": "",
    "viva_last": None,
    "viva_detected": "",
    "viva_diff": "Standard",
    "viva_input_mode": "Type",
    "viva_stt_issue": "",
    "vibe_q_box": "",
    "vibe_detected": "",
    "vibe_compare": False,
    "vibe_last": None,
    "vibe_input_mode": "Type",
    "vibe_stt_issue": "",
}
for k, v in ephemeral_defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if "nav" in st.query_params:
    target_nav = st.query_params["nav"]
    if target_nav in FLOW_ORDER:
        st.session_state.nav_id = target_nav
    st.query_params.clear()
elif st.query_params.get("open") == "stack":
    st.session_state.pending_open_dialog = "stack"
    st.query_params.clear()


# ─── Helpers ──────────────────────────────────────────────────────────────────
def queue_warning(msg: str):
    st.session_state.pending_warning = msg


def queue_toast(msg: str):
    st.session_state.pending_toast = msg


def flush_notices():
    if st.session_state.pending_balloons:
        st.session_state.pending_balloons = False
        st.balloons()
    if st.session_state.pending_toast:
        msg = st.session_state.pending_toast
        st.session_state.pending_toast = ""
        st.toast(msg)
    if st.session_state.pending_warning:
        msg = st.session_state.pending_warning
        st.session_state.pending_warning = ""
        st.warning(msg)


def persist():
    st.session_state.last_save_ok = save_progress(
        {
            "xp": st.session_state.xp,
            "streak": st.session_state.streak,
            "hearts": st.session_state.hearts,
            "rounds": st.session_state.rounds,
            "weak_spots": st.session_state.weak_spots,
            "topic_name": st.session_state.topic_name,
            "notes": st.session_state.notes,
            "keyterms_str": st.session_state.keyterms_str,
            "study_kit": st.session_state.study_kit,
            "language": st.session_state.language,
            "doc_lang": st.session_state.doc_lang,
            "stt_mode": st.session_state.stt_mode,
            "chintu_log": st.session_state.chintu_log[:25],
            "viva_log": st.session_state.viva_log[:25],
            "vibe_log": st.session_state.vibe_log[:15],
        }
    )


def reset_progress():
    st.session_state.xp = 0
    st.session_state.streak = 0
    st.session_state.hearts = 3
    st.session_state.rounds = 0
    st.session_state.weak_spots = []
    st.session_state.chintu_log = []
    st.session_state.viva_log = []
    st.session_state.vibe_log = []
    st.session_state.chintu_last = None
    st.session_state.viva_last = None
    st.session_state.vibe_last = None
    persist()


def compute_stats() -> dict:
    all_logs = list(st.session_state.chintu_log) + list(st.session_state.viva_log)
    total_logged = len(all_logs)
    lvl = st.session_state.xp // 100 + 1
    xp_in_lvl = st.session_state.xp % 100
    xp_to_next = 100 - xp_in_lvl

    nailed = sum(1 for x in all_logs if x.get("verdict") == "nailed")
    partial = sum(1 for x in all_logs if x.get("verdict") == "partial")
    missed = sum(1 for x in all_logs if x.get("verdict") not in ("nailed", "partial"))

    if total_logged > 0:
        avg_xp = round(sum(int(x.get("xp", 0)) for x in all_logs) / total_logged)
        pass_rate = round((nailed / total_logged) * 100)
        avg_xp_str = f"{avg_xp}"
        pass_rate_str = f"{pass_rate}%"
    elif st.session_state.rounds > 0:
        avg_xp_str = f"{round(st.session_state.xp / st.session_state.rounds)}"
        pass_rate_str = "—"
    else:
        avg_xp_str = "—"
        pass_rate_str = "—"

    acc_vals = [float(x["accuracy"]) for x in all_logs if x.get("accuracy") is not None]
    if not acc_vals:
        acc_vals = [float(c["accuracy"]) for c in st.session_state.weak_spots if c.get("accuracy") is not None]
    avg_acc_str = f"{sum(acc_vals) / len(acc_vals):.1f}/3" if acc_vals else "—"

    clarity_vals = [float(x["clarity"]) for x in all_logs if x.get("clarity") is not None]
    avg_clarity_str = f"{sum(clarity_vals) / len(clarity_vals):.1f}/3" if clarity_vals else "—"

    bluff_vals = [float(x["bluff"]) for x in all_logs if x.get("bluff") is not None]
    if not bluff_vals:
        bluff_vals = [float(c["bluff"]) for c in st.session_state.weak_spots if c.get("bluff") is not None]
    avg_bluff_num = round((sum(bluff_vals) / len(bluff_vals)) * 100) if bluff_vals else None
    avg_bluff_str = f"{avg_bluff_num}%" if avg_bluff_num is not None else "—"

    return {
        "level": lvl,
        "next_level": lvl + 1,
        "xp": st.session_state.xp,
        "xp_in_level": xp_in_lvl,
        "xp_to_next": xp_to_next,
        "total_logged": total_logged,
        "nailed": nailed,
        "partial": partial,
        "missed": missed,
        "avg_xp_str": avg_xp_str,
        "pass_rate_str": pass_rate_str,
        "avg_acc_str": avg_acc_str,
        "avg_clarity_str": avg_clarity_str,
        "avg_bluff_num": avg_bluff_num,
        "avg_bluff_str": avg_bluff_str,
        "is_demo": any(x.get("demo") for x in all_logs),
    }


def load_demo_stats():
    st.session_state.xp = 440
    st.session_state.streak = 3
    st.session_state.hearts = 2
    st.session_state.rounds = 10
    st.session_state.chintu_log = [
        {"q": "Do closures lose outer variables once the parent function returns?", "verdict": "nailed", "xp": 70, "accuracy": 3, "clarity": 3, "bluff": 0.09, "demo": True},
        {"q": "Does @decorator run at definition time or only when called?", "verdict": "nailed", "xp": 60, "accuracy": 3, "clarity": 2, "bluff": 0.14, "demo": True},
        {"q": "If a wrapper forgets to return the inner call result, Python keeps it anyway?", "verdict": "nailed", "xp": 50, "accuracy": 3, "clarity": 3, "bluff": 0.12, "demo": True},
        {"q": "Are closures just global variables with a different name?", "verdict": "partial", "xp": 20, "accuracy": 2, "clarity": 2, "bluff": 0.33, "demo": True},
        {"q": "Why use functools.wraps if the wrapper already executes fine?", "verdict": "nailed", "xp": 40, "accuracy": 3, "clarity": 2, "bluff": 0.16, "demo": True},
        {"q": "Can two decorators be stacked on a single function?", "verdict": "partial", "xp": 20, "accuracy": 2, "clarity": 1, "bluff": 0.38, "demo": True},
    ]
    st.session_state.viva_log = [
        {"q": "Trace the execution order when two decorators are stacked above a route.", "diff": "Standard", "verdict": "nailed", "xp": 65, "accuracy": 3, "clarity": 3, "bluff": 0.13, "demo": True},
        {"q": "Where does Python store free variables referenced by a closure?", "diff": "Standard", "verdict": "nailed", "xp": 50, "accuracy": 3, "clarity": 2, "bluff": 0.18, "demo": True},
        {"q": "Why does a closure created inside a for-loop capture the final loop value?", "diff": "Boss", "verdict": "missed", "xp": 0, "accuracy": 1, "clarity": 1, "bluff": 0.58, "demo": True},
        {"q": "Give one production backend example where a decorator removes boilerplate.", "diff": "Warm-up", "verdict": "nailed", "xp": 35, "accuracy": 3, "clarity": 3, "bluff": 0.10, "demo": True},
    ]
    st.session_state.vibe_log = [
        {"q": "Why do we need closures before decorators?", "persona": "Tea-Stall Buddy"},
        {"q": "What happens to the original return value inside a wrapper?", "persona": "Cricket Commentator"},
        {"q": "Give one real backend example using decorators.", "persona": "Strict Viva Prof"},
    ]
    st.session_state.weak_spots = [
        {
            "source": "Viva Boss",
            "question": "Why does a closure created inside a for-loop capture the final loop value?",
            "your_answer": "Because loops share memory somehow in Python.",
            "feedback": "Closures capture the variable binding (late binding), not its value at creation. Pass it as a default arg like `lambda i=i: ...` to bind eagerly.",
            "accuracy": 1,
            "bluff": 0.58,
            "mastered": False,
        },
        {
            "source": "Teach Chintu",
            "question": "Are closures just global variables with a different name?",
            "your_answer": "No, closures keep their outer function variables private in cell objects.",
            "feedback": "Spot on! Each call gets its own lexical cell without polluting global scope.",
            "accuracy": 3,
            "bluff": 0.14,
            "mastered": True,
        },
        {
            "source": "Teach Chintu",
            "question": "Can two decorators be stacked on a single function?",
            "your_answer": "Yes, bottom decorator wraps first, then the top decorator wraps that result.",
            "feedback": "Clean trace — `@outer` receives the wrapper returned by `@inner`.",
            "accuracy": 3,
            "bluff": 0.11,
            "mastered": True,
        },
    ]
    persist()


def render_flow_strip(steps: list[str], active_idx: int):
    """Subtle horizontal 1 -> 2 -> 3 guide showing exactly what to do next."""
    parts = []
    for i, label in enumerate(steps):
        cls = "done" if i < active_idx else ("active" if i == active_idx else "")
        mark = "✓" if i < active_idx else f"{i + 1}"
        parts.append(
            f'<span class="bg-flow-item {cls}">'
            f'<span class="bg-flow-num">{mark}</span>{html.escape(label)}'
            f'</span>'
        )
        if i < len(steps) - 1:
            parts.append('<span class="bg-flow-sep">→</span>')
    st.markdown(f'<div class="bg-flow-strip">{"".join(parts)}</div>', unsafe_allow_html=True)


def go_to(page_id: str):
    st.session_state.nav_id = page_id


def switch_to_type_mode(prefix: str):
    st.session_state[f"{prefix}_mode_prefill"] = "Type"
    st.session_state[f"{prefix}_stt_issue"] = ""


def play_wav(audio_data: bytes | str | None):
    if isinstance(audio_data, (bytes, bytearray)) and len(audio_data) > 0:
        st.audio(bytes(audio_data), format="audio/wav")
    elif isinstance(audio_data, str) and audio_data and os.path.exists(audio_data):
        st.audio(Path(audio_data).read_bytes(), format="audio/wav")


def get_keyterms() -> list[str]:
    return [x.strip() for x in st.session_state.keyterms_str.split(",") if x.strip()]


def transcribe_widget(audio_widget, prefix: str = "mic") -> tuple[str, str]:
    raw_bytes = audio_widget.getvalue() if audio_widget is not None else b""
    if not raw_bytes:
        raise ValueError("Recording appears empty. Check microphone permissions and try again.")
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", prefix=f"bg_{prefix}_", delete=False) as tf:
            tf.write(raw_bytes)
            tmp_path = tf.name
        transcript, detected = transcribe_voice(tmp_path, mode=st.session_state.stt_mode, keyterms=get_keyterms())
        return transcript.strip(), (detected or "auto")
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def synthesize(text: str, _filename: str = "reply.wav") -> bytes | None:
    if not st.session_state.enable_audio or not text.strip():
        return None
    tts_lang = get_lang_info(st.session_state.language)["code"]
    return speak_reply_bytes(
        text=text,
        language_code=tts_lang,
        speaker=st.session_state.speaker_id.strip() or None,
        pace=st.session_state.pace,
        temperature=st.session_state.voice_temp,
    )


def add_weak_spot(source: str, question: str, your_answer: str, feedback: str, ev: dict):
    st.session_state.weak_spots.insert(
        0,
        {
            "id": uuid.uuid4().hex[:10],
            "source": source,
            "question": question,
            "your_answer": your_answer,
            "feedback": feedback,
            "accuracy": ev["accuracy_score"],
            "bluff": ev["bluff_prob"],
            "mastered": False,
        },
    )


def render_prism_meters(ev: dict):
    c1, c2, c3 = st.columns(3)
    with c1:
        label = f" · {ev['accuracy_label']}" if ev.get("accuracy_label") else ""
        st.caption(f"ACCURACY `{ev['accuracy_score']}/3`{label}")
        st.progress(min(1.0, max(0.0, ev["accuracy_score"] / 3.0)))
    with c2:
        label = f" · {ev['clarity_label']}" if ev.get("clarity_label") else ""
        st.caption(f"CLARITY `{ev['clarity_score']}/3`{label}")
        st.progress(min(1.0, max(0.0, ev["clarity_score"] / 3.0)))
    with c3:
        bluff_pct = int(ev["bluff_prob"] * 100)
        tag = "High bluff risk" if bluff_pct >= 55 else "Genuine attempt"
        st.caption(f"BLUFF-O-METER `{bluff_pct}%` · {tag}")
        st.progress(min(1.0, max(0.0, ev["bluff_prob"])))
    st.caption(f"Sarvam Prism verdict: **{ev['verdict'].upper()}** ({int(ev['verdict_prob'] * 100)}% confidence)")


def apply_topic(name: str, notes: str, keyterms: str):
    st.session_state.topic_name = name
    st.session_state.notes = notes
    st.session_state.keyterms_str = keyterms or extract_quick_keyterms(notes)
    st.session_state.study_kit = None
    st.session_state.tldr_audio = None
    st.session_state.dubbed_audio = None
    st.session_state.dubbed_lang = ""
    st.session_state.chintu_prompt = ""
    st.session_state.chintu_q_audio = None
    st.session_state.chintu_hint = ""
    st.session_state.chintu_last = None
    st.session_state.viva_prompt = ""
    st.session_state.viva_q_audio = None
    st.session_state.viva_hint = ""
    st.session_state.viva_last = None
    persist()


def match_starter_pack(text: str) -> str | None:
    q = text.strip().lower()
    if not q or len(q) > 80:
        return None
    for pack_name in STARTER_PACKS:
        if q in pack_name.lower() or pack_name.lower() in q:
            return pack_name
    return None


MAX_PDF_UPLOAD_BYTES = 25 * 1024 * 1024
MAX_TEXT_UPLOAD_BYTES = 2 * 1024 * 1024


def extract_uploaded_doc(uploaded_file) -> tuple[str, str]:
    safe_name = Path(uploaded_file.name).name
    ext = Path(safe_name).suffix.lower()
    clean_title = Path(safe_name).stem.replace("_", " ").replace("-", " ").strip().title()
    raw_bytes = uploaded_file.getvalue()
    if ext == ".pdf":
        if len(raw_bytes) > MAX_PDF_UPLOAD_BYTES:
            raise ValueError("PDF exceeds the 25 MB limit. Try a smaller file (under 20 pages).")
        if not raw_bytes:
            raise ValueError("The uploaded PDF is empty.")
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".pdf", prefix="bg_doc_", delete=False) as tf:
                tf.write(raw_bytes)
                tmp_path = tf.name
            md = parse_pdf_to_markdown(tmp_path, language=st.session_state.doc_lang)
            return clean_title or safe_name, md
        finally:
            if tmp_path:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
    if len(raw_bytes) > MAX_TEXT_UPLOAD_BYTES:
        raise ValueError("Text file exceeds the 2 MB limit.")
    raw_txt = raw_bytes.decode("utf-8", errors="replace").strip()
    return clean_title or safe_name, raw_txt


def set_composer_mode(mode_name: str):
    if mode_name in OUTPUT_MODES:
        st.session_state.composer_mode = mode_name
        st.session_state["composer_mode_select"] = mode_name


def summary_to_markdown(summary: dict) -> str:
    lines = [f"# {summary.get('title', 'Document Summary')}"]
    lang_lbl = summary.get("language_short") or summary.get("language_code", "")
    if lang_lbl:
        lines.append(f"*Language: {lang_lbl}*")
    lines.append("")
    if summary.get("tldr"):
        lines.extend(["## TL;DR", str(summary["tldr"]), ""])
    if summary.get("key_points"):
        lines.append("## Key Points")
        for pt in summary["key_points"]:
            lines.append(f"- {pt}")
        lines.append("")
    if summary.get("key_terms"):
        lines.append("## Key Terms")
        for item in summary["key_terms"]:
            term = item.get("term", "") if isinstance(item, dict) else str(item)
            defn = item.get("definition", "") if isinstance(item, dict) else ""
            lines.append(f"- **{term}**" + (f": {defn}" if defn else ""))
        lines.append("")
    if summary.get("revision_questions"):
        lines.append("## Quick Recall Prompts")
        for q in summary["revision_questions"]:
            lines.append(f"- {q}")
        lines.append("")
    return "\n".join(lines)


def handle_composer_action(
    output_mode: str,
    raw_text: str,
    uploaded_file,
    custom_title: str,
    target_lang_code: str | None = None,
) -> None:
    active_lang = get_lang_info(st.session_state.language)
    out_lang_code = target_lang_code or st.session_state.composer_out_lang or active_lang["code"]
    out_meta = get_output_lang_meta(out_lang_code)
    cleaned_text = (raw_text or "").strip()
    vibe_question = ""

    if uploaded_file is not None:
        safe_upload = Path(uploaded_file.name).name
        with st.status(f"Processing {safe_upload}...", expanded=True) as status:
            st.write("1/2 · Extracting document text (Sarvam Document AI / local parser)...")
            inferred_title, content = extract_uploaded_doc(uploaded_file)
            if not content.strip():
                status.update(label="Empty or unreadable file", state="error", expanded=False)
                st.error("That file appears empty or unreadable. Try another PDF, TXT, MD, or CSV.")
                return
            apply_topic(custom_title.strip() or inferred_title, content, extract_quick_keyterms(content))
            if output_mode == "Vibe Studio" and cleaned_text:
                vibe_question = cleaned_text
            st.session_state.composer_upload_nonce += 1
            status.update(label=f"Loaded {safe_upload}", state="complete", expanded=False)

    elif cleaned_text:
        if output_mode == "Vibe Studio" and len(cleaned_text) < 160 and "\n" not in cleaned_text:
            vibe_question = cleaned_text
        elif len(cleaned_text) >= 120 or "\n" in cleaned_text:
            first_line = cleaned_text.splitlines()[0].strip(" #-*")[:52]
            title = custom_title.strip() or first_line or "Custom Notes"
            apply_topic(title, cleaned_text, extract_quick_keyterms(cleaned_text))
        else:
            pack_match = match_starter_pack(cleaned_text)
            if pack_match:
                pdata = STARTER_PACKS[pack_match]
                apply_topic(pack_match, pdata["notes"], pdata["keyterms"])
            else:
                topic_title = custom_title.strip() or cleaned_text[:52]
                prompt_notes = (
                    f"Topic: {topic_title}\n\n"
                    f"Focus request: {cleaned_text}\n\n"
                    "Explain core concepts accurately with concrete examples, common misconceptions, and clear takeaways."
                )
                apply_topic(topic_title, prompt_notes, extract_quick_keyterms(cleaned_text))

    elif output_mode in ("Summarize", "Mind Map") and not (st.session_state.notes or "").strip():
        st.warning("Paste notes, enter a topic, or attach a document first.")
        return

    st.session_state.composer_prefill = ""
    st.session_state.composer_title = ""
    st.session_state.pop("composer_title_input", None)
    st.session_state.composer_detected = ""

    if output_mode == "Summarize":
        with st.status(f"Summarizing in {out_meta['short']}...", expanded=True) as status:
            st.write(f"Generating structured summary in {out_meta['short']} (Sarvam-105B)...")
            result = summarize_content(
                st.session_state.notes,
                target_language=out_meta["code"],
                style="exam_notes",
                title_hint=st.session_state.topic_name,
            )
            st.session_state.summary_result = result
            st.session_state.summary_audio = None
            status.update(label="Summary ready!", state="complete", expanded=False)
        st.session_state.nav_id = "summary"
        st.rerun()

    elif output_mode == "Mind Map":
        with st.status(f"Building Mind Map in {out_meta['short']}...", expanded=True) as status:
            st.write(f"Extracting concept hierarchy in {out_meta['short']} (Sarvam-105B)...")
            mm = generate_mindmap(
                st.session_state.notes,
                target_language=out_meta["code"],
                title_hint=st.session_state.topic_name,
            )
            st.write("Rendering interactive SVG mind map...")
            st.session_state.mindmap_result = mm
            status.update(label="Mind Map ready!", state="complete", expanded=False)
        st.session_state.nav_id = "mindmap"
        st.rerun()

    elif output_mode == "Progress & Deck":
        st.session_state.nav_id = "deck"
        st.rerun()

    elif output_mode == "Flashcards":
        st.session_state.nav_id = "hub"
        queue_toast(f"Deck ready: {st.session_state.topic_name}")
        st.rerun()

    elif output_mode == "Audio Cheat-Sheet":
        with st.spinner(f"Building {active_lang['short']} Audio Cheat-Sheet..."):
            kit = generate_study_kit(st.session_state.topic_name, st.session_state.notes, st.session_state.language)
            st.session_state.study_kit = kit
            st.session_state.tldr_audio = None
            if kit.get("keyterms"):
                st.session_state.keyterms_str = ", ".join(kit["keyterms"])
            if st.session_state.enable_audio and kit.get("tldr_script"):
                try:
                    st.session_state.tldr_audio = synthesize(kit["tldr_script"])
                except Exception as exc:
                    queue_warning(f"Audio TL;DR skipped: {exc}")
            persist()
        st.session_state.nav_id = "hub"
        st.rerun()

    elif output_mode == "Teach Chintu":
        with st.spinner("Chintu is drafting a misconception..."):
            past = [h["q"] for h in st.session_state.chintu_log]
            q = generate_challenge(
                st.session_state.topic_name,
                st.session_state.notes,
                challenge_type="chintu",
                language=st.session_state.language,
                past_prompts=past,
            )
            st.session_state.chintu_prompt = q
            st.session_state.chintu_q_audio = None
            st.session_state.chintu_hint = ""
            st.session_state.chintu_prefill = ""
            st.session_state.chintu_last = None
            st.session_state.chintu_detected = ""
            if st.session_state.enable_audio:
                try:
                    st.session_state.chintu_q_audio = synthesize(q)
                except Exception as exc:
                    queue_warning(f"Voice playback skipped: {exc}")
        st.session_state.nav_id = "chintu"
        st.rerun()

    elif output_mode == "Viva Boss":
        with st.spinner("Generating oral-viva question..."):
            past = [h["q"] for h in st.session_state.viva_log]
            q = generate_challenge(
                st.session_state.topic_name,
                st.session_state.notes,
                challenge_type="viva",
                difficulty=st.session_state.viva_diff,
                language=st.session_state.language,
                past_prompts=past,
            )
            st.session_state.viva_prompt = q
            st.session_state.viva_q_audio = None
            st.session_state.viva_hint = ""
            st.session_state.viva_prefill = ""
            st.session_state.viva_last = None
            st.session_state.viva_detected = ""
            if st.session_state.enable_audio:
                try:
                    st.session_state.viva_q_audio = synthesize(q)
                except Exception as exc:
                    queue_warning(f"Voice playback skipped: {exc}")
        st.session_state.nav_id = "viva"
        st.rerun()

    elif output_mode == "Vibe Studio":
        q_use = vibe_question or f"Explain the core idea of {st.session_state.topic_name} clearly with one real-world analogy."
        persona_default = list(PERSONAS.keys())[0]
        with st.spinner(f"Explaining as {persona_default} ({active_lang['short']})..."):
            ans = ask_persona_tutor(q_use, st.session_state.notes, persona=persona_default, language=st.session_state.language)
            wav = None
            if st.session_state.enable_audio:
                try:
                    wav = synthesize(ans)
                except Exception as exc:
                    queue_warning(f"Voice playback skipped: {exc}")
            st.session_state.xp += 10
            st.session_state.vibe_prefill = q_use
            st.session_state.vibe_log.insert(0, {"q": q_use, "persona": persona_default})
            st.session_state.vibe_last = [(persona_default, ans, wav)]
            persist()
        st.session_state.nav_id = "vibe"
        st.rerun()


def render_voice_popover(label: str = "Voice & Language"):
    with st.popover(label, icon=":material/tune:", help="Voice, language & speech settings", width="stretch"):
        cur_idx = LANG_KEYS.index(st.session_state.language) if st.session_state.language in LANG_KEYS else 0
        new_lang = st.selectbox(
            "Tutor & Voice Language (11 full-stack)",
            LANG_KEYS,
            index=cur_idx,
            format_func=lambda k: TUTOR_LANGUAGES[k]["label"],
        )
        if new_lang != st.session_state.language:
            st.session_state.language = new_lang
            st.session_state.composer_out_lang = TUTOR_LANGUAGES[new_lang]["code"]
            st.session_state.pop("composer_out_lang_select", None)
            persist()
            st.rerun()

        stt_choice = st.radio(
            "Speech Input Mode (Saaras v4 · 23 langs)",
            ["codemix", "translate"],
            index=0 if st.session_state.stt_mode == "codemix" else 1,
            format_func=lambda m: "Codemix (native + EN)" if m == "codemix" else "Translate to EN (+12 langs)",
            horizontal=True,
        )
        if stt_choice != st.session_state.stt_mode:
            st.session_state.stt_mode = stt_choice
            persist()

        st.session_state.enable_audio = st.toggle("Spoken replies (Bulbul v4 Flash)", value=st.session_state.enable_audio)
        st.session_state.pace = st.slider("Voice Speed (pace)", 0.7, 1.5, st.session_state.pace, 0.1)
        st.session_state.voice_temp = st.slider("Expressiveness", 0.2, 1.0, st.session_state.voice_temp, 0.1)
        st.session_state.speaker_id = st.text_input(
            "Custom Speaker ID (optional)",
            value=st.session_state.speaker_id,
            placeholder="Default voice if blank",
        )
        new_keyterms = st.text_input(
            "Voice Keyterms (Saaras v4)",
            value=st.session_state.keyterms_str,
            help="Biases Saaras v4 toward English technical terms inside Indian-language speech.",
        )
        if new_keyterms != st.session_state.keyterms_str:
            st.session_state.keyterms_str = new_keyterms
            persist()


def render_page_stepper(current_pid: str):
    """Quiet bottom navigation between pages (never competes with main page CTA)."""
    idx = FLOW_ORDER.index(current_pid)
    prev_pid = FLOW_ORDER[idx - 1]
    next_pid = FLOW_ORDER[idx + 1] if idx + 1 < len(FLOW_ORDER) else "showcase"
    prev_lbl, _ = FLOW_META[prev_pid]
    next_lbl, _ = FLOW_META[next_pid]

    dots_html = "".join(
        f'<span class="bg-dot {"bg-dot-active" if i == idx else ("bg-dot-done" if i < idx else "")}"></span>'
        for i in range(1, len(FLOW_ORDER))
    )

    with st.container(key="page_stepper"):
        sc1, sc2, sc3 = st.columns([1.1, 2.2, 1.1], vertical_alignment="center")
        with sc1:
            st.button(f"← {prev_lbl}", key=f"step_prev_{current_pid}", type="secondary", on_click=go_to, args=(prev_pid,), width="stretch")
        with sc2:
            st.markdown(
                f'<nav aria-label="Page progress" class="bg-step-dots">{dots_html}'
                f'<span style="margin-left:0.4rem;">{idx:02d} / {len(FLOW_ORDER) - 1:02d}</span></nav>',
                unsafe_allow_html=True,
            )
        with sc3:
            st.button(f"{next_lbl} →", key=f"step_next_{current_pid}", type="secondary", on_click=go_to, args=(next_pid,), width="stretch")


# ─── Native Modals ────────────────────────────────────────────────────────────
@st.dialog("Feature Map — Live vs. Planned", width="large")
def show_features_dialog():
    st.caption("Green marks modules active in Streamlit today. Amber marks planned multi-source tools.")
    live_html = "".join(f'<span class="bg-chip" style="border-color:rgba(52,211,153,0.42);color:#a7f3d0;">{html.escape(x)}</span>' for x in LIVE_FEATURE_CHIPS)
    next_html = "".join(f'<span class="bg-chip" style="border-color:rgba(245,158,11,0.42);color:#fde68a;">{html.escape(x)}</span>' for x in PLANNED_FEATURE_CHIPS)
    st.markdown("**Live Now**")
    st.markdown(f'<div class="bg-chip-row">{live_html}</div>', unsafe_allow_html=True)
    st.write("")
    st.markdown("**Planned Next**")
    st.markdown(f'<div class="bg-chip-row">{next_html}</div>', unsafe_allow_html=True)


@st.dialog("Language Coverage", width="large")
def show_languages_dialog():
    full = ["Telugu", "Hindi", "Tamil", "Kannada", "Malayalam", "Bengali", "Marathi", "Gujarati", "Punjabi", "Odia (od-IN)", "English (en-IN)"]
    extra = ["Assamese", "Urdu", "Nepali", "Konkani", "Kashmiri", "Sindhi", "Sanskrit", "Santali", "Manipuri", "Bodo", "Maithili", "Dogri"]
    st.caption("Switch any of the 11 end-to-end tutor voices via Voice & Language. PDF OCR and Saaras v4 cover 12 additional Indian languages.")
    full_html = "".join(f'<span class="bg-chip">{html.escape(l)}</span>' for l in full)
    extra_html = "".join(f'<span class="bg-chip">{html.escape(l)}</span>' for l in extra)
    st.markdown("**Full-Stack Tutor & Voice (11)**")
    st.markdown(f'<div class="bg-chip-row">{full_html}</div>', unsafe_allow_html=True)
    st.write("")
    st.markdown("**Additional OCR & Speech Input (+12)**")
    st.markdown(f'<div class="bg-chip-row">{extra_html}</div>', unsafe_allow_html=True)


@st.dialog("Sarvam AI Stack", width="large")
def show_stack_dialog():
    st.caption("Voice, OCR, grading, and tutoring run strictly on Sarvam AI models inside Python and Streamlit.")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("**Sarvam-105B**")
            st.caption("Grounded explanations, Chintu doubts, Viva questions, personas, and JSON Study Kits.")
        with st.container(border=True):
            st.markdown("**Saaras v4**")
            st.caption("Speech-to-text in codemix and translate modes with technical keyterms.")
        with st.container(border=True):
            st.markdown("**Sarvam Prism**")
            st.caption("System-1 judge returning calibrated accuracy, clarity, and bluff scores.")
    with c2:
        with st.container(border=True):
            st.markdown("**Bulbul v4 Flash**")
            st.caption("Multilingual voice synthesis with pace (0.7–1.5×) and expressiveness controls.")
        with st.container(border=True):
            st.markdown("**Document AI Parse**")
            st.caption("Printed and scanned PDFs parsed into Markdown across 23 languages.")
        with st.container(border=True):
            st.markdown("**Content Studio (Dubbing)**")
            st.caption("Localizes generated Audio Cheat-Sheets into 12 target languages via async dubbing.")


stats = compute_stats()
pending_weak = sum(1 for c in st.session_state.weak_spots if not c.get("mastered"))
lang_info = get_lang_info(st.session_state.language)
page = st.session_state.nav_id

flush_notices()
if st.session_state.pending_open_dialog == "stack":
    st.session_state.pending_open_dialog = ""
    show_stack_dialog()

# ─── Persistent Sidebar ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div class="bg-brand-row">
            <div class="bg-brand-left">
                <span class="bg-brand-mark"></span>
                <div class="bg-brand-title">BhashaGuru</div>
            </div>
            <span class="bg-brand-tag">Sarvam</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="nav_rail"):
        for g_idx, (group_name, items) in enumerate(NAV_GROUPS):
            lbl_cls = "bg-nav-label bg-nav-label-first" if g_idx == 0 else "bg-nav-label"
            st.markdown(f'<div class="{lbl_cls}">{html.escape(group_name)}</div>', unsafe_allow_html=True)
            for pid, plabel, picon in items:
                display = f"{plabel} ({pending_weak})" if pid == "deck" and pending_weak > 0 else plabel
                st.button(
                    display,
                    key=f"nav_btn_{pid}",
                    icon=picon,
                    type="primary" if page == pid else "secondary",
                    width="stretch",
                    on_click=go_to,
                    args=(pid,),
                )

    with st.container(key="side_pipeline"):
        st.markdown('<div class="bg-nav-label bg-nav-label-first">Pipeline</div>', unsafe_allow_html=True)
        picked_filter = st.segmented_control(
            "Pipeline Filter",
            options=["all", "live", "next"],
            default=st.session_state.pipeline_filter,
            format_func=lambda v: {"all": "All", "live": "Live", "next": "Planned"}[v],
            selection_mode="single",
            label_visibility="collapsed",
            width="stretch",
            key="sb_filter_seg",
        )
        if picked_filter and picked_filter != st.session_state.pipeline_filter:
            st.session_state.pipeline_filter = picked_filter
            st.rerun()

        picked_speed = st.segmented_control(
            "Flow Speed",
            options=["1x", "fast", "paused"],
            default=st.session_state.flow_speed,
            format_func=lambda v: {"1x": "1×", "fast": "1.8×", "paused": "Pause"}[v],
            selection_mode="single",
            label_visibility="collapsed",
            width="stretch",
            key="sb_speed_seg",
        )
        if picked_speed and picked_speed != st.session_state.flow_speed:
            st.session_state.flow_speed = picked_speed
            st.rerun()

        with st.container(key="side_meta_btns"):
            mc1, mc2, mc3 = st.columns(3, gap="small")
            if mc1.button("Features", key="sb_feat_btn", width="stretch"):
                show_features_dialog()
            if mc2.button("Langs", key="sb_lang_btn", width="stretch"):
                show_languages_dialog()
            if mc3.button("Stack", key="sb_stack_btn", width="stretch"):
                show_stack_dialog()

    next_target, next_label = NEXT_CTA.get(page, ("hub", "Open Study Hub"))
    safe_topic = html.escape(st.session_state.topic_name)
    with st.container(key="side_footer"):
        st.markdown(
            f"""
            <div class="bg-side-ctx">
                <div class="bg-ctx-top">
                    <span class="bg-ctx-lbl">Active Deck</span>
                    <span class="bg-ctx-lang">{html.escape(lang_info["code"])}</span>
                </div>
                <div class="bg-ctx-topic" title="{safe_topic}">{safe_topic}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container(key="side_next_wrap"):
            st.button(
                next_label,
                key="side_next_btn",
                icon=":material/arrow_forward:",
                on_click=go_to,
                args=(next_target,),
                width="stretch",
            )
        st.markdown(
            f"""
            <div class="bg-side-stats">
                <div class="bg-lvl-row">
                    <div class="bg-lvl-main">Level {stats["level"]}<span class="bg-lvl-arrow">→</span>L{stats["next_level"]}</div>
                    <div class="bg-lvl-xp">{stats["xp"]} XP</div>
                </div>
                <div class="bg-xp-bar-bg">
                    <div class="bg-xp-bar-fill" style="width:{stats["xp_in_level"]}%;"></div>
                </div>
                <div class="bg-xp-sub">
                    <span>{stats["xp_in_level"]}/100 XP</span>
                    <span>{stats["xp_to_next"]} XP to L{stats["next_level"]}</span>
                </div>
                <div class="bg-stat-grid">
                    <div class="bg-stat-cell">
                        <div class="bg-stat-k">Avg XP/Rd</div>
                        <div class="bg-stat-v">{stats["avg_xp_str"]}</div>
                    </div>
                    <div class="bg-stat-cell">
                        <div class="bg-stat-k">Pass Rate</div>
                        <div class="bg-stat-v">{stats["pass_rate_str"]}</div>
                    </div>
                    <div class="bg-stat-cell">
                        <div class="bg-stat-k">Avg Acc</div>
                        <div class="bg-stat-v">{stats["avg_acc_str"]}</div>
                    </div>
                    <div class="bg-stat-cell">
                        <div class="bg-stat-k">Avg Bluff</div>
                        <div class="bg-stat-v">{stats["avg_bluff_str"]}</div>
                    </div>
                </div>
                <div class="bg-foot-meta">
                    <span>STRK {st.session_state.streak}</span>
                    <span>HP {st.session_state.hearts}/3</span>
                    <span><span class="bg-saved-dot" style="background:{'#34d399' if st.session_state.last_save_ok else '#f59e0b'};"></span>{'Saved' if st.session_state.last_save_ok else 'Session'}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ─── Quiet Workspace Top Bar (all feature pages) ──────────────────────────────
if page != "showcase":
    st.markdown(
        """
        <style>
        .block-container {
            animation: bgFadeIn 0.2s cubic-bezier(0.22, 1, 0.36, 1);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.container(key="ws_topbar"):
        home_col, top_l, top_r = st.columns([0.95, 3.45, 1.3], vertical_alignment="center")
        with home_col:
            with st.container(key="ws_home_btn"):
                st.button(
                    "Home Page",
                    icon=":material/home:",
                    key="ws_go_home",
                    type="secondary",
                    width="stretch",
                    on_click=go_to,
                    args=("showcase",),
                )
        with top_l:
            st.markdown(
                f'<div class="bg-topbar-meta"><strong>{html.escape(lang_info["short"])}</strong> ({html.escape(lang_info["code"])})'
                f' &nbsp;·&nbsp; {html.escape(st.session_state.stt_mode)}'
                f' &nbsp;·&nbsp; <strong>L{stats["level"]}</strong> ({stats["xp_to_next"]} XP left)'
                f' &nbsp;·&nbsp; {st.session_state.rounds} rounds</div>',
                unsafe_allow_html=True,
            )
        with top_r:
            render_voice_popover("Voice & Language")


# ══════════════════════════════════════════════════════════════════════════════
# 0. HOME PAGE (clean single composer bar — no redundant bottom button row)
# ══════════════════════════════════════════════════════════════════════════════
if page == "showcase":
    st.markdown(
        """
        <style>
        html, body, .stApp, section[data-testid="stMain"], section.main {
            background: #0b0c10 !important;
            overflow-x: hidden !important;
            overflow-y: auto !important;
        }
        .block-container,
        [data-testid="stMainBlockContainer"] {
            max-width: 100% !important;
            width: 100% !important;
            min-height: 100dvh !important;
            padding: 0 0 1.4rem 0 !important;
            margin: 0 !important;
            overflow: visible !important;
        }
        .block-container > [data-testid="stVerticalBlock"],
        [data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] {
            gap: 0 !important;
            min-height: 100dvh !important;
        }

        .st-key-showcase_topbar {
            position: relative !important;
            z-index: 1000 !important;
            pointer-events: auto !important;
            box-sizing: border-box !important;
            min-height: 58px !important;
            padding: 9px 1.6rem 9px 4.0rem !important;
            background: rgba(17, 19, 25, 0.90) !important;
            backdrop-filter: blur(16px) !important;
            border-bottom: 1px solid rgba(255, 255, 255, 0.13) !important;
            display: flex !important;
            align-items: center !important;
            width: 100% !important;
            transition: padding-left 0.24s cubic-bezier(0.22, 1, 0.36, 1) !important;
        }
        .stApp:has(section[data-testid="stSidebar"][aria-expanded="true"]) .st-key-showcase_topbar {
            padding-left: 1.5rem !important;
        }
        .stApp:has(section[data-testid="stSidebar"][aria-expanded="false"]) .st-key-showcase_topbar {
            padding-left: 4.0rem !important;
        }
        .st-key-showcase_topbar > div { width: 100% !important; }

        .st-key-sc_bar_row { position: relative !important; z-index: 1001 !important; pointer-events: auto !important; }
        .st-key-sc_bar_row [data-testid="stHorizontalBlock"] { align-items: center !important; flex-wrap: nowrap !important; gap: 0.65rem !important; }

        .st-key-top_pill_dock { position: relative !important; z-index: 1005 !important; pointer-events: auto !important; width: fit-content !important; margin: 0 auto !important; }
        .st-key-top_pill_dock [data-testid="stHorizontalBlock"] {
            gap: 4px !important;
            flex-wrap: nowrap !important;
            padding: 3px 4px;
            border-radius: 9px;
            background: rgba(255, 255, 255, 0.045);
            border: 1px solid rgba(255, 255, 255, 0.14);
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.10);
        }
        .st-key-top_pill_dock [data-testid="stColumn"] { flex: 0 0 auto !important; width: auto !important; min-width: max-content !important; }
        .st-key-top_pill_dock button {
            position: relative !important;
            z-index: 1006 !important;
            pointer-events: auto !important;
            cursor: pointer !important;
            border-radius: 6px !important;
            min-height: 1.98rem !important;
            padding: 0.22rem 0.72rem !important;
            box-shadow: none !important;
            white-space: nowrap !important;
        }
        .st-key-top_pill_dock button p { margin: 0 !important; font-size: 0.8rem !important; font-weight: 500 !important; white-space: nowrap !important; }
        .st-key-top_pill_dock button[kind="secondary"],
        .st-key-top_pill_dock button[data-testid="stBaseButton-secondary"] { background: transparent !important; border: 1px solid transparent !important; }
        .st-key-top_pill_dock button[kind="secondary"] p,
        .st-key-top_pill_dock button[data-testid="stBaseButton-secondary"] p { color: #d4d7e0 !important; }
        .st-key-top_pill_dock button[kind="secondary"]:hover,
        .st-key-top_pill_dock button[data-testid="stBaseButton-secondary"]:hover { background: rgba(255, 255, 255, 0.09) !important; border-color: rgba(255, 255, 255, 0.16) !important; }
        .st-key-top_pill_dock button[kind="primary"],
        .st-key-top_pill_dock button[data-testid="stBaseButton-primary"] { background: #f4f5f7 !important; border: 1px solid #f4f5f7 !important; }
        .st-key-top_pill_dock button[kind="primary"] p,
        .st-key-top_pill_dock button[data-testid="stBaseButton-primary"] p { color: #0d0e12 !important; font-weight: 600 !important; }

        .st-key-sc_lang_btn { position: relative !important; z-index: 1005 !important; pointer-events: auto !important; width: auto !important; min-width: 100px !important; max-width: 122px !important; margin-left: auto !important; }
        .st-key-sc_lang_btn button {
            position: relative !important;
            z-index: 1006 !important;
            pointer-events: auto !important;
            cursor: pointer !important;
            border-radius: 7px !important;
            min-height: 2.0rem !important;
            padding: 0.2rem 0.72rem !important;
            background: rgba(255, 255, 255, 0.06) !important;
            border: 1px solid rgba(255, 255, 255, 0.16) !important;
            font-family: "IBM Plex Mono", "Cascadia Mono", monospace !important;
            font-size: 0.73rem !important;
            color: #f4f5f7 !important;
            white-space: nowrap !important;
        }

        /* More breathing room for the centered hero pipeline + demo CTA + composer */
        [data-testid="stCustomComponentV1"],
        div[data-testid="stElementContainer"]:has(iframe) {
            position: relative !important;
            z-index: 1 !important;
            width: 100% !important;
            max-width: 100% !important;
            height: calc(100dvh - 304px) !important;
            min-height: 380px !important;
            margin: 0 !important;
            padding: 0 !important;
            line-height: 0 !important;
        }
        iframe {
            position: relative !important;
            z-index: 1 !important;
            display: block !important;
            width: 100% !important;
            height: 100% !important;
            min-height: 380px !important;
            border: none !important;
        }

        /* Primary Hero Demo CTA + Reassurance Line */
        .st-key-hero_demo_cta {
            display: flex !important;
            flex-direction: column !important;
            align-items: stretch !important;
            width: 100% !important;
            max-width: 340px !important;
            height: auto !important;
            min-height: 0 !important;
            overflow: visible !important;
            margin: 12px auto 0 auto !important;
            padding: 0 0.85rem !important;
            text-align: center !important;
            position: relative !important;
            z-index: 26 !important;
            box-sizing: border-box !important;
        }
        .st-key-hero_demo_cta > [data-testid="stVerticalBlock"],
        .st-key-hero_demo_cta [data-testid="stVerticalBlock"] {
            gap: 8px !important;
            height: auto !important;
            min-height: 0 !important;
            overflow: visible !important;
        }
        .st-key-hero_demo_cta [data-testid="stElementContainer"],
        .st-key-hero_demo_cta [data-testid="stMarkdownContainer"] {
            height: auto !important;
            min-height: 0 !important;
            overflow: visible !important;
            margin: 0 !important;
        }
        section[data-testid="stMain"] .st-key-hero_demo_cta button,
        section[data-testid="stMain"] .st-key-hero_demo_cta button[data-testid^="stBaseButton"] {
            min-height: 44px !important;
            border-radius: 10px !important;
            padding: 0.55rem 1.25rem !important;
            background: #f07845 !important;
            border: 1px solid #f07845 !important;
            color: #0b0f17 !important;
            font-weight: 600 !important;
            font-size: 0.9rem !important;
            box-shadow: 0 10px 26px rgba(0, 0, 0, 0.36) !important;
        }
        section[data-testid="stMain"] .st-key-hero_demo_cta button:hover,
        section[data-testid="stMain"] .st-key-hero_demo_cta button[data-testid^="stBaseButton"]:hover {
            background: #f48a5c !important;
            border-color: #f48a5c !important;
        }
        section[data-testid="stMain"] .st-key-hero_demo_cta button p,
        section[data-testid="stMain"] .st-key-hero_demo_cta button span,
        section[data-testid="stMain"] .st-key-hero_demo_cta button svg {
            color: #0b0f17 !important;
            fill: #0b0f17 !important;
        }
        .bg-demo-reassure {
            position: relative;
            z-index: 1;
            text-align: center;
            margin: 0 !important;
            padding: 0 0 2px 0;
            font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
            font-size: 0.67rem;
            letter-spacing: 0.04em;
            color: #a9b0be;
            line-height: 1.4;
        }

        /* Single Unified Obsidian-Slate Glass AI Composer */
        .st-key-hero_composer_shell {
            width: 100% !important;
            max-width: 820px !important;
            margin: 14px auto 0 auto !important;
            padding: 0 1.4rem !important;
            position: relative !important;
            z-index: 25 !important;
            box-sizing: border-box !important;
        }
        .st-key-hero_composer_box {
            display: block !important;
            height: auto !important;
            min-height: 0 !important;
            overflow: visible !important;
            background: linear-gradient(180deg, rgba(22, 27, 36, 0.90) 0%, rgba(14, 18, 26, 0.94) 100%) !important;
            backdrop-filter: blur(16px) !important;
            -webkit-backdrop-filter: blur(16px) !important;
            border: 1px solid rgba(255, 255, 255, 0.10) !important;
            border-radius: 16px !important;
            padding: 0 !important;
            box-shadow:
                inset 0 1px 0 rgba(255, 255, 255, 0.08),
                0 16px 40px rgba(0, 0, 0, 0.45) !important;
            transition: border-color 180ms ease, box-shadow 180ms ease !important;
            box-sizing: border-box !important;
        }
        .st-key-hero_composer_box:focus-within {
            border-color: rgba(249, 115, 22, 0.45) !important;
            box-shadow:
                0 0 0 3px rgba(249, 115, 22, 0.12),
                inset 0 1px 0 rgba(255, 255, 255, 0.10),
                0 18px 44px rgba(0, 0, 0, 0.52) !important;
        }
        .st-key-hero_composer_box > [data-testid="stVerticalBlock"],
        .st-key-hero_composer_box [data-testid="stVerticalBlock"] {
            gap: 0 !important;
            height: auto !important;
            min-height: 0 !important;
        }
        .st-key-hero_composer_box [data-testid="stElementContainer"],
        .st-key-hero_composer_box [data-testid="stMarkdownContainer"],
        .st-key-hero_composer_box [data-testid="stMarkdownContainer"] p {
            margin: 0 !important;
            line-height: 1.35 !important;
        }

        /* 1. Completely borderless, transparent prompt input inside unified shell */
        .st-key-hero_composer_box [data-testid="stTextInput"],
        .st-key-hero_composer_box [data-testid="stTextInput"] > div,
        .st-key-hero_composer_box [data-testid="stTextInput"] div[data-baseweb="input"],
        .st-key-hero_composer_box [data-testid="stTextInput"] div[data-baseweb="base-input"] {
            background: transparent !important;
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
            padding: 0 !important;
            margin: 0 !important;
            width: 100% !important;
        }
        .st-key-hero_composer_box [data-testid="stTextInput"] input {
            background: transparent !important;
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
            border-radius: 16px 16px 0 0 !important;
            min-height: 50px !important;
            padding: 14px 18px 10px 18px !important;
            font-size: 0.96rem !important;
            line-height: 1.45 !important;
            color: #f8fafc !important;
            width: 100% !important;
            box-sizing: border-box !important;
        }
        .st-key-hero_composer_box [data-testid="stTextInput"] input::placeholder {
            color: #8f96a6 !important;
            opacity: 1 !important;
        }
        .st-key-hero_composer_box [data-testid="stTextInput"] input:focus {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
        }
        /* Hide Streamlit's inline "Press Enter to apply" hint only inside unified composer bar */
        .st-key-hero_composer_box [data-testid="InputInstructions"] {
            display: none !important;
        }

        /* 2. Bottom action toolbar with subtle hairline divider */
        .st-key-hero_composer_box [data-testid="stHorizontalBlock"] {
            align-items: center !important;
            gap: 8px !important;
            padding: 10px 14px 12px 14px !important;
            border-top: 1px solid rgba(255, 255, 255, 0.06) !important;
            box-sizing: border-box !important;
        }

        /* Unified + Attach button (38px desktop) */
        section[data-testid="stMain"] .st-key-composer_attach_wrap button,
        section[data-testid="stMain"] .st-key-composer_attach_wrap [data-testid="stPopover"] > div > button {
            height: 38px !important;
            min-height: 38px !important;
            padding: 0 12px !important;
            border-radius: 10px !important;
            background: rgba(255, 255, 255, 0.055) !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            box-shadow: none !important;
            color: #e2e8f0 !important;
            white-space: nowrap !important;
            transition: background 140ms ease, border-color 140ms ease, transform 140ms ease !important;
        }
        section[data-testid="stMain"] .st-key-composer_attach_wrap button:hover,
        section[data-testid="stMain"] .st-key-composer_attach_wrap [data-testid="stPopover"] > div > button:hover {
            background: rgba(255, 255, 255, 0.10) !important;
            border-color: rgba(255, 255, 255, 0.22) !important;
            transform: translateY(-1px);
        }
        .st-key-composer_attach_wrap button p {
            font-size: 0.82rem !important;
            font-weight: 500 !important;
            color: #e2e8f0 !important;
            margin: 0 !important;
        }

        /* 3. Unified Mode Selectbox — strip all duplicate nested borders/fills */
        .st-key-hero_composer_box [data-testid="stSelectbox"],
        .st-key-hero_composer_box [data-testid="stSelectbox"] > div,
        .st-key-hero_composer_box [data-testid="stSelectbox"] div[data-baseweb="select"] {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
        }
        .st-key-hero_composer_box [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
            height: 38px !important;
            min-height: 38px !important;
            border-radius: 10px !important;
            background: rgba(255, 255, 255, 0.055) !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            box-shadow: none !important;
            font-size: 0.82rem !important;
            font-weight: 500 !important;
            color: #e2e8f0 !important;
            padding: 0 8px 0 12px !important;
            transition: background 140ms ease, border-color 140ms ease !important;
            box-sizing: border-box !important;
        }
        .st-key-hero_composer_box [data-testid="stSelectbox"] div[data-baseweb="select"] > div:hover {
            background: rgba(255, 255, 255, 0.095) !important;
            border-color: rgba(255, 255, 255, 0.22) !important;
        }
        .st-key-hero_composer_box [data-testid="stSelectbox"] div[data-baseweb="select"] > div > div,
        .st-key-hero_composer_box [data-testid="stSelectbox"] div[data-baseweb="select"] input {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
            color: #f1f5f9 !important;
        }
        .st-key-hero_composer_box [data-testid="stSelectbox"] svg {
            fill: #94a3b8 !important;
            color: #94a3b8 !important;
        }
        /* Dark obsidian dropdown menu for BaseWeb Select (no white flash, no double border) */
        div[data-baseweb="popover"] {
            background: #12161f !important;
            border: 1px solid rgba(255, 255, 255, 0.14) !important;
            border-radius: 12px !important;
            box-shadow: 0 16px 36px rgba(0, 0, 0, 0.55) !important;
            color: #e2e8f0 !important;
        }
        div[data-baseweb="popover"] > div {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
        }
        ul[role="listbox"][data-baseweb="menu"] {
            background: #12161f !important;
            border: none !important;
            box-shadow: none !important;
            border-radius: 12px !important;
            color: #e2e8f0 !important;
        }
        ul[role="listbox"][data-baseweb="menu"] li[role="option"] {
            background: transparent !important;
            color: #e2e8f0 !important;
            font-size: 0.84rem !important;
            border-radius: 7px !important;
            margin: 2px 4px !important;
        }
        ul[role="listbox"][data-baseweb="menu"] li[role="option"]:hover,
        ul[role="listbox"][data-baseweb="menu"] li[role="option"][aria-selected="true"] {
            background: rgba(255, 255, 255, 0.09) !important;
            color: #ffffff !important;
        }

        /* Crisp Primary Run Button (38px desktop) */
        section[data-testid="stMain"] .st-key-composer_send_wrap button,
        section[data-testid="stMain"] .st-key-composer_send_wrap button[data-testid^="stBaseButton"] {
            height: 38px !important;
            min-height: 38px !important;
            padding: 0 14px !important;
            border-radius: 10px !important;
            background: #f8fafc !important;
            border: 1px solid #f8fafc !important;
            color: #0b0f17 !important;
            font-weight: 600 !important;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.25) !important;
            white-space: nowrap !important;
            transition: background 140ms ease, box-shadow 140ms ease, transform 140ms ease !important;
        }
        section[data-testid="stMain"] .st-key-composer_send_wrap button:hover,
        section[data-testid="stMain"] .st-key-composer_send_wrap button[data-testid^="stBaseButton"]:hover {
            background: #ffffff !important;
            box-shadow: 0 6px 18px rgba(248, 250, 252, 0.18) !important;
            transform: translateY(-1px);
        }
        section[data-testid="stMain"] .st-key-composer_send_wrap button p,
        section[data-testid="stMain"] .st-key-composer_send_wrap button span,
        section[data-testid="stMain"] .st-key-composer_send_wrap button svg {
            font-size: 0.83rem !important;
            font-weight: 600 !important;
            color: #0b0f17 !important;
            fill: #0b0f17 !important;
            margin: 0 !important;
        }

        /* Sleek Active Deck / Attachment Pill */
        .bg-composer-chip {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            max-width: 100%;
            min-width: 0;
            padding: 5px 10px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.10);
            color: #cbd5e1;
            font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
            font-size: 0.77rem;
            font-weight: 500;
            line-height: 1.2;
            white-space: nowrap;
            overflow: hidden;
            box-sizing: border-box;
        }
        .bg-composer-chip-text {
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            min-width: 0;
        }
        .bg-composer-chip strong {
            color: #f1f5f9;
            font-weight: 600;
        }
        .bg-composer-chip-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #f07845;
            flex-shrink: 0;
        }
        .bg-composer-chip.is-ready {
            color: #a7f3d0;
            background: rgba(52, 211, 153, 0.09);
            border-color: rgba(52, 211, 153, 0.30);
        }
        .bg-composer-chip.is-ready .bg-composer-chip-dot {
            background: #34d399;
        }

        /* Compact Output Language + Quick-Action Row inside composer */
        .st-key-composer_extras_row [data-testid="stHorizontalBlock"] {
            padding: 8px 14px 10px 14px !important;
            border-top: 1px solid rgba(255, 255, 255, 0.05) !important;
            gap: 8px !important;
            align-items: center !important;
        }
        section[data-testid="stMain"] .st-key-composer_quick_pills button,
        section[data-testid="stMain"] .st-key-composer_quick_pills button[data-testid^="stBaseButton"] {
            height: 30px !important;
            min-height: 30px !important;
            padding: 0 10px !important;
            border-radius: 999px !important;
            font-size: 0.74rem !important;
            background: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            color: #cbd5e1 !important;
            white-space: nowrap !important;
        }
        section[data-testid="stMain"] .st-key-composer_quick_pills button[kind="primary"],
        section[data-testid="stMain"] .st-key-composer_quick_pills button[data-testid="stBaseButton-primary"] {
            background: rgba(240, 120, 69, 0.18) !important;
            border-color: rgba(240, 120, 69, 0.55) !important;
            color: #fdba74 !important;
        }
        section[data-testid="stMain"] .st-key-composer_quick_pills button p {
            font-size: 0.74rem !important;
            margin: 0 !important;
            white-space: nowrap !important;
        }
        .bg-composer-extra-lbl {
            font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
            font-size: 0.65rem;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: #94a3b8;
            white-space: nowrap;
        }

        /* Footer caption */
        .bg-composer-foot {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: center;
            gap: 0.4rem 0.6rem;
            text-align: center;
            margin-top: 0.6rem;
            font-family: "IBM Plex Mono", "Cascadia Mono", monospace;
            font-size: 0.66rem;
            color: #8f96a6;
            letter-spacing: 0.03em;
            line-height: 1.45;
        }
        .bg-composer-kbd {
            display: inline-block;
            padding: 1px 6px;
            border-radius: 4px;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.12);
            color: #cbd5e1;
            font-size: 0.62rem;
        }

        /* Compact tablet/laptop topbar wrap so open sidebar never clips pills */
        @media (max-width: 1080px) and (min-width: 769px) {
            .st-key-sc_bar_row [data-testid="stHorizontalBlock"]:has(.st-key-top_pill_dock) {
                flex-wrap: wrap !important;
                gap: 0.45rem !important;
            }
            .st-key-top_pill_dock [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap !important;
                justify-content: center !important;
            }
        }

        /* ── Showcase Responsive Mobile Layout ────────────────────────────── */
        @media (max-width: 768px) {
            html,
            body,
            .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stMain"],
            [data-testid="stMainBlockContainer"],
            section[data-testid="stMain"],
            section.main {
                overflow-x: clip !important;
                max-width: 100vw !important;
                box-sizing: border-box !important;
            }
            .block-container,
            [data-testid="stMainBlockContainer"] {
                padding: 0 0 5rem 0 !important;
                max-width: 100vw !important;
                overflow-x: clip !important;
                box-sizing: border-box !important;
            }

            /* Showcase top bar: 2 compact stacked rows (Row 1 Brand + Lang, Row 2 wrapped pill bar) */
            .st-key-showcase_topbar,
            .stApp:has(section[data-testid="stSidebar"][aria-expanded="false"]) .st-key-showcase_topbar,
            .stApp:has(section[data-testid="stSidebar"][aria-expanded="true"]) .st-key-showcase_topbar {
                display: flex !important;
                flex-direction: column !important;
                align-items: stretch !important;
                gap: 0.5rem !important;
                width: 100% !important;
                max-width: 100% !important;
                min-height: auto !important;
                padding: 0.65rem 0.75rem !important;
                box-sizing: border-box !important;
                overflow: hidden !important;
            }
            .st-key-showcase_topbar > div,
            .st-key-sc_bar_row {
                width: 100% !important;
                max-width: 100% !important;
                min-width: 0 !important;
                box-sizing: border-box !important;
            }
            .st-key-sc_bar_row [data-testid="stHorizontalBlock"]:has(.st-key-top_pill_dock) {
                display: flex !important;
                flex-wrap: wrap !important;
                align-items: center !important;
                justify-content: space-between !important;
                gap: 0.5rem !important;
                width: 100% !important;
                max-width: 100% !important;
                min-width: 0 !important;
                box-sizing: border-box !important;
            }

            /* Row 1 left: Brand (cleared from >> sidebar toggle button) */
            .st-key-sc_bar_row [data-testid="stHorizontalBlock"]:has(.st-key-top_pill_dock) > [data-testid="stColumn"]:first-child {
                order: 1 !important;
                flex: 1 1 auto !important;
                width: auto !important;
                min-width: 0 !important;
                max-width: calc(100% - 92px) !important;
                padding-left: 3.35rem !important;
                min-height: 40px !important;
                display: flex !important;
                align-items: center !important;
                box-sizing: border-box !important;
                overflow: hidden !important;
            }

            /* Row 1 right: Language selector button */
            .st-key-sc_bar_row [data-testid="stHorizontalBlock"]:has(.st-key-top_pill_dock) > [data-testid="stColumn"]:has(.st-key-sc_lang_btn) {
                order: 2 !important;
                flex: 0 0 auto !important;
                width: auto !important;
                min-width: 0 !important;
                max-width: 100% !important;
                box-sizing: border-box !important;
            }
            .st-key-sc_lang_btn {
                width: auto !important;
                min-width: 0 !important;
                max-width: none !important;
                margin-left: auto !important;
            }
            section[data-testid="stMain"] .st-key-sc_lang_btn button,
            section[data-testid="stMain"] .st-key-sc_lang_btn [data-testid="stPopover"] > div > button {
                min-height: 38px !important;
                height: auto !important;
                padding: 0.35rem 0.62rem !important;
                font-size: 0.72rem !important;
            }

            /* Row 2: Full-width rounded pill bar wrapping cleanly into 2 tidy rows at 360px */
            .st-key-sc_bar_row [data-testid="stHorizontalBlock"]:has(.st-key-top_pill_dock) > [data-testid="stColumn"]:has(.st-key-top_pill_dock) {
                order: 3 !important;
                flex: 1 1 100% !important;
                width: 100% !important;
                min-width: 0 !important;
                max-width: 100% !important;
                box-sizing: border-box !important;
                overflow: hidden !important;
            }
            .st-key-top_pill_dock {
                width: 100% !important;
                max-width: 100% !important;
                min-width: 0 !important;
                margin: 0 !important;
                box-sizing: border-box !important;
                overflow: hidden !important;
            }
            .st-key-top_pill_dock [data-testid="stHorizontalBlock"] {
                display: flex !important;
                flex-wrap: wrap !important;
                justify-content: center !important;
                align-items: stretch !important;
                gap: 0.35rem !important;
                width: 100% !important;
                max-width: 100% !important;
                min-width: 0 !important;
                padding: 0.4rem !important;
                box-sizing: border-box !important;
                overflow: hidden !important;
            }
            section[data-testid="stMain"] .st-key-top_pill_dock [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
                flex: 0 1 auto !important;
                width: auto !important;
                min-width: 0 !important;
                max-width: 100% !important;
                box-sizing: border-box !important;
            }
            section[data-testid="stMain"] .st-key-top_pill_dock [data-testid="stElementContainer"],
            section[data-testid="stMain"] .st-key-top_pill_dock [data-testid="stButton"] {
                width: auto !important;
                min-width: 0 !important;
                max-width: 100% !important;
            }
            section[data-testid="stMain"] .st-key-top_pill_dock button,
            section[data-testid="stMain"] .st-key-top_pill_dock button[data-testid^="stBaseButton"] {
                width: auto !important;
                min-width: 0 !important;
                max-width: 100% !important;
                min-height: 36px !important;
                height: auto !important;
                padding: 0.42rem 0.65rem !important;
                white-space: nowrap !important;
                box-sizing: border-box !important;
            }
            section[data-testid="stMain"] .st-key-top_pill_dock button p {
                font-size: 0.78rem !important;
                line-height: 1.2 !important;
                white-space: nowrap !important;
                margin: 0 !important;
            }

            /* Give stacked iframe generous height and strictly bound width on narrow viewports */
            [data-testid="stCustomComponentV1"],
            div[data-testid="stElementContainer"]:has(iframe) {
                width: 100% !important;
                max-width: 100% !important;
                height: auto !important;
                min-height: 440px !important;
                overflow: hidden !important;
                box-sizing: border-box !important;
            }
            iframe {
                width: 100% !important;
                max-width: 100% !important;
                height: 460px !important;
                min-height: 440px !important;
                overflow: hidden !important;
                box-sizing: border-box !important;
            }

            /* Mobile single hero composer: clean stacked full-width rows */
            .st-key-hero_composer_shell {
                padding: 0 0.85rem !important;
                margin: 14px auto 0 auto !important;
                max-width: 100% !important;
                box-sizing: border-box !important;
            }
            .st-key-hero_composer_box {
                padding: 0 !important;
                border-radius: 14px !important;
                max-width: 100% !important;
                box-sizing: border-box !important;
                overflow: hidden !important;
            }
            .st-key-hero_composer_box [data-testid="stTextInput"] input {
                font-size: 16px !important;
                min-height: 48px !important;
                padding: 13px 14px 9px 14px !important;
            }
            .st-key-hero_composer_box [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap !important;
                gap: 8px !important;
                padding: 10px 12px 12px 12px !important;
            }
            .st-key-hero_composer_box [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
                min-width: 100% !important;
                flex: 1 1 100% !important;
                width: 100% !important;
                max-width: 100% !important;
            }
            section[data-testid="stMain"] .st-key-composer_attach_wrap button,
            section[data-testid="stMain"] .st-key-composer_attach_wrap [data-testid="stPopover"] > div > button,
            section[data-testid="stMain"] .st-key-composer_send_wrap button,
            section[data-testid="stMain"] .st-key-composer_send_wrap button[data-testid^="stBaseButton"] {
                min-height: 44px !important;
                height: auto !important;
                width: 100% !important;
            }
            .st-key-hero_composer_box [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
                min-height: 44px !important;
                height: auto !important;
                font-size: 16px !important;
            }
            .bg-composer-chip {
                max-width: 100% !important;
                border-radius: 9px !important;
                padding: 6px 10px !important;
                font-size: 0.78rem !important;
            }
            .bg-composer-foot {
                font-size: 0.63rem !important;
                line-height: 1.45 !important;
                padding: 0 0.25rem !important;
            }
            section[data-testid="stMain"] .st-key-composer_quick_pills button,
            section[data-testid="stMain"] .st-key-composer_quick_pills button[data-testid^="stBaseButton"] {
                min-height: 44px !important;
                height: auto !important;
                border-radius: 10px !important;
                width: 100% !important;
            }
            .st-key-composer_extras_row [data-testid="stHorizontalBlock"] {
                padding: 8px 12px 10px 12px !important;
            }
            .bg-composer-kbd-wrap {
                display: none !important;
            }
        }

        @media (max-width: 640px) {
            [data-testid="stCustomComponentV1"],
            div[data-testid="stElementContainer"]:has(iframe) {
                height: auto !important;
                min-height: 480px !important;
            }
            iframe {
                height: 580px !important;
                min-height: 480px !important;
            }
        }

        @media (max-width: 480px) {
            .st-key-hero_composer_shell {
                padding: 0 0.85rem !important;
            }
            .st-key-hero_composer_box {
                padding: 0 !important;
            }
            [data-testid="stCustomComponentV1"],
            div[data-testid="stElementContainer"]:has(iframe) {
                min-height: 480px !important;
            }
            iframe {
                height: 575px !important;
                min-height: 480px !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="showcase_topbar"):
        with st.container(key="sc_bar_row"):
            nb, dock_col, lang_col = st.columns([1.05, 3.0, 1.05], vertical_alignment="center")
            nb.markdown(
                '<div style="display:flex;align-items:center;gap:0.5rem;white-space:nowrap;">'
                '<span style="width:8px;height:8px;border-radius:2px;background:#f07845;display:inline-block;flex-shrink:0;"></span>'
                '<span style="font-size:0.96rem;font-weight:600;letter-spacing:-0.025em;color:#f7f7f9;">BhashaGuru</span>'
                '<span style="font-family:\'IBM Plex Mono\',monospace;font-size:0.65rem;color:#c4c8d4;'
                'padding:0.08rem 0.4rem;border:1px solid rgba(255,255,255,0.16);border-radius:4px;'
                'background:rgba(255,255,255,0.06);">SARVAM</span>'
                '</div>',
                unsafe_allow_html=True,
            )
            with dock_col:
                with st.container(key="top_pill_dock"):
                    n1, n2, n3, n4, n5 = st.columns([1.0, 1.15, 0.96, 1.05, 0.9])
                    n1.button("Study Hub", key="sc_hub", type="primary", on_click=go_to, args=("hub",))
                    n2.button("Teach Chintu", key="sc_chintu", type="secondary", on_click=go_to, args=("chintu",))
                    n3.button("Viva Boss", key="sc_viva", type="secondary", on_click=go_to, args=("viva",))
                    n4.button("Vibe Studio", key="sc_vibe", type="secondary", on_click=go_to, args=("vibe",))
                    deck_lbl = f"Deck ({pending_weak})" if pending_weak > 0 else "Deck"
                    n5.button(deck_lbl, key="sc_deck", type="secondary", on_click=go_to, args=("deck",))

            with lang_col:
                with st.container(key="sc_lang_btn"):
                    render_voice_popover(lang_info["code"])

    render_hero_pipeline(
        height=520,
        pipeline_filter=st.session_state.pipeline_filter,
        flow_speed=st.session_state.flow_speed,
    )

    with st.container(key="hero_demo_cta"):
        if st.button(
            "Try a 60s Viva Demo",
            icon=":material/play_arrow:",
            key="sc_demo_viva_btn",
            type="primary",
            width="stretch",
        ):
            demo_topic = "Python Decorators & Closures"
            if demo_topic in STARTER_PACKS and st.session_state.topic_name != demo_topic:
                dp = STARTER_PACKS[demo_topic]
                apply_topic(demo_topic, dp["notes"], dp["keyterms"])
            st.session_state.hearts = max(1, st.session_state.hearts) if st.session_state.hearts > 0 else 3
            st.session_state.viva_diff = "Warm-up"
            st.session_state.viva_hint = ""
            st.session_state.viva_prefill = ""
            st.session_state.viva_last = None
            st.session_state.viva_detected = ""
            st.session_state.viva_q_audio = None
            try:
                with st.status("Launching 60s Viva Demo...", expanded=True) as status:
                    st.write("Loading starter pack & drafting a warm-up question...")
                    past = [h["q"] for h in st.session_state.viva_log]
                    q = generate_challenge(
                        st.session_state.topic_name,
                        st.session_state.notes,
                        challenge_type="viva",
                        difficulty="Warm-up",
                        language=st.session_state.language,
                        past_prompts=past,
                    )
                    st.session_state.viva_prompt = q
                    if st.session_state.enable_audio:
                        st.write("Generating spoken examiner prompt (Bulbul v4 Flash)...")
                        try:
                            st.session_state.viva_q_audio = synthesize(q)
                        except Exception as exc:
                            queue_warning(f"Audio prompt skipped: {exc}")
                    status.update(label="Viva Demo ready!", state="complete", expanded=False)
            except Exception as exc:
                queue_warning(f"Demo question could not be pre-loaded ({exc}). Click Next Question to start.")
            st.session_state.nav_id = "viva"
            st.rerun()
        st.markdown(
            '<div class="bg-demo-reassure">No login · 15 starter packs · 11 voices</div>',
            unsafe_allow_html=True,
        )

    if "composer_prefill" in st.session_state and st.session_state.composer_prefill is not None:
        st.session_state["composer_text"] = st.session_state.pop("composer_prefill")

    with st.container(key="hero_composer_shell"):
        with st.container(key="hero_composer_box"):
            composer_prompt = st.text_input(
                "Prompt",
                placeholder="Paste notes, type a topic, or ask a question...",
                label_visibility="collapsed",
                key="composer_text",
            )

            att_col, hint_col, mode_col, send_col = st.columns([1.05, 2.2, 1.75, 0.98], vertical_alignment="center")

            with att_col:
                with st.container(key="composer_attach_wrap"):
                    with st.popover("Attach", icon=":material/add:", help="Attach PDF, TXT, MD, CSV, or record voice", width="stretch"):
                        st.markdown("**Attach Document or Voice**")
                        st.caption("PDFs parse via Sarvam Document AI (23 languages). TXT, MD, and CSV load instantly.")

                        doc_idx = INPUT_CODES.index(st.session_state.doc_lang) if st.session_state.doc_lang in INPUT_CODES else 0
                        picked_doc_lang = st.selectbox(
                            "Document Language",
                            INPUT_CODES,
                            index=doc_idx,
                            format_func=lambda c: INPUT_LANGUAGES[c],
                            key="composer_doc_lang",
                        )
                        if picked_doc_lang != st.session_state.doc_lang:
                            st.session_state.doc_lang = picked_doc_lang
                            persist()

                        uploaded_doc = st.file_uploader(
                            "Upload PDF, TXT, MD, or CSV",
                            type=["pdf", "txt", "md", "csv"],
                            key=f"composer_file_{st.session_state.composer_upload_nonce}",
                        )
                        st.session_state.composer_title = st.text_input(
                            "Optional topic title",
                            value=st.session_state.composer_title,
                            placeholder="Auto-named if left blank",
                            key="composer_title_input",
                        )

                        st.divider()
                        voice_clip = st.audio_input("Record prompt or notes (up to 30s)", key="composer_mic")
                        if voice_clip is not None and st.button("Transcribe to Bar (Saaras v4)", icon=":material/mic:", key="composer_stt_btn", width="stretch"):
                            with st.spinner(f"Transcribing ({st.session_state.stt_mode})..."):
                                try:
                                    vtxt, vdet = transcribe_widget(voice_clip, "composer")
                                    if not vtxt:
                                        st.warning("No speech detected. Try recording closer to the mic.")
                                    else:
                                        st.session_state.composer_prefill = vtxt
                                        st.session_state.composer_detected = vdet
                                        queue_toast("Voice transcribed into input bar")
                                        st.rerun()
                                except Exception as exc:
                                    st.error(f"STT error: {exc}")

            with hint_col:
                if uploaded_doc is not None:
                    ext_lbl = Path(uploaded_doc.name).suffix.upper().lstrip(".") or "FILE"
                    safe_fn = html.escape(uploaded_doc.name)
                    hint_html = (
                        f'<span class="bg-composer-chip is-ready" title="{safe_fn}">'
                        f'<span class="bg-composer-chip-dot"></span>'
                        f'<span class="bg-composer-chip-text">{safe_fn} ({ext_lbl})</span>'
                        f'</span>'
                    )
                elif st.session_state.composer_detected:
                    safe_det = html.escape(st.session_state.composer_detected)
                    hint_html = (
                        f'<span class="bg-composer-chip is-ready" title="Detected voice language: {safe_det}">'
                        f'<span class="bg-composer-chip-dot"></span>'
                        f'<span class="bg-composer-chip-text">Voice: {safe_det}</span>'
                        f'</span>'
                    )
                else:
                    raw_t = st.session_state.topic_name
                    safe_t = html.escape(raw_t)
                    hint_html = (
                        f'<span class="bg-composer-chip" title="Active deck: {safe_t}">'
                        f'<span class="bg-composer-chip-dot"></span>'
                        f'<span class="bg-composer-chip-text">Deck: <strong>{safe_t}</strong></span>'
                        f'</span>'
                    )
                st.markdown(hint_html, unsafe_allow_html=True)

            with mode_col:
                out_mode = st.selectbox(
                    "Output mode",
                    OUTPUT_MODES,
                    index=OUTPUT_MODES.index(st.session_state.composer_mode) if st.session_state.composer_mode in OUTPUT_MODES else 0,
                    label_visibility="collapsed",
                    key="composer_mode_select",
                )
                st.session_state.composer_mode = out_mode

            with send_col:
                with st.container(key="composer_send_wrap"):
                    send_clicked = st.button("Run →", key="composer_go", type="primary", width="stretch")

            show_doc_extras = (uploaded_doc is not None) or (out_mode in ("Summarize", "Mind Map"))
            selected_out_lang = st.session_state.composer_out_lang or lang_info["code"]
            if selected_out_lang not in SUMMARY_LANGUAGE_CODES:
                selected_out_lang = lang_info["code"] if lang_info["code"] in SUMMARY_LANGUAGE_CODES else "en-IN"

            if show_doc_extras:
                with st.container(key="composer_extras_row"):
                    if uploaded_doc is not None:
                        ex_lbl, ex_pills, ex_lang = st.columns([0.9, 2.35, 1.55], vertical_alignment="center")
                        ex_lbl.markdown('<div class="bg-composer-extra-lbl">Quick action</div>', unsafe_allow_html=True)
                        with ex_pills:
                            with st.container(key="composer_quick_pills"):
                                qp1, qp2, qp3 = st.columns(3, gap="small")
                                qp1.button(
                                    "Summarize",
                                    key="qp_sum",
                                    type="primary" if out_mode == "Summarize" else "secondary",
                                    on_click=set_composer_mode,
                                    args=("Summarize",),
                                    width="stretch",
                                )
                                qp2.button(
                                    "Mind Map",
                                    key="qp_mm",
                                    type="primary" if out_mode == "Mind Map" else "secondary",
                                    on_click=set_composer_mode,
                                    args=("Mind Map",),
                                    width="stretch",
                                )
                                qp3.button(
                                    "Cheat-Sheet",
                                    key="qp_kit",
                                    type="primary" if out_mode == "Audio Cheat-Sheet" else "secondary",
                                    on_click=set_composer_mode,
                                    args=("Audio Cheat-Sheet",),
                                    width="stretch",
                                )
                    else:
                        ex_lbl, ex_lang = st.columns([1.4, 1.8], vertical_alignment="center")
                        ex_lbl.markdown(
                            f'<div class="bg-composer-extra-lbl">Output language for {html.escape(out_mode)}</div>',
                            unsafe_allow_html=True,
                        )
                    with ex_lang:
                        picked_out_lang = st.selectbox(
                            "Output Language",
                            SUMMARY_LANGUAGE_CODES,
                            index=SUMMARY_LANGUAGE_CODES.index(selected_out_lang),
                            format_func=lambda c: INPUT_LANGUAGES[c],
                            label_visibility="collapsed",
                            key="composer_out_lang_select",
                        )
                        st.session_state.composer_out_lang = picked_out_lang
                        selected_out_lang = picked_out_lang

            if send_clicked:
                if not (composer_prompt or "").strip() and uploaded_doc is None and out_mode != "Progress & Deck":
                    st.toast(f"Using active deck: {st.session_state.topic_name}")
                try:
                    handle_composer_action(
                        out_mode,
                        composer_prompt,
                        uploaded_doc,
                        st.session_state.composer_title,
                        target_lang_code=selected_out_lang,
                    )
                except Exception as exc:
                    st.error(f"Could not process input: {exc}")

        st.markdown(
            '<div class="bg-composer-foot">'
            '<span>PDF (23 languages) · TXT · MD · CSV · Voice (in + Attach) · Paste notes</span>'
            '<span class="bg-composer-kbd-wrap"><span class="bg-composer-kbd">Enter</span> to apply · <span class="bg-composer-kbd">Run →</span> to launch</span>'
            '</div>',
            unsafe_allow_html=True,
        )


# ══════════════════════════════════════════════════════════════════════════════
# 1. STUDY HUB
# ══════════════════════════════════════════════════════════════════════════════
elif page == "hub":
    active_pack = STARTER_PACKS.get(st.session_state.topic_name)

    st.markdown(
        '<div style="margin:0.1rem 0 0.25rem 0;">'
        '<div class="bg-step">01 · Study Hub</div>'
        '<h1 style="margin:0;font-size:1.85rem;">Study Hub</h1>'
        '<p style="margin:0.2rem 0 0 0;color:#9ba1b0;font-size:0.88rem;">'
        'Pick or upload a deck, build your spoken cheat-sheet, and jump straight into practice.'
        '</p></div>',
        unsafe_allow_html=True,
    )
    render_flow_strip(
        ["Pick or upload a deck", "Generate Audio Cheat-Sheet", "Practice out loud"],
        active_idx=2 if st.session_state.study_kit else 1,
    )

    tab_overview, tab_library, tab_add = st.tabs([
        "Overview",
        f"Library ({len(STARTER_PACKS)})",
        "Add Source",
    ])

    with tab_overview:
        with st.container(border=True):
            ov_l, ov_r = st.columns([2.3, 1.85], vertical_alignment="center")
            with ov_l:
                meta_txt = (
                    f"{active_pack['category']} / {active_pack['level']} / {active_pack['read_time']}"
                    if active_pack
                    else "Custom Imported Notes"
                )
                desc_txt = active_pack["summary"] if active_pack else (st.session_state.notes[:145] + ("…" if len(st.session_state.notes) > 145 else ""))
                st.markdown(
                    f'<div class="bg-step">Active Deck · {html.escape(meta_txt)}</div>'
                    f'<div class="bg-deck-title">{html.escape(st.session_state.topic_name)}</div>'
                    f'<p class="bg-sub">{html.escape(desc_txt)}</p>',
                    unsafe_allow_html=True,
                )
            with ov_r:
                a1, a2, a3 = st.columns(3)
                a1.button("Teach Chintu", type="primary", on_click=go_to, args=("chintu",), width="stretch")
                a2.button("Viva Boss", type="secondary", on_click=go_to, args=("viva",), width="stretch")
                a3.button("Vibe Studio", type="secondary", on_click=go_to, args=("vibe",), width="stretch")

        st.write("")
        left_kit, right_cards = st.columns([1.4, 1], gap="large")

        with left_kit:
            with st.container(border=True):
                kh1, kh2 = st.columns([2.1, 1], vertical_alignment="center")
                kh1.markdown("#### Audio Cheat-Sheet")
                if kh2.button("Generate Kit", icon=":material/auto_awesome:", type="secondary", key="gen_kit_btn", width="stretch"):
                    with st.spinner(f"Building {lang_info['short']} cheat-sheet & audio summary..."):
                        try:
                            kit = generate_study_kit(st.session_state.topic_name, st.session_state.notes, st.session_state.language)
                        except Exception as exc:
                            st.error(f"Could not generate Study Kit: {exc}")
                        else:
                            st.session_state.study_kit = kit
                            st.session_state.tldr_audio = None
                            st.session_state.dubbed_audio = None
                            st.session_state.dubbed_lang = ""
                            if kit.get("keyterms"):
                                st.session_state.keyterms_str = ", ".join(kit["keyterms"])
                            if st.session_state.enable_audio and kit.get("tldr_script"):
                                try:
                                    st.session_state.tldr_audio = synthesize(kit["tldr_script"])
                                except Exception as exc:
                                    queue_warning(f"Audio TL;DR skipped: {exc}")
                            persist()
                            st.rerun()

                if st.session_state.study_kit:
                    kit = st.session_state.study_kit
                    for t in kit.get("takeaways", []):
                        st.markdown(f"— {t}")
                    if kit.get("analogy"):
                        st.info(f"**Analogy:** {kit['analogy']}")
                    if kit.get("tldr_script") and st.session_state.tldr_audio:
                        st.caption("SPOKEN TL;DR · Bulbul v4 Flash")
                        play_wav(st.session_state.tldr_audio)
                        with st.expander("Dub / Localize Cheat-Sheet (Content Studio)"):
                            st.caption("Localize this spoken TL;DR audio into another Indian language using Sarvam Content Studio (Dubbing API).")
                            cur_dub_src = "or-IN" if lang_info["code"] == "od-IN" else lang_info["code"]
                            dub_options = [code for code in DUBBING_TARGET_LANGS if code != cur_dub_src]
                            target_dub = st.selectbox(
                                "Target language",
                                dub_options,
                                index=0,
                                format_func=lambda c: f"{DUBBING_TARGET_LANGS[c]} ({c})",
                                key="dub_target_lang",
                            )
                            if st.button(
                                "Dub Audio Clip",
                                icon=":material/translate:",
                                type="secondary",
                                key="dub_cheat_btn",
                                width="stretch",
                            ):
                                try:
                                    with st.status(f"Localizing to {DUBBING_TARGET_LANGS[target_dub]}...", expanded=True) as status:
                                        st.write("Creating dubbing job & uploading WAV to Content Studio...")
                                        dub_bytes = dub_audio_clip(
                                            st.session_state.tldr_audio,
                                            target_language_code=target_dub,
                                            source_language_code=cur_dub_src,
                                            job_name=f"bg_{st.session_state.topic_name[:32]}",
                                        )
                                        st.session_state.dubbed_audio = dub_bytes
                                        st.session_state.dubbed_lang = target_dub
                                        status.update(label=f"Dubbed to {DUBBING_TARGET_LANGS[target_dub]}!", state="complete", expanded=False)
                                except Exception as exc:
                                    st.error(f"Content Studio dubbing skipped: {exc}")
                            if st.session_state.dubbed_audio and st.session_state.dubbed_lang:
                                dub_label = DUBBING_TARGET_LANGS.get(st.session_state.dubbed_lang, st.session_state.dubbed_lang)
                                st.caption(f"LOCALIZED AUDIO · {dub_label}")
                                play_wav(st.session_state.dubbed_audio)
                                st.download_button(
                                    f"Download {dub_label.split(' · ')[0]} WAV",
                                    data=st.session_state.dubbed_audio,
                                    file_name=f"bhashaguru_dub_{st.session_state.dubbed_lang}.wav",
                                    mime="audio/wav",
                                    key="dl_dubbed_wav",
                                    width="stretch",
                                )
                    elif kit.get("tldr_script") and st.session_state.enable_audio:
                        st.caption("Click **Generate Kit** to synthesize spoken audio for this summary.")
                elif active_pack:
                    for line in active_pack["cheat_lines"]:
                        st.markdown(f"— {line}")
                    st.caption(f"Click **Generate Kit** for a spoken {lang_info['short']} summary.")
                else:
                    st.caption("Click **Generate Kit** to turn your uploaded notes into 4 takeaways, an analogy, and spoken audio.")

        with right_cards:
            with st.container(border=True):
                st.markdown("#### Quick Flashcards")
                if active_pack and active_pack.get("flashcards"):
                    for idx, fc in enumerate(active_pack["flashcards"], 1):
                        with st.expander(f"Q0{idx} · {fc['q']}"):
                            st.write(fc["a"])
                else:
                    st.caption(f"Custom notes use oral recall directly—jump into **Teach Chintu** or **Viva Boss**, or load a pack from **Library ({len(STARTER_PACKS)})** for built-in flashcards.")

                with st.expander("View raw notes"):
                    st.text(st.session_state.notes[:2800] + ("…" if len(st.session_state.notes) > 2800 else ""))

    with tab_library:
        selected_cat = st.pills(
            "Filter by category",
            ["All"] + PACK_CATEGORIES,
            default="All",
            selection_mode="single",
            label_visibility="collapsed",
        ) or "All"

        st.write("")
        visible_packs = [
            (name, p) for name, p in STARTER_PACKS.items()
            if selected_cat == "All" or p["category"] == selected_cat
        ]

        for row_idx in range(0, len(visible_packs), 3):
            chunk = visible_packs[row_idx : row_idx + 3]
            with st.container(key=f"lib_row_{row_idx}"):
                cols = st.columns(3, gap="medium")
                for c_idx, (col, (pname, pdata)) in enumerate(zip(cols, chunk)):
                    is_current = pname == st.session_state.topic_name
                    with col:
                        with st.container(border=True):
                            st.markdown(
                                f'<div class="bg-step">{html.escape(pdata["category"])}</div>'
                                f'<div class="bg-lib-title">{html.escape(pname)}</div>'
                                f'<div class="bg-lib-meta">{html.escape(pdata["level"])} · {html.escape(pdata["read_time"])} · {len(pdata["flashcards"])} cards</div>'
                                f'<div class="bg-lib-desc">{html.escape(pdata["summary"])}</div>',
                                unsafe_allow_html=True,
                            )
                            with st.container(key=f"lib_cta_{row_idx}_{c_idx}"):
                                if st.button(
                                    "Active Deck" if is_current else "Load Pack",
                                    type="secondary",
                                    key=f"lib_btn_{row_idx}_{c_idx}",
                                    disabled=is_current,
                                    width="stretch",
                                ):
                                    apply_topic(pname, pdata["notes"], pdata["keyterms"])
                                    st.toast(f"Loaded {pname}")
                                    st.rerun()
            st.write("")

    with tab_add:
        add_l, add_r = st.columns(2, gap="large")

        with add_l:
            with st.container(border=True):
                st.markdown('<div class="bg-step">File Import</div>', unsafe_allow_html=True)
                st.markdown("#### Upload Document Notes")
                st.caption("PDFs (up to 20 pages, 23 languages) via Document AI, or instant TXT / MD / CSV.")

                doc_idx = INPUT_CODES.index(st.session_state.doc_lang) if st.session_state.doc_lang in INPUT_CODES else 0
                selected_doc_lang = st.selectbox(
                    "PDF Language",
                    INPUT_CODES,
                    index=doc_idx,
                    format_func=lambda c: INPUT_LANGUAGES[c],
                )
                if selected_doc_lang != st.session_state.doc_lang:
                    st.session_state.doc_lang = selected_doc_lang
                    persist()

                uploaded = st.file_uploader(
                    "Select a PDF, TXT, MD, or CSV file",
                    type=["pdf", "txt", "md", "csv"],
                    label_visibility="collapsed",
                    key=f"hub_file_{st.session_state.hub_upload_nonce}",
                )
                st.write("")
                if st.button(
                    "Import Document",
                    icon=":material/upload_file:",
                    type="primary",
                    key="parse_pdf_btn",
                    width="stretch",
                    disabled=(uploaded is None),
                ) and uploaded is not None:
                    with st.spinner(f"Importing {Path(uploaded.name).name}..."):
                        try:
                            title, md = extract_uploaded_doc(uploaded)
                            if not md.strip():
                                st.error("That file appears empty or unreadable. Try another PDF, TXT, MD, or CSV.")
                            else:
                                apply_topic(title, md, extract_quick_keyterms(md))
                                st.session_state.hub_upload_nonce += 1
                                queue_toast("Document imported — check Overview tab.")
                                st.rerun()
                        except Exception as exc:
                            st.error(f"Import error: {exc}")

        with add_r:
            with st.container(border=True):
                st.markdown('<div class="bg-step">Paste Text</div>', unsafe_allow_html=True)
                st.markdown("#### Paste Custom Notes")
                st.caption("Paste lecture notes, docs, or syllabus outlines to create a deck.")

                c_title = st.text_input("Topic title", placeholder="e.g., Class 12 Optics")
                c_notes = st.text_area(
                    "Study notes",
                    height=132,
                    placeholder="Paste paragraphs, bullet points, or summaries...",
                    label_visibility="collapsed",
                )
                st.write("")
                if st.button(
                    "Use Custom Notes",
                    icon=":material/edit_note:",
                    type="primary",
                    key="use_custom_btn",
                    width="stretch",
                    disabled=(not c_notes.strip()),
                ):
                    apply_topic(c_title.strip() or "Custom Topic", c_notes.strip(), extract_quick_keyterms(c_notes))
                    st.toast("Custom notes active — check Overview tab.")
                    st.rerun()

    render_page_stepper("hub")


# ══════════════════════════════════════════════════════════════════════════════
# 2. TEACH CHINTU (clean 1 -> 2 -> 3 flow + Type/Speak toggle)
# ══════════════════════════════════════════════════════════════════════════════
elif page == "chintu":
    if "chintu_prefill" in st.session_state and st.session_state.chintu_prefill is not None:
        st.session_state["chintu_ans_box"] = st.session_state.pop("chintu_prefill")
    if "chintu_mode_prefill" in st.session_state:
        st.session_state.chintu_input_mode = st.session_state.pop("chintu_mode_prefill")
        st.session_state["chintu_mode_seg"] = st.session_state.chintu_input_mode

    chintu_stage = 2 if st.session_state.chintu_last else (1 if st.session_state.chintu_prompt else 0)

    st.markdown(
        f'<div style="margin:0.1rem 0 0.25rem 0;">'
        f'<div class="bg-step">02 · Feynman Reverse Tutor</div>'
        f'<h1 style="margin:0;font-size:1.85rem;">Teach Chintu</h1>'
        f'<p style="margin:0.2rem 0 0 0;color:#9ba1b0;font-size:0.88rem;">Active deck: <strong style="color:#f4f5f7;">{html.escape(st.session_state.topic_name)}</strong> · Explain it simply to fix a wrong mental model.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    render_flow_strip(["Generate Chintu's doubt", "Explain by text or voice", "Review Prism score"], active_idx=chintu_stage)

    with st.container(border=True):
        s1_l, s1_r = st.columns([3.2, 1.15], vertical_alignment="center")
        with s1_l:
            st.markdown('<div class="bg-step">01 · Chintu\'s Misconception</div>', unsafe_allow_html=True)
            if not st.session_state.chintu_prompt:
                st.write(f"Click **New Prompt** to hear a wrong assumption in **{lang_info['short']}**—then teach Chintu the right idea.")
        with s1_r:
            if st.button(
                "New Prompt",
                icon=":material/refresh:",
                type="secondary" if st.session_state.chintu_prompt else "primary",
                key="spawn_chintu",
                width="stretch",
            ):
                with st.spinner("Chintu is drafting a misconception..."):
                    try:
                        past = [h["q"] for h in st.session_state.chintu_log]
                        q = generate_challenge(
                            st.session_state.topic_name,
                            st.session_state.notes,
                            challenge_type="chintu",
                            language=st.session_state.language,
                            past_prompts=past,
                        )
                    except Exception as exc:
                        st.error(f"Could not generate Chintu's doubt: {exc}")
                    else:
                        st.session_state.chintu_prompt = q
                        st.session_state.chintu_q_audio = None
                        st.session_state.chintu_hint = ""
                        st.session_state.chintu_prefill = ""
                        st.session_state.chintu_last = None
                        st.session_state.chintu_detected = ""
                        if st.session_state.enable_audio:
                            try:
                                st.session_state.chintu_q_audio = synthesize(q)
                            except Exception as exc:
                                queue_warning(f"Audio skipped: {exc}")
                        st.rerun()

        if st.session_state.chintu_prompt:
            st.markdown(f'<div class="bg-quote">“{html.escape(st.session_state.chintu_prompt)}”</div>', unsafe_allow_html=True)
            if st.session_state.enable_audio and st.session_state.chintu_q_audio:
                play_wav(st.session_state.chintu_q_audio)

    if st.session_state.chintu_prompt:
        st.write("")
        with st.container(border=True):
            h_l, h_m, h_r = st.columns([2.2, 1.15, 0.85], vertical_alignment="center")
            h_l.markdown('<div class="bg-step">02 · Your Explanation</div>', unsafe_allow_html=True)
            with h_m:
                c_mode = st.segmented_control(
                    "Input mode",
                    ["Type", "Speak"],
                    default=st.session_state.chintu_input_mode,
                    selection_mode="single",
                    label_visibility="collapsed",
                    width="stretch",
                    key="chintu_mode_seg",
                )
                if c_mode and c_mode != st.session_state.chintu_input_mode:
                    st.session_state.chintu_input_mode = c_mode
                    st.rerun()
            with h_r:
                if st.button(
                    "Hint",
                    icon=":material/lightbulb:",
                    type="secondary",
                    key="chintu_hint_btn",
                    width="stretch",
                    disabled=bool(st.session_state.chintu_hint),
                ):
                    with st.spinner("Finding a clue..."):
                        try:
                            st.session_state.chintu_hint = generate_hint(
                                st.session_state.chintu_prompt, st.session_state.notes, st.session_state.language
                            )
                        except Exception as exc:
                            st.error(f"Could not generate hint: {exc}")

            if st.session_state.chintu_hint:
                st.info(f"**Hint:** {st.session_state.chintu_hint}")

            if st.session_state.chintu_input_mode == "Speak":
                st.caption(f"Voice coaching: **{lang_info['short']}** · Saaras v4 `{st.session_state.stt_mode}` (speak naturally, mix English technical terms).")
                audio_in = st.audio_input("Record explanation (up to 30s, 23 languages)", key="chintu_mic")
                if audio_in is not None and st.button("Transcribe to Box (Saaras v4)", icon=":material/mic:", type="primary", key="chintu_stt", width="stretch"):
                    st.session_state.chintu_stt_issue = ""
                    try:
                        with st.status(f"Transcribing speech ({st.session_state.stt_mode})...", expanded=True) as status:
                            txt, det = transcribe_widget(audio_in, "chintu")
                            if not txt:
                                status.update(label="No speech detected", state="error", expanded=False)
                                st.session_state.chintu_stt_issue = "Audio was empty or too quiet. Speak closer to the mic, retry recording, or switch to Type mode."
                            else:
                                status.update(label=f"Transcribed ({det})", state="complete", expanded=False)
                                st.session_state.chintu_prefill = txt
                                st.session_state.chintu_detected = det
                                st.session_state.chintu_mode_prefill = "Type"
                                queue_toast("Transcribed — review & click Score")
                                st.rerun()
                    except Exception as exc:
                        st.session_state.chintu_stt_issue = f"Could not transcribe audio ({exc}). Retry or switch to Type mode."
                elif st.session_state.chintu_stt_issue == "":
                    st.caption("After recording, click **Transcribe to Box**—your text opens ready to review and score.")
                if st.session_state.chintu_stt_issue:
                    st.warning(st.session_state.chintu_stt_issue)
                    st.button("Switch to Type mode", key="chintu_to_type", type="secondary", on_click=switch_to_type_mode, args=("chintu",))
            else:
                if st.session_state.chintu_detected:
                    st.caption(f"TRANSCRIBED `{st.session_state.chintu_detected}` · Saaras v4 ({st.session_state.stt_mode})")
                ans = st.text_area(
                    "Explanation",
                    height=110,
                    placeholder="Correct Chintu simply, like explaining to a friend...",
                    label_visibility="collapsed",
                    key="chintu_ans_box",
                )
                act_l, _ = st.columns([1.2, 2.8])
                if act_l.button("Score Explanation", icon=":material/verified:", type="primary", key="chintu_grade", width="stretch"):
                    if not ans.strip():
                        st.warning("Type or record an explanation first.")
                    else:
                        try:
                            with st.status("Grading your explanation...", expanded=True) as status:
                                st.write("1/3 · Scoring accuracy, clarity & bluffing (Sarvam Prism)...")
                                ev = evaluate_with_prism(st.session_state.chintu_prompt, ans.strip(), st.session_state.notes)
                                st.write(f"2/3 · Drafting Chintu's reply in {lang_info['short']} (Sarvam-105B)...")
                                reply = react_as_character(
                                    "chintu",
                                    st.session_state.chintu_prompt,
                                    ans.strip(),
                                    ev,
                                    st.session_state.notes,
                                    st.session_state.language,
                                )
                                wav = None
                                if st.session_state.enable_audio:
                                    st.write("3/3 · Generating voice reply (Bulbul v4 Flash)...")
                                    try:
                                        wav = synthesize(reply)
                                    except Exception as exc:
                                        queue_warning(f"Voice playback skipped: {exc}")
                                status.update(label="Score ready!", state="complete", expanded=False)
                        except Exception as exc:
                            st.error(f"Could not score explanation: {exc}")
                        else:
                            xp_gain = 0
                            if ev["verdict"] == "nailed":
                                xp_gain = 40 + st.session_state.streak * 10
                                st.session_state.xp += xp_gain
                                st.session_state.streak += 1
                                st.session_state.pending_balloons = True
                            elif ev["verdict"] == "partial":
                                xp_gain = 20
                                st.session_state.xp += xp_gain
                                add_weak_spot("Teach Chintu", st.session_state.chintu_prompt, ans.strip(), reply, ev)
                            else:
                                st.session_state.streak = 0
                                add_weak_spot("Teach Chintu", st.session_state.chintu_prompt, ans.strip(), reply, ev)

                            st.session_state.rounds += 1
                            st.session_state.chintu_log.insert(
                                0,
                                {
                                    "q": st.session_state.chintu_prompt,
                                    "verdict": ev["verdict"],
                                    "xp": xp_gain,
                                    "accuracy": ev["accuracy_score"],
                                    "clarity": ev["clarity_score"],
                                    "bluff": ev["bluff_prob"],
                                },
                            )
                            st.session_state.chintu_last = (ev, reply, xp_gain, wav)
                            persist()
                            st.rerun()

    if st.session_state.chintu_last:
        ev, reply, xp_gain, wav = st.session_state.chintu_last
        st.write("")
        with st.container(border=True):
            st.markdown('<div class="bg-step">03 · Sarvam Prism Scoreboard</div>', unsafe_allow_html=True)
            render_prism_meters(ev)
            st.success(f"**Chintu:** {reply}" + (f"  (+{xp_gain} XP)" if xp_gain else ""))
            play_wav(wav)

    if st.session_state.chintu_log:
        st.write("")
        with st.expander(f"Recent rounds ({len(st.session_state.chintu_log)})"):
            for item in st.session_state.chintu_log:
                st.caption(f"`{item['verdict'].upper()}` · +{item['xp']} XP — {item['q'][:95]}")

    render_page_stepper("chintu")


# ══════════════════════════════════════════════════════════════════════════════
# 3. VIVA BOSS (clean 1 -> 2 -> 3 flow + Type/Speak toggle)
# ══════════════════════════════════════════════════════════════════════════════
elif page == "viva":
    if "viva_prefill" in st.session_state and st.session_state.viva_prefill is not None:
        st.session_state["viva_ans_box"] = st.session_state.pop("viva_prefill")
    if "viva_mode_prefill" in st.session_state:
        st.session_state.viva_input_mode = st.session_state.pop("viva_mode_prefill")
        st.session_state["viva_mode_seg"] = st.session_state.viva_input_mode

    viva_stage = 2 if st.session_state.viva_last else (1 if st.session_state.viva_prompt else 0)

    st.markdown(
        f'<div style="margin:0.1rem 0 0.25rem 0;">'
        f'<div class="bg-step">03 · Oral Defense</div>'
        f'<h1 style="margin:0;font-size:1.85rem;">Viva Boss</h1>'
        f'<p style="margin:0.2rem 0 0 0;color:#9ba1b0;font-size:0.88rem;">Active deck: <strong style="color:#f4f5f7;">{html.escape(st.session_state.topic_name)}</strong> · {st.session_state.hearts}/3 HP remaining.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    render_flow_strip(["Pick tier & get question", "Defend by text or voice", "Beat the Bluff-o-Meter"], active_idx=viva_stage)

    if st.session_state.hearts <= 0:
        with st.container(border=True):
            st.error("Out of HP. Review your Weak-Spots Deck or restore HP to start a fresh run.")
            bc1, bc2 = st.columns([1, 1.4])
            if bc1.button("Restore 3 HP", icon=":material/refresh:", type="primary", width="stretch"):
                st.session_state.hearts = 3
                st.session_state.streak = 0
                persist()
                st.rerun()
            bc2.button("Open Weak-Spots Deck", icon=":material/insights:", type="secondary", on_click=go_to, args=("deck",), width="stretch")
    else:
        with st.container(border=True):
            d_col, b_col = st.columns([2.6, 1.2], vertical_alignment="center")
            with d_col:
                st.markdown('<div class="bg-step">01 · Difficulty &amp; Examiner Prompt</div>', unsafe_allow_html=True)
                st.session_state.viva_diff = st.radio(
                    "Difficulty",
                    ["Warm-up", "Standard", "Boss"],
                    index=["Warm-up", "Standard", "Boss"].index(st.session_state.viva_diff),
                    horizontal=True,
                    label_visibility="collapsed",
                    key="viva_diff_radio",
                )
            with b_col:
                if st.button(
                    "Next Question",
                    icon=":material/shield:",
                    type="secondary" if st.session_state.viva_prompt else "primary",
                    key="next_viva",
                    width="stretch",
                ):
                    with st.spinner("Generating oral-viva question..."):
                        try:
                            past = [h["q"] for h in st.session_state.viva_log]
                            q = generate_challenge(
                                st.session_state.topic_name,
                                st.session_state.notes,
                                challenge_type="viva",
                                difficulty=st.session_state.viva_diff,
                                language=st.session_state.language,
                                past_prompts=past,
                            )
                        except Exception as exc:
                            st.error(f"Could not generate Viva question: {exc}")
                        else:
                            st.session_state.viva_prompt = q
                            st.session_state.viva_q_audio = None
                            st.session_state.viva_hint = ""
                            st.session_state.viva_prefill = ""
                            st.session_state.viva_last = None
                            st.session_state.viva_detected = ""
                            if st.session_state.enable_audio:
                                try:
                                    st.session_state.viva_q_audio = synthesize(q)
                                except Exception as exc:
                                    queue_warning(f"Audio skipped: {exc}")
                            st.rerun()

            if st.session_state.viva_prompt:
                st.markdown(f'<div class="bg-quote">“{html.escape(st.session_state.viva_prompt)}”</div>', unsafe_allow_html=True)
                if st.session_state.enable_audio and st.session_state.viva_q_audio:
                    play_wav(st.session_state.viva_q_audio)

        if st.session_state.viva_prompt:
            st.write("")
            with st.container(border=True):
                h_l, h_m, h_r = st.columns([2.2, 1.15, 0.85], vertical_alignment="center")
                h_l.markdown('<div class="bg-step">02 · Your Defense</div>', unsafe_allow_html=True)
                with h_m:
                    v_mode = st.segmented_control(
                        "Input mode",
                        ["Type", "Speak"],
                        default=st.session_state.viva_input_mode,
                        selection_mode="single",
                        label_visibility="collapsed",
                        width="stretch",
                        key="viva_mode_seg",
                    )
                    if v_mode and v_mode != st.session_state.viva_input_mode:
                        st.session_state.viva_input_mode = v_mode
                        st.rerun()
                with h_r:
                    if st.button(
                        "Hint",
                        icon=":material/lightbulb:",
                        type="secondary",
                        key="viva_hint_btn",
                        width="stretch",
                        disabled=bool(st.session_state.viva_hint),
                    ):
                        with st.spinner("Finding a clue..."):
                            try:
                                st.session_state.viva_hint = generate_hint(
                                    st.session_state.viva_prompt, st.session_state.notes, st.session_state.language
                                )
                            except Exception as exc:
                                st.error(f"Could not generate hint: {exc}")

                if st.session_state.viva_hint:
                    st.info(f"**Hint:** {st.session_state.viva_hint}")

                if st.session_state.viva_input_mode == "Speak":
                    st.caption(f"Oral defense: **{lang_info['short']}** · Saaras v4 `{st.session_state.stt_mode}` (clear 10–25s answer works best).")
                    v_audio = st.audio_input("Record oral defense (up to 30s)", key="viva_mic")
                    if v_audio is not None and st.button("Transcribe to Box (Saaras v4)", icon=":material/mic:", type="primary", key="viva_stt", width="stretch"):
                        st.session_state.viva_stt_issue = ""
                        try:
                            with st.status(f"Transcribing speech ({st.session_state.stt_mode})...", expanded=True) as status:
                                txt, det = transcribe_widget(v_audio, "viva")
                                if not txt:
                                    status.update(label="No speech detected", state="error", expanded=False)
                                    st.session_state.viva_stt_issue = "Audio was empty or too quiet. Speak closer to the mic, retry recording, or switch to Type mode."
                                else:
                                    status.update(label=f"Transcribed ({det})", state="complete", expanded=False)
                                    st.session_state.viva_prefill = txt
                                    st.session_state.viva_detected = det
                                    st.session_state.viva_mode_prefill = "Type"
                                    queue_toast("Transcribed — review & submit")
                                    st.rerun()
                        except Exception as exc:
                            st.session_state.viva_stt_issue = f"Could not transcribe audio ({exc}). Retry or switch to Type mode."
                    elif st.session_state.viva_stt_issue == "":
                        st.caption("After recording, click **Transcribe to Box**—your text opens ready to edit and submit.")
                    if st.session_state.viva_stt_issue:
                        st.warning(st.session_state.viva_stt_issue)
                        st.button("Switch to Type mode", key="viva_to_type", type="secondary", on_click=switch_to_type_mode, args=("viva",))
                else:
                    if st.session_state.viva_detected:
                        st.caption(f"TRANSCRIBED `{st.session_state.viva_detected}` · Saaras v4 ({st.session_state.stt_mode})")
                    v_ans = st.text_area(
                        "Defense",
                        height=105,
                        placeholder="State your answer directly—avoid vague buzzwords...",
                        label_visibility="collapsed",
                        key="viva_ans_box",
                    )
                    act_l, _ = st.columns([1.2, 2.8])
                    if act_l.button("Submit Defense", icon=":material/verified:", type="primary", key="viva_grade", width="stretch"):
                        if not v_ans.strip():
                            st.warning("Type or record your defense first.")
                        else:
                            try:
                                with st.status("Evaluating your oral defense...", expanded=True) as status:
                                    st.write("1/3 · Running bluff-check & rubric (Sarvam Prism)...")
                                    ev = evaluate_with_prism(st.session_state.viva_prompt, v_ans.strip(), st.session_state.notes)
                                    st.write(f"2/3 · Drafting examiner verdict in {lang_info['short']} (Sarvam-105B)...")
                                    reply = react_as_character(
                                        "boss",
                                        st.session_state.viva_prompt,
                                        v_ans.strip(),
                                        ev,
                                        st.session_state.notes,
                                        st.session_state.language,
                                    )
                                    wav = None
                                    if st.session_state.enable_audio:
                                        st.write("3/3 · Generating examiner voice (Bulbul v4 Flash)...")
                                        try:
                                            wav = synthesize(reply)
                                        except Exception as exc:
                                            queue_warning(f"Voice playback skipped: {exc}")
                                    status.update(label="Verdict ready!", state="complete", expanded=False)
                            except Exception as exc:
                                st.error(f"Could not evaluate defense: {exc}")
                            else:
                                xp_gain = 0
                                lost_heart = False
                                if ev["verdict"] == "nailed" and ev["bluff_prob"] < 0.6:
                                    bonus = {"Warm-up": 35, "Standard": 50, "Boss": 75}[st.session_state.viva_diff]
                                    xp_gain = bonus + st.session_state.streak * 15
                                    st.session_state.xp += xp_gain
                                    st.session_state.streak += 1
                                    st.session_state.pending_balloons = True
                                elif ev["verdict"] == "partial":
                                    xp_gain = 15
                                    st.session_state.xp += xp_gain
                                    add_weak_spot("Viva Boss", st.session_state.viva_prompt, v_ans.strip(), reply, ev)
                                else:
                                    st.session_state.hearts = max(0, st.session_state.hearts - 1)
                                    st.session_state.streak = 0
                                    lost_heart = True
                                    add_weak_spot("Viva Boss", st.session_state.viva_prompt, v_ans.strip(), reply, ev)

                                st.session_state.rounds += 1
                                st.session_state.viva_log.insert(
                                    0,
                                    {
                                        "q": st.session_state.viva_prompt,
                                        "diff": st.session_state.viva_diff,
                                        "verdict": ev["verdict"],
                                        "xp": xp_gain,
                                        "accuracy": ev["accuracy_score"],
                                        "clarity": ev["clarity_score"],
                                        "bluff": ev["bluff_prob"],
                                    },
                                )
                                st.session_state.viva_last = (ev, reply, xp_gain, lost_heart, wav)
                                persist()
                                st.rerun()

        if st.session_state.viva_last:
            ev, reply, xp_gain, lost_heart, wav = st.session_state.viva_last
            st.write("")
            with st.container(border=True):
                st.markdown('<div class="bg-step">03 · Verdict</div>', unsafe_allow_html=True)
                render_prism_meters(ev)
                if lost_heart:
                    st.error(f"**Examiner (-1 HP):** {reply}")
                else:
                    st.success(f"**Examiner (+{xp_gain} XP):** {reply}")
                play_wav(wav)

        if st.session_state.viva_log:
            st.write("")
            with st.expander(f"Round history ({len(st.session_state.viva_log)})"):
                for item in st.session_state.viva_log:
                    st.caption(f"`{item['diff']}` · `{item['verdict'].upper()}` · +{item['xp']} XP — {item['q'][:90]}")

    render_page_stepper("viva")


# ══════════════════════════════════════════════════════════════════════════════
# 4. VIBE STUDIO (2-column studio layout, short readable chips, Type/Speak)
# ══════════════════════════════════════════════════════════════════════════════
elif page == "vibe":
    if "vibe_prefill" in st.session_state and st.session_state.vibe_prefill is not None:
        st.session_state["vibe_q_box"] = st.session_state.pop("vibe_prefill")
    if "vibe_mode_prefill" in st.session_state:
        st.session_state.vibe_input_mode = st.session_state.pop("vibe_mode_prefill")
        st.session_state["vibe_mode_seg"] = st.session_state.vibe_input_mode

    vibe_stage = 2 if st.session_state.vibe_last else 1

    st.markdown(
        f'<div style="margin:0.1rem 0 0.25rem 0;">'
        f'<div class="bg-step">04 · Persona Explanations</div>'
        f'<h1 style="margin:0;font-size:1.85rem;">Vibe Studio</h1>'
        f'<p style="margin:0.2rem 0 0 0;color:#9ba1b0;font-size:0.88rem;">Active deck: <strong style="color:#f4f5f7;">{html.escape(st.session_state.topic_name)}</strong> · Hear the concept explained through a different lens.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    render_flow_strip(["Pick a persona", "Ask by text or voice", "Listen or compare"], active_idx=vibe_stage)

    persona_names = list(PERSONAS.keys())
    active_pack = STARTER_PACKS.get(st.session_state.topic_name)
    if active_pack and active_pack.get("sample_doubts"):
        quick_prompts = [
            (d if len(d) <= 32 else d[:29].rstrip() + "…", d)
            for d in active_pack["sample_doubts"]
        ]
    else:
        tname = st.session_state.topic_name
        quick_prompts = [
            ("Core idea", f"Explain the core idea of {tname} simply."),
            ("Common mistake", f"What is the #1 beginner mistake in {tname}?"),
            ("Real analogy", f"Give me a real-world analogy for {tname}."),
        ]

    # Top sleek lens selector bar
    with st.container(border=True):
        lc1, lc2 = st.columns([2.6, 1.15], vertical_alignment="center")
        with lc1:
            persona_a = st.selectbox(
                "Tutor persona",
                persona_names,
                index=0,
                format_func=lambda p: f"{p} — {PERSONAS[p]['tagline']}",
                label_visibility="collapsed",
            )
        with lc2:
            compare = st.toggle("Compare 2 personas", value=st.session_state.vibe_compare, key="vibe_cmp_toggle")
            st.session_state.vibe_compare = compare

        persona_b = None
        if compare:
            other_choices = [p for p in persona_names if p != persona_a]
            persona_b = st.selectbox(
                "Compare with",
                other_choices,
                index=0,
                format_func=lambda p: f"{p} — {PERSONAS[p]['tagline']}",
            )

    st.write("")

    def render_vibe_ask_box():
        with st.container(border=True):
            ah_l, ah_r = st.columns([1.6, 1.1], vertical_alignment="center")
            ah_l.markdown('<div class="bg-step">02 · Your Question</div>', unsafe_allow_html=True)
            with ah_r:
                vm = st.segmented_control(
                    "Input mode",
                    ["Type", "Speak"],
                    default=st.session_state.vibe_input_mode,
                    selection_mode="single",
                    label_visibility="collapsed",
                    width="stretch",
                    key="vibe_mode_seg",
                )
                if vm and vm != st.session_state.vibe_input_mode:
                    st.session_state.vibe_input_mode = vm
                    st.rerun()

            with st.container(key="vibe_chips"):
                chip_cols = st.columns(len(quick_prompts), gap="small")
                for ci, (cc, (short_lbl, full_q)) in enumerate(zip(chip_cols, quick_prompts)):
                    if cc.button(short_lbl, key=f"chip_{ci}", type="secondary", help=full_q, width="stretch"):
                        st.session_state.vibe_prefill = full_q
                        st.session_state.vibe_mode_prefill = "Type"
                        st.rerun()

            if st.session_state.vibe_input_mode == "Speak":
                st.caption(f"Voice doubt: **{lang_info['short']}** · Saaras v4 `{st.session_state.stt_mode}`.")
                s_audio = st.audio_input("Record your doubt (up to 30s)", key="vibe_mic")
                if s_audio is not None and st.button("Transcribe to Box (Saaras v4)", icon=":material/mic:", type="primary", key="vibe_stt", width="stretch"):
                    st.session_state.vibe_stt_issue = ""
                    try:
                        with st.status(f"Transcribing speech ({st.session_state.stt_mode})...", expanded=True) as status:
                            txt, det = transcribe_widget(s_audio, "vibe")
                            if not txt:
                                status.update(label="No speech detected", state="error", expanded=False)
                                st.session_state.vibe_stt_issue = "Audio was empty or too quiet. Speak closer to the mic, retry recording, or switch to Type mode."
                            else:
                                status.update(label=f"Transcribed ({det})", state="complete", expanded=False)
                                st.session_state.vibe_prefill = txt
                                st.session_state.vibe_detected = det
                                st.session_state.vibe_mode_prefill = "Type"
                                queue_toast("Transcribed — click Explain Now")
                                st.rerun()
                    except Exception as exc:
                        st.session_state.vibe_stt_issue = f"Could not transcribe audio ({exc}). Retry or switch to Type mode."
                elif st.session_state.vibe_stt_issue == "":
                    st.caption("Speak in any of 23 languages—your transcript opens inside **Type** ready to run.")
                if st.session_state.vibe_stt_issue:
                    st.warning(st.session_state.vibe_stt_issue)
                    st.button("Switch to Type mode", key="vibe_to_type", type="secondary", on_click=switch_to_type_mode, args=("vibe",))
            else:
                if st.session_state.vibe_detected:
                    st.caption(f"TRANSCRIBED `{st.session_state.vibe_detected}`")
                q_text = st.text_area(
                    "Ask anything",
                    height=94,
                    placeholder="e.g., Explain this like I'm preparing for a technical interview...",
                    label_visibility="collapsed",
                    key="vibe_q_box",
                )
                go_clicked = st.button("Explain Now", icon=":material/play_arrow:", type="primary", key="vibe_go", width="stretch")
                if go_clicked:
                    if not q_text.strip():
                        st.warning("Pick a quick prompt or enter a question first.")
                    else:
                        results = []
                        try:
                            with st.status(f"Explaining in {lang_info['short']}...", expanded=True) as status:
                                st.write(f"Drafting {persona_a} explanation (Sarvam-105B)...")
                                ans_a = ask_persona_tutor(q_text.strip(), st.session_state.notes, persona=persona_a, language=st.session_state.language)
                                wav_a = None
                                if st.session_state.enable_audio:
                                    st.write(f"Synthesizing {persona_a} voice (Bulbul v4 Flash)...")
                                    try:
                                        wav_a = synthesize(ans_a)
                                    except Exception as exc:
                                        queue_warning(f"Voice playback skipped for {persona_a}: {exc}")
                                results.append((persona_a, ans_a, wav_a))

                                if persona_b:
                                    st.write(f"Drafting {persona_b} explanation (Sarvam-105B)...")
                                    ans_b = ask_persona_tutor(q_text.strip(), st.session_state.notes, persona=persona_b, language=st.session_state.language)
                                    wav_b = None
                                    if st.session_state.enable_audio:
                                        st.write(f"Synthesizing {persona_b} voice (Bulbul v4 Flash)...")
                                        try:
                                            wav_b = synthesize(ans_b)
                                        except Exception as exc:
                                            queue_warning(f"Voice playback skipped for {persona_b}: {exc}")
                                    results.append((persona_b, ans_b, wav_b))
                                status.update(label="Explanation ready!", state="complete", expanded=False)
                        except Exception as exc:
                            st.error(f"Could not generate explanation: {exc}")
                        else:
                            st.session_state.xp += 10
                            st.session_state.vibe_log.insert(0, {"q": q_text.strip(), "persona": persona_a})
                            st.session_state.vibe_last = results
                            persist()
                            st.rerun()

    if compare:
        render_vibe_ask_box()
        if st.session_state.vibe_last:
            st.write("")
            res = st.session_state.vibe_last
            cols = st.columns(len(res), gap="medium")
            for col, (pname, ans, wav) in zip(cols, res):
                with col:
                    with st.container(border=True):
                        st.markdown('<div class="bg-step">03 · Explanation</div>', unsafe_allow_html=True)
                        st.markdown(f"#### {pname}")
                        st.write(ans)
                        play_wav(wav)
    else:
        ask_col, out_col = st.columns([1.0, 1.15], gap="large")
        with ask_col:
            render_vibe_ask_box()
        with out_col:
            with st.container(border=True):
                if st.session_state.vibe_last:
                    pname, ans, wav = st.session_state.vibe_last[0]
                    st.markdown('<div class="bg-step">03 · Explanation</div>', unsafe_allow_html=True)
                    st.markdown(f"#### {pname}")
                    st.write(ans)
                    play_wav(wav)
                else:
                    st.markdown(
                        f'<div class="bg-empty-state">'
                        f'<div class="bg-step">03 · Ready</div>'
                        f'<div class="bg-empty-title">{html.escape(persona_a)}</div>'
                        f'<div class="bg-empty-body">Click a quick prompt on the left or ask your own question. You will get a focused explanation grounded in your active deck, with inline spoken audio in {html.escape(lang_info["short"])}.</div>'
                        f'<div class="bg-empty-meta">Sarvam-105B + Bulbul v4 Flash · +10 XP</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

    render_page_stepper("vibe")


# ══════════════════════════════════════════════════════════════════════════════
# 5. PROGRESS & WEAK-SPOTS DECK
# ══════════════════════════════════════════════════════════════════════════════
elif page == "deck":
    dh_l, dh_r = st.columns([3.2, 1.3], vertical_alignment="bottom")
    demo_pill = '<span class="bg-demo-pill">Sample Data</span>' if stats["is_demo"] else ""
    with dh_l:
        st.markdown(
            f'<div style="margin:0.1rem 0 0.25rem 0;">'
            f'<div class="bg-step">05 · Spaced Review &amp; Stats</div>'
            f'<h1 style="margin:0;font-size:1.85rem;">Progress &amp; Weak-Spots{demo_pill}</h1>'
            f'<p style="margin:0.2rem 0 0 0;color:#9ba1b0;font-size:0.88rem;">Track level progress, Prism averages, and retry weak spots until mastered.</p>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with dh_r:
        if not stats["is_demo"] and st.session_state.rounds == 0:
            if st.button("Load Demo Stats", icon=":material/analytics:", type="primary", key="top_load_demo", width="stretch"):
                load_demo_stats()
                st.toast("Sample stats loaded for presentation")
                st.rerun()
        elif stats["is_demo"]:
            if st.button("Clear Demo Stats", icon=":material/restart_alt:", type="secondary", key="top_clear_demo", width="stretch"):
                reset_progress()
                st.toast("Cleared back to live state")
                st.rerun()

    render_flow_strip(["Check level & averages", "Inspect Prism trends", "Retry open gaps"], active_idx=2 if st.session_state.weak_spots else 0)

    total_cards = len(st.session_state.weak_spots)
    mastered_cards = sum(1 for c in st.session_state.weak_spots if c.get("mastered"))

    with st.container(border=True):
        lv1, lv2 = st.columns([3.2, 1.2], vertical_alignment="center")
        with lv1:
            st.markdown(
                f'<div class="bg-step">Level Progression</div>'
                f'<div style="font-size:1.3rem;font-weight:600;color:#f7f7f9;letter-spacing:-0.025em;">'
                f'Level {stats["level"]} <span style="color:#9ba1b0;font-weight:400;">→</span> Level {stats["next_level"]}'
                f'</div>',
                unsafe_allow_html=True,
            )
            st.progress(stats["xp_in_level"] / 100.0)
            st.caption(f"**{stats['xp_in_level']} / 100 XP** in current level · **{stats['xp_to_next']} XP needed** for Level {stats['next_level']}")
        with lv2:
            st.metric("Total XP", stats["xp"], f"{stats['xp_to_next']} to L{stats['next_level']}")

    st.write("")
    st.caption("PERFORMANCE AVERAGES")
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Avg XP / Round", stats["avg_xp_str"], "per scored round" if stats["total_logged"] else None, delta_color="off")
    a2.metric("Pass Rate", stats["pass_rate_str"], f"{stats['nailed']}/{stats['total_logged']} nailed" if stats["total_logged"] else None, delta_color="off")
    a3.metric("Avg Accuracy", stats["avg_acc_str"], f"clarity {stats['avg_clarity_str']}" if stats["avg_clarity_str"] != "—" else None, delta_color="off")
    bluff_note = None
    if stats["avg_bluff_num"] is not None:
        bluff_note = "low risk" if stats["avg_bluff_num"] < 30 else ("moderate" if stats["avg_bluff_num"] < 55 else "high risk")
    a4.metric("Avg Bluff Risk", stats["avg_bluff_str"], bluff_note, delta_color="off")

    st.write("")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Rounds Played", st.session_state.rounds)
    m2.metric("Mastered Gaps", f"{mastered_cards}/{total_cards}")
    m3.metric("Current Streak", st.session_state.streak)
    m4.metric("Health (Viva)", f"{st.session_state.hearts}/3")

    recent_c = [
        (f"C{i}", float(item["accuracy"]), float(item["bluff"]), str(item.get("verdict", "")))
        for i, item in enumerate(reversed(st.session_state.chintu_log), 1)
        if item.get("accuracy") is not None and item.get("bluff") is not None
    ][-5:]
    recent_v = [
        (f"V{i}", float(item["accuracy"]), float(item["bluff"]), str(item.get("verdict", "")))
        for i, item in enumerate(reversed(st.session_state.viva_log), 1)
        if item.get("accuracy") is not None and item.get("bluff") is not None
    ][-5:]
    recent_rows = recent_c + recent_v

    if recent_rows:
        st.write("")
        ch_l, ch_r = st.columns([1.45, 1], gap="medium")
        with ch_l:
            with st.container(border=True):
                st.markdown('<div class="bg-step">Score History</div>', unsafe_allow_html=True)
                st.markdown("#### Recent Prism Scores")
                cols_html = []
                for lbl, acc, bluff, verd in recent_rows:
                    acc_h = max(8, int((acc / 3.0) * 100))
                    bluff_h = max(6, int(bluff * 100))
                    tip = html.escape(f"{lbl} ({verd.upper()}): Acc {acc:.0f}/3 · Bluff {int(bluff * 100)}%")
                    cols_html.append(
                        f'<div class="bg-bar-col" title="{tip}">'
                        f'<div class="bg-bar-pair">'
                        f'<div class="bg-bar-acc" style="height:{acc_h}%;"></div>'
                        f'<div class="bg-bar-bluff" style="height:{bluff_h}%;"></div>'
                        f'</div>'
                        f'<div class="bg-bar-lbl">{lbl}</div>'
                        f'</div>'
                    )
                st.markdown(
                    f'<div class="bg-chart-wrap" role="img" aria-label="Recent accuracy and bluff risk scores">{"".join(cols_html)}</div>'
                    f'<div class="bg-legend">'
                    f'<span><span class="bg-sw" style="background:#34d399;"></span>Accuracy (0–3)</span>'
                    f'<span><span class="bg-sw" style="background:#f07845;"></span>Bluff Risk (%)</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                summary_bits = [f"{lbl}: {acc:.0f}/3 ({int(bluff * 100)}%)" for lbl, acc, bluff, _ in recent_rows[-4:]]
                st.caption("Latest: " + " · ".join(summary_bits))

        with ch_r:
            with st.container(border=True):
                st.markdown('<div class="bg-step">Distribution</div>', unsafe_allow_html=True)
                st.markdown("#### Verdict &amp; Mode Split")
                tot_v = max(1, stats["nailed"] + stats["partial"] + stats["missed"])
                p_n = round((stats["nailed"] / tot_v) * 100)
                p_p = round((stats["partial"] / tot_v) * 100)
                p_m = max(0, 100 - p_n - p_p)
                st.markdown(
                    f'<div class="bg-split-track">'
                    f'<div style="width:{p_n}%;background:#34d399;"></div>'
                    f'<div style="width:{p_p}%;background:#f59e0b;"></div>'
                    f'<div style="width:{p_m}%;background:#f87171;"></div>'
                    f'</div>'
                    f'<div class="bg-split-row"><span>Nailed</span><span class="bg-split-val">{stats["nailed"]} ({p_n}%)</span></div>'
                    f'<div class="bg-split-row"><span>Partial</span><span class="bg-split-val">{stats["partial"]} ({p_p}%)</span></div>'
                    f'<div class="bg-split-row"><span>Missed</span><span class="bg-split-val">{stats["missed"]} ({p_m}%)</span></div>'
                    f'<div class="bg-split-row"><span>Teach Chintu / Viva / Vibe</span>'
                    f'<span class="bg-split-val">{len(st.session_state.chintu_log)} / {len(st.session_state.viva_log)} / {len(st.session_state.vibe_log)}</span></div>',
                    unsafe_allow_html=True,
                )

    st.write("")
    quest_items = [
        ("Pick or upload a topic", bool(st.session_state.notes.strip())),
        ("Generate Audio Cheat-Sheet", bool(st.session_state.study_kit)),
        ("Complete 1 Teach Chintu round", len(st.session_state.chintu_log) > 0),
        ("Face the Viva Boss once", len(st.session_state.viva_log) > 0),
    ]
    quest_done = sum(1 for _, ok in quest_items if ok)

    dq_col, act_col = st.columns([1.4, 1], gap="medium")
    with dq_col:
        with st.container(border=True):
            st.markdown(f'<div class="bg-step">Checklist · {quest_done}/4</div>', unsafe_allow_html=True)
            st.markdown("#### Daily Quest")
            st.progress(quest_done / len(quest_items))
            for label, ok in quest_items:
                cls = "bg-quest-done" if ok else ""
                marker = "✓" if ok else "·"
                st.markdown(f'<div class="bg-quest-row {cls}">{marker}&nbsp;&nbsp;{html.escape(label)}</div>', unsafe_allow_html=True)

    with act_col:
        with st.container(border=True):
            st.markdown('<div class="bg-step">Export &amp; Demo</div>', unsafe_allow_html=True)
            st.markdown("#### Study Report")
            st.caption("Download your active cheat-sheet and weak-spots deck as Markdown.")
            report_md = build_markdown_export(
                st.session_state.topic_name,
                st.session_state.study_kit,
                st.session_state.weak_spots,
                st.session_state.xp,
                st.session_state.rounds,
            )
            st.download_button(
                "Download Report (.md)",
                icon=":material/download:",
                data=report_md,
                file_name="bhashaguru_study_report.md",
                mime="text/markdown",
                type="primary",
                width="stretch",
            )
            if not stats["is_demo"] and st.session_state.rounds > 0:
                if st.button("Load Demo Stats", icon=":material/analytics:", type="secondary", key="act_load_demo", width="stretch"):
                    load_demo_stats()
                    queue_toast("Sample stats loaded")
                    st.rerun()
            with st.popover("Reset Saved Progress", icon=":material/delete_outline:", width="stretch"):
                st.caption("This clears XP, streaks, round history, and your Weak-Spots Deck.")
                if st.button("Confirm Reset", type="primary", key="reset_prog_btn", width="stretch"):
                    reset_progress()
                    queue_toast("Progress cleared")
                    st.rerun()

    st.write("")
    st.markdown("#### Weak-Spots Deck")
    if not st.session_state.weak_spots:
        st.info("No weak spots logged yet. Complete a **Teach Chintu** or **Viva Boss** round, or click **Load Demo Stats** above to preview a populated dashboard.")
    else:
        for i, card in enumerate(st.session_state.weak_spots):
            card_id = card.get("id") or f"idx_{i}"
            if not card.get("id"):
                card["id"] = card_id
            is_done = bool(card.get("mastered", False))
            status_tag = "MASTERED" if is_done else "RETRY"
            q_text_card = str(card.get("question", ""))
            ans_prev = str(card.get("your_answer", ""))
            fb_text = str(card.get("feedback", "") or "No coach feedback recorded.")
            acc_val = card.get("accuracy", "—")
            bluff_pct_card = int(float(card.get("bluff", 0) or 0) * 100)
            with st.expander(f"{status_tag} · {q_text_card[:78]}", expanded=(i == 0 and not is_done)):
                st.markdown(f"**Prompt:** {q_text_card}")
                st.caption(f"Previous answer: {ans_prev}  ·  ACC `{acc_val}/3` · BLUFF `{bluff_pct_card}%`")
                st.info(f"**Coach Hint:** {fb_text}")

                if not is_done:
                    st.session_state.setdefault(f"retry_text_{card_id}", "")
                    rmic = st.audio_input("Record retry (up to 30s)", key=f"retry_mic_{card_id}")
                    if rmic is not None and st.button("Transcribe (Saaras v4)", icon=":material/mic:", type="secondary", key=f"retry_stt_{card_id}"):
                        with st.spinner("Transcribing..."):
                            try:
                                rtxt, _ = transcribe_widget(rmic, f"retry_{card_id}")
                                if not rtxt:
                                    st.warning("No speech detected. Try speaking clearly closer to the mic.")
                                else:
                                    st.session_state[f"retry_text_{card_id}"] = rtxt
                                    st.rerun()
                            except Exception as exc:
                                st.error(f"STT error: {exc}")

                    retry_ans = st.text_area("Retry answer:", key=f"retry_text_{card_id}", height=80)
                    rc1, rc2 = st.columns([1.4, 1])
                    if rc1.button("Grade Retry (Prism)", icon=":material/science:", type="primary", key=f"retry_grade_{card_id}"):
                        if not retry_ans.strip():
                            st.warning("Type or record your retry answer first.")
                        else:
                            with st.spinner("Re-evaluating..."):
                                try:
                                    ev = evaluate_with_prism(q_text_card, retry_ans.strip(), st.session_state.notes)
                                except Exception as exc:
                                    st.error(f"Could not evaluate retry: {exc}")
                                else:
                                    st.session_state.rounds += 1
                                    if ev["verdict"] == "nailed":
                                        st.session_state.weak_spots[i]["mastered"] = True
                                        st.session_state.xp += 35
                                        st.session_state.pending_balloons = True
                                        queue_toast("Gap mastered (+35 XP)")
                                    else:
                                        st.session_state.weak_spots[i]["your_answer"] = retry_ans.strip()
                                        st.session_state.weak_spots[i]["accuracy"] = ev["accuracy_score"]
                                        st.session_state.weak_spots[i]["bluff"] = ev["bluff_prob"]
                                        queue_toast(f"Verdict: {ev['verdict'].upper()} — try once more")
                                    persist()
                                    st.rerun()

                    if rc2.button("Mark Mastered (+25 XP)", icon=":material/check_circle:", type="secondary", key=f"mark_done_{card_id}"):
                        st.session_state.weak_spots[i]["mastered"] = True
                        st.session_state.xp += 25
                        persist()
                        st.rerun()

    render_page_stepper("deck")


# ══════════════════════════════════════════════════════════════════════════════
# 6. DOCUMENT SUMMARY VIEW (multilingual structured study notes)
# ══════════════════════════════════════════════════════════════════════════════
elif page == "summary":
    summary = st.session_state.summary_result
    st.markdown(
        f'<div style="margin:0.1rem 0 0.25rem 0;">'
        f'<div class="bg-step">Summary · Multilingual Study Notes</div>'
        f'<h1 style="margin:0;font-size:1.85rem;">{html.escape((summary or {}).get("title") or st.session_state.topic_name)}</h1>'
        f'<p style="margin:0.2rem 0 0 0;color:#9ba1b0;font-size:0.88rem;">Structured TL;DR, key points, glossary terms, and quick recall prompts.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if not summary:
        with st.container(border=True):
            st.info("No summary generated yet. Choose **Summarize** from the Home composer or click below to summarize your active deck.")
            if st.button("Summarize Active Deck", icon=":material/summarize:", type="primary", key="sum_gen_empty"):
                try:
                    with st.status("Generating summary...", expanded=True) as status:
                        target_c = st.session_state.composer_out_lang or lang_info["code"]
                        st.session_state.summary_result = summarize_content(
                            st.session_state.notes, target_language=target_c, title_hint=st.session_state.topic_name
                        )
                        st.session_state.summary_audio = None
                        status.update(label="Summary ready!", state="complete", expanded=False)
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not summarize: {exc}")
    else:
        sum_lang_code = summary.get("language_code", "en-IN")
        sum_lang_short = summary.get("language_short", sum_lang_code)
        sum_supports_tts = bool(summary.get("supports_tts"))
        if summary.get("truncated"):
            st.info("Long document note: summary covers the first ~10,000 characters to stay within model context limits.")
        if summary.get("fallback_used"):
            st.caption("Showing clean fallback formatting because the model returned non-standard JSON.")

        st.markdown(
            f'<div class="bg-chip-row">'
            f'<span class="bg-chip" style="border-color:rgba(240,120,69,0.45);color:#fdba74;">{html.escape(sum_lang_short)} ({html.escape(sum_lang_code)})</span>'
            f'<span class="bg-chip">Sarvam-105B</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.write("")

        with st.container(border=True):
            st.markdown('<div class="bg-step">TL;DR</div>', unsafe_allow_html=True)
            st.write(summary.get("tldr", ""))

            ac1, ac2, ac3 = st.columns(3, gap="small")
            sum_md = summary_to_markdown(summary)
            ac1.download_button(
                "Download .md",
                icon=":material/download:",
                data=sum_md,
                file_name=f"bhashaguru_summary_{sum_lang_code}.md",
                mime="text/markdown",
                type="secondary",
                key="dl_summary_md",
                width="stretch",
            )
            if ac2.button("Create Mind Map from this", icon=":material/account_tree:", type="primary", key="sum_to_mm", width="stretch"):
                try:
                    with st.status(f"Building Mind Map in {sum_lang_short}...", expanded=True) as status:
                        st.session_state.mindmap_result = generate_mindmap(
                            st.session_state.notes, target_language=sum_lang_code, title_hint=summary.get("title") or st.session_state.topic_name
                        )
                        status.update(label="Mind Map ready!", state="complete", expanded=False)
                    st.session_state.nav_id = "mindmap"
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not generate Mind Map: {exc}")

            if sum_supports_tts:
                if ac3.button(f"Listen in {sum_lang_short}", icon=":material/volume_up:", type="secondary", key="sum_tts_btn", width="stretch"):
                    spoken_src = summary.get("tldr", "")
                    if summary.get("key_points"):
                        spoken_src += " " + " ".join(summary["key_points"][:3])
                    try:
                        with st.spinner(f"Synthesizing {sum_lang_short} audio (Bulbul v4 Flash)..."):
                            st.session_state.summary_audio = speak_reply_bytes(
                                text=spoken_src[:1800],
                                language_code=sum_lang_code,
                                speaker=st.session_state.speaker_id.strip() or None,
                                pace=st.session_state.pace,
                                temperature=st.session_state.voice_temp,
                            )
                    except Exception as exc:
                        st.error(f"Audio playback skipped: {exc}")
            else:
                ac3.button("Listen (11 voice langs)", disabled=True, key="sum_tts_na", width="stretch")
                st.caption(f"Voice playback via Bulbul v4 Flash supports the 11 core languages; text summary is available in {sum_lang_short}.")

            if st.session_state.summary_audio:
                st.caption(f"SPOKEN SUMMARY · Bulbul v4 Flash ({sum_lang_short})")
                play_wav(st.session_state.summary_audio)

        st.write("")
        sl, sr = st.columns([1.25, 1], gap="medium")
        with sl:
            with st.container(border=True):
                st.markdown('<div class="bg-step">Key Points</div>', unsafe_allow_html=True)
                for pt in summary.get("key_points", []):
                    st.markdown(f"— {pt}")
        with sr:
            with st.container(border=True):
                st.markdown('<div class="bg-step">Key Terms</div>', unsafe_allow_html=True)
                terms = summary.get("key_terms", [])
                if terms:
                    for item in terms:
                        term = item.get("term", "") if isinstance(item, dict) else str(item)
                        defn = item.get("definition", "") if isinstance(item, dict) else ""
                        st.markdown(f"**{term}**" + (f" — {defn}" if defn else ""))
                else:
                    st.caption("No key terms extracted.")

        if summary.get("revision_questions"):
            st.write("")
            with st.container(border=True):
                st.markdown('<div class="bg-step">Quick Recall Prompts</div>', unsafe_allow_html=True)
                for qi, qtxt in enumerate(summary["revision_questions"], 1):
                    st.markdown(f"**{qi}.** {qtxt}")

    st.write("")
    nav_b1, nav_b2 = st.columns(2, gap="small")
    nav_b1.button("← Back to Home Page", type="secondary", on_click=go_to, args=("showcase",), width="stretch", key="sum_back_home")
    nav_b2.button("Practice in Study Hub →", type="secondary", on_click=go_to, args=("hub",), width="stretch", key="sum_to_hub")


# ══════════════════════════════════════════════════════════════════════════════
# 7. INTERACTIVE MIND MAP VIEW (pure HTML/CSS/SVG + Markdown/SVG exports)
# ══════════════════════════════════════════════════════════════════════════════
elif page == "mindmap":
    mm = st.session_state.mindmap_result
    mm_root = ((mm or {}).get("root") or {}).get("label") or st.session_state.topic_name
    st.markdown(
        f'<div style="margin:0.1rem 0 0.25rem 0;">'
        f'<div class="bg-step">Mind Map · Interactive Concept Tree</div>'
        f'<h1 style="margin:0;font-size:1.85rem;">{html.escape(mm_root)}</h1>'
        f'<p style="margin:0.2rem 0 0 0;color:#9ba1b0;font-size:0.88rem;">Click any branch to expand/collapse or inspect details. Automatically switches to a vertical tree on mobile.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if not mm:
        with st.container(border=True):
            st.info("No mind map generated yet. Choose **Mind Map** from the Home composer or click below to map your active deck.")
            if st.button("Generate Mind Map", icon=":material/account_tree:", type="primary", key="mm_gen_empty"):
                try:
                    with st.status("Building Mind Map...", expanded=True) as status:
                        target_c = st.session_state.composer_out_lang or lang_info["code"]
                        st.session_state.mindmap_result = generate_mindmap(
                            st.session_state.notes, target_language=target_c, title_hint=st.session_state.topic_name
                        )
                        status.update(label="Mind Map ready!", state="complete", expanded=False)
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not generate Mind Map: {exc}")
    else:
        mm_lang_code = mm.get("language_code", "en-IN")
        mm_lang_short = mm.get("language_short", mm_lang_code)
        if mm.get("truncated"):
            st.info("Long document note: mind map covers the first ~9,000 characters to keep branches concise.")
        if mm.get("fallback_used"):
            st.caption("Showing a deterministic fallback hierarchy built from your headings and sentences.")

        st.markdown(
            f'<div class="bg-chip-row">'
            f'<span class="bg-chip" style="border-color:rgba(56,189,248,0.45);color:#7dd3fc;">{html.escape(mm_lang_short)} ({html.escape(mm_lang_code)})</span>'
            f'<span class="bg-chip">{len(mm.get("branches", []))} branches</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.write("")

        components.html(render_mindmap_html(mm), height=540, scrolling=False)

        st.write("")
        mc1, mc2, mc3 = st.columns(3, gap="small")
        mm_svg = mindmap_to_svg(mm)
        mm_md = mindmap_to_markdown(mm)
        mc1.download_button(
            "Download SVG",
            icon=":material/image:",
            data=mm_svg.encode("utf-8"),
            file_name=f"bhashaguru_mindmap_{mm_lang_code}.svg",
            mime="image/svg+xml",
            type="secondary",
            key="dl_mm_svg",
            width="stretch",
        )
        mc2.download_button(
            "Download Outline (.md)",
            icon=":material/download:",
            data=mm_md.encode("utf-8"),
            file_name=f"bhashaguru_mindmap_{mm_lang_code}.md",
            mime="text/markdown",
            type="secondary",
            key="dl_mm_md",
            width="stretch",
        )
        if mc3.button(f"Summarize in {mm_lang_short}", icon=":material/summarize:", type="primary", key="mm_to_sum", width="stretch"):
            try:
                with st.status(f"Summarizing in {mm_lang_short}...", expanded=True) as status:
                    st.session_state.summary_result = summarize_content(
                        st.session_state.notes, target_language=mm_lang_code, title_hint=mm_root
                    )
                    st.session_state.summary_audio = None
                    status.update(label="Summary ready!", state="complete", expanded=False)
                st.session_state.nav_id = "summary"
                st.rerun()
            except Exception as exc:
                st.error(f"Could not summarize: {exc}")

        with st.expander("View / Copy Outline"):
            st.markdown(mm_md)

    st.write("")
    nav_m1, nav_m2 = st.columns(2, gap="small")
    nav_m1.button("← Back to Home Page", type="secondary", on_click=go_to, args=("showcase",), width="stretch", key="mm_back_home")
    nav_m2.button("Practice in Study Hub →", type="secondary", on_click=go_to, args=("hub",), width="stretch", key="mm_to_hub")