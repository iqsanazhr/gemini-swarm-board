"""Single-file AGY-Style Agentic Harness UI for Gemini Swarm Board.

Aesthetic: macOS Sequoia HIG + Emil Kowalski Design Engineering (/emil-design-eng).
Transport: 100% Web2API (gemini-omni) — zero Windows UIA / Ghost Mode bloat.
"""

from __future__ import annotations

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="id" data-theme="light">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Gemini Swarm Board</title>
<style>
  :root {
    color-scheme: light;
    --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
    --ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);
    --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Segoe UI", system-ui, sans-serif;
    --font-mono: "SF Mono", ui-monospace, "Cascadia Code", "JetBrains Mono", Consolas, monospace;

    /* Concentric Radius Scale */
    --radius-window: 14px;
    --radius-card: 12px;
    --radius-tile: 10px;
    --radius-inner: 8px;
    --radius-tight: 6px;
    --radius-pill: 999px;

    /* macOS Sequoia HIG — Light */
    --bg-canvas: #ECECEE;
    --bg-window: #FFFFFF;
    --bg-sidebar: rgba(246, 246, 248, 0.90);
    --bg-titlebar: rgba(248, 248, 250, 0.92);
    --bg-surface: #FFFFFF;
    --bg-subtle: rgba(118, 118, 128, 0.075);
    --bg-subtle-hover: rgba(118, 118, 128, 0.13);
    --bg-selected: rgba(0, 122, 255, 0.11);
    --bg-segment: rgba(118, 118, 128, 0.11);
    --bg-segment-active: #FFFFFF;
    --bg-code: #F5F5F7;

    --hairline: rgba(0, 0, 0, 0.075);
    --hairline-strong: rgba(0, 0, 0, 0.13);

    --text-primary: #1D1D1F;
    --text-secondary: #636366;
    --text-tertiary: #8E8E93;

    --accent: #007AFF;
    --accent-hover: #0066D6;
    --accent-soft: rgba(0, 122, 255, 0.11);
    --focus-ring: rgba(0, 122, 255, 0.42);

    --green: #248A3D;
    --green-dot: #34C759;
    --green-soft: rgba(52, 199, 89, 0.13);
    --amber: #B25000;
    --amber-dot: #FF9500;
    --amber-soft: rgba(255, 149, 0, 0.14);
    --red: #D70015;
    --red-dot: #FF3B30;
    --red-soft: rgba(255, 59, 48, 0.12);
    --indigo: #5856D6;
    --indigo-soft: rgba(88, 86, 214, 0.11);

    --diff-add-bg: rgba(52, 199, 89, 0.12);
    --diff-add-ink: #1B6B2E;
    --diff-del-bg: rgba(255, 59, 48, 0.12);
    --diff-del-ink: #B40012;
    --diff-hunk-bg: rgba(0, 122, 255, 0.08);

    --scrollbar-thumb: rgba(0, 0, 0, 0.16);
    --scrollbar-thumb-hover: rgba(0, 0, 0, 0.28);

    --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.04), 0 0 0 0.5px rgba(0, 0, 0, 0.05);
    --shadow-popover: 0 14px 36px rgba(0, 0, 0, 0.14), 0 0 0 0.5px rgba(0, 0, 0, 0.08);
    --shadow-seg: 0 1px 2.5px rgba(0, 0, 0, 0.09), 0 0 0 0.5px rgba(0, 0, 0, 0.04);

    --right-w: 416px;
  }

  html[data-theme="dark"] {
    color-scheme: dark;
    --bg-canvas: #0D0D0F;
    --bg-window: #1A1A1C;
    --bg-sidebar: rgba(28, 28, 30, 0.92);
    --bg-titlebar: rgba(32, 32, 34, 0.92);
    --bg-surface: #242427;
    --bg-subtle: rgba(142, 142, 147, 0.15);
    --bg-subtle-hover: rgba(142, 142, 147, 0.24);
    --bg-selected: rgba(10, 132, 255, 0.21);
    --bg-segment: rgba(142, 142, 147, 0.20);
    --bg-segment-active: #3E3E42;
    --bg-code: #141416;

    --hairline: rgba(255, 255, 255, 0.085);
    --hairline-strong: rgba(255, 255, 255, 0.15);

    --text-primary: #F5F5F7;
    --text-secondary: #A1A1A6;
    --text-tertiary: #78787D;

    --accent: #0A84FF;
    --accent-hover: #3599FF;
    --accent-soft: rgba(10, 132, 255, 0.20);
    --focus-ring: rgba(10, 132, 255, 0.55);

    --green: #30D158;
    --green-dot: #30D158;
    --green-soft: rgba(48, 209, 88, 0.17);
    --amber: #FFB340;
    --amber-dot: #FF9F0A;
    --amber-soft: rgba(255, 159, 10, 0.19);
    --red: #FF6961;
    --red-dot: #FF453A;
    --red-soft: rgba(255, 69, 58, 0.19);
    --indigo: #9D9BFF;
    --indigo-soft: rgba(94, 92, 230, 0.22);

    --diff-add-bg: rgba(48, 209, 88, 0.16);
    --diff-add-ink: #6BE28A;
    --diff-del-bg: rgba(255, 69, 58, 0.18);
    --diff-del-ink: #FF8A82;
    --diff-hunk-bg: rgba(10, 132, 255, 0.14);

    --scrollbar-thumb: rgba(255, 255, 255, 0.18);
    --scrollbar-thumb-hover: rgba(255, 255, 255, 0.30);

    --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.32), inset 0 0.5px 0 rgba(255, 255, 255, 0.05);
    --shadow-popover: 0 18px 44px rgba(0, 0, 0, 0.56), 0 0 0 0.5px rgba(255, 255, 255, 0.14);
    --shadow-seg: 0 1px 3px rgba(0, 0, 0, 0.38);
  }

  *, *::before, *::after {
    box-sizing: border-box;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    scrollbar-width: thin;
    scrollbar-color: var(--scrollbar-thumb) transparent;
  }
  *::-webkit-scrollbar { width: 6px; height: 6px; }
  *::-webkit-scrollbar-track { background: transparent; }
  *::-webkit-scrollbar-thumb { background: var(--scrollbar-thumb); border-radius: 999px; }
  @media (hover: hover) and (pointer: fine) {
    *::-webkit-scrollbar-thumb:hover { background: var(--scrollbar-thumb-hover); }
  }

  :focus:not(:focus-visible) { outline: none; }
  :focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 2px; }

  html, body {
    margin: 0;
    padding: 0;
    height: 100%;
    font-family: var(--font-sans);
    font-size: 13.5px;
    background: var(--bg-window);
    color: var(--text-primary);
    overflow: hidden;
  }

  .hidden { display: none !important; }
  .mono { font-family: var(--font-mono); }
  .tabular { font-variant-numeric: tabular-nums; }
  .muted { color: var(--text-secondary); }

  /* ==================== APP SHELL (3-PANEL AGY) ==================== */
  .shell {
    height: 100vh;
    width: 100vw;
    display: flex;
    flex-direction: column;
    background: var(--bg-window);
    overflow: hidden;
  }

  /* Titlebar (44px macOS Sequoia + Electron drag) */
  .titlebar {
    height: 44px;
    flex-shrink: 0;
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    align-items: center;
    padding: 0 14px;
    gap: 10px;
    background: var(--bg-titlebar);
    backdrop-filter: blur(24px) saturate(180%);
    -webkit-backdrop-filter: blur(24px) saturate(180%);
    border-bottom: 1px solid var(--hairline);
    -webkit-app-region: drag;
    user-select: none;
  }
  .titlebar button, .titlebar input, .titlebar select, .titlebar a {
    -webkit-app-region: no-drag;
  }

  .tb-left {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }
  .traffic-lights {
    display: flex;
    align-items: center;
    gap: 7px;
    margin-right: 6px;
  }
  .tl-dot {
    width: 12px;
    height: 12px;
    border-radius: 999px;
    border: 0.5px solid rgba(0, 0, 0, 0.14);
    padding: 0;
    cursor: pointer;
    transition: transform 130ms var(--ease-out);
  }
  .tl-dot:active { transform: scale(0.92); }
  .tl-red { background: #FF5F57; }
  .tl-yellow { background: #FEBC2E; }
  .tl-green { background: #28C840; }

  .tb-center {
    font-size: 13px;
    font-weight: 600;
    letter-spacing: -0.015em;
    color: var(--text-primary);
    max-width: 420px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .tb-right {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 6px;
    min-width: 0;
  }

  /* Buttons */
  .icon-btn {
    width: 28px;
    height: 28px;
    border-radius: var(--radius-tight);
    border: 0;
    background: transparent;
    color: var(--text-secondary);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    padding: 0;
    flex-shrink: 0;
    transition: transform 130ms var(--ease-out), background-color 130ms ease, color 130ms ease;
  }
  .icon-btn:active:not(:disabled) { transform: scale(0.95); }
  .icon-btn:disabled { opacity: 0.35; cursor: not-allowed; }
  .icon-btn.active { background: var(--bg-selected); color: var(--accent); }
  @media (hover: hover) and (pointer: fine) {
    .icon-btn:hover:not(:disabled) { background: var(--bg-subtle); color: var(--text-primary); }
  }

  .pill-btn {
    height: 27px;
    padding: 0 10px;
    border-radius: var(--radius-inner);
    border: 1px solid var(--hairline);
    background: var(--bg-surface);
    color: var(--text-primary);
    font: inherit;
    font-size: 12px;
    font-weight: 500;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    box-shadow: var(--shadow-card);
    white-space: nowrap;
    max-width: 190px;
    overflow: hidden;
    text-overflow: ellipsis;
    transition: transform 130ms var(--ease-out), background-color 130ms ease, border-color 130ms ease;
  }
  .pill-btn:active:not(:disabled) { transform: scale(0.97); }
  .pill-btn.primary {
    background: var(--accent);
    color: #fff;
    border-color: transparent;
  }
  .pill-btn.danger {
    background: var(--red-soft);
    color: var(--red);
    border-color: transparent;
    box-shadow: none;
  }
  @media (hover: hover) and (pointer: fine) {
    .pill-btn:hover:not(:disabled) { background: var(--bg-subtle); border-color: var(--hairline-strong); }
    .pill-btn.primary:hover:not(:disabled) { background: var(--accent-hover); }
    .pill-btn.danger:hover:not(:disabled) { background: var(--red-dot); color: #fff; }
  }

  .status-dot {
    width: 7px;
    height: 7px;
    border-radius: 999px;
    flex-shrink: 0;
    background: var(--text-tertiary);
  }
  .status-dot.ok { background: var(--green-dot); }
  .status-dot.warn { background: var(--amber-dot); }
  .status-dot.err { background: var(--red-dot); }

  /* ==================== WORKSPACE BODY (LEFT | CENTER | RESIZER | RIGHT) ==================== */
  .body-grid {
    flex: 1;
    min-height: 0;
    display: flex;
    overflow: hidden;
  }

  /* Left Sidebar (AGY Style) */
  .left-sidebar {
    width: 248px;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    background: var(--bg-sidebar);
    border-right: 1px solid var(--hairline);
    padding: 10px 10px 10px;
    gap: 8px;
    overflow: hidden;
  }
  .left-sidebar.collapsed { display: none; }

  .new-conv-btn {
    width: 100%;
    height: 36px;
    padding: 0 12px;
    border-radius: var(--radius-tile);
    border: 1px solid var(--hairline);
    background: var(--bg-surface);
    color: var(--text-primary);
    font: inherit;
    font-size: 13px;
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    box-shadow: var(--shadow-card);
    transition: transform 130ms var(--ease-out), background-color 130ms ease, border-color 130ms ease;
  }
  .new-conv-btn:active { transform: scale(0.98); }
  @media (hover: hover) and (pointer: fine) {
    .new-conv-btn:hover { background: var(--bg-subtle); border-color: var(--hairline-strong); }
  }

  .agy-nav-list {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .agy-nav-item {
    width: 100%;
    height: 32px;
    padding: 0 10px;
    border-radius: var(--radius-inner);
    border: 0;
    background: transparent;
    color: var(--text-primary);
    font: inherit;
    font-size: 13px;
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 9px;
    cursor: pointer;
    text-align: left;
    transition: none; /* 0ms instant switch */
  }
  .agy-nav-item svg { color: var(--text-secondary); flex-shrink: 0; }
  .agy-nav-item:active { transform: scale(0.98); }
  .agy-nav-item.active { background: var(--bg-selected); color: var(--accent); font-weight: 600; }
  .agy-nav-item.active svg { color: var(--accent); }
  @media (hover: hover) and (pointer: fine) {
    .agy-nav-item:not(.active):hover { background: var(--bg-subtle); }
  }

  .sidebar-search-wrap {
    position: relative;
  }
  .sidebar-search {
    width: 100%;
    height: 30px;
    padding: 0 10px 0 28px;
    border-radius: var(--radius-inner);
    border: 1px solid var(--hairline);
    background: var(--bg-subtle);
    color: var(--text-primary);
    font: inherit;
    font-size: 12px;
  }
  .sidebar-search:focus { background: var(--bg-surface); border-color: var(--accent); }
  .sidebar-search-ico {
    position: absolute;
    left: 8px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-tertiary);
    pointer-events: none;
  }

  .rooms-scroll {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding-top: 2px;
  }
  .group-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 2px 8px;
    font-size: 11.5px;
    font-weight: 500;
    color: var(--text-tertiary);
  }
  .conv-item {
    position: relative;
    width: 100%;
    min-height: 32px;
    padding: 5px 8px;
    border-radius: var(--radius-inner);
    border: 0;
    background: transparent;
    color: var(--text-primary);
    font: inherit;
    font-size: 12.5px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    cursor: pointer;
    text-align: left;
    transition: none; /* 0ms instant room switch */
  }
  .conv-item:active { transform: scale(0.98); }
  .conv-item.active {
    background: var(--bg-subtle-hover);
    font-weight: 500;
  }
  @media (hover: hover) and (pointer: fine) {
    .conv-item:not(.active):hover { background: var(--bg-subtle); }
  }
  .conv-more-btn {
    width: 20px;
    height: 20px;
    border-radius: 5px;
    border: 0;
    background: transparent;
    color: var(--text-tertiary);
    display: none;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    flex-shrink: 0;
    padding: 0;
    font-size: 13px;
    line-height: 1;
  }
  @media (hover: hover) and (pointer: fine) {
    .conv-item:hover .conv-more-btn,
    .conv-item.active .conv-more-btn { display: inline-flex; }
    .conv-item:hover .conv-meta { display: none; }
    .conv-more-btn:hover { background: var(--bg-subtle-hover); color: var(--text-primary); }
  }

  /* Native macOS Context Menu (Portal z-index: 9999) */
  .ctx-menu {
    position: fixed;
    min-width: 176px;
    background: var(--bg-surface);
    backdrop-filter: blur(26px) saturate(190%);
    -webkit-backdrop-filter: blur(26px) saturate(190%);
    border: 0.5px solid var(--hairline-strong);
    border-radius: 10px;
    box-shadow: var(--shadow-popover);
    padding: 4px;
    z-index: 9999;
    transform-origin: top left;
    opacity: 1;
    transform: scale(1);
    transition: transform 140ms var(--ease-out), opacity 120ms ease-out;
  }
  @starting-style {
    .ctx-menu { opacity: 0; transform: scale(0.95); }
  }
  .ctx-item {
    width: 100%;
    border: 0;
    background: transparent;
    color: var(--text-primary);
    border-radius: 6px;
    padding: 6px 9px;
    font: inherit;
    font-size: 12.5px;
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    text-align: left;
  }
  .ctx-item:active { transform: scale(0.98); }
  .ctx-item.danger { color: var(--red); }
  @media (hover: hover) and (pointer: fine) {
    .ctx-item:hover { background: var(--accent); color: #fff; }
    .ctx-item.danger:hover { background: var(--red-dot); color: #fff; }
  }
  .ctx-sep { height: 1px; background: var(--hairline); margin: 4px 6px; }
  .conv-title {
    flex: 1;
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .conv-meta {
    font-size: 11px;
    color: var(--text-tertiary);
    font-variant-numeric: tabular-nums;
    flex-shrink: 0;
  }
  .conv-running-ico {
    color: var(--text-secondary);
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 700;
    flex-shrink: 0;
  }

  .sidebar-footer {
    flex-shrink: 0;
    padding-top: 8px;
    border-top: 1px solid var(--hairline);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
  .acct-foot-pill {
    flex: 1;
    height: 28px;
    padding: 0 9px;
    border-radius: var(--radius-inner);
    border: 1px solid var(--hairline);
    background: var(--bg-surface);
    color: var(--text-secondary);
    font: inherit;
    font-size: 11.5px;
    font-weight: 500;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
    transition: transform 130ms var(--ease-out), background-color 130ms ease;
  }
  .acct-foot-pill:active { transform: scale(0.97); }
  .acct-foot-pill.is-alert {
    background: var(--red-soft);
    color: var(--red);
    border-color: transparent;
  }

  /* ==================== CENTER PANE ==================== */
  .center-pane {
    flex: 1;
    min-width: 320px;
    display: flex;
    flex-direction: column;
    background: var(--bg-window);
    overflow: hidden;
    position: relative;
  }

  .center-subbar {
    height: 40px;
    flex-shrink: 0;
    padding: 0 16px;
    border-bottom: 1px solid var(--hairline);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .ws-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    height: 25px;
    padding: 0 9px;
    border-radius: var(--radius-tight);
    border: 1px solid var(--hairline);
    background: var(--bg-subtle);
    color: var(--text-secondary);
    font-family: var(--font-mono);
    font-size: 11px;
    cursor: pointer;
    max-width: 320px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .ws-chip:active { transform: scale(0.97); }

  .segmented {
    display: inline-flex;
    padding: 2px;
    border-radius: 8px;
    background: var(--bg-segment);
    gap: 2px;
  }
  .seg-btn {
    height: 23px;
    padding: 0 9px;
    border-radius: 6px;
    border: 0;
    background: transparent;
    color: var(--text-secondary);
    font: inherit;
    font-size: 11.5px;
    font-weight: 500;
    cursor: pointer;
    transition: none;
  }
  .seg-btn.active {
    background: var(--bg-segment-active);
    color: var(--text-primary);
    font-weight: 600;
    box-shadow: var(--shadow-seg);
  }

  /* Feed */
  .feed-scroll {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 18px 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .msg-row {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    max-width: 820px;
    width: 100%;
    margin: 0 auto;
  }
  .msg-row.is-user {
    flex-direction: row-reverse;
  }
  .msg-avatar {
    width: 30px;
    height: 30px;
    border-radius: 8px;
    object-fit: cover;
    flex-shrink: 0;
    background: var(--bg-subtle);
  }
  .msg-bubble {
    min-width: 0;
    max-width: 82%;
    padding: 10px 14px;
    border-radius: 13px;
    border: 1px solid var(--hairline);
    background: var(--bg-subtle);
    color: var(--text-primary);
    line-height: 1.55;
    font-size: 13.5px;
    overflow-wrap: anywhere;
  }
  .msg-row.is-user .msg-bubble {
    background: var(--accent);
    color: #fff;
    border-color: transparent;
  }
  .msg-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 4px;
    font-size: 11.5px;
  }
  .msg-sender { font-weight: 600; }
  .msg-time { opacity: 0.7; font-family: var(--font-mono); font-size: 10.5px; }
  .msg-body pre {
    margin: 8px 0;
    padding: 10px 12px;
    border-radius: var(--radius-inner);
    background: var(--bg-code);
    color: var(--text-primary);
    border: 1px solid var(--hairline);
    overflow-x: auto;
    font-family: var(--font-mono);
    font-size: 12px;
  }
  .msg-body code {
    font-family: var(--font-mono);
    font-size: 12px;
    padding: 1px 4px;
    border-radius: 4px;
    background: rgba(128, 128, 128, 0.14);
  }
  .msg-tag {
    display: inline-block;
    padding: 1px 6px;
    border-radius: 5px;
    font-size: 10.5px;
    font-weight: 600;
    font-family: var(--font-mono);
    margin-right: 4px;
  }
  .tag-done { background: var(--green-soft); color: var(--green); }
  .tag-blocker { background: var(--red-soft); color: var(--red); }

  /* Composer + Slash Skill Popover */
  .composer-area {
    flex-shrink: 0;
    padding: 10px 18px 14px;
    border-top: 1px solid var(--hairline);
    background: var(--bg-window);
    position: relative;
  }
  .composer-box {
    max-width: 820px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 8px 6px 14px;
    border-radius: 14px;
    border: 1px solid var(--hairline-strong);
    background: var(--bg-surface);
    box-shadow: var(--shadow-card);
  }
  .composer-box:focus-within {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px var(--focus-ring);
  }
  .composer-input {
    flex: 1;
    min-width: 0;
    border: 0;
    background: transparent;
    color: var(--text-primary);
    font: inherit;
    font-size: 13.5px;
    outline: none;
    padding: 4px 0;
  }
  /* Spacedive 1:1 Dynamic Model Picker (Fixed Portal z-index: 9999) + Cosmic Plasma & Liquid-Chrome Thinking Bar */
  .model-picker-wrap {
    position: relative;
    flex-shrink: 0;
  }
  .model-trigger {
    height: 28px;
    padding: 0 9px;
    border-radius: 999px;
    border: 1px solid var(--hairline);
    background: var(--bg-subtle);
    color: var(--text-primary);
    font: inherit;
    font-size: 11.5px;
    font-weight: 500;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    white-space: nowrap;
    transition: transform 130ms var(--ease-out), background-color 130ms ease, border-color 130ms ease;
  }
  .model-trigger:active { transform: scale(0.96); }
  @media (hover: hover) and (pointer: fine) {
    .model-trigger:hover { background: var(--bg-subtle-hover); border-color: var(--hairline-strong); }
  }
  .model-dot {
    width: 7px;
    height: 7px;
    border-radius: 999px;
    flex-shrink: 0;
    box-shadow: 0 0 6px currentColor;
  }
  .model-popover {
    position: fixed;
    width: 320px;
    max-width: calc(100vw - 24px);
    background: var(--bg-surface);
    backdrop-filter: blur(28px) saturate(190%);
    -webkit-backdrop-filter: blur(28px) saturate(190%);
    border: 0.5px solid var(--hairline-strong);
    border-radius: 14px;
    box-shadow: var(--shadow-popover);
    padding: 10px;
    z-index: 9999;
    transform-origin: bottom right;
    opacity: 1;
    transform: scale(1);
    transition: transform 160ms var(--ease-out), opacity 130ms ease-out;
  }
  @starting-style {
    .model-popover { opacity: 0; transform: scale(0.95); }
  }
  .mp-head {
    padding: 0 4px 7px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .mp-head-title {
    font-size: 10.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-tertiary);
  }
  .mp-tier-pill {
    font-size: 10px;
    font-weight: 600;
    padding: 2px 7px;
    border-radius: 999px;
    background: var(--accent-soft);
    color: var(--accent);
    text-transform: capitalize;
  }
  .mp-list { display: flex; flex-direction: column; gap: 2px; }
  .mp-sec-lbl {
    font-size: 10px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-tertiary);
    padding: 6px 6px 3px;
  }
  .mp-item {
    width: 100%;
    border: 0;
    background: transparent;
    color: var(--text-primary);
    border-radius: 8px;
    padding: 7px 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    text-align: left;
    cursor: pointer;
    font: inherit;
    transition: background-color 120ms ease;
  }
  .mp-item:active { transform: scale(0.98); }
  .mp-item.active { background: var(--bg-selected); }
  @media (hover: hover) and (pointer: fine) {
    .mp-item:not(.active):hover { background: var(--bg-subtle); }
  }
  .mp-item-left { display: flex; align-items: center; gap: 7px; min-width: 0; }
  .mp-check-slot { width: 14px; font-size: 12px; font-weight: 700; color: var(--accent); text-align: center; flex-shrink: 0; }
  .mp-name { font-size: 12.5px; font-weight: 500; }
  .mp-item.active .mp-name { font-weight: 600; }
  .mp-tag { font-size: 11px; color: var(--text-tertiary); flex-shrink: 0; }
  .mp-divider { height: 1px; background: var(--hairline); margin: 8px 2px; }

  /* === 1:1 Spacedive Cosmic Plasma & Liquid-Chrome Thinking Level Bar === */
  .thinking-bar-block {
    padding: 8px 9px 7px;
    border-radius: 10px;
    background: rgba(15, 23, 42, 0.042);
    border: 0.5px solid rgba(0, 0, 0, 0.09);
    box-shadow: inset 0 0.5px 0 rgba(255, 255, 255, 0.75);
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  html[data-theme="dark"] .thinking-bar-block {
    background: rgba(14, 16, 22, 0.72);
    border-color: rgba(255, 255, 255, 0.10);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06), 0 2px 10px rgba(0, 0, 0, 0.28);
  }
  .thinking-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    font-size: 11px;
    font-weight: 600;
  }
  .thinking-level-label {
    font-size: 11px;
    font-weight: 650;
    color: #0284C7;
    transition: color 160ms var(--ease-out);
  }
  .thinking-level-label[data-tier="minimal"] { color: #0284C7; }
  .thinking-level-label[data-tier="low"]     { color: #2563EB; }
  .thinking-level-label[data-tier="medium"]  { color: #4F46E5; }
  .thinking-level-label[data-tier="high"]    { color: #7C3AED; }
  .thinking-level-label[data-tier="xhigh"]   { color: #9333EA; }
  .thinking-level-label[data-tier="auto"]    { color: #475569; }
  html[data-theme="dark"] .thinking-level-label[data-tier="minimal"] { color: #38BDF8; }
  html[data-theme="dark"] .thinking-level-label[data-tier="low"]     { color: #60A5FA; }
  html[data-theme="dark"] .thinking-level-label[data-tier="medium"]  { color: #818CF8; }
  html[data-theme="dark"] .thinking-level-label[data-tier="high"]    { color: #A78BFA; }
  html[data-theme="dark"] .thinking-level-label[data-tier="xhigh"]   { color: #C084FC; text-shadow: 0 0 10px rgba(192, 132, 252, 0.55); }
  html[data-theme="dark"] .thinking-level-label[data-tier="auto"]    { color: #E2E8F0; }

  .thinking-slider-shell {
    position: relative;
    height: 22px;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.09);
    border: 0.5px solid rgba(15, 23, 42, 0.12);
    box-shadow: inset 0 1.5px 3px rgba(15, 23, 42, 0.14), 0 0.5px 0 rgba(255, 255, 255, 0.72);
    overflow: hidden;
    cursor: pointer;
    touch-action: none;
    user-select: none;
  }
  html[data-theme="dark"] .thinking-slider-shell {
    background: rgba(8, 10, 16, 0.85);
    border-color: rgba(148, 163, 184, 0.20);
    box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.75), 0 0 0 0.5px rgba(255, 255, 255, 0.04);
  }
  .thinking-slider-shell.is-auto { cursor: default; }

  .thinking-plasma-fill {
    position: absolute;
    top: 0; bottom: 0; left: 0; width: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #0369A1 0%, #0EA5E9 35%, #38BDF8 65%, #0EA5E9 100%);
    background-size: 220% 100%;
    box-shadow: inset 0 1px 1.5px rgba(255,255,255,0.45), inset 0 -1.5px 3px rgba(0,0,0,0.25), 0 0 12px rgba(56,189,248,0.45);
    transform-origin: left center;
    transform: scaleX(0.5);
    transition: transform 180ms var(--ease-out), box-shadow 180ms var(--ease-out);
    overflow: hidden;
    animation: plasmaFlow 4.2s ease-in-out infinite alternate;
  }
  .thinking-plasma-fill[data-tier="low"] {
    background: linear-gradient(90deg, #1E3A8A 0%, #2563EB 36%, #60A5FA 68%, #1D4ED8 100%);
    background-size: 220% 100%;
    box-shadow: inset 0 1px 1.5px rgba(255,255,255,0.45), 0 0 14px rgba(59,130,246,0.52);
  }
  .thinking-plasma-fill[data-tier="medium"] {
    background: linear-gradient(90deg, #312E81 0%, #4F46E5 35%, #818CF8 66%, #4338CA 100%);
    background-size: 220% 100%;
    box-shadow: inset 0 1px 1.5px rgba(255,255,255,0.45), 0 0 15px rgba(99,102,241,0.55);
  }
  .thinking-plasma-fill[data-tier="high"] {
    background: linear-gradient(90deg, #2E1065 0%, #6D28D9 28%, #A855F7 56%, #D8B4FE 76%, #7C3AED 100%);
    background-size: 240% 100%;
    box-shadow: inset 0 1px 2px rgba(255,255,255,0.55), inset 0 -1.5px 3px rgba(30,10,60,0.45), 0 0 20px rgba(168,85,247,0.78);
    animation-duration: 2.8s;
  }
  @keyframes plasmaFlow {
    0%   { background-position: 0% 50%; }
    100% { background-position: 100% 50%; }
  }

  /* Sculpted Liquid-Chrome Metallic Bar for Auto Mode */
  .thinking-plasma-fill[data-tier="auto"] {
    transform: scaleX(1) !important;
    background:
      linear-gradient(122deg, rgba(255,255,255,0.92) 0%, rgba(203,213,225,0.45) 14%, rgba(30,41,59,0.55) 26%, rgba(248,250,252,0.95) 39%, rgba(100,116,139,0.52) 52%, rgba(241,245,249,0.94) 68%, rgba(51,65,85,0.50) 80%, rgba(255,255,255,0.90) 93%, rgba(71,85,105,0.68) 100%),
      linear-gradient(180deg, #F8FAFC 0%, #CBD5E1 42%, #475569 52%, #94A3B8 82%, #E2E8F0 100%);
    background-size: 100% 100%;
    box-shadow: inset 0 1.5px 2px rgba(255,255,255,0.92), inset 0 -2px 4px rgba(15,23,42,0.55), 0 0 12px rgba(226,232,240,0.35);
    animation: none;
  }
  .thinking-chrome-sheen {
    position: absolute;
    top: -4px; bottom: -4px; left: -38%; width: 34%;
    background: linear-gradient(108deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.25) 35%, rgba(255,255,255,0.88) 50%, rgba(224,242,254,0.30) 65%, rgba(255,255,255,0) 100%);
    pointer-events: none;
    opacity: 0;
  }
  .thinking-plasma-fill[data-tier="auto"] .thinking-chrome-sheen {
    opacity: 1;
    animation: chromeSweep 3.4s cubic-bezier(0.25, 0.8, 0.25, 1) infinite;
  }
  @keyframes chromeSweep {
    0%   { transform: translateX(0); opacity: 0; }
    12%  { opacity: 1; }
    55%  { transform: translateX(460%); opacity: 1; }
    68%  { transform: translateX(520%); opacity: 0; }
    100% { transform: translateX(520%); opacity: 0; }
  }

  /* Dual-Layer Parallax Twinkling Stardust */
  .thinking-stardust, .thinking-stardust::after {
    position: absolute;
    inset: 0 -24px;
    pointer-events: none;
  }
  .thinking-stardust {
    background-image:
      radial-gradient(1.4px 1.4px at 7% 36%, rgba(255,255,255,0.96), transparent),
      radial-gradient(1.7px 1.7px at 15% 68%, rgba(224,242,254,0.92), transparent),
      radial-gradient(1.2px 1.2px at 24% 26%, rgba(255,255,255,0.88), transparent),
      radial-gradient(1.9px 1.9px at 34% 58%, rgba(255,255,255,0.98), transparent),
      radial-gradient(1.3px 1.3px at 45% 32%, rgba(233,213,255,0.92), transparent),
      radial-gradient(1.6px 1.6px at 56% 72%, rgba(255,255,255,0.94), transparent),
      radial-gradient(2.0px 2.0px at 66% 38%, rgba(255,255,255,0.98), transparent),
      radial-gradient(1.3px 1.3px at 76% 64%, rgba(245,208,254,0.90), transparent),
      radial-gradient(1.7px 1.7px at 85% 30%, rgba(255,255,255,0.96), transparent),
      radial-gradient(1.4px 1.4px at 93% 62%, rgba(255,255,255,0.92), transparent);
    opacity: 0.92;
    animation: stardustDriftA 3.8s ease-in-out infinite alternate;
  }
  .thinking-stardust::after {
    content: "";
    background-image:
      radial-gradient(1.1px 1.1px at 11% 52%, rgba(255,255,255,0.95), transparent),
      radial-gradient(1.5px 1.5px at 21% 74%, rgba(216,180,254,0.95), transparent),
      radial-gradient(1.8px 1.8px at 39% 24%, rgba(255,255,255,0.98), transparent),
      radial-gradient(1.2px 1.2px at 49% 60%, rgba(224,242,254,0.92), transparent),
      radial-gradient(1.6px 1.6px at 62% 26%, rgba(255,255,255,0.95), transparent),
      radial-gradient(1.4px 1.4px at 73% 70%, rgba(233,213,255,0.94), transparent),
      radial-gradient(1.8px 1.8px at 82% 46%, rgba(255,255,255,0.98), transparent),
      radial-gradient(1.1px 1.1px at 90% 24%, rgba(255,255,255,0.90), transparent);
    opacity: 0.78;
    animation: stardustDriftB 2.7s ease-in-out infinite alternate;
  }
  .thinking-plasma-fill[data-tier="auto"] .thinking-stardust,
  .thinking-plasma-fill[data-tier="auto"] .thinking-stardust::after {
    opacity: 0;
    animation: none;
  }
  @keyframes stardustDriftA {
    0%   { opacity: 0.58; transform: translateX(-8px) translateY(0.5px); }
    50%  { opacity: 1.0;  transform: translateX(2px) translateY(-0.5px); }
    100% { opacity: 0.72; transform: translateX(10px) translateY(0.5px); }
  }
  @keyframes stardustDriftB {
    0%   { opacity: 0.96; transform: translateX(9px) translateY(-0.5px); }
    50%  { opacity: 0.42; transform: translateX(0px) translateY(0.5px); }
    100% { opacity: 0.94; transform: translateX(-9px) translateY(-0.5px); }
  }

  .thinking-glass-gloss {
    position: absolute;
    top: 1px; left: 6px; right: 6px; height: 6px;
    border-radius: 999px;
    background: linear-gradient(180deg, rgba(255,255,255,0.42) 0%, rgba(255,255,255,0) 100%);
    pointer-events: none;
    z-index: 3;
  }
  .thinking-auto-lock {
    position: absolute;
    right: 6px; top: 50%; transform: translateY(-50%);
    width: 14px; height: 14px;
    display: none;
    align-items: center; justify-content: center;
    color: rgba(15, 23, 42, 0.72);
    z-index: 4;
    pointer-events: none;
  }
  .thinking-slider-shell.is-auto .thinking-auto-lock { display: inline-flex; }

  .thinking-orb-thumb {
    --orb-glow: rgba(147, 51, 234, 0.84);
    --orb-x: 11px;
    position: absolute;
    top: 50%; left: 0;
    width: 18px; height: 18px;
    border-radius: 50%;
    background: radial-gradient(circle at 38% 34%, #FFFFFF 0%, #F8FAFC 68%, #E2E8F0 100%);
    box-shadow: 0 0 10px rgba(255,255,255,0.95), 0 0 18px var(--orb-glow), 0 1px 3px rgba(15,23,42,0.35);
    transform: translate3d(calc(var(--orb-x) - 9px), -50%, 0);
    pointer-events: none;
    z-index: 4;
    transition: transform 180ms var(--ease-out), opacity 140ms var(--ease-out), box-shadow 180ms var(--ease-out);
    animation: orbBreathe 2.4s ease-in-out infinite alternate;
  }
  .thinking-orb-thumb[data-tier="low"]    { --orb-glow: rgba(59, 130, 246, 0.76); }
  .thinking-orb-thumb[data-tier="medium"] { --orb-glow: rgba(99, 102, 241, 0.80); }
  .thinking-orb-thumb[data-tier="high"]   { --orb-glow: rgba(168, 85, 247, 0.92); }
  @keyframes orbBreathe {
    0%   { box-shadow: 0 0 8px rgba(255,255,255,0.90), 0 0 14px var(--orb-glow), 0 1px 3px rgba(15,23,42,0.32); }
    100% { box-shadow: 0 0 13px rgba(255,255,255,1.0), 0 0 24px var(--orb-glow), 0 1px 3px rgba(15,23,42,0.32); }
  }
  .thinking-orb-burst {
    position: absolute;
    inset: -2px; border-radius: 50%;
    border: 1.5px solid rgba(255,255,255,0.9);
    opacity: 0; transform: scale(0.95); pointer-events: none;
  }
  .thinking-orb-thumb.burst .thinking-orb-burst { animation: orbRipple 260ms var(--ease-out) forwards; }
  @keyframes orbRipple {
    0%   { opacity: 0.85; transform: scale(0.95); }
    100% { opacity: 0;    transform: scale(1.9); }
  }
  .thinking-slider-shell.is-auto .thinking-orb-thumb { opacity: 0; animation: none; }
  .thinking-slider-shell:active:not(.is-auto) .thinking-orb-thumb { transform: translate3d(calc(var(--orb-x) - 9px), -50%, 0) scale(1.09); }

  .thinking-stops-row {
    display: flex; align-items: center; justify-content: space-between;
    gap: 2px; padding: 0 2px;
  }
  .thinking-stop-btn {
    flex: 1; border: none; background: transparent; padding: 1px 2px;
    border-radius: 5px; font: inherit; font-size: 10.5px; font-weight: 500;
    color: var(--text-secondary); cursor: pointer; text-align: center;
    transition: color 130ms var(--ease-out);
  }
  .thinking-stop-btn:first-child { text-align: left; }
  .thinking-stop-btn:last-child  { text-align: right; }
  .thinking-stop-btn.active { color: var(--text-primary); font-weight: 650; }
  .thinking-auto-note { width: 100%; text-align: center; font-size: 10.5px; color: var(--text-secondary); }
  .send-btn {
    width: 30px;
    height: 30px;
    border-radius: 999px;
    border: 0;
    background: var(--accent);
    color: #fff;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    flex-shrink: 0;
    transition: transform 130ms var(--ease-out), background-color 130ms ease;
  }
  .send-btn:active { transform: scale(0.95); }
  @media (hover: hover) and (pointer: fine) {
    .send-btn:hover { background: var(--accent-hover); }
  }

  .slash-popover {
    position: absolute;
    left: 20px;
    bottom: calc(100% + 6px);
    width: min(420px, calc(100% - 40px));
    max-height: 240px;
    overflow-y: auto;
    background: var(--bg-surface);
    border: 1px solid var(--hairline-strong);
    border-radius: var(--radius-card);
    box-shadow: var(--shadow-popover);
    padding: 6px;
    z-index: 40;
    transform-origin: bottom left;
    transition: transform 150ms var(--ease-out), opacity 130ms ease-out;
  }
  .slash-item {
    width: 100%;
    text-align: left;
    padding: 7px 9px;
    border-radius: var(--radius-inner);
    border: 0;
    background: transparent;
    color: var(--text-primary);
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 2px;
    font: inherit;
  }
  @media (hover: hover) and (pointer: fine) {
    .slash-item:hover { background: var(--bg-subtle); }
  }
  .slash-name { font-family: var(--font-mono); font-size: 12px; font-weight: 600; color: var(--accent); }
  .slash-desc { font-size: 11.5px; color: var(--text-secondary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

  /* Center Secondary Views (Plugins/Skills, Automations, Accounts) */
  .view-panel {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 20px 24px 30px;
  }
  .view-inner {
    max-width: 860px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .view-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
  }
  .view-head h2 { margin: 0; font-size: 18px; font-weight: 600; letter-spacing: -0.02em; }
  .card {
    background: var(--bg-surface);
    border: 1px solid var(--hairline);
    border-radius: var(--radius-card);
    box-shadow: var(--shadow-card);
    padding: 14px 16px;
  }
  .list-col { display: flex; flex-direction: column; gap: 8px; }
  .item-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 10px 12px;
    border-radius: var(--radius-tile);
    border: 1px solid var(--hairline);
    background: var(--bg-subtle);
  }
  .item-main { flex: 1; min-width: 0; }
  .item-title { font-weight: 600; font-size: 13px; }
  .item-sub { font-size: 11.5px; color: var(--text-secondary); margin-top: 2px; overflow-wrap: anywhere; }

  /* ==================== RESIZER & RIGHT WORKBENCH ==================== */
  .resizer {
    width: 4px;
    cursor: col-resize;
    background: transparent;
    flex-shrink: 0;
    transition: background-color 140ms ease;
  }
  .resizer.hidden { display: none !important; }
  @media (hover: hover) and (pointer: fine) {
    .resizer:hover, .resizer.dragging { background: var(--accent); }
  }

  .right-workbench {
    width: var(--right-w);
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    background: var(--bg-sidebar);
    border-left: 1px solid var(--hairline);
    overflow: hidden;
  }
  .right-workbench.collapsed { display: none; }

  .wb-tabs {
    height: 40px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    gap: 2px;
    padding: 0 8px;
    border-bottom: 1px solid var(--hairline);
    overflow-x: auto;
    scrollbar-width: none;
  }
  .wb-tabs::-webkit-scrollbar { display: none; }
  .wb-tab {
    height: 27px;
    padding: 0 7px;
    border-radius: var(--radius-tight);
    border: 0;
    background: transparent;
    color: var(--text-secondary);
    font: inherit;
    font-size: 11px;
    font-weight: 500;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    cursor: pointer;
    white-space: nowrap;
    transition: none; /* 0ms instant tab switch */
  }
  .wb-tab:active { transform: scale(0.97); }
  .wb-tab.active {
    background: var(--bg-selected);
    color: var(--accent);
    font-weight: 600;
  }
  @media (hover: hover) and (pointer: fine) {
    .wb-tab:not(.active):hover { background: var(--bg-subtle); color: var(--text-primary); }
  }
  .wb-badge {
    font-size: 10px;
    font-family: var(--font-mono);
    padding: 0 5px;
    border-radius: 999px;
    background: var(--bg-subtle-hover);
    color: var(--text-secondary);
  }
  .wb-tab.active .wb-badge { background: var(--accent-soft); color: var(--accent); }

  .wb-body {
    flex: 1;
    min-height: 0;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  .wb-pane {
    flex: 1;
    min-height: 0;
    display: none;
    flex-direction: column;
    overflow: hidden;
  }
  .wb-pane.active { display: flex; }

  .wb-toolbar {
    padding: 8px 10px;
    border-bottom: 1px solid var(--hairline);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    flex-shrink: 0;
  }
  .wb-scroll {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  /* Diff & Code Viewer */
  .diff-file-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    padding: 6px 8px;
    border-radius: var(--radius-tight);
    border: 1px solid var(--hairline);
    background: var(--bg-surface);
    cursor: pointer;
    font-size: 12px;
  }
  .diff-file-row.active { border-color: var(--accent); background: var(--bg-selected); }
  .diff-code {
    font-family: var(--font-mono);
    font-size: 11.5px;
    line-height: 1.45;
    background: var(--bg-code);
    border: 1px solid var(--hairline);
    border-radius: var(--radius-inner);
    padding: 8px 0;
    overflow: auto;
    max-height: 50vh;
  }
  .diff-line { padding: 0 10px; white-space: pre; }
  .diff-line.add { background: var(--diff-add-bg); color: var(--diff-add-ink); }
  .diff-line.del { background: var(--diff-del-bg); color: var(--diff-del-ink); }
  .diff-line.hunk { background: var(--diff-hunk-bg); color: var(--accent); font-weight: 600; }

  .file-row {
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 5px 8px;
    border-radius: var(--radius-tight);
    cursor: pointer;
    font-size: 12px;
    border: 0;
    background: transparent;
    color: var(--text-primary);
    width: 100%;
    text-align: left;
  }
  @media (hover: hover) and (pointer: fine) {
    .file-row:hover { background: var(--bg-subtle); }
  }
  .code-viewer {
    font-family: var(--font-mono);
    font-size: 11.5px;
    line-height: 1.5;
    background: var(--bg-code);
    border: 1px solid var(--hairline);
    border-radius: var(--radius-inner);
    padding: 10px;
    overflow: auto;
    white-space: pre;
    margin: 0;
    flex: 1;
  }

  /* Terminal */
  .term-out {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 10px;
    font-family: var(--font-mono);
    font-size: 11.5px;
    line-height: 1.5;
    background: var(--bg-code);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .term-block {
    border: 1px solid var(--hairline);
    border-radius: var(--radius-inner);
    background: var(--bg-surface);
    overflow: hidden;
  }
  .term-block-head {
    padding: 5px 9px;
    border-bottom: 1px solid var(--hairline);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    font-size: 11px;
  }
  .term-block pre {
    margin: 0;
    padding: 8px 9px;
    white-space: pre-wrap;
    word-break: break-word;
    max-height: 220px;
    overflow-y: auto;
  }
  .term-input-bar {
    padding: 8px;
    border-top: 1px solid var(--hairline);
    display: flex;
    gap: 6px;
    background: var(--bg-surface);
  }
  .term-input {
    flex: 1;
    height: 30px;
    padding: 0 9px;
    border-radius: var(--radius-tight);
    border: 1px solid var(--hairline-strong);
    background: var(--bg-code);
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-size: 12px;
  }

  /* Embedded Browser */
  .browser-bar {
    padding: 6px 8px;
    border-bottom: 1px solid var(--hairline);
    display: flex;
    align-items: center;
    gap: 4px;
    background: var(--bg-surface);
    flex-shrink: 0;
  }
  .browser-url {
    flex: 1;
    height: 27px;
    padding: 0 9px;
    border-radius: var(--radius-tight);
    border: 1px solid var(--hairline);
    background: var(--bg-subtle);
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-size: 11.5px;
    min-width: 0;
  }
  .browser-stage {
    flex: 1;
    min-height: 0;
    position: relative;
    overflow: hidden;
    background: var(--bg-surface);
  }
  .browser-stage webview,
  .browser-stage iframe {
    width: 100%;
    height: 100%;
    border: 0;
    display: flex;
  }

  /* Forms & Modal */
  .field-input {
    width: 100%;
    height: 32px;
    padding: 0 10px;
    border-radius: var(--radius-inner);
    border: 1px solid var(--hairline-strong);
    background: var(--bg-surface);
    color: var(--text-primary);
    font: inherit;
    font-size: 12.5px;
  }
  .empty-state {
    padding: 20px 14px;
    text-align: center;
    color: var(--text-tertiary);
    font-size: 12px;
    border: 1px dashed var(--hairline-strong);
    border-radius: var(--radius-tile);
  }

  .modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 90;
    background: rgba(0, 0, 0, 0.35);
    backdrop-filter: blur(6px);
    display: grid;
    place-items: center;
    padding: 16px;
  }
  .modal-card {
    width: min(560px, 100%);
    max-height: 82vh;
    background: var(--bg-surface);
    border: 0.5px solid var(--hairline-strong);
    border-radius: var(--radius-window);
    box-shadow: var(--shadow-popover);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    transform-origin: center;
    transition: transform 180ms var(--ease-out), opacity 150ms ease-out;
  }
  @starting-style {
    .modal-card { opacity: 0; transform: scale(0.95); }
  }
  .modal-head {
    padding: 12px 16px;
    border-bottom: 1px solid var(--hairline);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .modal-body {
    padding: 14px 16px;
    overflow-y: auto;
    font-size: 12.5px;
  }
  .modal-body pre {
    margin: 0;
    white-space: pre-wrap;
    font-family: var(--font-mono);
    font-size: 11.5px;
    background: var(--bg-code);
    padding: 10px;
    border-radius: var(--radius-inner);
  }

  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; }
  }
</style>
</head>
<body>
<div class="shell">
  <!-- TOP TITLEBAR -->
  <header class="titlebar">
    <div class="tb-left">
      <div class="traffic-lights">
        <button class="tl-dot tl-red" id="tlClose" title="Tutup"></button>
        <button class="tl-dot tl-yellow" id="tlMin" title="Perkecil"></button>
        <button class="tl-dot tl-green" id="tlMax" title="Perbesar"></button>
      </div>
      <button class="icon-btn" id="toggleLeftBtn" title="Toggle Sidebar (Ctrl+B)">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="3" y="4" width="18" height="16" rx="2.5"/><line x1="9" y1="4" x2="9" y2="20"/></svg>
      </button>
      <button class="icon-btn" id="histBackBtn" title="Kembali (Alt+←)" disabled>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><polyline points="15 18 9 12 15 6"/></svg>
      </button>
      <button class="icon-btn" id="histFwdBtn" title="Maju (Alt+→)" disabled>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><polyline points="9 18 15 12 9 6"/></svg>
      </button>
      <button class="icon-btn" id="focusSearchBtn" title="Cari percakapan (Ctrl+K)">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
      </button>
    </div>

    <div class="tb-center" id="activeHeaderTitle">Gemini Swarm Board</div>

    <div class="tb-right">
      <button class="pill-btn" id="omniStatusBtn" title="Status Web2API & Akun">
        <span class="status-dot" id="omniDot"></span>
        <span id="omniStatusLabel">Web2API</span>
      </button>
      <button class="icon-btn active" id="toggleRightBtn" title="Toggle Right Workbench (Ctrl+Shift+B)">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="3" y="4" width="18" height="16" rx="2.5"/><line x1="15" y1="4" x2="15" y2="20"/></svg>
      </button>
      <button class="icon-btn" id="shortcutsHelpBtn" title="Keyboard Shortcuts (Ctrl+/)">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><rect x="2" y="5" width="20" height="14" rx="2.5"/><line x1="6" y1="9" x2="6.01" y2="9"/><line x1="10" y1="9" x2="10.01" y2="9"/><line x1="14" y1="9" x2="14.01" y2="9"/><line x1="18" y1="9" x2="18.01" y2="9"/><line x1="8" y1="15" x2="16" y2="15"/></svg>
      </button>
      <button class="icon-btn" id="themeBtn" title="Ganti Tema (Ctrl+Shift+D)">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
      </button>
      <button class="icon-btn" id="openAdminBtn" title="Buka Gemini Omni Admin (:8768)">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
      </button>
    </div>
  </header>

  <!-- 3-PANEL AGY WORKSPACE -->
  <div class="body-grid">
    <!-- LEFT SIDEBAR -->
    <aside class="left-sidebar" id="leftSidebar">
      <button class="new-conv-btn" id="newConvBtn">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
        <span>New Conversation</span>
      </button>

      <nav class="agy-nav-list">
        <button class="agy-nav-item" data-center-view="automations">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/></svg>
          <span>Automations</span>
        </button>
        <button class="agy-nav-item" data-center-view="plugins">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><line x1="17.5" y1="14" x2="17.5" y2="21"/><line x1="14" y1="17.5" x2="21" y2="17.5"/></svg>
          <span>Plugins &amp; Skills</span>
        </button>
        <button class="agy-nav-item" data-center-view="accounts">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
          <span>Web2API Accounts</span>
        </button>
      </nav>

      <div class="sidebar-search-wrap hidden" id="searchWrap">
        <svg class="sidebar-search-ico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <input class="sidebar-search" id="roomFilterInput" placeholder="Cari percakapan..." />
      </div>

      <div class="rooms-scroll" id="roomsScroll">
        <div id="pinnedGroup" class="hidden">
          <div class="group-head"><span>Pinned</span></div>
          <div id="pinnedList"></div>
        </div>
        <div id="runningGroup" class="hidden">
          <div class="group-head"><span>Running</span></div>
          <div id="runningList"></div>
        </div>
        <div id="idleGroup">
          <div class="group-head">
            <span>Idle</span>
            <button class="icon-btn" id="toggleArchivedBtn" title="Tampilkan Arsip" style="width:20px;height:20px;">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="21 8 21 21 3 21 3 8"/><rect x="1" y="3" width="22" height="5"/></svg>
            </button>
          </div>
          <div id="idleList"></div>
        </div>
      </div>

      <div class="sidebar-footer">
        <button class="acct-foot-pill" id="acctFooterBtn">
          <span class="status-dot ok" id="acctFootDot"></span>
          <span id="acctFootText">Memeriksa akun...</span>
        </button>
      </div>
    </aside>

    <!-- CENTER PANE -->
    <main class="center-pane">
      <!-- VIEW 1: CONVERSATION -->
      <div id="viewConversation" style="display:flex;flex-direction:column;flex:1;min-height:0;">
        <div class="center-subbar">
          <button class="ws-chip" id="pickWorkspaceBtn" title="Pilih folder workspace proyek untuk Review, Files & Terminal">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>
            <span id="workspaceLabel">Pilih Workspace...</span>
          </button>
          <div style="display:flex;align-items:center;gap:8px;">
            <div class="segmented" id="channelSeg">
              <button class="seg-btn active" data-ch="main">#main</button>
              <button class="seg-btn" data-ch="*">All</button>
            </div>
            <button class="icon-btn" id="archiveRoomBtn" title="Arsipkan room">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="21 8 21 21 3 21 3 8"/><rect x="1" y="3" width="22" height="5"/></svg>
            </button>
          </div>
        </div>

        <div class="feed-scroll" id="feedScroll">
          <div class="empty-state">Pilih percakapan atau klik <b>+ New Conversation</b> untuk mulai.</div>
        </div>

        <div class="composer-area">
          <div class="slash-popover hidden" id="slashPopover"></div>
          <form class="composer-box" id="composerForm">
            <input class="composer-input" id="composerInput" placeholder="Tulis pesan, tugas Swarm, atau ketik / untuk panggil skill..." autocomplete="off" />
            <div class="model-picker-wrap" id="modelPickerWrap">
              <button type="button" class="model-trigger" id="modelTriggerBtn" aria-haspopup="true" aria-expanded="false">
                <span class="model-dot" id="modelTriggerDot" style="background:#007AFF;color:#007AFF;"></span>
                <span id="modelTriggerLabel">Gemini Helium</span>
                <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><polyline points="6 9 12 15 18 9"/></svg>
              </button>
            </div>
            <button class="send-btn" type="submit" title="Kirim">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/></svg>
            </button>
          </form>
        </div>
      </div>

      <!-- VIEW 2: PLUGINS & SKILLS -->
      <div id="viewPlugins" class="view-panel hidden">
        <div class="view-inner">
          <div class="view-head">
            <h2>Plugins &amp; Skills (FTS5)</h2>
            <div style="display:flex;gap:8px;align-items:center;">
              <div class="segmented" id="pluginTabSeg">
                <button class="seg-btn active" data-ptab="plugins">Plugins</button>
                <button class="seg-btn" data-ptab="skills">Skills (FTS5)</button>
              </div>
              <button class="pill-btn primary" id="syncPluginsSkillsBtn">Sync</button>
            </div>
          </div>
          <div id="pluginsSubView" class="list-col"></div>
          <div id="skillsSubView" class="hidden" style="display:flex;flex-direction:column;gap:10px;">
            <input class="field-input" id="skillSearchInput" placeholder="Cari skill FTS5 (mis. emil-design-eng, rust-anything, debugging)..." />
            <div id="skillsList" class="list-col"></div>
          </div>
        </div>
      </div>

      <!-- VIEW 3: AUTOMATIONS -->
      <div id="viewAutomations" class="view-panel hidden">
        <div class="view-inner">
          <div class="view-head">
            <h2>Automations</h2>
          </div>
          <form class="card" id="autoForm" style="display:grid;grid-template-columns:1fr 120px;gap:8px;">
            <input class="field-input" id="autoName" placeholder="Nama jadwal (mis. Audit harian repo)" required />
            <input class="field-input" id="autoInterval" type="number" min="1" max="10080" value="60" title="Interval (menit)" />
            <input class="field-input" id="autoPrompt" placeholder="Prompt otomatis yang akan dikirim ke room aktif..." style="grid-column:1/-1;" required />
            <div style="grid-column:1/-1;display:flex;justify-content:flex-end;">
              <button class="pill-btn primary" type="submit">+ Tambah Automation</button>
            </div>
          </form>
          <div id="automationsList" class="list-col"></div>
        </div>
      </div>

      <!-- VIEW 4: WEB2API ACCOUNTS -->
      <div id="viewAccounts" class="view-panel hidden">
        <div class="view-inner">
          <div class="view-head">
            <h2>Web2API Accounts (Gemini Omni)</h2>
            <div style="display:flex;gap:6px;">
              <button class="pill-btn" id="refreshAccountsBtn">Segarkan</button>
              <button class="pill-btn primary" id="openOmniBrowserBtn">Buka Admin di Panel Browser</button>
            </div>
          </div>
          <div id="accountsViewList" class="list-col"></div>
        </div>
      </div>
    </main>

    <!-- RESIZER -->
    <div class="resizer" id="wbResizer"></div>

    <!-- RIGHT WORKBENCH PANEL (6 TABS ALA AGY) -->
    <aside class="right-workbench" id="rightWorkbench">
      <div class="wb-tabs" id="wbTabs">
        <button class="wb-tab active" data-wbtab="review">Review <span class="wb-badge" id="badgeReview">0</span></button>
        <button class="wb-tab" data-wbtab="files">Files</button>
        <button class="wb-tab" data-wbtab="subagents">Agents <span class="wb-badge" id="badgeAgents">0</span></button>
        <button class="wb-tab" data-wbtab="tasks">Tasks <span class="wb-badge" id="badgeTasks">0</span></button>
        <button class="wb-tab" data-wbtab="terminal">Terminal</button>
        <button class="wb-tab" data-wbtab="browser">Browser</button>
      </div>

      <div class="wb-body">
        <!-- TAB 1: REVIEW (GIT DIFF) -->
        <section class="wb-pane active" id="wb-review">
          <div class="wb-toolbar">
            <span class="mono muted" id="gitBranchLabel" style="font-size:11px;">git: -</span>
            <button class="pill-btn" id="refreshReviewBtn">Refresh Diff</button>
          </div>
          <div class="wb-scroll">
            <div id="reviewFilesList" class="list-col"></div>
            <div id="reviewDiffBox"></div>
          </div>
        </section>

        <!-- TAB 2: FILES -->
        <section class="wb-pane" id="wb-files">
          <div class="wb-toolbar">
            <span class="mono muted" id="filesCwdLabel" style="font-size:11px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">/</span>
            <div style="display:flex;gap:4px;">
              <button class="pill-btn" id="filesUpBtn">..</button>
              <button class="pill-btn" id="refreshFilesBtn">↻</button>
            </div>
          </div>
          <div class="wb-scroll" id="filesTreeList" style="flex:0 0 42%;border-bottom:1px solid var(--hairline);"></div>
          <div style="flex:1;min-height:0;display:flex;flex-direction:column;padding:8px;gap:6px;">
            <div class="mono muted" id="filePreviewPath" style="font-size:11px;">Pilih file untuk preview</div>
            <pre class="code-viewer" id="filePreviewContent"></pre>
          </div>
        </section>

        <!-- TAB 3: SUBAGENTS -->
        <section class="wb-pane" id="wb-subagents">
          <div class="wb-toolbar">
            <span style="font-size:11.5px;font-weight:600;">Workers (Web2API)</span>
            <button class="pill-btn primary" id="spawnWorkerToggleBtn">+ Spawn</button>
          </div>
          <div class="wb-scroll">
            <form id="spawnWorkerForm" class="card hidden" style="display:flex;flex-direction:column;gap:6px;">
              <input class="field-input" id="spawnName" placeholder="Nama worker (mis. researcher, writer)" required />
              <input class="field-input" id="spawnRole" placeholder="Peran singkat (mis. Code Reviewer)" />
              <button class="pill-btn primary" type="submit">Jalankan Worker</button>
            </form>
            <div id="subagentsList" class="list-col"></div>
            <div style="margin-top:8px;font-size:11px;font-weight:600;color:var(--text-tertiary);text-transform:uppercase;">Active File Locks</div>
            <div id="locksList" class="list-col"></div>
          </div>
        </section>

        <!-- TAB 4: BACKGROUND TASKS -->
        <section class="wb-pane" id="wb-tasks">
          <div class="wb-toolbar">
            <span style="font-size:11.5px;font-weight:600;">Background Jobs &amp; Undo</span>
            <button class="pill-btn" id="refreshTasksBtn">Refresh</button>
          </div>
          <div class="wb-scroll" id="tasksList"></div>
        </section>

        <!-- TAB 5: TERMINAL -->
        <section class="wb-pane" id="wb-terminal">
          <div class="wb-toolbar">
            <span class="mono muted" id="termCwdLabel" style="font-size:11px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">PowerShell</span>
            <button class="pill-btn" id="refreshTermBtn">Refresh</button>
          </div>
          <div class="term-out" id="termOut">
            <div class="empty-state">Jalankan perintah PowerShell di bawah untuk melihat output langsung di workspace.</div>
          </div>
          <form class="term-input-bar" id="termForm">
            <input class="term-input" id="termInput" placeholder="> git status / cargo test / dir ..." autocomplete="off" />
            <button class="pill-btn primary" type="submit">Run</button>
          </form>
        </section>

        <!-- TAB 6: EMBEDDED BROWSER -->
        <section class="wb-pane" id="wb-browser">
          <div class="browser-bar">
            <button class="icon-btn" id="brBackBtn" title="Back">←</button>
            <button class="icon-btn" id="brFwdBtn" title="Forward">→</button>
            <button class="icon-btn" id="brReloadBtn" title="Reload">↻</button>
            <input class="browser-url" id="brUrlInput" value="http://127.0.0.1:8768/" />
            <button class="pill-btn" id="brGoBtn">Go</button>
            <button class="icon-btn" id="brExtBtn" title="Buka di browser eksternal">↗</button>
          </div>
          <div class="browser-stage" id="browserStage"></div>
        </section>
      </div>
    </aside>
  </div>
</div>

<!-- PORTAL: SPACEDIVE 1:1 MODEL & COSMIC PLASMA / LIQUID-CHROME POPOVER (z-index: 9999) -->
<div class="model-popover hidden" id="modelPopover" role="menu">
  <div class="mp-head">
    <span class="mp-head-title" id="mpPlanHead">WEB2API · PRO PLAN</span>
    <span class="mp-tier-pill" id="mpTierPill">Pro</span>
  </div>
  <div class="mp-list" id="mpList"></div>
  <div class="mp-divider"></div>
  <div class="thinking-bar-block" id="thinkingBarBlock">
    <div class="thinking-head">
      <span>Thinking</span>
      <span class="thinking-level-label" id="thinkingStatusLabel" data-tier="high">High</span>
    </div>
    <div class="thinking-slider-shell" id="thinkingSliderShell" role="slider" tabindex="0" aria-label="Thinking Level">
      <div class="thinking-plasma-fill" id="thinkingPlasmaFill" data-tier="high">
        <div class="thinking-stardust" aria-hidden="true"></div>
        <div class="thinking-chrome-sheen" aria-hidden="true"></div>
      </div>
      <div class="thinking-glass-gloss" aria-hidden="true"></div>
      <div class="thinking-orb-thumb" id="thinkingOrbThumb" data-tier="high" aria-hidden="true">
        <span class="thinking-orb-burst" aria-hidden="true"></span>
      </div>
      <span class="thinking-auto-lock" aria-hidden="true">
        <svg width="11" height="11" viewBox="0 0 12 12" fill="none">
          <rect x="2.5" y="5.5" width="7" height="5" rx="1.4" stroke="currentColor" stroke-width="1.25"/>
          <path d="M4.2 5.5V4a1.8 1.8 0 0 1 3.6 0v1.5" stroke="currentColor" stroke-width="1.25" stroke-linecap="round"/>
        </svg>
      </span>
    </div>
    <div class="thinking-stops-row" id="thinkingStopsRow"></div>
  </div>
</div>

<!-- PORTAL: NATIVE MACOS CONVERSATION CONTEXT MENU -->
<div class="ctx-menu hidden" id="convCtxMenu" role="menu"></div>

<!-- MODAL (SKILL PREVIEW / QUICK DIALOG) -->
<div class="modal-backdrop hidden" id="appModal">
  <div class="modal-card">
    <div class="modal-head">
      <strong id="modalTitle">Detail</strong>
      <button class="pill-btn" id="modalCloseBtn">Tutup</button>
    </div>
    <div class="modal-body" id="modalBody"></div>
  </div>
</div>

<script>
(() => {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

  const state = {
    swarms: [],
    activeId: null,
    snapshot: null,
    channel: 'main',
    showArchived: false,
    centerView: 'conversation',
    wbTab: 'review',
    filesSub: '',
    selectedDiffFile: '',
    history: [],
    histIdx: -1,
    sse: null,
    skillsCache: [],
    browserMounted: false,
    selectedModel: localStorage.getItem('swarm_model') || 'gemini-helium',
    thinkingLevel: localStorage.getItem('swarm_think') || 'high',
    availableModels: ['gemini-helium', 'gemini-4-neon', 'gemini-auto'],
    accountTier: 'pro',
  };

  const MODEL_META = {
    'gemini-helium': { name: 'Gemini Helium', tag: 'Ultra-fast', dot: '#007AFF', smart: false },
    'gemini-4-neon': { name: 'Gemini 4 Neon', tag: 'Reasoning', dot: '#7C3AED', smart: false },
    'gemini-4-carbon': { name: 'Gemini 4 Carbon', tag: 'Deep Ultra', dot: '#AF52DE', smart: false },
    'gemini-4-hydrogen': { name: 'Gemini 4 Hydrogen', tag: 'Everyday', dot: '#FF9500', smart: false },
    'gemini-auto': { name: 'Auto Smart', tag: 'Auto Routing', dot: '#8E8E93', smart: true },
  };
  const THINK_LEVELS = ['low', 'medium', 'high'];
  const THINK_PCT = { low: 24, medium: 58, high: 100 };
  const THINK_LABEL = { low: 'Low', medium: 'Med', high: 'High' };

  function metaForModel(id) {
    if (MODEL_META[id]) return MODEL_META[id];
    const clean = id.replace(/^gemini-/, '').replace(/-/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
    return { name: 'Gemini ' + clean, tag: 'Available', dot: '#007AFF', smart: id.includes('auto') };
  }

  function renderModelPicker() {
    const avail = state.availableModels.length ? state.availableModels : ['gemini-helium', 'gemini-auto'];
    if (!avail.includes(state.selectedModel)) {
      state.selectedModel = avail[0];
      localStorage.setItem('swarm_model', state.selectedModel);
    }
    const curMeta = metaForModel(state.selectedModel);
    $('modelTriggerLabel').textContent = curMeta.name;
    $('modelTriggerDot').style.background = curMeta.dot;
    $('modelTriggerDot').style.color = curMeta.dot;

    const tierTxt = (state.accountTier || 'pro').toUpperCase();
    $('mpPlanHead').textContent = `WEB2API · ${tierTxt} PLAN`;
    $('mpTierPill').textContent = state.accountTier || 'Pro';

    const mainModels = avail.filter((id) => !metaForModel(id).smart);
    const smartModels = avail.filter((id) => metaForModel(id).smart);

    const renderRow = (id) => {
      const m = metaForModel(id);
      const act = id === state.selectedModel;
      return `
        <button type="button" class="mp-item ${act ? 'active' : ''}" data-pick-model="${esc(id)}">
          <span class="mp-item-left">
            <span class="mp-check-slot">${act ? '✓' : ''}</span>
            <span class="mp-name">${esc(m.name)}</span>
          </span>
          <span class="mp-tag">${esc(m.tag)}</span>
        </button>`;
    };

    let html = mainModels.map(renderRow).join('');
    if (smartModels.length) {
      html += '<div class="mp-sec-lbl">Smart Routing</div>' + smartModels.map(renderRow).join('');
    }
    $('mpList').innerHTML = html;
    $('mpList').querySelectorAll('[data-pick-model]').forEach((b) => {
      b.onclick = () => {
        state.selectedModel = b.dataset.pickModel;
        localStorage.setItem('swarm_model', state.selectedModel);
        renderModelPicker();
        $('modelPopover').classList.add('hidden');
        $('modelTriggerBtn').setAttribute('aria-expanded', 'false');
      };
    });

    // Update 1:1 Spacedive Cosmic Plasma vs Liquid-Chrome Thinking Bar
    const isAuto = Boolean(curMeta.smart);
    const shell = $('thinkingSliderShell');
    const fill = $('thinkingPlasmaFill');
    const thumb = $('thinkingOrbThumb');
    const lbl = $('thinkingStatusLabel');
    const stopsRow = $('thinkingStopsRow');

    shell.classList.toggle('is-auto', isAuto);
    if (isAuto) {
      fill.dataset.tier = 'auto';
      fill.style.transform = 'scaleX(1)';
      lbl.dataset.tier = 'auto';
      lbl.textContent = 'Auto';
      stopsRow.innerHTML = '<span class="thinking-auto-note">Otomatis dikelola oleh Smart Routing</span>';
    } else {
      const lvl = THINK_LEVELS.includes(state.thinkingLevel) ? state.thinkingLevel : 'high';
      const frac = THINK_PCT[lvl] / 100;
      fill.dataset.tier = lvl;
      thumb.dataset.tier = lvl;
      lbl.dataset.tier = lvl;
      lbl.textContent = THINK_LABEL[lvl];
      fill.style.transform = `scaleX(${frac.toFixed(4)})`;
      const trackW = shell.clientWidth || 280;
      const orbX = Math.max(11, Math.min(trackW - 11, Math.round(trackW * frac)));
      thumb.style.setProperty('--orb-x', `${orbX}px`);
      stopsRow.innerHTML = THINK_LEVELS.map((lv) => `
        <button type="button" class="thinking-stop-btn ${lv === lvl ? 'active' : ''}" data-think="${lv}">${THINK_LABEL[lv]}</button>
      `).join('');
      stopsRow.querySelectorAll('[data-think]').forEach((b) => {
        b.onclick = (e) => { e.stopPropagation(); setThinkLevel(b.dataset.think); };
      });
    }
  }

  function triggerOrbBurst() {
    const thumb = $('thinkingOrbThumb');
    thumb.classList.remove('burst');
    requestAnimationFrame(() => thumb.classList.add('burst'));
  }

  function setThinkLevel(lvl) {
    if (metaForModel(state.selectedModel).smart) return;
    if (!THINK_LEVELS.includes(lvl)) return;
    state.thinkingLevel = lvl;
    localStorage.setItem('swarm_think', lvl);
    renderModelPicker();
    triggerOrbBurst();
  }

  $('thinkingSliderShell').onclick = (e) => {
    e.stopPropagation();
    if (metaForModel(state.selectedModel).smart) return;
    const rect = $('thinkingSliderShell').getBoundingClientRect();
    const ratio = (e.clientX - rect.left) / Math.max(1, rect.width);
    if (ratio < 0.34) setThinkLevel('low');
    else if (ratio < 0.68) setThinkLevel('medium');
    else setThinkLevel('high');
  };

  function positionModelPopover() {
    const btn = $('modelTriggerBtn');
    const pop = $('modelPopover');
    const r = btn.getBoundingClientRect();
    const popW = Math.min(320, window.innerWidth - 24);
    const left = Math.max(12, Math.min(window.innerWidth - popW - 12, r.right - popW));
    const bottom = Math.max(12, window.innerHeight - r.top + 8);
    pop.style.left = `${left}px`;
    pop.style.bottom = `${bottom}px`;
    pop.style.right = 'auto';
  }

  $('modelTriggerBtn').onclick = (e) => {
    e.stopPropagation();
    const pop = $('modelPopover');
    const willOpen = pop.classList.contains('hidden');
    if (willOpen) {
      positionModelPopover();
      pop.classList.remove('hidden');
      requestAnimationFrame(() => renderModelPicker());
    } else {
      pop.classList.add('hidden');
    }
    $('modelTriggerBtn').setAttribute('aria-expanded', String(willOpen));
  };
  window.addEventListener('resize', () => {
    if (!$('modelPopover').classList.contains('hidden')) positionModelPopover();
  });
  document.addEventListener('click', (e) => {
    if (!$('modelPickerWrap').contains(e.target) && !$('modelPopover').contains(e.target)) {
      $('modelPopover').classList.add('hidden');
      $('modelTriggerBtn').setAttribute('aria-expanded', 'false');
    }
  });
  renderModelPicker();

  async function api(url, opts = {}) {
    const r = await fetch(url, opts);
    const data = await r.json().catch(() => ({}));
    return { ok: r.ok, status: r.status, data };
  }

  function relTime(iso) {
    if (!iso) return '';
    const d = new Date(iso);
    if (isNaN(d.getTime())) return '';
    const mins = Math.max(0, Math.floor((Date.now() - d.getTime()) / 60000));
    if (mins < 1) return 'now';
    if (mins < 60) return `${mins}m`;
    const hrs = Math.floor(mins / 60);
    if (hrs < 24) return `${hrs}h`;
    return `${Math.floor(hrs / 24)}d`;
  }

  function openModal(title, html) {
    $('modalTitle').textContent = title;
    $('modalBody').innerHTML = html;
    $('appModal').classList.remove('hidden');
  }
  function closeModal() { $('appModal').classList.add('hidden'); }
  $('modalCloseBtn').onclick = closeModal;
  $('appModal').onclick = (e) => { if (e.target === $('appModal')) closeModal(); };

  /* ==================== THEME & WINDOW CONTROLS ==================== */
  const savedTheme = localStorage.getItem('swarm_theme') || 'light';
  document.documentElement.setAttribute('data-theme', savedTheme);
  $('themeBtn').onclick = () => {
    const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('swarm_theme', next);
  };
  if (window.swarmWindow) {
    $('tlClose').onclick = () => window.swarmWindow.close();
    $('tlMin').onclick = () => window.swarmWindow.minimize();
    $('tlMax').onclick = () => window.swarmWindow.toggleMaximize();
  }
  $('toggleLeftBtn').onclick = () => $('leftSidebar').classList.toggle('collapsed');
  $('toggleRightBtn').onclick = () => {
    const collapsed = $('rightWorkbench').classList.toggle('collapsed');
    $('wbResizer').classList.toggle('hidden', collapsed);
    $('toggleRightBtn').classList.toggle('active', !collapsed);
  };
  $('focusSearchBtn').onclick = () => {
    $('searchWrap').classList.toggle('hidden');
    if (!$('searchWrap').classList.contains('hidden')) $('roomFilterInput').focus();
  };
  $('openAdminBtn').onclick = () => {
    setWbTab('browser');
    navigateBrowser('http://127.0.0.1:8768/');
  };

  /* ==================== CENTER VIEW SWITCHER ==================== */
  function setCenterView(v) {
    state.centerView = v;
    $('viewConversation').classList.toggle('hidden', v !== 'conversation');
    $('viewPlugins').classList.toggle('hidden', v !== 'plugins');
    $('viewAutomations').classList.toggle('hidden', v !== 'automations');
    $('viewAccounts').classList.toggle('hidden', v !== 'accounts');
    document.querySelectorAll('.agy-nav-item').forEach((b) => {
      b.classList.toggle('active', b.dataset.centerView === v);
    });
    if (v === 'plugins') { loadPlugins(); loadSkills(''); }
    if (v === 'automations') loadAutomations();
    if (v === 'accounts') loadAccounts();
  }
  document.querySelectorAll('.agy-nav-item').forEach((b) => {
    b.onclick = () => setCenterView(b.dataset.centerView);
  });
  $('omniStatusBtn').onclick = () => setCenterView('accounts');
  $('acctFooterBtn').onclick = () => setCenterView('accounts');
  $('openOmniBrowserBtn').onclick = () => {
    setWbTab('browser');
    navigateBrowser('http://127.0.0.1:8768/');
  };

  /* ==================== SWARMS LIST (RUNNING / IDLE) ==================== */
  async function loadSwarms() {
    const { data } = await api('/api/swarms');
    state.swarms = data.swarms || [];
    renderSwarms();
    if (!state.activeId && state.swarms.length) {
      const first = state.swarms.find((s) => s.state !== 'archived') || state.swarms[0];
      if (first) selectSwarm(first.swarm_id, true);
    }
  }

  function renderSwarms() {
    const q = ($('roomFilterInput').value || '').trim().toLowerCase();
    const list = state.swarms.filter((s) => {
      if (!state.showArchived && s.state === 'archived') return false;
      if (q && !(s.title || s.swarm_id).toLowerCase().includes(q)) return false;
      return true;
    });
    const pinned = list.filter((s) => s.pinned);
    const rest = list.filter((s) => !s.pinned);
    const running = rest.filter((s) => s.has_running_worker);
    const idle = rest.filter((s) => !s.has_running_worker);

    const renderConvRow = (s, isRunning = false) => `
      <div class="conv-item ${s.swarm_id === state.activeId && state.centerView === 'conversation' ? 'active' : ''}" data-sid="${esc(s.swarm_id)}" role="button" tabindex="0">
        <span class="conv-title">${s.pinned ? '<span style="opacity:.65;margin-right:4px;">📌</span>' : ''}${esc(s.title || s.swarm_id)}</span>
        ${isRunning ? '<span class="conv-running-ico">&gt;_</span>' : `<span class="conv-meta">${esc(relTime(s.last_activity_at || s.created_at))}</span>`}
        <button type="button" class="conv-more-btn" data-ctx-sid="${esc(s.swarm_id)}" title="Opsi (Pin / Arsip / Hapus)">⋯</button>
      </div>`;

    $('pinnedGroup').classList.toggle('hidden', pinned.length === 0);
    $('pinnedList').innerHTML = pinned.map((s) => renderConvRow(s, s.has_running_worker)).join('');

    $('runningGroup').classList.toggle('hidden', running.length === 0);
    $('runningList').innerHTML = running.map((s) => renderConvRow(s, true)).join('');

    $('idleList').innerHTML = idle.length
      ? idle.map((s) => renderConvRow(s, false)).join('')
      : (pinned.length || running.length ? '' : '<div class="empty-state" style="padding:12px;">Belum ada percakapan</div>');

    document.querySelectorAll('.conv-item').forEach((el) => {
      const sid = el.dataset.sid;
      el.onclick = () => selectSwarm(sid, true);
      el.oncontextmenu = (e) => {
        e.preventDefault();
        e.stopPropagation();
        openConvContextMenu(sid, e.clientX, e.clientY);
      };
    });
    document.querySelectorAll('.conv-more-btn').forEach((b) => {
      b.onclick = (e) => {
        e.preventDefault();
        e.stopPropagation();
        const r = b.getBoundingClientRect();
        openConvContextMenu(b.dataset.ctxSid, r.left, r.bottom + 4);
      };
    });
  }

  function closeConvContextMenu() {
    $('convCtxMenu').classList.add('hidden');
  }

  function openConvContextMenu(sid, x, y) {
    const sw = state.swarms.find((s) => s.swarm_id === sid);
    if (!sw) return;
    const isPinned = Boolean(sw.pinned);
    const isArch = sw.state === 'archived';
    const menu = $('convCtxMenu');
    menu.innerHTML = `
      <button type="button" class="ctx-item" id="ctxPinBtn">
        <span>${isPinned ? 'Unpin' : 'Pin ke Atas'}</span>
      </button>
      <button type="button" class="ctx-item" id="ctxArchiveBtn">
        <span>${isArch ? 'Pulihkan dari Arsip' : 'Arsipkan'}</span>
      </button>
      <div class="ctx-sep"></div>
      <button type="button" class="ctx-item danger" id="ctxDeleteBtn">
        <span>Hapus Percakapan</span>
      </button>
    `;
    menu.classList.remove('hidden');
    const mw = menu.offsetWidth || 184;
    const mh = menu.offsetHeight || 110;
    const left = Math.max(8, Math.min(window.innerWidth - mw - 8, x));
    const top = Math.max(8, Math.min(window.innerHeight - mh - 8, y));
    menu.style.left = `${left}px`;
    menu.style.top = `${top}px`;

    $('ctxPinBtn').onclick = async () => {
      closeConvContextMenu();
      await api(`/api/swarms/${encodeURIComponent(sid)}/pin`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ pinned: !isPinned }),
      });
      await loadSwarms();
    };
    $('ctxArchiveBtn').onclick = async () => {
      closeConvContextMenu();
      await api(`/api/swarms/${encodeURIComponent(sid)}/archive`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ archived: !isArch }),
      });
      if (!isArch && state.activeId === sid) state.activeId = null;
      await loadSwarms();
    };
    $('ctxDeleteBtn').onclick = () => {
      closeConvContextMenu();
      openModal('Hapus Percakapan?', `
        <p style="margin:0 0 12px;">Percakapan <b>${esc(sw.title || sid)}</b> beserta riwayat pesannya akan dihapus permanen.</p>
        <div style="display:flex;justify-content:flex-end;gap:8px;">
          <button type="button" class="pill-btn" id="delCancelBtn">Batal</button>
          <button type="button" class="pill-btn danger" id="delConfirmBtn">Hapus Permanen</button>
        </div>
      `);
      $('delCancelBtn').onclick = closeModal;
      $('delConfirmBtn').onclick = async () => {
        closeModal();
        await api(`/api/swarms/${encodeURIComponent(sid)}/delete`, { method: 'POST' });
        if (state.activeId === sid) {
          state.activeId = null;
          state.snapshot = null;
          $('feedScroll').innerHTML = '<div class="empty-state">Pilih percakapan atau klik <b>+ New Conversation</b> untuk mulai.</div>';
        }
        await loadSwarms();
      };
    };
  }
  document.addEventListener('click', (e) => {
    if (!$('convCtxMenu').contains(e.target)) closeConvContextMenu();
  });
  /* ==================== AGY-STYLE KEYBOARD SHORTCUTS (0ms INSTANT) ==================== */
  function openShortcutsModal() {
    const rows = [
      ['Ctrl + N', 'New Conversation'],
      ['Ctrl + K', 'Cari Percakapan / Quick Filter'],
      ['Ctrl + B', 'Toggle Left Sidebar'],
      ['Ctrl + Shift + B', 'Toggle Right Workbench'],
      ['Ctrl + 1 .. 6', 'Tab Kanan: Review, Files, Agents, Tasks, Terminal, Browser'],
      ['Ctrl + `', 'Buka & Fokus Terminal'],
      ['Ctrl + Shift + P', 'Buka Plugins & Skills (FTS5)'],
      ['Ctrl + Shift + A', 'Buka Automations'],
      ['Ctrl + Shift + O', 'Pilih Folder Workspace (File Explorer)'],
      ['Ctrl + Shift + D', 'Toggle Dark / Light Mode'],
      ['Alt + ← / →', 'Navigasi History Percakapan'],
      ['Ctrl + /', 'Tampilkan Daftar Shortcut Ini'],
      ['Esc', 'Tutup Modal / Popover / Context Menu'],
    ];
    openModal('Keyboard Shortcuts (AGY)', `
      <div class="list-col">
        ${rows.map(([k, desc]) => `
          <div class="item-row" style="padding:7px 10px;">
            <span style="font-size:12.5px;">${esc(desc)}</span>
            <kbd class="mono" style="font-size:11px;padding:2px 7px;border-radius:6px;border:1px solid var(--hairline-strong);background:var(--bg-surface);">${esc(k)}</kbd>
          </div>
        `).join('')}
      </div>
    `);
  }
  $('shortcutsHelpBtn').onclick = openShortcutsModal;

  document.addEventListener('keydown', (e) => {
    const mod = e.ctrlKey || e.metaKey;
    const key = (e.key || '').toLowerCase();

    if (e.key === 'Escape') {
      closeConvContextMenu();
      closeModal();
      $('modelPopover').classList.add('hidden');
      $('slashPopover').classList.add('hidden');
      return;
    }

    if (e.altKey && !mod && e.key === 'ArrowLeft') {
      e.preventDefault();
      $('histBackBtn').click();
      return;
    }
    if (e.altKey && !mod && e.key === 'ArrowRight') {
      e.preventDefault();
      $('histFwdBtn').click();
      return;
    }

    if (!mod) return;

    if (key === 'n' && !e.shiftKey) {
      e.preventDefault();
      $('newConvBtn').click();
    } else if (key === 'k' && !e.shiftKey) {
      e.preventDefault();
      $('leftSidebar').classList.remove('collapsed');
      $('searchWrap').classList.remove('hidden');
      $('roomFilterInput').focus();
      $('roomFilterInput').select();
    } else if (key === 'b' && !e.shiftKey && !e.altKey) {
      e.preventDefault();
      $('toggleLeftBtn').click();
    } else if (key === 'b' && (e.shiftKey || e.altKey)) {
      e.preventDefault();
      $('toggleRightBtn').click();
    } else if (key === '`' || e.code === 'Backquote') {
      e.preventDefault();
      setWbTab('terminal');
      setTimeout(() => $('termInput').focus(), 0);
    } else if (key === 'p' && e.shiftKey) {
      e.preventDefault();
      setCenterView('plugins');
    } else if (key === 'a' && e.shiftKey) {
      e.preventDefault();
      setCenterView('automations');
    } else if (key === 'o' && e.shiftKey) {
      e.preventDefault();
      $('pickWorkspaceBtn').click();
    } else if (key === 'd' && e.shiftKey) {
      e.preventDefault();
      $('themeBtn').click();
    } else if (key === '/' || e.code === 'Slash') {
      e.preventDefault();
      openShortcutsModal();
    } else if (!e.shiftKey && !e.altKey && ['1','2','3','4','5','6'].includes(e.key)) {
      e.preventDefault();
      const map = ['review', 'files', 'subagents', 'tasks', 'terminal', 'browser'];
      setWbTab(map[Number(e.key) - 1]);
    }
  });
  $('roomFilterInput').oninput = renderSwarms;
  $('toggleArchivedBtn').onclick = () => {
    state.showArchived = !state.showArchived;
    $('toggleArchivedBtn').classList.toggle('active', state.showArchived);
    renderSwarms();
  };

  async function selectSwarm(sid, pushHist = false) {
    state.activeId = sid;
    setCenterView('conversation');
    if (pushHist && state.history[state.histIdx] !== sid) {
      state.history = state.history.slice(0, state.histIdx + 1);
      state.history.push(sid);
      state.histIdx = state.history.length - 1;
    }
    $('histBackBtn').disabled = state.histIdx <= 0;
    $('histFwdBtn').disabled = state.histIdx >= state.history.length - 1;
    renderSwarms();
    await loadSnapshot();
    connectSse(sid);
    refreshActiveWorkbenchTab();
  }
  $('histBackBtn').onclick = () => { if (state.histIdx > 0) { state.histIdx--; selectSwarm(state.history[state.histIdx], false); } };
  $('histFwdBtn').onclick = () => { if (state.histIdx < state.history.length - 1) { state.histIdx++; selectSwarm(state.history[state.histIdx], false); } };

  async function pickFolderNative() {
    if (window.swarmWindow && window.swarmWindow.pickFolder) {
      const res = await window.swarmWindow.pickFolder();
      return (res && !res.canceled && res.path) ? res.path : '';
    }
    const { ok, data } = await api('/api/workspace/browse', { method: 'POST' });
    return (ok && !data.canceled && data.path) ? data.path : '';
  }

  $('newConvBtn').onclick = () => {
    openModal('New Conversation', `
      <form id="newConvModalForm" style="display:flex;flex-direction:column;gap:10px;">
        <div>
          <label style="display:block;font-size:11.5px;font-weight:600;color:var(--text-secondary);margin-bottom:4px;">Judul Percakapan</label>
          <input class="field-input" id="newConvTitleInput" placeholder="mis. Refactor Backend API" value="Percakapan Baru" required />
        </div>
        <div>
          <label style="display:block;font-size:11.5px;font-weight:600;color:var(--text-secondary);margin-bottom:4px;">Folder Workspace (klik untuk buka File Explorer)</label>
          <div style="display:flex;gap:6px;">
            <input class="field-input mono" id="newConvWsInput" placeholder="Klik untuk pilih folder proyek..." readonly style="flex:1;cursor:pointer;" />
            <button type="button" class="pill-btn" id="newConvPickBtn">📁 Pilih Folder</button>
          </div>
        </div>
        <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:6px;">
          <button type="button" class="pill-btn" id="newConvCancelBtn">Batal</button>
          <button type="submit" class="pill-btn primary">Buat Percakapan</button>
        </div>
      </form>
    `);
    const inp = $('newConvTitleInput');
    if (inp) { inp.focus(); inp.select(); }
    $('newConvCancelBtn').onclick = closeModal;
    const doPick = async () => {
      const p = await pickFolderNative();
      if (p) $('newConvWsInput').value = p;
    };
    $('newConvPickBtn').onclick = doPick;
    $('newConvWsInput').onclick = doPick;
    $('newConvModalForm').onsubmit = async (e) => {
      e.preventDefault();
      const title = ($('newConvTitleInput').value || '').trim() || 'New Conversation';
      const ws = ($('newConvWsInput').value || '').trim();
      closeModal();
      const { ok, data } = await api('/api/swarms', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ title, workspace_dir: ws }),
      });
      if (ok && data.swarm_id) {
        await loadSwarms();
        selectSwarm(data.swarm_id, true);
      }
    };
  };

  $('archiveRoomBtn').onclick = async () => {
    if (!state.activeId) return;
    await api(`/api/swarms/${encodeURIComponent(state.activeId)}/archive`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ archived: true }),
    });
    state.activeId = null;
    await loadSwarms();
  };

  /* ==================== SNAPSHOT & SSE ==================== */
  async function loadSnapshot() {
    if (!state.activeId) return;
    const { ok, data } = await api(`/api/swarms/${encodeURIComponent(state.activeId)}`);
    if (!ok) return;
    state.snapshot = data;
    const sw = data.swarm || {};
    $('activeHeaderTitle').textContent = sw.title || sw.swarm_id || 'Gemini Swarm Board';
    const ws = sw.workspace_dir || '';
    $('workspaceLabel').textContent = ws ? ws.split(/[\\/]/).filter(Boolean).pop() + ' · ' + ws : 'Pilih Workspace...';
    $('termCwdLabel').textContent = ws || 'PowerShell';
    renderMessages();
    renderSubagents();
  }

  function connectSse(sid) {
    if (state.sse) { state.sse.close(); state.sse = null; }
    const es = new EventSource(`/api/events?swarm_id=${encodeURIComponent(sid)}`);
    es.onmessage = () => { loadSnapshot(); loadSwarms(); };
    state.sse = es;
  }

  function renderMarkdown(text) {
    let html = esc(text || '');
    html = html.replace(/```([\s\S]*?)```/g, (_, code) => `<pre><code>${code.trim()}</code></pre>`);
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
    html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/\n/g, '<br>');
    return html;
  }

  function avatarFor(sender, role = '', status = '') {
    if (String(status || '').toLowerCase() === 'blocked') return '/assets/avatars/blocked.png';
    const s = `${sender || ''} ${role || ''}`.toLowerCase();
    if (sender && ['user', 'anda'].includes(String(sender).toLowerCase())) return '/assets/avatars/user.svg';
    if (s.includes('coord') || s.includes('lead') || s.includes('manager') || s.includes('orchestr')) return '/assets/avatars/coordinator.png';
    if (s.includes('verif') || s.includes('qa') || s.includes('review') || s.includes('test') || s.includes('audit') || s.includes('ping')) return '/assets/avatars/verifier.png';
    if (s.includes('res') || s.includes('scout') || s.includes('explor') || s.includes('doc') || s.includes('analy')) return '/assets/avatars/researcher.png';
    return '/assets/avatars/writer.png';
  }

  function renderMessages() {
    const snap = state.snapshot;
    if (!snap) return;
    const msgs = (snap.messages || []).filter((m) => state.channel === '*' || (m.channel || 'main') === state.channel);
    if (!msgs.length) {
      $('feedScroll').innerHTML = '<div class="empty-state">Belum ada pesan di percakapan ini. Mulai ketik pesan atau <code>/skill</code> di bawah.</div>';
      return;
    }
    $('feedScroll').innerHTML = msgs.map((m) => {
      const rawSender = (m.sender || '').toLowerCase();
      const rawText = (m.text || '').trim();
      const isLegacyUser =
        rawSender === 'coordinator' &&
        !rawText.includes('[done]') &&
        !rawText.includes('[blocker]') &&
        !rawText.startsWith('[contract]') &&
        (rawText.startsWith('[task]') || /^@coordinator\s+/i.test(rawText));
      const isUser = rawSender === 'user' || rawSender === 'anda' || isLegacyUser;
      const ts = m.ts ? new Date(m.ts).toLocaleTimeString('id-ID', {hour:'2-digit',minute:'2-digit',second:'2-digit'}) : '';
      let txt = m.text || '';
      if (isUser) {
        txt = txt.replace(/^\[task\]\s*/i, '').replace(/^@coordinator\s+/i, '');
      }
      let tags = '';
      if (txt.includes('[done]')) { tags += '<span class="msg-tag tag-done">done</span>'; txt = txt.replace('[done]', '').trim(); }
      if (txt.includes('[blocker]')) { tags += '<span class="msg-tag tag-blocker">blocker</span>'; txt = txt.replace('[blocker]', '').trim(); }
      return `
        <div class="msg-row ${isUser ? 'is-user' : ''}" data-seq="${m.seq}">
          <img class="msg-avatar" src="${isUser ? '/assets/avatars/user.svg' : avatarFor(m.sender)}" alt="" />
          <div class="msg-bubble">
            <div class="msg-head">
              <span class="msg-sender">${esc(isUser ? 'Anda' : m.sender)} <span class="mono" style="opacity:.6">#${m.seq}</span></span>
              <span class="msg-time">${esc(ts)}</span>
            </div>
            ${tags ? `<div style="margin-bottom:4px;">${tags}</div>` : ''}
            <div class="msg-body">${renderMarkdown(txt)}</div>
          </div>
        </div>`;
    }).join('');
    $('feedScroll').scrollTop = $('feedScroll').scrollHeight;
  }

  document.querySelectorAll('#channelSeg .seg-btn').forEach((b) => {
    b.onclick = () => {
      state.channel = b.dataset.ch;
      document.querySelectorAll('#channelSeg .seg-btn').forEach((x) => x.classList.toggle('active', x === b));
      renderMessages();
    };
  });

  /* ==================== WORKSPACE PICKER ==================== */
  async function applyWorkspaceDir(dir) {
    if (!state.activeId || !dir) return;
    const { ok, data } = await api(`/api/swarms/${encodeURIComponent(state.activeId)}/workspace`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ workspace_dir: dir }),
    });
    if (ok) {
      state.filesSub = '';
      await loadSnapshot();
      refreshActiveWorkbenchTab();
    } else {
      openModal('Gagal Mengatur Workspace', `<p style="color:var(--red);">${esc(data.error || 'Folder tidak valid')}</p>`);
    }
  }

  $('pickWorkspaceBtn').onclick = async () => {
    if (!state.activeId) return;
    const dir = await pickFolderNative();
    if (dir) await applyWorkspaceDir(dir);
  };

  /* ==================== COMPOSER & SLASH /SKILL AUTOCOMPLETE ==================== */
  $('composerInput').oninput = async () => {
    const val = $('composerInput').value;
    if (!val.startsWith('/')) {
      $('slashPopover').classList.add('hidden');
      return;
    }
    const q = val.slice(1).split(/\s+/)[0];
    if (val.includes(' ')) { $('slashPopover').classList.add('hidden'); return; }
    const { ok, data } = await api(`/api/omni/skills?q=${encodeURIComponent(q)}`);
    const items = (ok ? (data.hits || data.skills || data.results || []) : []).slice(0, 8);
    if (!items.length) { $('slashPopover').classList.add('hidden'); return; }
    $('slashPopover').innerHTML = items.map((sk) => `
      <button type="button" class="slash-item" data-skill="${esc(sk.name || sk.id)}">
        <span class="slash-name">/${esc(sk.name || sk.id)}</span>
        <span class="slash-desc">${esc(sk.description || sk.summary || '')}</span>
      </button>
    `).join('');
    $('slashPopover').classList.remove('hidden');
    $('slashPopover').querySelectorAll('.slash-item').forEach((b) => {
      b.onclick = () => {
        $('composerInput').value = `/${b.dataset.skill} `;
        $('slashPopover').classList.add('hidden');
        $('composerInput').focus();
      };
    });
  };

  $('composerForm').onsubmit = async (e) => {
    e.preventDefault();
    const text = $('composerInput').value.trim();
    if (!text || !state.activeId) return;
    $('composerInput').value = '';
    $('slashPopover').classList.add('hidden');
    await api(`/api/swarms/${encodeURIComponent(state.activeId)}/post`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        sender: 'user',
        text,
        channel: state.channel === '*' ? 'main' : state.channel,
        auto_dispatch: true,
        model: state.selectedModel,
        thinking_level: state.thinkingLevel,
      }),
    });
    await loadSnapshot();
  };

  /* ==================== PLUGINS & SKILLS VIEW ==================== */
  document.querySelectorAll('#pluginTabSeg .seg-btn').forEach((b) => {
    b.onclick = () => {
      const p = b.dataset.ptab;
      document.querySelectorAll('#pluginTabSeg .seg-btn').forEach((x) => x.classList.toggle('active', x === b));
      $('pluginsSubView').classList.toggle('hidden', p !== 'plugins');
      $('skillsSubView').classList.toggle('hidden', p !== 'skills');
    };
  });

  async function loadPlugins() {
    const { ok, data } = await api('/api/omni/plugins');
    const list = ok ? (data.plugins || []) : [];
    $('pluginsSubView').innerHTML = list.length ? list.map((p) => `
      <div class="item-row">
        <div class="item-main">
          <div class="item-title">${esc(p.name || p.id)} <span class="mono muted" style="font-size:11px;">${esc(p.source || '')}</span></div>
          <div class="item-sub">${esc(p.description || p.id)}</div>
        </div>
        <button class="pill-btn ${p.enabled ? 'primary' : ''}" data-toggle-plugin="${esc(p.id)}" data-enabled="${p.enabled ? '1' : '0'}">${p.enabled ? 'Aktif' : 'Nonaktif'}</button>
      </div>
    `).join('') : '<div class="empty-state">Tidak ada plugin terdeteksi dari gemini-omni (:8768).</div>';

    $('pluginsSubView').querySelectorAll('[data-toggle-plugin]').forEach((b) => {
      b.onclick = async () => {
        const pid = b.dataset.togglePlugin;
        const action = b.dataset.enabled === '1' ? 'disable' : 'enable';
        await api(`/api/omni/plugins/${encodeURIComponent(pid)}/${action}`, { method: 'POST' });
        loadPlugins();
      };
    });
  }

  async function loadSkills(q) {
    const { ok, data } = await api(`/api/omni/skills?q=${encodeURIComponent(q || '')}`);
    const list = ok ? (data.hits || data.skills || data.results || []) : [];
    $('skillsList').innerHTML = list.length ? list.slice(0, 40).map((s) => `
      <div class="item-row">
        <div class="item-main">
          <div class="item-title mono" style="color:var(--accent);">/${esc(s.name || s.id)}</div>
          <div class="item-sub">${esc(s.description || s.snippet || '')}</div>
        </div>
        <button class="pill-btn" data-read-skill="${esc(s.name || s.id)}">Lihat</button>
      </div>
    `).join('') : '<div class="empty-state">Tidak ada skill ditemukan.</div>';

    $('skillsList').querySelectorAll('[data-read-skill]').forEach((b) => {
      b.onclick = async () => {
        const { data: sd } = await api(`/api/omni/skills/${encodeURIComponent(b.dataset.readSkill)}`);
        openModal('/' + b.dataset.readSkill, `<pre>${esc(sd.content || sd.body || JSON.stringify(sd, null, 2))}</pre>`);
      };
    });
  }
  $('skillSearchInput').oninput = () => loadSkills($('skillSearchInput').value);
  $('syncPluginsSkillsBtn').onclick = async () => {
    await Promise.all([api('/api/omni/plugins/sync', {method:'POST'}), api('/api/omni/skills/sync', {method:'POST'})]);
    loadPlugins();
    loadSkills($('skillSearchInput').value);
  };

  /* ==================== AUTOMATIONS VIEW ==================== */
  async function loadAutomations() {
    const { data } = await api('/api/automations');
    const items = data.automations || [];
    $('automationsList').innerHTML = items.length ? items.map((a) => `
      <div class="item-row">
        <div class="item-main">
          <div class="item-title">${esc(a.name)} <span class="mono muted" style="font-size:11px;">tiap ${a.interval_minutes}m</span></div>
          <div class="item-sub">${esc(a.prompt)}</div>
        </div>
        <div style="display:flex;gap:6px;">
          <button class="pill-btn ${a.enabled ? 'primary' : ''}" data-auto-toggle="${esc(a.id)}">${a.enabled ? 'Aktif' : 'Pause'}</button>
          <button class="pill-btn danger" data-auto-del="${esc(a.id)}">Hapus</button>
        </div>
      </div>
    `).join('') : '<div class="empty-state">Belum ada automation terjadwal.</div>';

    $('automationsList').querySelectorAll('[data-auto-toggle]').forEach((b) => {
      b.onclick = async () => { await api(`/api/automations/${encodeURIComponent(b.dataset.autoToggle)}/toggle`, {method:'POST'}); loadAutomations(); };
    });
    $('automationsList').querySelectorAll('[data-auto-del]').forEach((b) => {
      b.onclick = async () => { await api(`/api/automations/${encodeURIComponent(b.dataset.autoDel)}/delete`, {method:'POST'}); loadAutomations(); };
    });
  }
  $('autoForm').onsubmit = async (e) => {
    e.preventDefault();
    await api('/api/automations', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        name: $('autoName').value,
        interval_minutes: Number($('autoInterval').value || 60),
        prompt: $('autoPrompt').value,
        swarm_id: state.activeId || '',
      }),
    });
    $('autoName').value = '';
    $('autoPrompt').value = '';
    loadAutomations();
  };

  /* ==================== WEB2API ACCOUNTS & DYNAMIC MODEL CATALOG ==================== */
  async function loadAccounts() {
    const [svc, acc] = await Promise.all([api('/api/services/status'), api('/api/omni/accounts')]);
    const gw = (svc.data && svc.data.gemini_omni) || {};
    const online = Boolean(gw.online);
    if (Array.isArray(gw.models) && gw.models.length) {
      state.availableModels = gw.models;
    }
    if (gw.account_tier) {
      state.accountTier = gw.account_tier;
    }
    renderModelPicker();
    $('omniDot').className = 'status-dot ' + (online ? 'ok' : 'err');
    const accounts = (acc.ok && acc.data.accounts) ? acc.data.accounts : [];
    const errCount = accounts.filter((a) => a.status === 'auth_error').length;
    const okCount = accounts.filter((a) => a.enabled && a.status !== 'auth_error').length;
    $('acctFooterBtn').classList.toggle('is-alert', errCount > 0);
    $('acctFootDot').className = 'status-dot ' + (errCount > 0 ? 'err' : (online ? 'ok' : 'warn'));
    $('acctFootText').textContent = errCount > 0 ? `${errCount} akun error · Cek` : `Web2API · ${okCount}/${accounts.length} aktif`;

    $('accountsViewList').innerHTML = accounts.length ? accounts.map((a) => `
      <div class="item-row">
        <div class="item-main">
          <div class="item-title">${esc(a.label || a.id)} <span class="mono muted" style="font-size:11px;">${esc(a.tier || '')}</span></div>
          <div class="item-sub">${esc(a.last_error || a.status || 'active')}</div>
        </div>
        <span class="pill-btn ${a.status === 'auth_error' ? 'danger' : ''}">${esc(a.status || 'active')}</span>
      </div>
    `).join('') : '<div class="empty-state">Belum ada akun Web2API terdaftar di gemini-omni.</div>';
  }
  $('refreshAccountsBtn').onclick = loadAccounts;

  /* ==================== RIGHT WORKBENCH (6 TABS + RESIZER) ==================== */
  function setWbTab(tab) {
    state.wbTab = tab;
    document.querySelectorAll('#wbTabs .wb-tab').forEach((b) => b.classList.toggle('active', b.dataset.wbtab === tab));
    document.querySelectorAll('.wb-pane').forEach((p) => p.classList.toggle('active', p.id === 'wb-' + tab));
    if ($('rightWorkbench').classList.contains('collapsed')) {
      $('rightWorkbench').classList.remove('collapsed');
      $('wbResizer').classList.remove('hidden');
      $('toggleRightBtn').classList.add('active');
    }
    refreshActiveWorkbenchTab();
  }
  document.querySelectorAll('#wbTabs .wb-tab').forEach((b) => { b.onclick = () => setWbTab(b.dataset.wbtab); });

  function refreshActiveWorkbenchTab() {
    if (state.wbTab === 'review') loadReview();
    if (state.wbTab === 'files') loadFiles();
    if (state.wbTab === 'subagents') renderSubagents();
    if (state.wbTab === 'tasks') loadTasks();
    if (state.wbTab === 'terminal') loadTerminal();
    if (state.wbTab === 'browser') mountBrowser();
  }

  // Drag resizer
  (() => {
    const rz = $('wbResizer');
    let dragging = false;
    rz.addEventListener('pointerdown', (e) => { dragging = true; rz.classList.add('dragging'); rz.setPointerCapture(e.pointerId); });
    rz.addEventListener('pointermove', (e) => {
      if (!dragging) return;
      const w = Math.max(280, Math.min(680, window.innerWidth - e.clientX));
      document.documentElement.style.setProperty('--right-w', w + 'px');
    });
    rz.addEventListener('pointerup', () => { dragging = false; rz.classList.remove('dragging'); });
  })();

  /* TAB 1: REVIEW (GIT DIFF) */
  async function loadReview() {
    if (!state.activeId) return;
    const { data } = await api(`/api/workspace/git-status?swarm_id=${encodeURIComponent(state.activeId)}`);
    $('gitBranchLabel').textContent = data.is_git ? `git: ${data.branch}` : 'no git';
    const files = data.files || [];
    $('badgeReview').textContent = String(files.length);
    if (!data.is_git) {
      $('reviewFilesList').innerHTML = `<div class="empty-state">${esc(data.note || 'Pilih folder workspace Git di bar atas.')}</div>`;
      $('reviewDiffBox').innerHTML = '';
      return;
    }
    if (!files.length) {
      $('reviewFilesList').innerHTML = '<div class="empty-state">Working tree bersih — tidak ada perubahan.</div>';
      $('reviewDiffBox').innerHTML = '';
      return;
    }
    $('reviewFilesList').innerHTML = files.map((f) => `
      <div class="diff-file-row ${state.selectedDiffFile === f.path ? 'active' : ''}" data-diff-path="${esc(f.path)}">
        <span class="mono" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;"><b>${esc(f.status)}</b> ${esc(f.path)}</span>
        <span class="mono" style="flex-shrink:0;font-size:11px;">
          <span style="color:var(--green);">+${f.added}</span>
          <span style="color:var(--red);">-${f.deleted}</span>
        </span>
      </div>
    `).join('');
    $('reviewFilesList').querySelectorAll('[data-diff-path]').forEach((el) => {
      el.onclick = () => openDiff(el.dataset.diffPath);
    });
    if (!state.selectedDiffFile || !files.some((f) => f.path === state.selectedDiffFile)) {
      openDiff(files[0].path);
    }
  }

  async function openDiff(relPath) {
    state.selectedDiffFile = relPath;
    document.querySelectorAll('.diff-file-row').forEach((el) => el.classList.toggle('active', el.dataset.diffPath === relPath));
    const { data } = await api(`/api/workspace/git-diff?swarm_id=${encodeURIComponent(state.activeId)}&path=${encodeURIComponent(relPath)}`);
    const lines = (data.diff || '').split('\n').map((ln) => {
      let cls = '';
      if (ln.startsWith('+') && !ln.startsWith('+++')) cls = 'add';
      else if (ln.startsWith('-') && !ln.startsWith('---')) cls = 'del';
      else if (ln.startsWith('@@')) cls = 'hunk';
      return `<div class="diff-line ${cls}">${esc(ln)}</div>`;
    }).join('');
    $('reviewDiffBox').innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <span class="mono" style="font-size:11px;font-weight:600;">${esc(relPath)}</span>
        <button class="pill-btn danger" id="revertFileBtn">Revert</button>
      </div>
      <div class="diff-code">${lines || '<div class="diff-line muted">(kosong)</div>'}</div>`;
    $('revertFileBtn').onclick = async () => {
      if (!confirm(`Revert perubahan pada ${relPath}?`)) return;
      await api('/api/workspace/git-revert', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ swarm_id: state.activeId, path: relPath }),
      });
      state.selectedDiffFile = '';
      loadReview();
    };
  }
  $('refreshReviewBtn').onclick = loadReview;

  /* TAB 2: FILES */
  async function loadFiles() {
    if (!state.activeId) return;
    const { data } = await api(`/api/workspace/tree?swarm_id=${encodeURIComponent(state.activeId)}&sub=${encodeURIComponent(state.filesSub)}`);
    $('filesCwdLabel').textContent = data.workspace ? ('/' + (data.sub_path || '')) : 'Belum ada workspace';
    const entries = data.entries || [];
    $('filesTreeList').innerHTML = entries.length ? entries.map((e) => `
      <button class="file-row" data-fpath="${esc(e.path)}" data-isdir="${e.is_dir ? '1' : '0'}">
        <span>${e.is_dir ? '📁' : '📄'}</span>
        <span class="mono" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(e.name)}</span>
      </button>
    `).join('') : `<div class="empty-state">${esc(data.note || 'Folder kosong')}</div>`;

    $('filesTreeList').querySelectorAll('.file-row').forEach((b) => {
      b.onclick = async () => {
        if (b.dataset.isdir === '1') {
          state.filesSub = b.dataset.fpath;
          loadFiles();
        } else {
          const { data: fd } = await api(`/api/workspace/file?swarm_id=${encodeURIComponent(state.activeId)}&path=${encodeURIComponent(b.dataset.fpath)}`);
          $('filePreviewPath').textContent = fd.path || b.dataset.fpath;
          $('filePreviewContent').textContent = fd.binary ? '[Binary file]' : (fd.content || '');
        }
      };
    });
  }
  $('filesUpBtn').onclick = () => {
    if (!state.filesSub) return;
    const parts = state.filesSub.split('/');
    parts.pop();
    state.filesSub = parts.join('/');
    loadFiles();
  };
  $('refreshFilesBtn').onclick = loadFiles;

  /* TAB 3: SUBAGENTS */
  function renderSubagents() {
    const snap = state.snapshot;
    const members = Object.values((snap && snap.members) || {});
    const locks = Object.entries((snap && snap.locks) || {});
    $('badgeAgents').textContent = String(members.length);
    $('subagentsList').innerHTML = members.length ? members.map((m) => `
      <div class="item-row">
        <img class="msg-avatar" src="${avatarFor(m.name, m.role, m.status)}" alt="" style="width:26px;height:26px;" />
        <div class="item-main">
          <div class="item-title">${esc(m.name)}</div>
          <div class="item-sub mono">${esc(m.role || 'worker')} · ${esc(m.status || 'waiting')}</div>
        </div>
        ${m.status === 'working' ? `<button class="pill-btn danger" data-stop-worker="${esc(m.name)}">Stop</button>` : ''}
      </div>
    `).join('') : '<div class="empty-state">Belum ada subagent aktif.</div>';

    $('subagentsList').querySelectorAll('[data-stop-worker]').forEach((b) => {
      b.onclick = async () => {
        await api(`/api/swarms/${encodeURIComponent(state.activeId)}/workers/${encodeURIComponent(b.dataset.stopWorker)}/stop`, { method: 'POST' });
        loadSnapshot();
      };
    });

    $('locksList').innerHTML = locks.length ? locks.map(([p, info]) => `
      <div class="item-row"><div class="item-main"><div class="item-title mono" style="font-size:11px;">🔒 ${esc(p)}</div><div class="item-sub">${esc(info.owner || '')}</div></div></div>
    `).join('') : '<div class="empty-state" style="padding:10px;">No locks held</div>';
  }
  $('spawnWorkerToggleBtn').onclick = () => $('spawnWorkerForm').classList.toggle('hidden');
  $('spawnWorkerForm').onsubmit = async (e) => {
    e.preventDefault();
    if (!state.activeId) return;
    await api(`/api/swarms/${encodeURIComponent(state.activeId)}/spawn`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        name: $('spawnName').value.trim(),
        role: $('spawnRole').value.trim() || 'worker',
        mode: 'web2api',
        model: state.selectedModel,
      }),
    });
    $('spawnName').value = '';
    $('spawnRole').value = '';
    $('spawnWorkerForm').classList.add('hidden');
    loadSnapshot();
  };

  /* TAB 4: BACKGROUND TASKS */
  async function loadTasks() {
    const [jRes, tRes] = await Promise.all([
      api('/api/omni/jobs'),
      api(`/api/terminal/sessions?swarm_id=${encodeURIComponent(state.activeId || '')}`),
    ]);
    const jobs = (jRes.ok && (jRes.data.jobs || jRes.data)) || [];
    const terms = (tRes.ok && tRes.data.sessions) || [];
    const runningCnt = (Array.isArray(jobs) ? jobs.filter((j) => j.status === 'running').length : 0) + terms.filter((t) => t.status === 'running').length;
    $('badgeTasks').textContent = String(runningCnt);

    const rows = [];
    if (Array.isArray(jobs)) {
      jobs.forEach((j) => rows.push(`
        <div class="item-row">
          <div class="item-main">
            <div class="item-title mono" style="font-size:11.5px;">${esc(j.command || j.id)}</div>
            <div class="item-sub">ProcessSupervisor · ${esc(j.status)}</div>
          </div>
          ${j.status === 'running' ? `<button class="pill-btn danger" data-stop-job="${esc(j.id)}">Stop</button>` : ''}
        </div>`));
    }
    terms.forEach((t) => rows.push(`
      <div class="item-row">
        <div class="item-main">
          <div class="item-title mono" style="font-size:11.5px;">&gt; ${esc(t.command)}</div>
          <div class="item-sub">Terminal · ${esc(t.status)} ${t.exit_code !== null ? `(exit ${t.exit_code})` : ''}</div>
        </div>
        ${t.status === 'running' ? `<button class="pill-btn danger" data-kill-term="${esc(t.id)}">Kill</button>` : ''}
      </div>`));

    $('tasksList').innerHTML = rows.length ? rows.join('') : '<div class="empty-state">Tidak ada background task berjalan.</div>';
    $('tasksList').querySelectorAll('[data-stop-job]').forEach((b) => {
      b.onclick = async () => { await api(`/api/omni/jobs/${encodeURIComponent(b.dataset.stopJob)}/stop`, {method:'POST'}); loadTasks(); };
    });
    $('tasksList').querySelectorAll('[data-kill-term]').forEach((b) => {
      b.onclick = async () => { await api(`/api/terminal/${encodeURIComponent(b.dataset.killTerm)}/kill`, {method:'POST'}); loadTasks(); loadTerminal(); };
    });
  }
  $('refreshTasksBtn').onclick = loadTasks;

  /* TAB 5: TERMINAL */
  async function loadTerminal() {
    const { data } = await api(`/api/terminal/sessions?swarm_id=${encodeURIComponent(state.activeId || '')}`);
    const list = data.sessions || [];
    if (!list.length) {
      $('termOut').innerHTML = '<div class="empty-state">Jalankan perintah PowerShell di bawah untuk melihat output langsung di workspace.</div>';
      return;
    }
    $('termOut').innerHTML = list.map((s) => `
      <div class="term-block">
        <div class="term-block-head">
          <span class="mono" style="font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">&gt; ${esc(s.command)}</span>
          <div style="display:flex;align-items:center;gap:6px;">
            <span class="mono muted">${esc(s.status)}${s.exit_code !== null ? ':' + s.exit_code : ''}</span>
            ${s.status === 'running' ? `<button class="pill-btn danger" style="height:20px;font-size:10px;padding:0 6px;" data-term-kill="${esc(s.id)}">Kill</button>` : ''}
          </div>
        </div>
        <pre>${esc(s.output || '(menunggu output...)')}</pre>
      </div>
    `).join('');
    $('termOut').querySelectorAll('[data-term-kill]').forEach((b) => {
      b.onclick = async () => { await api(`/api/terminal/${encodeURIComponent(b.dataset.termKill)}/kill`, {method:'POST'}); loadTerminal(); };
    });
  }
  $('termForm').onsubmit = async (e) => {
    e.preventDefault();
    const cmd = $('termInput').value.trim();
    if (!cmd) return;
    $('termInput').value = '';
    await api('/api/terminal/run', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ swarm_id: state.activeId || '', command: cmd }),
    });
    loadTerminal();
    setTimeout(loadTerminal, 1200);
  };
  $('refreshTermBtn').onclick = loadTerminal;

  /* TAB 6: EMBEDDED BROWSER (NATIVE <webview> IN ELECTRON, IFRAME FALLBACK IN WEB) */
  function mountBrowser() {
    if (state.browserMounted) return;
    state.browserMounted = true;
    const url = $('brUrlInput').value.trim() || 'http://127.0.0.1:8768/';
    const stage = $('browserStage');
    if (window.swarmWindow && window.swarmWindow.isElectron) {
      stage.innerHTML = `<webview id="brFrame" src="${esc(url)}" allowpopups></webview>`;
    } else {
      stage.innerHTML = `<iframe id="brFrame" src="${esc(url)}"></iframe>`;
    }
  }
  function navigateBrowser(url) {
    mountBrowser();
    let u = (url || '').trim();
    if (!u) return;
    if (!/^https?:\/\//i.test(u)) u = 'http://' + u;
    $('brUrlInput').value = u;
    const f = $('brFrame');
    if (f) f.src = u;
  }
  $('brGoBtn').onclick = () => navigateBrowser($('brUrlInput').value);
  $('brExtBtn').onclick = () => window.open($('brUrlInput').value.trim() || 'http://127.0.0.1:8768/', '_blank', 'noopener');
  $('brUrlInput').onkeydown = (e) => { if (e.key === 'Enter') navigateBrowser($('brUrlInput').value); };
  $('brReloadBtn').onclick = () => { const f = $('brFrame'); if (f && f.reload) f.reload(); else if (f) f.src = f.src; };
  $('brBackBtn').onclick = () => { const f = $('brFrame'); if (f && f.goBack) f.goBack(); };
  $('brFwdBtn').onclick = () => { const f = $('brFrame'); if (f && f.goForward) f.goForward(); };

  /* ==================== INIT & POLLING ==================== */
  loadSwarms();
  loadAccounts();
  setInterval(() => {
    loadAccounts();
    if (state.wbTab === 'tasks') loadTasks();
    if (state.wbTab === 'terminal') loadTerminal();
  }, 6000);
})();
</script>
</body>
</html>
"""
