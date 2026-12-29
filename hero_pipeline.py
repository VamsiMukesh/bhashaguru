from pathlib import Path
import streamlit.components.v1 as components

HERO_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>BhashaGuru — Spoken Learning Studio</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

  :root {
    --bg: #0b0c10;
    --surface: rgba(255, 255, 255, 0.048);
    --surface-hover: rgba(255, 255, 255, 0.088);
    --glass-border: rgba(255, 255, 255, 0.16);
    --glass-border-strong: rgba(255, 255, 255, 0.30);
    --glass-shine: inset 0 1px 0 rgba(255, 255, 255, 0.14);
    --text: #f7f7f9;
    --text-2: #c4c8d4;
    --text-3: #9ba1b0;
    --accent: #f07845;
    --live: #34d399;
    --next: #f59e0b;

    --speed-in: __SPEED_IN__;
    --speed-out: __SPEED_OUT__;

    /* Larger focal scale (wide screens) */
    --orb-slot: 204px;
    --orb-bezel: 192px;
    --orb-ring: 148px;
    --orb-radius: 38px;
    --in-w: 94px;
    --in-h: 112px;
    --in-gap: 16px;
    --out-w: 184px;
    --out-preview-h: 100px;
    --out-gap: 18px;
    --lane-h: 166px;

    --font-sans: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI",
      "Noto Sans Telugu", "Noto Sans Devanagari", "Noto Sans Tamil", system-ui, sans-serif;
    --font-mono: "IBM Plex Mono", "Cascadia Mono", "Consolas", ui-monospace, monospace;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  html, body {
    width: 100%;
    height: 100%;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    overflow: hidden;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }

  /* ── Centered Stage lifted above the chat bar ─────────────────────────── */
  .stage {
    position: relative;
    width: 100%;
    height: 100%;
    padding: clamp(12px, 2.2vh, 24px) 0 clamp(30px, 5.5vh, 52px);
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: clamp(18px, 3.4vh, 34px);
    background:
      radial-gradient(64% 58% at 50% 54%, rgba(255, 255, 255, 0.046), transparent 74%),
      var(--bg);
    overflow: hidden;
  }

  /* Compact width (laptop with sidebar open) — still noticeably bigger */
  .stage[data-size="compact"] {
    --orb-slot: 180px;
    --orb-bezel: 168px;
    --orb-ring: 128px;
    --orb-radius: 34px;
    --in-w: 84px;
    --in-h: 98px;
    --in-gap: 13px;
    --out-w: 164px;
    --out-preview-h: 88px;
    --out-gap: 14px;
    --lane-h: 148px;
  }

  .stage[data-size="narrow"] {
    --orb-slot: 136px;
    --orb-bezel: 128px;
    --orb-ring: 98px;
    --orb-radius: 26px;
    --in-w: 66px;
    --in-h: 78px;
    --in-gap: 10px;
    --out-w: 132px;
    --out-preview-h: 68px;
    --out-gap: 11px;
    --lane-h: 118px;
  }

  /* Short viewport height safeguard so cards stay lifted and unclipped */
  .stage[data-vsize="short"] {
    padding: 8px 0 22px;
    gap: 14px;
    --orb-slot: 156px;
    --orb-bezel: 146px;
    --orb-ring: 110px;
    --orb-radius: 30px;
    --in-w: 74px;
    --in-h: 86px;
    --in-gap: 12px;
    --out-w: 146px;
    --out-preview-h: 76px;
    --out-gap: 13px;
    --lane-h: 128px;
  }

  /* ── Editorial Headline ───────────────────────────────────────────────── */
  .hero-copy {
    text-align: center;
    max-width: min(860px, 92vw);
    padding: 0 24px;
    z-index: 3;
    flex-shrink: 0;
  }

  .hero-eyebrow {
    display: inline-block;
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 500;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--text-2);
    padding: 4px 11px;
    border-radius: 5px;
    background: var(--surface);
    border: 1px solid var(--glass-border);
    box-shadow: var(--glass-shine);
    margin-bottom: 12px;
  }

  .hero-copy h1 {
    font-size: clamp(1.85rem, 3.6vw, 3.1rem);
    font-weight: 600;
    line-height: 1.06;
    letter-spacing: -0.04em;
    color: var(--text);
  }

  .hero-copy h1 span {
    color: #cfd3de;
    font-weight: 400;
  }

  .hero-sub {
    font-size: clamp(12.5px, 1.02vw, 14px);
    color: var(--text-2);
    margin-top: 10px;
    line-height: 1.48;
  }

  .hero-loop-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-wrap: wrap;
    gap: 7px;
    margin-top: 12px;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.045);
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: var(--glass-shine);
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 500;
    letter-spacing: 0.06em;
    color: #e4e7ee;
  }
  .hero-loop-arrow {
    color: var(--accent);
    font-weight: 600;
  }

  .stage[data-size="compact"] .hero-copy h1 { font-size: clamp(1.65rem, 3.05vw, 2.45rem); }
  .stage[data-vsize="short"] .hero-copy h1 { font-size: clamp(1.5rem, 2.75vw, 2.15rem); }
  .stage[data-vsize="short"] .hero-eyebrow { margin-bottom: 7px; font-size: 9.8px; }
  .stage[data-vsize="short"] .hero-sub { margin-top: 6px; font-size: 12px; }

  /* ── Full-Width Edge-to-Edge Pipeline ─────────────────────────────────── */
  .pipeline-wrap {
    width: 100%;
    max-width: 100%;
    position: relative;
    z-index: 2;
    flex-shrink: 0;
    overflow: hidden;
  }

  .pipeline {
    width: 100%;
    max-width: 100%;
    display: grid;
    grid-template-columns: minmax(0, 1fr) var(--orb-slot) minmax(0, 1fr);
    align-items: center;
    gap: clamp(8px, 1vw, 14px);
    position: relative;
    overflow: hidden;
    transition: grid-template-columns 0.25s cubic-bezier(0.22, 1, 0.36, 1);
  }

  /* Centered hairline horizon directly through the orb and both lanes */
  .pipeline::before {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    top: 50%;
    transform: translateY(-50%);
    height: 1px;
    background: linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.14) 8%, rgba(255,255,255,0.14) 92%, transparent 100%);
    pointer-events: none;
    z-index: 0;
  }

  .zone {
    position: relative;
    overflow: hidden;
    height: var(--lane-h);
    display: flex;
    align-items: center;
    z-index: 1;
  }

  .zone-in,
  .zone-out {
    -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 3.5%, #000 96.5%, transparent 100%);
    mask-image: linear-gradient(90deg, transparent 0%, #000 3.5%, #000 96.5%, transparent 100%);
  }

  .track {
    display: flex;
    align-items: center;
    width: max-content;
    will-change: transform;
  }

  .track-in  { animation: flowLeftToRight var(--speed-in) linear infinite; }
  .track-out { animation: flowLeftToRight var(--speed-out) linear infinite; }

  @keyframes flowLeftToRight {
    0%   { transform: translateX(-50%); }
    100% { transform: translateX(0); }
  }

  .zone:hover .track,
  .stage.paused .track,
  .stage.paused .orb-field,
  .stage.paused .orb-text-ring,
  .stage.paused .wave-bar {
    animation-play-state: paused !important;
  }

  .stage[data-filter="live"] .is-next { opacity: 0.20; filter: grayscale(1); }
  .stage[data-filter="next"] .is-live { opacity: 0.20; filter: grayscale(1); }

  /* Glass-Bordered Input Tiles */
  .in-card {
    width: var(--in-w);
    height: var(--in-h);
    margin-right: var(--in-gap);
    flex-shrink: 0;
    border-radius: 11px;
    background: var(--surface);
    border: 1px solid var(--glass-border);
    box-shadow: var(--glass-shine), 0 8px 22px rgba(0, 0, 0, 0.36);
    backdrop-filter: blur(12px);
    padding: 10px 8px 9px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    cursor: pointer;
    transition: border-color 0.16s ease, background 0.16s ease, opacity 0.2s ease, transform 0.16s ease;
  }

  .in-card:hover {
    border-color: var(--glass-border-strong);
    background: var(--surface-hover);
    transform: translateY(-2px);
  }

  .in-card svg {
    width: 58%;
    height: auto;
    stroke: #c4c8d4;
    fill: none;
    transition: stroke 0.16s ease;
  }

  .in-card:hover svg { stroke: #ffffff; }

  .in-tag {
    font-family: var(--font-mono);
    font-size: 9.5px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #e4e7ee;
    border: 1px solid rgba(255, 255, 255, 0.18);
    background: rgba(255, 255, 255, 0.06);
    padding: 2px 7px;
    border-radius: 4px;
    line-height: 1.25;
  }

  /* Center Glass-Rimmed Optical Engine */
  .orb-slot {
    position: relative;
    width: var(--orb-slot);
    height: var(--orb-slot);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 4;
  }

  .orb-bezel {
    width: var(--orb-bezel);
    height: var(--orb-bezel);
    border-radius: var(--orb-radius);
    background: rgba(22, 25, 34, 0.90);
    padding: 9px;
    border: 1px solid rgba(255, 255, 255, 0.24);
    box-shadow:
      0 24px 52px rgba(0, 0, 0, 0.65),
      inset 0 1px 0 rgba(255, 255, 255, 0.24),
      inset 0 -1px 0 rgba(255, 255, 255, 0.05);
    cursor: pointer;
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.2s ease;
    position: relative;
  }

  .orb-bezel:hover {
    transform: scale(1.035);
    border-color: rgba(255, 255, 255, 0.40);
  }

  .orb-core {
    position: relative;
    width: 100%;
    height: 100%;
    border-radius: calc(var(--orb-radius) - 9px);
    overflow: hidden;
    background: #171c2d;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid rgba(255, 255, 255, 0.16);
  }

  .orb-field {
    position: absolute;
    inset: -38%;
    background:
      radial-gradient(circle at 24% 26%, #3b82f6 0%, transparent 50%),
      radial-gradient(circle at 78% 24%, #253363 0%, transparent 52%),
      radial-gradient(circle at 74% 78%, #ea580c 0%, transparent 50%),
      radial-gradient(circle at 26% 78%, #be123c 0%, transparent 52%),
      conic-gradient(from 30deg, #2563eb, #1e293b, #e11d48, #ea580c, #2563eb);
    filter: blur(10px) saturate(1.06);
    animation: orbDrift 18s linear infinite;
  }

  @keyframes orbDrift {
    0%   { transform: rotate(0deg) scale(1.06); }
    50%  { transform: rotate(180deg) scale(1.1); }
    100% { transform: rotate(360deg) scale(1.06); }
  }

  .orb-vignette {
    position: absolute;
    inset: 0;
    background:
      radial-gradient(circle at 30% 20%, rgba(255, 255, 255, 0.22), transparent 45%),
      radial-gradient(circle at 50% 50%, transparent 48%, rgba(6, 8, 12, 0.36) 100%);
    pointer-events: none;
  }

  .orb-text-ring {
    position: relative;
    width: var(--orb-ring);
    height: var(--orb-ring);
    z-index: 2;
    animation: orbSpin 32s linear infinite;
    pointer-events: none;
  }

  .orb-text-ring text {
    font-family: var(--font-mono);
    fill: rgba(255, 255, 255, 0.96);
    font-size: 8.8px;
    font-weight: 500;
    letter-spacing: 0.16em;
    text-transform: uppercase;
  }

  @keyframes orbSpin {
    0%   { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }

  .orb-wave {
    position: absolute;
    z-index: 3;
    display: flex;
    align-items: center;
    gap: 4px;
    height: 26px;
    pointer-events: none;
  }

  .wave-bar {
    width: 4px;
    border-radius: 2px;
    background: #ffffff;
    animation: wavePulse 1.5s ease-in-out infinite;
  }
  .wave-bar:nth-child(1) { height: 10px; animation-delay: 0s; }
  .wave-bar:nth-child(2) { height: 24px; animation-delay: 0.22s; }
  .wave-bar:nth-child(3) { height: 14px; animation-delay: 0.44s; }

  @keyframes wavePulse {
    0%, 100% { transform: scaleY(0.55); opacity: 0.85; }
    50%      { transform: scaleY(1.06); opacity: 1; }
  }

  /* Glass-Bordered Output Cards */
  .out-card {
    width: var(--out-w);
    margin-right: var(--out-gap);
    flex-shrink: 0;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.052);
    border: 1px solid var(--glass-border);
    box-shadow: var(--glass-shine), 0 10px 28px rgba(0, 0, 0, 0.40);
    backdrop-filter: blur(12px);
    padding: 6px 6px 9px;
    cursor: pointer;
    text-align: left;
    transition: border-color 0.18s ease, transform 0.18s ease, background 0.18s ease, opacity 0.2s ease;
  }

  .out-card:hover {
    transform: translateY(-2px);
    border-color: var(--glass-border-strong);
    background: var(--surface-hover);
  }

  .out-preview {
    width: 100%;
    height: var(--out-preview-h);
    border-radius: 7px;
    overflow: hidden;
    position: relative;
    margin-bottom: 7px;
    border: 1px solid rgba(255, 255, 255, 0.14);
  }

  .out-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    padding: 0 4px;
  }

  .out-title {
    font-size: 11.4px;
    font-weight: 500;
    letter-spacing: -0.01em;
    color: #f4f5f7;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .out-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    flex-shrink: 0;
  }

  .dot-live { background: var(--live); }
  .dot-next { background: var(--next); }

  /* Readable Axis Labels */
  .zone-labels {
    display: grid;
    grid-template-columns: minmax(0, 1fr) var(--orb-slot) minmax(0, 1fr);
    align-items: center;
    gap: clamp(8px, 1vw, 14px);
    margin-top: 12px;
    text-align: center;
    font-family: var(--font-mono);
    font-size: 10.5px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--text-3);
  }

  .zone-label-center {
    color: var(--text);
    font-weight: 500;
    white-space: nowrap;
  }

  /* Frosted Hover Tooltip */
  .tooltip {
    position: fixed;
    z-index: 40;
    pointer-events: none;
    background: rgba(21, 24, 31, 0.95);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 8px;
    padding: 7px 10px;
    max-width: 245px;
    box-shadow: var(--glass-shine), 0 12px 28px rgba(0, 0, 0, 0.6);
    opacity: 0;
    transform: translate(-50%, -100%) translateY(-6px);
    transition: opacity 0.12s ease;
  }

  .in-card:focus-visible,
  .out-card:focus-visible,
  .orb-bezel:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
  }

  .tooltip.show { opacity: 1; }
  .tooltip-t { font-size: 11.4px; font-weight: 600; color: var(--text); margin-bottom: 2px; }
  .tooltip-s { font-family: var(--font-mono); font-size: 10px; color: var(--text-2); line-height: 1.38; }

  @media (max-width: 640px) {
    html, body {
      width: 100%;
      max-width: 100%;
      height: auto;
      min-height: 0;
      overflow-x: hidden;
      overflow-y: auto;
    }

    .stage,
    .stage[data-size="narrow"],
    .stage[data-size="compact"],
    .stage[data-vsize="short"] {
      width: 100%;
      max-width: 100%;
      height: auto;
      min-height: 0;
      padding: 18px 0 20px;
      gap: 16px;
      justify-content: flex-start;
      overflow-x: hidden;
      overflow-y: visible;
      --orb-slot: 112px;
      --orb-bezel: 104px;
      --orb-ring: 78px;
      --orb-radius: 22px;
      --in-w: 66px;
      --in-h: 74px;
      --in-gap: 9px;
      --out-w: 146px;
      --out-preview-h: 74px;
      --out-gap: 10px;
      --lane-h: auto;
    }

    .hero-copy {
      max-width: 100%;
      padding: 0 16px;
    }

    .hero-eyebrow,
    .stage[data-vsize="short"] .hero-eyebrow {
      font-size: 9px;
      letter-spacing: 0.08em;
      padding: 4px 9px;
      margin-bottom: 10px;
      max-width: 100%;
      line-height: 1.4;
      white-space: normal;
    }

    .hero-copy h1,
    .stage[data-size="compact"] .hero-copy h1,
    .stage[data-vsize="short"] .hero-copy h1 {
      font-size: clamp(1.5rem, 7vw, 2.05rem);
      line-height: 1.08;
      letter-spacing: -0.035em;
    }

    .hero-sub,
    .stage[data-vsize="short"] .hero-sub {
      font-size: 12.5px;
      line-height: 1.45;
      margin-top: 8px;
      max-width: 34ch;
      margin-left: auto;
      margin-right: auto;
    }

    .hero-loop-pill {
      margin-top: 9px;
      padding: 4px 10px;
      font-size: 9.8px;
      gap: 5px;
    }

    .pipeline-wrap {
      width: 100%;
      max-width: 100%;
      overflow: hidden;
    }

    .pipeline {
      grid-template-columns: minmax(0, 1fr);
      justify-items: center;
      gap: 14px;
      width: 100%;
      max-width: 100%;
      overflow: hidden;
    }

    /* Switch center horizon line to a vertical spine for stacked flow */
    .pipeline::before {
      left: 50%;
      right: auto;
      top: 0;
      bottom: 0;
      width: 1px;
      height: auto;
      transform: translateX(-50%);
      background: linear-gradient(
        180deg,
        transparent 0%,
        rgba(255, 255, 255, 0.16) 12%,
        rgba(255, 255, 255, 0.16) 88%,
        transparent 100%
      );
    }

    .zone {
      width: 100%;
      max-width: 100%;
      height: auto;
      padding: 6px 0;
      flex-direction: column;
      align-items: flex-start;
      gap: 6px;
    }

    .zone::before {
      font-family: var(--font-mono);
      font-size: 9px;
      letter-spacing: 0.11em;
      text-transform: uppercase;
      color: var(--text-3);
      align-self: center;
      background: var(--bg);
      padding: 1px 8px;
      border-radius: 4px;
      border: 1px solid rgba(255, 255, 255, 0.10);
      z-index: 2;
    }
    .zone-in::before  { content: "Inputs \2193"; }
    .zone-out::before { content: "Outputs \2193"; }

    .orb-slot {
      flex-direction: column;
      width: auto;
      height: auto;
      gap: 6px;
    }
    .orb-slot::after {
      content: "BhashaGuru Engine";
      font-family: var(--font-mono);
      font-size: 9.5px;
      font-weight: 500;
      letter-spacing: 0.09em;
      text-transform: uppercase;
      color: var(--text);
      background: var(--bg);
      padding: 2px 9px;
      border-radius: 4px;
      border: 1px solid rgba(255, 255, 255, 0.14);
    }

    .orb-bezel {
      padding: 6px;
    }
    .orb-core {
      border-radius: calc(var(--orb-radius) - 6px);
    }
    .orb-wave {
      height: 20px;
      gap: 3px;
    }
    .wave-bar { width: 3px; }
    .wave-bar:nth-child(1) { height: 8px; }
    .wave-bar:nth-child(2) { height: 18px; }
    .wave-bar:nth-child(3) { height: 11px; }

    .in-card {
      padding: 8px 6px 7px;
      border-radius: 9px;
    }
    .in-tag {
      font-size: 8.5px;
      padding: 2px 5px;
    }

    .out-card {
      padding: 5px 5px 8px;
      border-radius: 10px;
    }
    .out-preview {
      margin-bottom: 6px;
    }
    .out-title {
      font-size: 10.6px;
    }

    .zone-labels {
      display: none;
    }
  }

  @media (max-width: 420px) {
    .stage,
    .stage[data-size="narrow"],
    .stage[data-size="compact"],
    .stage[data-vsize="short"] {
      padding: 16px 0 12px;
      gap: 14px;
      --orb-slot: 100px;
      --orb-bezel: 94px;
      --orb-ring: 70px;
      --orb-radius: 20px;
      --in-w: 60px;
      --in-h: 68px;
      --in-gap: 8px;
      --out-w: 138px;
      --out-preview-h: 70px;
      --out-gap: 9px;
    }
  }

  @media (hover: none) {
    .tooltip { display: none !important; }
  }

  @media (prefers-reduced-motion: reduce) {
    .track, .orb-field, .orb-text-ring, .wave-bar { animation: none !important; }
  }
</style>
</head>
<body>
<div class="stage __STAGE_CLASS__" id="stage" data-filter="__FILTER__" data-size="wide" data-vsize="tall">
  <div class="hero-copy">
    <div class="hero-eyebrow">Built on Sarvam AI &nbsp;·&nbsp; 11 Voice Languages &nbsp;·&nbsp; 23 Input Languages</div>
    <h1>Turn passive notes<br/><span>into spoken recall.</span></h1>
    <p class="hero-sub">Hear a tough question, explain it out loud in your language, and get bluff-checked in seconds.</p>
    <div class="hero-loop-pill" aria-label="Core learning loop">
      <span>Listen</span><span class="hero-loop-arrow" aria-hidden="true">→</span>
      <span>Explain</span><span class="hero-loop-arrow" aria-hidden="true">→</span>
      <span>Bluff-check</span>
    </div>
  </div>

  <div class="pipeline-wrap">
    <div class="pipeline">
      <div class="zone zone-in" aria-label="Study Input Formats">
        <div class="track track-in" id="trackIn"></div>
      </div>

      <div class="orb-slot">
        <button class="orb-bezel" id="orbBtn" title="Sarvam AI Stack (open sidebar to inspect)" aria-label="Open Sarvam AI Stack details">
          <div class="orb-core">
            <div class="orb-field"></div>
            <div class="orb-vignette"></div>
            <svg class="orb-text-ring" viewBox="0 0 140 140" aria-hidden="true">
              <defs>
                <path id="orbPath" d="M 70,70 m -48,0 a 48,48 0 1,1 96,0 a 48,48 0 1,1 -96,0"/>
              </defs>
              <text>
                <textPath href="#orbPath" startOffset="0%" textLength="296" lengthAdjust="spacing">· SPEAK · LEARN · VERIFY · MASTER </textPath>
              </text>
            </svg>
            <div class="orb-wave" aria-hidden="true">
              <div class="wave-bar"></div>
              <div class="wave-bar"></div>
              <div class="wave-bar"></div>
            </div>
          </div>
        </button>
      </div>

      <div class="zone zone-out" aria-label="Learning Outputs">
        <div class="track track-out" id="trackOut"></div>
      </div>
    </div>

    <div class="zone-labels">
      <div>Input &nbsp;→</div>
      <div class="zone-label-center">BhashaGuru Engine</div>
      <div>Output &nbsp;→</div>
    </div>
  </div>
</div>

<div class="tooltip" id="tooltip" role="tooltip">
  <div class="tooltip-t" id="ttTitle"></div>
  <div class="tooltip-s" id="ttSub"></div>
</div>

<script>
const INPUTS = [
  { tag: "PDF",  name: "Study PDFs & Scans",     status: "live", engine: "Sarvam Document AI (Parse)",        page: "hub",    pageLabel: "Study Hub",
    icon: `<rect x="10" y="6" width="28" height="32" rx="2.5" stroke-width="1.6"/><line x1="16" y1="15" x2="32" y2="15" stroke-width="1.6"/><line x1="16" y1="21" x2="32" y2="21" stroke-width="1.6"/><line x1="16" y1="27" x2="26" y2="27" stroke-width="1.6"/>` },
  { tag: "MIC",  name: "Spoken Voice Notes",     status: "live", engine: "Saaras v4 (codemix & translate)",   page: "chintu", pageLabel: "Teach Chintu",
    icon: `<rect x="19" y="6" width="10" height="19" rx="5" stroke-width="1.6"/><path d="M13 20c0 6.5 4.8 11 11 11s11-4.5 11-11" stroke-width="1.6"/><line x1="24" y1="31" x2="24" y2="38" stroke-width="1.6"/><line x1="18" y1="38" x2="30" y2="38" stroke-width="1.6"/>` },
  { tag: "TXT",  name: "TXT / MD / CSV Notes",   status: "live", engine: "Instant Local Reader + Sarvam-105B", page: "hub",   pageLabel: "Study Hub",
    icon: `<rect x="9" y="8" width="30" height="28" rx="2.5" stroke-width="1.6"/><line x1="15" y1="16" x2="33" y2="16" stroke-width="1.6"/><line x1="15" y1="22" x2="33" y2="22" stroke-width="1.6"/><line x1="15" y1="28" x2="25" y2="28" stroke-width="1.6"/>` },
  { tag: "PACK", name: "15 Starter Packs",       status: "live", engine: "Built-In Local Library",            page: "hub",    pageLabel: "Study Hub",
    icon: `<rect x="10" y="13" width="28" height="22" rx="2.5" stroke-width="1.6"/><path d="M14 13v-3a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v3" stroke-width="1.5"/><line x1="16" y1="22" x2="32" y2="22" stroke-width="1.5"/><line x1="16" y1="28" x2="27" y2="28" stroke-width="1.5"/>` },
  { tag: "YT",   name: "YouTube Lecture Links",  status: "next", engine: "youtube-transcript-api (Planned)",  page: null,     pageLabel: null,
    icon: `<rect x="7" y="10" width="34" height="24" rx="4" stroke-width="1.6"/><polygon points="21,16 31,22 21,28" stroke-width="1.6" stroke-linejoin="round"/>` },
  { tag: "URL",  name: "Web Articles & Docs",    status: "next", engine: "trafilatura + Sarvam-105B (Planned)", page: null,   pageLabel: null,
    icon: `<circle cx="24" cy="22" r="14" stroke-width="1.6"/><ellipse cx="24" cy="22" rx="6.5" ry="14" stroke-width="1.4"/><line x1="10" y1="22" x2="38" y2="22" stroke-width="1.4"/>` },
  { tag: "IMG",  name: "Handwritten & Slides",   status: "next", engine: "Sarvam Document AI (PNG/JPEG)",     page: null,     pageLabel: null,
    icon: `<rect x="8" y="9" width="32" height="26" rx="2.5" stroke-width="1.6"/><circle cx="17" cy="18" r="2.8" stroke-width="1.5"/><path d="M11 31l9-9 6 6 5-5 6 8" stroke-width="1.5" stroke-linejoin="round"/>` },
  { tag: "DOC",  name: "DOCX & Study Sheets",    status: "next", engine: "Local Python Parsers (Planned)",    page: null,     pageLabel: null,
    icon: `<rect x="10" y="7" width="28" height="30" rx="2.5" stroke-width="1.6"/><line x1="10" y1="17" x2="38" y2="17" stroke-width="1.4"/><line x1="10" y1="27" x2="38" y2="27" stroke-width="1.4"/><line x1="21" y1="17" x2="21" y2="37" stroke-width="1.4"/>` }
];

const OUTPUTS = [
  { title: "Teach Chintu",      status: "live", engine: "Sarvam-105B + Saaras v4 + Prism",    page: "chintu", pageLabel: "Teach Chintu",
    preview: `<div style="height:100%;background:#181c26;padding:11px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="display:flex;align-items:center;gap:5px;"><span style="width:15px;height:15px;border-radius:3px;background:#2563eb;color:#fff;font-size:7.5px;font-family:var(--font-mono);display:inline-flex;align-items:center;justify-content:center;">C</span><div style="height:11px;width:68%;border-radius:3px;background:#2e3545;"></div></div>
      <div style="align-self:flex-end;width:64%;height:12px;border-radius:3px;background:#3b82f6;"></div>
      <div style="display:flex;align-items:center;gap:5px;"><div style="flex:1;height:4.5px;background:#2a303d;border-radius:2px;overflow:hidden;"><div style="width:76%;height:100%;background:#60a5fa;"></div></div><span style="font-family:var(--font-mono);font-size:7.5px;color:#bfdbfe;">3/3</span></div></div>` },
  { title: "Viva Boss Fight",   status: "live", engine: "Sarvam Prism + Sarvam-105B",         page: "viva",   pageLabel: "Viva Boss",
    preview: `<div style="height:100%;background:#1d181b;padding:11px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="display:flex;justify-content:space-between;align-items:center;font-family:var(--font-mono);font-size:8px;"><span style="color:#e4e7ee;">HP 2/3</span><span style="color:#fca5a5;">BLUFF 18%</span></div>
      <div style="display:flex;flex-direction:column;gap:7px;"><div style="height:5.5px;border-radius:2px;background:#31292e;overflow:hidden;"><div style="width:82%;height:100%;background:#f4f5f7;"></div></div><div style="height:5.5px;border-radius:2px;background:#31292e;overflow:hidden;"><div style="width:68%;height:100%;background:#a1a8b8;"></div></div><div style="height:5.5px;border-radius:2px;background:#31292e;overflow:hidden;"><div style="width:18%;height:100%;background:#ef4444;"></div></div></div></div>` },
  { title: "Audio Cheat-Sheet", status: "live", engine: "Sarvam-105B + Bulbul v4 Flash",      page: "hub",    pageLabel: "Study Hub",
    preview: `<div style="height:100%;background:#151d1a;padding:11px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="display:flex;justify-content:space-between;font-family:var(--font-mono);font-size:8px;color:#a7f3d0;"><span>TL;DR WAV</span><span>0:35</span></div>
      <div style="display:flex;align-items:center;gap:3.5px;height:36px;"><span style="flex:1;height:36%;background:#3a4c45;border-radius:2px;"></span><span style="flex:1;height:68%;background:#34d399;border-radius:2px;"></span><span style="flex:1;height:94%;background:#a7f3d0;border-radius:2px;"></span><span style="flex:1;height:54%;background:#34d399;border-radius:2px;"></span><span style="flex:1;height:82%;background:#6ee7b7;border-radius:2px;"></span><span style="flex:1;height:46%;background:#4a6058;border-radius:2px;"></span></div></div>` },
  { title: "Vibe Studio",       status: "live", engine: "Sarvam-105B + Bulbul v4 Flash",      page: "vibe",   pageLabel: "Vibe Studio",
    preview: `<div style="height:100%;background:#181a21;padding:9px;display:grid;grid-template-columns:1fr 1fr;gap:5px;">
      <div style="border:1px solid rgba(255,255,255,0.16);border-radius:4px;padding:7px;background:#20232d;display:flex;flex-direction:column;gap:5px;"><div style="height:5px;width:60%;background:#f07845;border-radius:1.5px;"></div><div style="height:4px;width:90%;background:#646a78;"></div><div style="height:4px;width:72%;background:#484d59;"></div></div>
      <div style="border:1px solid rgba(255,255,255,0.16);border-radius:4px;padding:7px;background:#20232d;display:flex;flex-direction:column;gap:5px;"><div style="height:5px;width:54%;background:#f4f5f7;border-radius:1.5px;"></div><div style="height:4px;width:88%;background:#646a78;"></div><div style="height:4px;width:76%;background:#484d59;"></div></div></div>` },
  { title: "Weak-Spots Deck",   status: "live", engine: "Sarvam Prism + Local JSON Save",     page: "deck",   pageLabel: "Progress & Deck",
    preview: `<div style="height:100%;background:#181a21;padding:10px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,0.10);padding-bottom:4px;"><div style="height:4.5px;width:54%;background:#e4e7ee;"></div><span style="font-family:var(--font-mono);font-size:7.5px;color:#fbbf24;">RETRY</span></div>
      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,0.10);padding-bottom:4px;"><div style="height:4.5px;width:62%;background:#8b92a2;"></div><span style="font-family:var(--font-mono);font-size:7.5px;color:#6ee7b7;">DONE</span></div>
      <div style="display:flex;justify-content:space-between;align-items:center;"><div style="height:4.5px;width:46%;background:#8b92a2;"></div><span style="font-family:var(--font-mono);font-size:7.5px;color:#6ee7b7;">DONE</span></div></div>` },
  { title: "Flashcards",        status: "live", engine: "15 Starter Packs + Study Hub",       page: "hub",    pageLabel: "Study Hub",
    preview: `<div style="height:100%;background:#171920;padding:8px;position:relative;display:flex;align-items:center;justify-content:center;">
      <div style="position:absolute;width:66%;height:66%;border-radius:5px;background:#242834;border:1px solid rgba(255,255,255,0.16);transform:rotate(-5deg) translate(-5px,-2px);"></div>
      <div style="position:relative;width:72%;height:68%;border-radius:5px;background:#f7f7f9;padding:8px;display:flex;flex-direction:column;justify-content:space-between;"><span style="font-family:var(--font-mono);font-size:7.2px;font-weight:600;color:#4b5563;">Q 01</span><div style="display:flex;flex-direction:column;gap:3.5px;"><div style="height:4px;width:90%;background:#18181b;"></div><div style="height:4px;width:64%;background:#6b7280;"></div></div></div></div>` },
  { title: "Mind Maps",         status: "next", engine: "Sarvam-105B + Mermaid (Planned)",    page: null,     pageLabel: null,
    preview: `<div style="height:100%;background:#171921;"><svg viewBox="0 0 140 80" style="width:100%;height:100%;display:block;"><path d="M70 40 L28 20 M70 40 L28 60 M70 40 L112 22 M70 40 L112 58" stroke="#646b7d" stroke-width="1.4"/><rect x="57" y="31" width="26" height="18" rx="3" fill="#f7f7f9"/><rect x="17" y="13" width="22" height="13" rx="2.5" fill="#252935" stroke="#858da0" stroke-width="1"/><rect x="17" y="54" width="22" height="13" rx="2.5" fill="#252935" stroke="#858da0" stroke-width="1"/><rect x="101" y="15" width="22" height="13" rx="2.5" fill="#252935" stroke="#f07845" stroke-width="1.2"/><rect x="101" y="52" width="22" height="13" rx="2.5" fill="#252935" stroke="#858da0" stroke-width="1"/></svg></div>` },
  { title: "Quiz Arena",        status: "next", engine: "Sarvam-105B + Prism (Planned)",      page: null,     pageLabel: null,
    preview: `<div style="height:100%;background:#181a21;padding:10px;display:flex;flex-direction:column;justify-content:center;gap:6px;"><div style="height:11px;border:1px solid rgba(255,255,255,0.14);border-radius:3px;background:#222631;"></div><div style="height:11px;border:1px solid #f07845;border-radius:3px;background:rgba(240,120,69,0.16);display:flex;align-items:center;justify-content:flex-end;padding-right:6px;"><span style="width:5px;height:5px;border-radius:50%;background:#f07845;"></span></div><div style="height:11px;border:1px solid rgba(255,255,255,0.14);border-radius:3px;background:#222631;"></div></div>` },
  { title: "23-Lang Translate", status: "next", engine: "sarvam-translate:v1 (Planned)",      page: null,     pageLabel: null,
    preview: `<div style="height:100%;background:#181a21;padding:11px;display:flex;align-items:center;justify-content:space-between;"><div style="flex:1;height:46px;border:1px solid rgba(255,255,255,0.16);border-radius:5px;background:#20232d;display:flex;align-items:center;justify-content:center;font-family:var(--font-mono);font-size:12px;color:#e4e7ee;">EN</div><span style="padding:0 6px;font-family:var(--font-mono);font-size:11.5px;color:#a1a8b8;">⇄</span><div style="flex:1;height:46px;border:1px solid rgba(255,255,255,0.28);border-radius:5px;background:#2a2e3b;display:flex;align-items:center;justify-content:center;font-size:13.5px;font-weight:600;color:#ffffff;">తె</div></div>` }
];

const stage = document.getElementById("stage");
const trackIn = document.getElementById("trackIn");
const trackOut = document.getElementById("trackOut");
const tooltip = document.getElementById("tooltip");
const ttTitle = document.getElementById("ttTitle");
const ttSub = document.getElementById("ttSub");

let _lastMobileFrameH = 0;

function syncMobileFrameHeight() {
  try {
    const frame = window.frameElement;
    if (!frame) return;
    if (window.innerWidth <= 640) {
      const measured = Math.ceil(stage.getBoundingClientRect().height);
      const targetH = Math.max(480, measured);
      if (Math.abs(targetH - _lastMobileFrameH) > 2) {
        _lastMobileFrameH = targetH;
        frame.style.setProperty("height", targetH + "px", "important");
        frame.style.setProperty("min-height", targetH + "px", "important");
        if (frame.parentElement) {
          frame.parentElement.style.setProperty("height", "auto", "important");
          frame.parentElement.style.setProperty("min-height", targetH + "px", "important");
        }
      }
      frame.dataset.mobileSized = "1";
    } else if (frame.dataset.mobileSized === "1") {
      _lastMobileFrameH = 0;
      frame.style.removeProperty("height");
      frame.style.removeProperty("min-height");
      if (frame.parentElement) {
        frame.parentElement.style.removeProperty("height");
        frame.parentElement.style.removeProperty("min-height");
      }
      frame.dataset.mobileSized = "0";
    }
  } catch (err) {}
}

function applyResponsiveSize(width, height) {
  let mode = "wide";
  if (width < 760) mode = "narrow";
  else if (width < 1100) mode = "compact";
  if (stage.dataset.size !== mode) stage.dataset.size = mode;

  const vmode = height < 480 ? "short" : "tall";
  if (stage.dataset.vsize !== vmode) stage.dataset.vsize = vmode;
  syncMobileFrameHeight();
}

if (typeof ResizeObserver !== "undefined") {
  new ResizeObserver(() => applyResponsiveSize(window.innerWidth, window.innerHeight))
    .observe(document.documentElement);
}
window.addEventListener("resize", () => applyResponsiveSize(window.innerWidth, window.innerHeight));
window.addEventListener("load", syncMobileFrameHeight);
if (document.fonts && document.fonts.ready) {
  document.fonts.ready.then(syncMobileFrameHeight).catch(() => {});
}
applyResponsiveSize(window.innerWidth, window.innerHeight);

function jumpToPage(pageId, matchLabel) {
  if (!pageId || !matchLabel) return;
  try {
    const selectors = ['.st-key-top_pill_dock button', '.st-key-nav_rail button'];
    for (const sel of selectors) {
      const btns = Array.from(window.parent.document.querySelectorAll(sel));
      const target = btns.find((b) => (b.textContent || "").toLowerCase().includes(matchLabel.toLowerCase()));
      if (target) { target.click(); return; }
    }
  } catch (err) {}
  try {
    const url = new URL(window.top.location.href);
    url.searchParams.set("nav", pageId);
    window.top.location.href = url.toString();
  } catch (err) {}
}

function showTip(e, title, sub) {
  ttTitle.textContent = title;
  ttSub.textContent = sub;
  const x = Math.min(window.innerWidth - 130, Math.max(130, e.clientX));
  const y = Math.max(46, e.clientY - 12);
  tooltip.style.left = x + "px";
  tooltip.style.top = y + "px";
  tooltip.classList.add("show");
}

function showTipAtEl(el, title, sub) {
  const rect = el.getBoundingClientRect();
  ttTitle.textContent = title;
  ttSub.textContent = sub;
  const x = Math.min(window.innerWidth - 130, Math.max(130, rect.left + rect.width / 2));
  const y = Math.max(46, rect.top - 10);
  tooltip.style.left = x + "px";
  tooltip.style.top = y + "px";
  tooltip.classList.add("show");
}

function hideTip() { tooltip.classList.remove("show"); }

function buildInputCard(item, isClone = false) {
  const el = document.createElement("button");
  const isPlanned = item.status !== "live";
  el.className = "in-card " + (isPlanned ? "is-next" : "is-live");
  el.type = "button";
  el.setAttribute("aria-label", `${item.name}${isPlanned ? " (Planned next)" : ""}`);
  if (isClone) {
    el.setAttribute("aria-hidden", "true");
    el.setAttribute("tabindex", "-1");
  } else if (isPlanned) {
    el.setAttribute("aria-disabled", "true");
  }
  el.innerHTML = `<svg viewBox="0 0 48 44" aria-hidden="true">${item.icon}</svg><span class="in-tag">${item.tag}</span>`;
  const suffix = item.page ? " · Click to open" : " · Planned next";
  const tipSub = (isPlanned ? "PLANNED · " : "LIVE · ") + item.engine + suffix;
  el.addEventListener("mousemove", (e) => showTip(e, item.name, tipSub));
  el.addEventListener("mouseleave", hideTip);
  if (!isClone) {
    el.addEventListener("focus", () => showTipAtEl(el, item.name, tipSub));
    el.addEventListener("blur", hideTip);
  }
  el.addEventListener("click", () => {
    if (!isPlanned) jumpToPage(item.page, item.pageLabel);
  });
  return el;
}

function buildOutputCard(item, isClone = false) {
  const el = document.createElement("button");
  const isPlanned = item.status !== "live";
  el.className = "out-card " + (isPlanned ? "is-next" : "is-live");
  el.type = "button";
  el.setAttribute("aria-label", `${item.title}${isPlanned ? " (Planned next)" : ""}`);
  if (isClone) {
    el.setAttribute("aria-hidden", "true");
    el.setAttribute("tabindex", "-1");
  } else if (isPlanned) {
    el.setAttribute("aria-disabled", "true");
  }
  el.innerHTML = `
    <div class="out-preview" aria-hidden="true">${item.preview}</div>
    <div class="out-foot">
      <span class="out-title">${item.title}</span>
      <span class="out-dot ${isPlanned ? "dot-next" : "dot-live"}" aria-hidden="true"></span>
    </div>`;
  const suffix = item.page ? " · Click to open" : " · Planned next";
  const tipSub = (isPlanned ? "PLANNED · " : "LIVE · ") + item.engine + suffix;
  el.addEventListener("mousemove", (e) => showTip(e, item.title, tipSub));
  el.addEventListener("mouseleave", hideTip);
  if (!isClone) {
    el.addEventListener("focus", () => showTipAtEl(el, item.title, tipSub));
    el.addEventListener("blur", hideTip);
  }
  el.addEventListener("click", () => {
    if (!isPlanned) jumpToPage(item.page, item.pageLabel);
  });
  return el;
}

INPUTS.forEach((item) => trackIn.appendChild(buildInputCard(item, false)));
INPUTS.forEach((item) => trackIn.appendChild(buildInputCard(item, true)));
OUTPUTS.forEach((item) => trackOut.appendChild(buildOutputCard(item, false)));
OUTPUTS.forEach((item) => trackOut.appendChild(buildOutputCard(item, true)));

document.getElementById("orbBtn").addEventListener("click", () => {
  try {
    const btns = Array.from(window.parent.document.querySelectorAll('section[data-testid="stSidebar"] button'));
    const target = btns.find((b) => (b.textContent || "").trim().toLowerCase() === "stack");
    if (target) { target.click(); return; }
  } catch (err) {}
  try {
    const url = new URL(window.top.location.href);
    url.searchParams.set("open", "stack");
    window.top.location.href = url.toString();
  } catch (err) {}
});
</script>
</body>
</html>
"""


def render_hero_pipeline(
    height: int = 560,
    pipeline_filter: str = "all",
    flow_speed: str = "1x",
) -> None:
    """Embeds the centered, larger left-to-right Sarvam AI transformation pipeline."""
    safe_filter = pipeline_filter if pipeline_filter in ("all", "live", "next") else "all"
    if flow_speed == "fast":
        speed_in, speed_out, stage_cls = "16s", "17.5s", ""
    elif flow_speed == "paused":
        speed_in, speed_out, stage_cls = "30s", "32s", "paused"
    else:
        speed_in, speed_out, stage_cls = "30s", "32s", ""

    html_out = (
        HERO_HTML
        .replace("__FILTER__", safe_filter)
        .replace("__SPEED_IN__", speed_in)
        .replace("__SPEED_OUT__", speed_out)
        .replace("__STAGE_CLASS__", stage_cls)
    )
    components.html(html_out, height=height, scrolling=True)


if __name__ == "__main__":
    out_file = Path("standalone_landing.html")
    out_file.write_text(
        HERO_HTML
        .replace("__FILTER__", "all")
        .replace("__SPEED_IN__", "30s")
        .replace("__SPEED_OUT__", "32s")
        .replace("__STAGE_CLASS__", ""),
        encoding="utf-8",
    )
    print(f"Exported standalone page -> {out_file.resolve()}")