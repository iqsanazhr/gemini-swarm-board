"""Single-file macOS Sequoia HIG + Emil Kowalski UI template for Gemini Swarm Board."""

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
    --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Segoe UI", system-ui, sans-serif;
    --font-mono: "SF Mono", ui-monospace, "Cascadia Code", "Consolas", monospace;

    /* Concentric Radius Scale: window 16px -> card 12px -> inner 8px / 6px */
    --radius-window: 16px;
    --radius-card: 12px;
    --radius-inner: 8px;
    --radius-tight: 6px;

    /* macOS Sequoia HIG — Light */
    --bg-canvas: #EBEBED;
    --bg-window: #FBFBFD;
    --bg-sidebar: rgba(244, 244, 246, 0.84);
    --bg-titlebar: rgba(246, 246, 248, 0.88);
    --bg-surface: #FFFFFF;
    --bg-subtle: rgba(118, 118, 128, 0.07);
    --bg-subtle-hover: rgba(118, 118, 128, 0.13);
    --bg-selected: rgba(0, 122, 255, 0.11);
    --bg-segment: rgba(118, 118, 128, 0.11);
    --bg-segment-active: #FFFFFF;
    --hairline: rgba(0, 0, 0, 0.075);
    --hairline-strong: rgba(0, 0, 0, 0.12);
    --text-primary: #1D1D1F;
    --text-secondary: #636366;
    --text-tertiary: #8E8E93;

    --accent: #007AFF;
    --focus-ring: rgba(0, 122, 255, 0.42);
    --indigo: #5856D6;
    --indigo-soft: rgba(88, 86, 214, 0.10);
    --green: #248A3D;
    --green-dot: #34C759;
    --green-soft: rgba(52, 199, 89, 0.12);
    --amber: #B25000;
    --amber-dot: #FF9500;
    --amber-soft: rgba(255, 149, 0, 0.13);
    --blue-soft: rgba(0, 122, 255, 0.10);
    --red: #D70015;
    --red-dot: #FF3B30;
    --red-soft: rgba(255, 59, 48, 0.11);

    --scrollbar-thumb: rgba(0, 0, 0, 0.16);
    --scrollbar-thumb-hover: rgba(0, 0, 0, 0.28);

    --shadow-window: 0 24px 64px rgba(0, 0, 0, 0.09), 0 2px 10px rgba(0, 0, 0, 0.04);
    --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.035), 0 0 0 0.5px rgba(0, 0, 0, 0.03);
    --shadow-popover: 0 14px 36px rgba(0, 0, 0, 0.12), 0 0 0 0.5px rgba(0, 0, 0, 0.08);
    --shadow-seg: 0 1px 2.5px rgba(0, 0, 0, 0.09), 0 0 0 0.5px rgba(0, 0, 0, 0.04);
    --spotlight-bg: rgba(0, 122, 255, 0.08);
  }

  html[data-theme="dark"] {
    color-scheme: dark;

    /* macOS Sequoia HIG — Dark */
    --bg-canvas: #0D0D0F;
    --bg-window: #1A1A1C;
    --bg-sidebar: rgba(32, 32, 34, 0.84);
    --bg-titlebar: rgba(34, 34, 36, 0.88);
    --bg-surface: #262629;
    --bg-subtle: rgba(142, 142, 147, 0.16);
    --bg-subtle-hover: rgba(142, 142, 147, 0.25);
    --bg-selected: rgba(10, 132, 255, 0.21);
    --bg-segment: rgba(142, 142, 147, 0.20);
    --bg-segment-active: #424246;
    --hairline: rgba(255, 255, 255, 0.085);
    --hairline-strong: rgba(255, 255, 255, 0.15);
    --text-primary: #F5F5F7;
    --text-secondary: #A1A1A6;
    --text-tertiary: #78787D;

    --accent: #0A84FF;
    --focus-ring: rgba(10, 132, 255, 0.55);
    --indigo: #9D9BFF;
    --indigo-soft: rgba(94, 92, 230, 0.22);
    --green: #30D158;
    --green-dot: #30D158;
    --green-soft: rgba(48, 209, 88, 0.17);
    --amber: #FFB340;
    --amber-dot: #FF9F0A;
    --amber-soft: rgba(255, 159, 10, 0.19);
    --blue-soft: rgba(10, 132, 255, 0.19);
    --red: #FF6961;
    --red-dot: #FF453A;
    --red-soft: rgba(255, 69, 58, 0.19);

    --scrollbar-thumb: rgba(255, 255, 255, 0.18);
    --scrollbar-thumb-hover: rgba(255, 255, 255, 0.30);

    --shadow-window: 0 30px 76px rgba(0, 0, 0, 0.58), 0 0 0 0.5px rgba(255, 255, 255, 0.10);
    --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.28), inset 0 0.5px 0 rgba(255, 255, 255, 0.05);
    --shadow-popover: 0 18px 44px rgba(0, 0, 0, 0.52), 0 0 0 0.5px rgba(255, 255, 255, 0.14);
    --shadow-seg: 0 1px 3px rgba(0, 0, 0, 0.36);
    --spotlight-bg: rgba(10, 132, 255, 0.16);
  }

  * {
    box-sizing: border-box;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    scrollbar-width: thin;
    scrollbar-color: var(--scrollbar-thumb) transparent;
  }

  *::-webkit-scrollbar {
    width: 6px;
    height: 6px;
  }
  *::-webkit-scrollbar-track {
    background: transparent;
  }
  *::-webkit-scrollbar-thumb {
    background: var(--scrollbar-thumb);
    border-radius: 999px;
  }
  @media (hover: hover) and (pointer: fine) {
    *::-webkit-scrollbar-thumb:hover {
      background: var(--scrollbar-thumb-hover);
    }
  }

  :focus:not(:focus-visible) {
    outline: none;
  }

  :focus-visible {
    outline: 2px solid var(--focus-ring);
    outline-offset: 2px;
  }

  html, body {
    margin: 0;
    padding: 0;
    height: 100%;
    font-family: var(--font-sans);
    background: var(--bg-canvas);
    color: var(--text-primary);
    overflow: hidden;
  }

  .lucide {
    width: 15px;
    height: 15px;
    flex-shrink: 0;
    display: block;
  }

  .app-frame {
    height: 100%;
    padding: 14px;
    display: flex;
    align-items: stretch;
    justify-content: center;
  }

  .mac-window {
    width: 100%;
    height: 100%;
    max-width: 1680px;
    border-radius: var(--radius-window);
    background: var(--bg-window);
    box-shadow: var(--shadow-window);
    border: 0.5px solid var(--hairline-strong);
    display: grid;
    grid-template-columns: 256px minmax(0, 1fr) 288px;
    grid-template-rows: 48px minmax(0, 1fr);
    overflow: hidden;
  }

  .mac-window.compact {
    grid-template-columns: 0 minmax(0, 1fr) 0;
  }

  .mac-window.compact .sidebar-left,
  .mac-window.compact .sidebar-right {
    opacity: 0;
    pointer-events: none;
    border: 0;
  }

  /* Titlebar */
  .titlebar {
    grid-column: 1 / -1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 16px;
    background: var(--bg-titlebar);
    backdrop-filter: blur(28px) saturate(180%);
    -webkit-backdrop-filter: blur(28px) saturate(180%);
    border-bottom: 1px solid var(--hairline);
    user-select: none;
    gap: 12px;
  }

  .titlebar-left {
    display: flex;
    align-items: center;
    gap: 14px;
    min-width: 0;
  }

  .traffic-lights {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }

  .tl-dot {
    width: 12px;
    height: 12px;
    border-radius: 999px;
    border: 0.5px solid rgba(0, 0, 0, 0.14);
    padding: 0;
    cursor: pointer;
    transition: transform 140ms var(--ease-out);
  }
  .tl-dot:active { transform: scale(0.97); }
  .tl-red { background: #FF5F57; }
  .tl-yellow { background: #FEBC2E; }
  .tl-green { background: #28C840; }

  .brand-title {
    font-size: 13px;
    font-weight: 600;
    letter-spacing: -0.015em;
    color: var(--text-primary);
    white-space: nowrap;
  }

  .titlebar-center {
    font-size: 12px;
    font-family: var(--font-mono);
    color: var(--text-secondary);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    padding: 0 12px;
    font-variant-numeric: tabular-nums;
  }

  .titlebar-right {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }

  .pill-btn {
    height: 28px;
    padding: 0 10px;
    border-radius: var(--radius-inner);
    border: 1px solid var(--hairline);
    background: var(--bg-surface);
    color: var(--text-primary);
    font-family: inherit;
    font-size: 12px;
    font-weight: 500;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    box-shadow: var(--shadow-card);
    white-space: nowrap;
    transition: transform 140ms var(--ease-out), background-color 150ms ease, border-color 150ms ease;
  }
  .pill-btn:active { transform: scale(0.97); }
  @media (hover: hover) and (pointer: fine) {
    .pill-btn:hover {
      background: var(--bg-subtle);
      border-color: var(--hairline-strong);
    }
  }

  .icon-btn {
    width: 28px;
    height: 28px;
    border-radius: var(--radius-tight);
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-secondary);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    padding: 0;
    transition: transform 140ms var(--ease-out), background-color 150ms ease, color 150ms ease;
  }
  .icon-btn:active { transform: scale(0.97); }
  @media (hover: hover) and (pointer: fine) {
    .icon-btn:hover {
      background: var(--bg-subtle);
      color: var(--text-primary);
    }
  }

  /* Left Sidebar */
  .sidebar-left {
    display: flex;
    flex-direction: column;
    min-height: 0;
    background: var(--bg-sidebar);
    backdrop-filter: blur(28px) saturate(180%);
    -webkit-backdrop-filter: blur(28px) saturate(180%);
    border-right: 1px solid var(--hairline);
    padding: 14px 12px 12px;
    gap: 10px;
  }

  .search-wrap {
    position: relative;
  }

  .search-input {
    width: 100%;
    height: 32px;
    padding: 0 10px 0 32px;
    border-radius: var(--radius-inner);
    border: 1px solid var(--hairline);
    background: var(--bg-subtle);
    color: var(--text-primary);
    font-family: inherit;
    font-size: 12.5px;
    transition: background-color 150ms ease, border-color 150ms ease;
  }
  .search-input::placeholder { color: var(--text-tertiary); }
  .search-input:focus {
    background: var(--bg-surface);
    border-color: var(--accent);
  }

  .search-icon {
    position: absolute;
    left: 10px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-tertiary);
    pointer-events: none;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }

  .section-label {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.045em;
    color: var(--text-tertiary);
    padding: 6px 8px 2px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-variant-numeric: tabular-nums;
  }

  .room-list {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 2px;
    padding-right: 2px;
  }

  .room-item {
    width: 100%;
    text-align: left;
    border: 0;
    background: transparent;
    color: var(--text-primary);
    padding: 9px 10px;
    border-radius: var(--radius-inner);
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 3px;
    font-family: inherit;
    /* High-frequency room switching: 0ms instant response */
    transition: none;
  }
  .room-item:active { transform: scale(0.97); }
  .room-item.active {
    background: var(--bg-selected);
  }
  @media (hover: hover) and (pointer: fine) {
    .room-item:not(.active):hover {
      background: var(--bg-subtle);
    }
  }

  .room-row-top {
    display: flex;
    align-items: center;
    gap: 7px;
    min-width: 0;
  }

  .status-dot {
    width: 7px;
    height: 7px;
    border-radius: 999px;
    flex-shrink: 0;
    background: var(--text-tertiary);
  }
  .status-dot.live { background: var(--green-dot); }
  .status-dot.amber { background: var(--amber-dot); }
  .status-dot.red { background: var(--red-dot); }

  .room-name {
    font-size: 12.5px;
    font-weight: 500;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    flex: 1;
  }

  .room-meta {
    font-size: 11px;
    color: var(--text-secondary);
    padding-left: 14px;
    display: flex;
    justify-content: space-between;
    font-variant-numeric: tabular-nums;
  }

  .sidebar-footer {
    border-top: 1px solid var(--hairline);
    padding-top: 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }

  .sse-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 11px;
    font-family: var(--font-mono);
    color: var(--text-secondary);
    padding: 4px 9px;
    border-radius: var(--radius-tight);
    background: var(--bg-subtle);
    font-variant-numeric: tabular-nums;
  }

  /* Center Workspace */
  .main-pane {
    display: flex;
    flex-direction: column;
    min-width: 0;
    min-height: 0;
    background: var(--bg-window);
  }

  .workspace-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 24px;
    border-bottom: 1px solid var(--hairline);
    gap: 14px;
    position: relative;
  }

  .header-title-group {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }

  .room-heading {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: -0.02em;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .meta-pill {
    font-size: 11.5px;
    font-family: var(--font-mono);
    color: var(--text-secondary);
    background: var(--bg-subtle);
    padding: 3px 8px;
    border-radius: var(--radius-tight);
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }

  .header-controls {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }

  /* macOS Segmented Control — 0ms instant for high-frequency tab switch */
  .segmented {
    position: relative;
    display: inline-grid;
    grid-template-columns: 1fr 1fr;
    background: var(--bg-segment);
    padding: 2px;
    border-radius: var(--radius-inner);
    user-select: none;
  }

  .seg-thumb {
    position: absolute;
    top: 2px;
    bottom: 2px;
    left: 2px;
    width: calc(50% - 2px);
    border-radius: var(--radius-tight);
    background: var(--bg-segment-active);
    box-shadow: var(--shadow-seg);
    transform: translateX(0);
    transition: transform 0ms;
    pointer-events: none;
  }
  .segmented[data-index="1"] .seg-thumb {
    transform: translateX(100%);
  }

  .seg-btn {
    position: relative;
    z-index: 1;
    border: 0;
    background: transparent;
    color: var(--text-primary);
    font-family: inherit;
    font-size: 12px;
    font-weight: 500;
    padding: 5px 12px;
    border-radius: var(--radius-tight);
    cursor: pointer;
    white-space: nowrap;
    transition: none;
  }
  .seg-btn:active { transform: scale(0.97); }

  /* Origin-Aware Popover Filter */
  .popover {
    position: absolute;
    top: calc(100% - 4px);
    right: 24px;
    min-width: 204px;
    background: var(--bg-surface);
    border-radius: var(--radius-card);
    box-shadow: var(--shadow-popover);
    padding: 6px;
    z-index: 40;
    transform-origin: top right;
    opacity: 0;
    transform: scale(0.96) translateY(-4px);
    pointer-events: none;
    transition: opacity 150ms var(--ease-out), transform 160ms var(--ease-out);
  }
  .popover.open {
    opacity: 1;
    transform: scale(1) translateY(0);
    pointer-events: auto;
  }

  .pop-item {
    width: 100%;
    text-align: left;
    border: 0;
    background: transparent;
    color: var(--text-primary);
    padding: 7px 10px;
    border-radius: var(--radius-tight);
    font-family: inherit;
    font-size: 12.5px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: transform 140ms var(--ease-out), background-color 140ms ease, color 140ms ease;
  }
  .pop-item:active { transform: scale(0.97); }
  .pop-item.active {
    background: var(--bg-selected);
    color: var(--accent);
    font-weight: 500;
  }
  @media (hover: hover) and (pointer: fine) {
    .pop-item:not(.active):hover { background: var(--bg-subtle); }
  }

  /* Message Feed */
  .feed {
    flex: 1;
    overflow-y: auto;
    padding: 10px 24px 22px;
    display: flex;
    flex-direction: column;
  }

  .msg-row {
    position: relative;
    display: grid;
    grid-template-columns: 38px minmax(0, 1fr);
    gap: 14px;
    padding: 16px 12px;
    border-radius: var(--radius-inner);
    transition: background-color 200ms var(--ease-out);
  }
  /* Inset hairline divider ala macOS */
  .msg-row:not(:last-child)::after {
    content: "";
    position: absolute;
    left: 64px;
    right: 12px;
    bottom: 0;
    height: 1px;
    background: var(--hairline);
    pointer-events: none;
  }
  .msg-row.spotlight {
    background: var(--spotlight-bg);
  }
  .msg-row.is-new {
    animation: msgEnter 180ms var(--ease-out) both;
  }

  @keyframes msgEnter {
    from {
      opacity: 0;
      transform: scale(0.97) translateY(4px);
    }
    to {
      opacity: 1;
      transform: scale(1) translateY(0);
    }
  }

  .avatar-img {
    width: 38px;
    height: 38px;
    border-radius: var(--radius-inner);
    display: block;
    object-fit: cover;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.09);
  }

  .avatar-sm {
    width: 30px;
    height: 30px;
    border-radius: var(--radius-tight);
    display: block;
    object-fit: cover;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.09);
    flex-shrink: 0;
  }

  .msg-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 5px;
  }

  .msg-sender-line {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .sender-name {
    font-size: 13.5px;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: -0.015em;
  }

  .seq-pill {
    font-size: 11px;
    font-family: var(--font-mono);
    color: var(--text-secondary);
    font-variant-numeric: tabular-nums;
  }

  .msg-ts {
    font-size: 11px;
    font-family: var(--font-mono);
    color: var(--text-tertiary);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  .chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 7px;
  }

  .chip {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    font-weight: 500;
    padding: 2px 7px;
    border-radius: var(--radius-tight);
    line-height: 1.4;
    font-family: var(--font-mono);
    font-variant-numeric: tabular-nums;
  }

  .chip-done { background: var(--green-soft); color: var(--green); }
  .chip-blocker { background: var(--red-soft); color: var(--red); }
  .chip-mention-coord { background: var(--indigo-soft); color: var(--indigo); }
  .chip-mention-writer { background: var(--green-soft); color: var(--green); }
  .chip-mention-verifier { background: var(--amber-soft); color: var(--amber); }
  .chip-mention-other { background: var(--blue-soft); color: var(--accent); }

  .chip-ref {
    background: var(--bg-subtle);
    color: var(--text-secondary);
    border: 0;
    cursor: pointer;
    transition: transform 140ms var(--ease-out), background-color 140ms ease, color 140ms ease;
  }
  .chip-ref:active { transform: scale(0.97); }
  @media (hover: hover) and (pointer: fine) {
    .chip-ref:hover { background: var(--blue-soft); color: var(--accent); }
  }

  .msg-body {
    margin: 0;
    max-width: 68ch;
    font-size: 13.5px;
    line-height: 1.56;
    color: var(--text-primary);
    white-space: pre-wrap;
    word-break: break-word;
  }

  .expand-btn {
    margin-top: 7px;
    padding: 3px 9px;
    border-radius: var(--radius-tight);
    border: 1px solid var(--hairline);
    background: var(--bg-subtle);
    color: var(--accent);
    font-family: inherit;
    font-size: 11.5px;
    font-weight: 500;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    transition: transform 140ms var(--ease-out), background-color 140ms ease, border-color 140ms ease;
  }
  .expand-btn:active { transform: scale(0.97); }
  @media (hover: hover) and (pointer: fine) {
    .expand-btn:hover {
      background: var(--blue-soft);
      border-color: var(--hairline-strong);
    }
  }

  .inline-ref {
    border: 0;
    padding: 0 5px;
    margin: 0 1px;
    border-radius: var(--radius-tight);
    background: var(--bg-subtle);
    color: var(--accent);
    font-family: var(--font-mono);
    font-size: 12px;
    font-variant-numeric: tabular-nums;
    cursor: pointer;
    transition: transform 140ms var(--ease-out), background-color 140ms ease;
  }
  .inline-ref:active { transform: scale(0.97); }
  @media (hover: hover) and (pointer: fine) {
    .inline-ref:hover { background: var(--blue-soft); }
  }

  .empty-state {
    margin: auto;
    text-align: center;
    padding: 40px 20px;
    color: var(--text-secondary);
    font-size: 13px;
  }

  .new-room-wrap {
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }

  .new-room-btn {
    width: 20px;
    height: 20px;
    border-radius: 5px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-secondary);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    padding: 0;
    transition: transform 120ms var(--ease-out), background-color 140ms ease, color 140ms ease;
  }
  .new-room-btn:active { transform: scale(0.92); }
  @media (hover: hover) and (pointer: fine) {
    .new-room-btn:hover { background: var(--bg-subtle-hover); color: var(--text-primary); }
  }

  .new-room-popover {
    position: absolute;
    top: calc(100% + 6px);
    right: -4px;
    width: 224px;
    background: var(--bg-surface);
    border-radius: 12px;
    box-shadow: var(--shadow-popover);
    padding: 10px;
    z-index: 50;
    transform-origin: top right;
    opacity: 0;
    transform: scale(0.95) translateY(-4px);
    pointer-events: none;
    transition: opacity 150ms var(--ease-out), transform 150ms var(--ease-out);
  }
  .new-room-popover.open {
    opacity: 1;
    transform: scale(1) translateY(0);
    pointer-events: auto;
  }

  .new-room-input {
    width: 100%;
    height: 30px;
    padding: 0 9px;
    border-radius: 7px;
    border: 1px solid var(--hairline-strong);
    background: var(--bg-subtle);
    color: var(--text-primary);
    font-family: inherit;
    font-size: 12.5px;
    outline: none;
    margin-bottom: 8px;
    transition: border-color 140ms ease, background-color 140ms ease;
  }
  .new-room-input:focus {
    border-color: var(--accent);
    background: var(--bg-surface);
  }

  .new-room-submit {
    width: 100%;
    height: 28px;
    border-radius: 7px;
    border: 0;
    background: var(--accent);
    color: #FFFFFF;
    font-family: inherit;
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    transition: transform 120ms var(--ease-out), opacity 140ms ease;
  }
  .new-room-submit:active { transform: scale(0.97); }
  .new-room-submit:disabled { opacity: 0.45; cursor: default; }

  /* Composer */
  .composer-wrap {
    padding: 12px 24px 18px;
    border-top: 1px solid var(--hairline);
    background: var(--bg-window);
  }

  .composer {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    padding: 6px 6px 6px 14px;
    border-radius: var(--radius-card);
    border: 1px solid var(--hairline-strong);
    background: var(--bg-subtle);
    transition: border-color 150ms ease, background-color 150ms ease;
  }
  .composer:focus-within {
    border-color: var(--accent);
    background: var(--bg-surface);
  }

  .composer-input {
    flex: 1;
    border: 0;
    background: transparent;
    color: var(--text-primary);
    font-family: inherit;
    font-size: 13px;
    line-height: 1.48;
    resize: none;
    max-height: 120px;
    padding: 5px 0;
  }
  .composer-input:focus-visible {
    outline: none;
  }
  .composer-input::placeholder { color: var(--text-tertiary); }

  .composer-toggle {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 11.5px;
    font-family: var(--font-mono);
    color: var(--text-secondary);
    padding: 5px 8px;
    border-radius: var(--radius-tight);
    cursor: pointer;
    user-select: none;
    white-space: nowrap;
  }
  .composer-toggle input { accent-color: var(--green-dot); margin: 0; }

  .send-btn {
    width: 30px;
    height: 30px;
    border-radius: var(--radius-inner);
    border: 0;
    background: var(--accent);
    color: #FFFFFF;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    flex-shrink: 0;
    padding: 0;
    transition: transform 140ms var(--ease-out), opacity 140ms ease, background-color 140ms ease;
  }
  .send-btn:active { transform: scale(0.97); }
  .send-btn:disabled { opacity: 0.4; cursor: default; }

  /* Right Inspector — Members & Active File Locks only */
  .sidebar-right {
    display: flex;
    flex-direction: column;
    min-height: 0;
    background: var(--bg-sidebar);
    backdrop-filter: blur(28px) saturate(180%);
    -webkit-backdrop-filter: blur(28px) saturate(180%);
    border-left: 1px solid var(--hairline);
    padding: 14px;
    gap: 14px;
    overflow-y: auto;
  }

  .inspector-card {
    background: var(--bg-surface);
    border: 1px solid var(--hairline);
    border-radius: var(--radius-card);
    box-shadow: var(--shadow-card);
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .card-title {
    margin: 0;
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 0.02em;
    text-transform: uppercase;
    color: var(--text-secondary);
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-variant-numeric: tabular-nums;
  }

  .member-row {
    position: relative;
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 8px 4px;
    border-radius: var(--radius-inner);
  }
  .member-row:not(:last-child)::after {
    content: "";
    position: absolute;
    left: 44px;
    right: 4px;
    bottom: 0;
    height: 1px;
    background: var(--hairline);
    pointer-events: none;
  }

  .member-info {
    flex: 1;
    min-width: 0;
  }

  .member-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }

  .member-name {
    font-size: 12.5px;
    font-weight: 600;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .member-sub {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    margin-top: 3px;
    font-size: 10.5px;
    color: var(--text-tertiary);
    font-family: var(--font-mono);
    font-variant-numeric: tabular-nums;
  }

  .status-pill {
    font-size: 10.5px;
    font-weight: 600;
    padding: 1.5px 7px;
    border-radius: 999px;
    line-height: 1.4;
    flex-shrink: 0;
  }
  .st-done { background: var(--green-soft); color: var(--green); }
  .st-working { background: var(--indigo-soft); color: var(--indigo); }
  .st-waiting { background: var(--amber-soft); color: var(--amber); }
  .st-blocked { background: var(--red-soft); color: var(--red); }

  .member-task-summary {
    margin-top: 6px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .member-progress-row {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .member-progress-track {
    flex: 1;
    height: 3px;
    border-radius: 999px;
    background: var(--bg-subtle-hover);
    overflow: hidden;
  }

  .member-progress-fill {
    height: 100%;
    border-radius: 999px;
    background: var(--accent);
    transition: width 220ms var(--ease-out);
  }
  .member-progress-fill.done { background: var(--green-dot); }
  .member-progress-fill.blocked { background: var(--red-dot); }

  .member-progress-label {
    font-size: 10px;
    font-family: var(--font-mono);
    color: var(--text-tertiary);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  .member-current-task {
    font-size: 11px;
    color: var(--text-secondary);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    display: flex;
    align-items: center;
    gap: 4px;
    cursor: pointer;
    border: 0;
    background: transparent;
    padding: 0;
    text-align: left;
    font-family: inherit;
    width: 100%;
  }

  .member-checklist {
    margin-top: 5px;
    padding: 6px 8px;
    border-radius: 8px;
    background: var(--bg-subtle);
    display: flex;
    flex-direction: column;
    gap: 4px;
    animation: msgEnter 160ms var(--ease-out) both;
  }

  .task-item {
    display: flex;
    align-items: flex-start;
    gap: 6px;
    font-size: 11px;
    line-height: 1.38;
    color: var(--text-primary);
  }
  .task-item.done { color: var(--text-tertiary); text-decoration: line-through; }
  .task-item.blocked { color: var(--red); }

  .task-glyph {
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 700;
    width: 12px;
    flex-shrink: 0;
    text-align: center;
    margin-top: 1px;
  }
  .task-glyph.done { color: var(--green-dot); }
  .task-glyph.in_progress { color: var(--indigo); }
  .task-glyph.blocked { color: var(--red-dot); }
  .task-glyph.pending { color: var(--text-tertiary); }

  .member-chat-btn {
    margin-top: 6px;
    width: 100%;
    height: 24px;
    border-radius: var(--radius-tight);
    border: 1px solid var(--hairline);
    background: var(--bg-subtle);
    color: var(--text-secondary);
    font-family: inherit;
    font-size: 10.5px;
    font-weight: 500;
    cursor: pointer;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    padding: 0 7px;
    text-align: left;
    transition: transform 140ms var(--ease-out), background-color 140ms ease, color 140ms ease;
  }
  .member-chat-btn:active { transform: scale(0.97); }
  @media (hover: hover) and (pointer: fine) {
    .member-chat-btn:hover { background: var(--blue-soft); color: var(--accent); }
  }

  .mode-badge {
    background: var(--bg-subtle);
    color: var(--text-secondary);
    padding: 1px 5px;
    border-radius: 4px;
    font-size: 10px;
  }

  .lock-empty {
    text-align: center;
    padding: 16px 8px;
    color: var(--text-tertiary);
    font-size: 12px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 7px;
  }

  .lock-item {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 8px 9px;
    border-radius: var(--radius-inner);
    background: var(--bg-subtle);
    font-size: 11px;
  }
  .lock-item-icon {
    color: var(--text-secondary);
    margin-top: 1px;
  }
  .lock-item-meta {
    min-width: 0;
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .lock-path {
    font-family: var(--font-mono);
    color: var(--text-primary);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .lock-owner {
    color: var(--text-secondary);
  }

  /* Room Archive Filter & Hover Actions */
  .room-tabs {
    display: inline-grid;
    grid-template-columns: 1fr 1fr;
    background: var(--bg-segment);
    padding: 2px;
    border-radius: 7px;
    gap: 2px;
  }
  .room-tab-btn {
    border: 0;
    background: transparent;
    color: var(--text-secondary);
    font-family: inherit;
    font-size: 11px;
    font-weight: 500;
    padding: 3px 6px;
    border-radius: 5px;
    cursor: pointer;
    transition: background-color 140ms ease, color 140ms ease;
  }
  .room-tab-btn.active {
    background: var(--bg-segment-active);
    color: var(--text-primary);
    box-shadow: var(--shadow-seg);
  }
  .room-item-wrap {
    position: relative;
    display: flex;
    align-items: center;
  }
  .room-item-wrap .room-item { flex: 1; padding-right: 48px; }
  .room-actions {
    position: absolute;
    right: 6px;
    top: 50%;
    transform: translateY(-50%);
    display: flex;
    gap: 2px;
    opacity: 0;
    pointer-events: none;
    transition: opacity 140ms ease;
  }
  .room-item-wrap:focus-within .room-actions { opacity: 1; pointer-events: auto; }
  @media (hover: hover) and (pointer: fine) {
    .room-item-wrap:hover .room-actions { opacity: 1; pointer-events: auto; }
  }
  .room-act-btn {
    width: 20px;
    height: 20px;
    border-radius: 5px;
    border: 0;
    background: var(--bg-surface);
    color: var(--text-secondary);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    padding: 0;
    font-size: 11px;
    box-shadow: var(--shadow-card);
    transition: transform 120ms var(--ease-out), color 140ms ease, background-color 140ms ease;
  }
  .room-act-btn:active { transform: scale(0.92); }
  .room-act-btn.danger:hover { color: var(--red); background: var(--red-soft); }

  /* File Preview / Diff Modal */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.28);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 100;
    opacity: 0;
    pointer-events: none;
    transition: opacity 160ms var(--ease-out);
  }
  .modal-backdrop.open { opacity: 1; pointer-events: auto; }
  .modal-card {
    width: min(820px, 92vw);
    max-height: 82vh;
    background: var(--bg-surface);
    border: 1px solid var(--hairline-strong);
    border-radius: 14px;
    box-shadow: var(--shadow-popover);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    transform: scale(0.95);
    transition: transform 180ms var(--ease-out);
  }
  .modal-backdrop.open .modal-card { transform: scale(1); }
  .modal-head {
    padding: 12px 16px;
    border-bottom: 1px solid var(--hairline);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .modal-title {
    font-size: 13px;
    font-weight: 600;
    font-family: var(--font-mono);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .modal-pre {
    margin: 0;
    padding: 14px 16px;
    overflow: auto;
    font-family: var(--font-mono);
    font-size: 12px;
    line-height: 1.5;
    background: var(--bg-window);
    color: var(--text-primary);
    flex: 1;
    white-space: pre;
  }
  .diff-add { color: var(--green); display: block; background: var(--green-soft); }
  .diff-del { color: var(--red); display: block; background: var(--red-soft); }
  .diff-hdr { color: var(--accent); display: block; font-weight: 600; }

  .lock-item { cursor: pointer; }
  .wt-badge {
    font-size: 9.5px;
    font-family: var(--font-mono);
    background: var(--blue-soft);
    color: var(--accent);
    padding: 1px 4px;
    border-radius: 4px;
    margin-left: 4px;
  }

  html.is-electron .app-frame { padding: 0; }
  html.is-electron .mac-window {
    border-radius: 0;
    max-width: none;
    border: 0;
    box-shadow: none;
  }
  html.is-electron .titlebar { -webkit-app-region: drag; }
  html.is-electron .titlebar button,
  html.is-electron .titlebar .traffic-lights,
  html.is-electron .titlebar .titlebar-right {
    -webkit-app-region: no-drag;
  }

  /* Toast */
  .toast {
    position: fixed;
    bottom: 24px;
    left: 50%;
    transform: translateX(-50%) translateY(8px) scale(0.96);
    background: var(--text-primary);
    color: var(--bg-window);
    padding: 8px 14px;
    border-radius: var(--radius-inner);
    font-size: 12px;
    font-weight: 500;
    opacity: 0;
    pointer-events: none;
    z-index: 90;
    box-shadow: var(--shadow-popover);
    transition: opacity 150ms var(--ease-out), transform 180ms var(--ease-out);
  }
  .toast.show {
    opacity: 1;
    transform: translateX(-50%) translateY(0) scale(1);
  }

  @media (max-width: 960px) {
    .app-frame { padding: 0; }
    .mac-window {
      border-radius: 0;
      grid-template-columns: 204px minmax(0, 1fr);
    }
    .sidebar-right { display: none; }
  }

  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: 0.001ms !important;
      animation-iteration-count: 1 !important;
      transition-duration: 0.001ms !important;
    }
  }
</style>
</head>
<body>
<div class="app-frame">
  <div class="mac-window" id="macWindow">
    <!-- Titlebar -->
    <header class="titlebar">
      <div class="titlebar-left">
        <div class="traffic-lights">
          <button class="tl-dot tl-red" type="button" title="Refresh" id="btnDotRefresh" aria-label="Refresh"></button>
          <button class="tl-dot tl-yellow" type="button" title="Theme Light/Dark" id="btnDotTheme" aria-label="Toggle Theme"></button>
          <button class="tl-dot tl-green" type="button" title="Focus Mode" id="btnDotFocus" aria-label="Toggle Focus Mode"></button>
        </div>
        <span class="brand-title">Gemini Swarm Board</span>
      </div>
      <div class="titlebar-center" id="titlebarRoom">—</div>
      <div class="titlebar-right">
        <button class="pill-btn" id="btnGhost" type="button" title="Sembunyikan Gemini Desktop (Ghost Mode alpha=1, klik tembus)">
          <svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"/><path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/><path d="M6.61 6.61A13.526 13.526 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/><line x1="2" y1="2" x2="22" y2="22"/></svg>
          <span id="ghostLabel">Sembunyikan</span>
        </button>
        <button class="pill-btn" id="btnBringGemini" type="button" title="Fokuskan & tampilkan jendela Gemini Desktop">
          <svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M10 4v4"/><path d="M2 8h20"/><path d="M6 4v4"/></svg>
          <span>Buka Jendela Gemini</span>
        </button>
        <button class="pill-btn" id="btnTheme" type="button" title="Ganti tema Light / Dark" aria-label="Ganti tema Light / Dark">
          <span id="themeIcon" aria-hidden="true"></span>
          <span id="themeLabel">Dark</span>
        </button>
        <button class="icon-btn" id="btnRefresh" type="button" title="Muat ulang" aria-label="Muat ulang">
          <svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/></svg>
        </button>
      </div>
    </header>

    <!-- Left Sidebar -->
    <aside class="sidebar-left">
      <div class="search-wrap">
        <span class="search-icon" aria-hidden="true">
          <svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
        </span>
        <input id="roomSearch" class="search-input" type="search" placeholder="Filter rooms..." autocomplete="off" />
      </div>
      <div class="section-label">
        <span>Rooms</span>
        <div class="new-room-wrap">
          <span id="roomCount">0</span>
          <button class="new-room-btn" id="btnNewRoom" type="button" title="Buat room swarm baru" aria-label="Buat room swarm baru">
            <svg class="lucide" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="M12 5v14"/></svg>
          </button>
          <div class="new-room-popover" id="newRoomPopover" role="dialog" aria-label="Room swarm baru">
            <input id="newRoomTitle" class="new-room-input" type="text" placeholder="Judul proyek swarm..." maxlength="60" autocomplete="off" />
            <button id="btnCreateRoom" class="new-room-submit" type="button">Buat Room</button>
          </div>
        </div>
      </div>
      <div class="room-tabs" id="roomTabs">
        <button class="room-tab-btn active" data-state="active" type="button">Active</button>
        <button class="room-tab-btn" data-state="archived" type="button">Archived</button>
      </div>
      <div class="room-list" id="roomList"></div>
      <div class="sidebar-footer">
        <span class="sse-badge" id="sseBadge">
          <span class="status-dot" id="sseDot"></span>
          <span id="sseText">Connecting…</span>
        </span>
      </div>
    </aside>

    <!-- Main Board -->
    <main class="main-pane">
      <div class="workspace-header">
        <div class="header-title-group">
          <h1 class="room-heading" id="roomTitle">Pilih room swarm</h1>
          <span class="meta-pill" id="roomMeta">0 msgs</span>
        </div>
        <div class="header-controls">
          <div class="segmented" id="channelSeg" data-index="0">
            <span class="seg-thumb"></span>
            <button class="seg-btn" data-channel="main" type="button">#main</button>
            <button class="seg-btn" data-channel="*" type="button">All</button>
          </div>
          <button class="pill-btn" id="btnFilter" type="button" aria-haspopup="menu">
            <svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h18"/><path d="M7 12h10"/><path d="M10 18h4"/></svg>
            <span>Filter</span>
            <span id="filterActiveDot" class="status-dot live" style="display:none"></span>
          </button>
        </div>
        <div class="popover" id="filterPopover" role="menu"></div>
      </div>

      <div class="feed" id="feed">
        <div class="empty-state">Belum ada room swarm dipilih.</div>
      </div>

      <div class="composer-wrap">
        <div class="composer">
          <textarea id="composerInput" class="composer-input" rows="1" placeholder="Ketik tugas untuk Coordinator…"></textarea>
          <label class="composer-toggle" title="Otomatis buka / kirim ke chat Coordinator di Gemini Desktop (mode Tugas)">
            <input type="checkbox" id="chkGemini" checked />
            <span>Gemini</span>
          </label>
          <label class="composer-toggle" title="Tandai pesan dengan awalan [done]">
            <input type="checkbox" id="chkDone" />
            <span>[done]</span>
          </label>
          <button class="send-btn" id="btnSend" type="button" title="Kirim pesan" aria-label="Kirim pesan">
            <svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 7-7 7 7"/><path d="M12 19V5"/></svg>
          </button>
        </div>
      </div>
    </main>

    <!-- Right Inspector: Members & Active File Locks -->
    <aside class="sidebar-right">
      <section class="inspector-card">
        <h2 class="card-title">
          <span>Members</span>
          <span id="memberCount">0</span>
        </h2>
        <div id="membersList"></div>
      </section>

      <section class="inspector-card">
        <h2 class="card-title">
          <span>Active File Locks</span>
          <span id="lockCount">0</span>
        </h2>
        <div id="locksList"></div>
      </section>
    </aside>
  </div>
</div>

<div class="modal-backdrop" id="previewModal" role="dialog" aria-modal="true" aria-label="Preview File / Diff">
  <div class="modal-card">
    <div class="modal-head">
      <span class="modal-title" id="previewTitle">Preview</span>
      <span class="meta-pill" id="previewMode">file</span>
      <button class="icon-btn" id="btnClosePreview" type="button" title="Tutup (ESC)" aria-label="Tutup">×</button>
    </div>
    <pre class="modal-pre" id="previewBody"></pre>
  </div>
</div>

<div class="toast" id="toast" role="status" aria-live="polite"></div>

<script>
(() => {
  const COLLAPSE_LIMIT = 220;

  const ICONS = {
    moon: `<svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>`,
    sun: `<svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>`,
    lock: `<svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>`,
  };

  const state = {
    swarms: [],
    activeId: null,
    snapshot: null,
    channel: "main",
    filterKey: "all",
    roomQuery: "",
    knownSeqs: new Set(),
    expandedSeqs: new Set(),
    expandedMembers: new Set(),
    es: null,
  };

  const $ = (id) => document.getElementById(id);

  function avatarFor(name, role, status) {
    if (status === "blocked") return "/assets/avatars/blocked.png";
    const key = `${name || ""} ${role || ""}`.toLowerCase();
    if (/(coord|lead|manager|orchestr)/.test(key)) return "/assets/avatars/coordinator.png";
    if (/(verif|qa|review|test|ping|audit)/.test(key)) return "/assets/avatars/verifier.png";
    if (/(research|scout|explor|doc|search)/.test(key)) return "/assets/avatars/researcher.png";
    return "/assets/avatars/writer.png";
  }

  function mentionClass(name) {
    const k = (name || "").toLowerCase();
    if (/(coord|lead|manager)/.test(k)) return "chip-mention-coord";
    if (/(verif|qa|review|test|ping)/.test(k)) return "chip-mention-verifier";
    if (/(writer|author|backend|frontend|build)/.test(k)) return "chip-mention-writer";
    return "chip-mention-other";
  }

  function fmtTime(iso) {
    if (!iso) return "";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return iso.slice(11, 19);
    return d.toLocaleTimeString("id-ID", { hour12: false, hour: "2-digit", minute: "2-digit", second: "2-digit" });
  }

  function fmtElapsed(messages) {
    if (!messages || messages.length < 2) return null;
    const t0 = new Date(messages[0].ts).getTime();
    const t1 = new Date(messages[messages.length - 1].ts).getTime();
    if (Number.isNaN(t0) || Number.isNaN(t1) || t1 < t0) return null;
    const sec = Math.floor((t1 - t0) / 1000);
    const m = String(Math.floor(sec / 60)).padStart(2, "0");
    const s = String(sec % 60).padStart(2, "0");
    return `${m}:${s}`;
  }

  function truncateMessage(text, limit = COLLAPSE_LIMIT) {
    if (text.length <= limit) return text;
    const slice = text.slice(0, limit);
    const lastSpace = slice.lastIndexOf(" ");
    const clean = lastSpace > limit * 0.72 ? slice.slice(0, lastSpace) : slice;
    return `${clean.trimEnd()}…`;
  }

  function showToast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove("show"), 2000);
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("swarm-theme", theme);
    const isDark = theme === "dark";
    $("themeIcon").innerHTML = isDark ? ICONS.sun : ICONS.moon;
    $("themeLabel").textContent = isDark ? "Light" : "Dark";
  }

  function toggleTheme() {
    const cur = document.documentElement.getAttribute("data-theme") || "light";
    applyTheme(cur === "dark" ? "light" : "dark");
  }

  function renderRooms() {
    const q = state.roomQuery.trim().toLowerCase();
    const showState = state.roomStateFilter || "active";
    const filtered = state.swarms.filter((r) => {
      const rState = r.state || "active";
      if (rState !== showState) return false;
      return !q || r.swarm_id.toLowerCase().includes(q) || (r.title || "").toLowerCase().includes(q);
    });
    $("roomCount").textContent = String(filtered.length);
    const list = $("roomList");
    list.textContent = "";
    if (!filtered.length) {
      const empty = document.createElement("div");
      empty.className = "empty-state";
      empty.style.padding = "20px 8px";
      empty.textContent = "Tidak ada room.";
      list.appendChild(empty);
      return;
    }
    for (const r of filtered) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "room-item" + (r.swarm_id === state.activeId ? " active" : "");
      btn.addEventListener("click", () => selectRoom(r.swarm_id));

      const top = document.createElement("div");
      top.className = "room-row-top";
      const dot = document.createElement("span");
      dot.className = "status-dot" + (r.swarm_id === state.activeId ? " live" : "");
      const nm = document.createElement("span");
      nm.className = "room-name";
      nm.textContent = r.title || r.swarm_id;
      top.append(dot, nm);

      const meta = document.createElement("div");
      meta.className = "room-meta";
      const left = document.createElement("span");
      left.textContent = `${r.message_count} msgs · ${r.member_count} agents`;
      const right = document.createElement("span");
      right.textContent = `#${r.last_seq}`;
      meta.append(left, right);

      btn.append(top, meta);
      const wrap = document.createElement("div");
      wrap.className = "room-item-wrap";
      const acts = document.createElement("div");
      acts.className = "room-actions";

      const isArch = (r.state || "active") === "archived";
      const archBtn = document.createElement("button");
      archBtn.type = "button";
      archBtn.className = "room-act-btn";
      archBtn.title = isArch ? "Pulihkan room" : "Arsipkan room";
      archBtn.textContent = isArch ? "↺" : "▣";
      archBtn.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        await fetch(`/api/swarms/${encodeURIComponent(r.swarm_id)}/archive`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ archived: !isArch }),
        });
        showToast(isArch ? "Room dipulihkan" : "Room diarsipkan");
        await loadSwarms(false);
      });

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "room-act-btn danger";
      delBtn.title = "Hapus room permanen";
      delBtn.textContent = "×";
      delBtn.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        if (!confirm(`Hapus permanen room "${r.title || r.swarm_id}"?`)) return;
        await fetch(`/api/swarms/${encodeURIComponent(r.swarm_id)}/delete`, { method: "POST" });
        if (state.activeId === r.swarm_id) {
          state.activeId = null;
          state.snapshot = null;
        }
        showToast("Room dihapus");
        await loadSwarms(true);
      });

      acts.append(archBtn, delBtn);
      wrap.append(btn, acts);
      list.appendChild(wrap);
    }
  }

  function appendRichText(container, text) {
    const re = /(Ref\s+#\d+|#\d+)/gi;
    let last = 0;
    let m;
    while ((m = re.exec(text)) !== null) {
      if (m.index > last) container.appendChild(document.createTextNode(text.slice(last, m.index)));
      const seqNum = (m[0].match(/\d+/) || [""])[0];
      const b = document.createElement("button");
      b.type = "button";
      b.className = "inline-ref";
      b.textContent = m[0];
      b.addEventListener("click", () => jumpToSeq(Number(seqNum)));
      container.appendChild(b);
      last = m.index + m[0].length;
    }
    if (last < text.length) container.appendChild(document.createTextNode(text.slice(last)));
  }

  function jumpToSeq(seq) {
    const target = document.querySelector(`[data-seq="${seq}"]`);
    if (!target) {
      showToast(`Pesan #${seq} tidak ada di filter saat ini`);
      return;
    }
    target.scrollIntoView({ behavior: "smooth", block: "center" });
    target.classList.remove("spotlight");
    void target.offsetWidth;
    target.classList.add("spotlight");
    setTimeout(() => target.classList.remove("spotlight"), 1400);
  }

  function renderFilterPopover() {
    const pop = $("filterPopover");
    pop.textContent = "";
    const options = [
      { key: "all", label: "Semua pesan" },
      { key: "done", label: "Hanya [done]" },
      { key: "blocker", label: "Hanya [blocker]" },
    ];
    const members = state.snapshot ? Object.keys(state.snapshot.members || {}) : [];
    for (const nm of members) options.push({ key: `sender:${nm}`, label: `Dari: ${nm}` });

    for (const opt of options) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "pop-item" + (state.filterKey === opt.key ? " active" : "");
      b.textContent = opt.label;
      b.addEventListener("click", () => {
        state.filterKey = opt.key;
        pop.classList.remove("open");
        $("filterActiveDot").style.display = opt.key === "all" ? "none" : "inline-block";
        renderBoard(false);
      });
      pop.appendChild(b);
    }
  }

  function renderBoard(animateNew = false, preserveScroll = false) {
    const snap = state.snapshot;
    if (!snap) return;

    const title = snap.swarm?.title || snap.swarm?.swarm_id || "—";
    $("roomTitle").textContent = title;
    $("titlebarRoom").textContent = snap.swarm?.swarm_id || "—";

    const allMsgs = snap.messages || [];
    const elapsed = fmtElapsed(allMsgs);
    $("roomMeta").textContent = elapsed ? `${allMsgs.length} msgs · ${elapsed}` : `${allMsgs.length} msgs`;

    // Update dynamic composer placeholder for Coordinator launch vs follow-up
    const coordName = snap.swarm?.coordinator || "coordinator";
    const coordMem = (snap.members || {})[coordName] || {};
    const toGemini = $("chkGemini") && $("chkGemini").checked;
    if (!toGemini) {
      $("composerInput").placeholder = "Tulis catatan ke board.jsonl saja…";
    } else if (coordMem.chat_title) {
      $("composerInput").placeholder = `Kirim instruksi / revisi ke Coordinator (${coordMem.chat_title})…`;
    } else {
      $("composerInput").placeholder = "Jelaskan tugas untuk Coordinator (otomatis buka Gemini Desktop Tugas)…";
    }

    const msgs = allMsgs.filter((m) => {
      if (state.channel !== "*" && (m.channel || "main") !== state.channel) return false;
      if (state.filterKey === "done") return /\[done\]/i.test(m.text || "");
      if (state.filterKey === "blocker") return /\[blocker\]/i.test(m.text || "");
      if (state.filterKey.startsWith("sender:")) return m.sender === state.filterKey.slice(7);
      return true;
    });

    const feed = $("feed");
    const prevScrollTop = feed.scrollTop;
    const wasNearBottom = feed.scrollHeight - feed.scrollTop - feed.clientHeight < 90;
    feed.textContent = "";

    if (!msgs.length) {
      const e = document.createElement("div");
      e.className = "empty-state";
      e.textContent = "Belum ada pesan di tampilan ini.";
      feed.appendChild(e);
    } else {
      const members = snap.members || {};
      for (const m of msgs) {
        const isNew = animateNew && !state.knownSeqs.has(m.seq);
        const mem = members[m.sender] || {};
        const row = document.createElement("article");
        row.className = "msg-row" + (isNew ? " is-new" : "");
        row.dataset.seq = String(m.seq);

        const img = document.createElement("img");
        img.className = "avatar-img";
        img.src = avatarFor(m.sender, mem.role, /^(?:@[a-z0-9_-]+\s+)*\[blocker\]/i.test(m.text || "") ? "blocked" : "");
        img.alt = m.sender;

        const content = document.createElement("div");
        const head = document.createElement("div");
        head.className = "msg-head";
        const sLine = document.createElement("div");
        sLine.className = "msg-sender-line";
        const sName = document.createElement("span");
        sName.className = "sender-name";
        sName.textContent = m.sender;
        const seq = document.createElement("span");
        seq.className = "seq-pill";
        seq.textContent = `#${m.seq}`;
        sLine.append(sName, seq);
        const ts = document.createElement("span");
        ts.className = "msg-ts";
        ts.textContent = fmtTime(m.ts);
        head.append(sLine, ts);

        const chips = document.createElement("div");
        chips.className = "chip-row";
        if (/^(?:@[a-z0-9_-]+\s+)*\[done\]/i.test(m.text || "")) {
          const c = document.createElement("span");
          c.className = "chip chip-done";
          c.textContent = "[done]";
          chips.appendChild(c);
        } else if (/^(?:@[a-z0-9_-]+\s+)*\[blocker\]/i.test(m.text || "")) {
          const c = document.createElement("span");
          c.className = "chip chip-blocker";
          c.textContent = "[blocker]";
          chips.appendChild(c);
        }
        for (const mn of (m.mentions || [])) {
          const c = document.createElement("span");
          c.className = `chip ${mentionClass(mn)}`;
          c.textContent = `@${mn}`;
          chips.appendChild(c);
        }
        const refMatch = (m.text || "").match(/Ref\s+#(\d+)/i);
        if (refMatch) {
          const rb = document.createElement("button");
          rb.type = "button";
          rb.className = "chip chip-ref";
          rb.textContent = `Ref #${refMatch[1]}`;
          rb.addEventListener("click", () => jumpToSeq(Number(refMatch[1])));
          chips.appendChild(rb);
        }

        const rawText = m.text || "";
        const isLong = rawText.length > COLLAPSE_LIMIT;
        const isExpanded = state.expandedSeqs.has(m.seq);
        const displayText = isLong && !isExpanded ? truncateMessage(rawText, COLLAPSE_LIMIT) : rawText;

        const body = document.createElement("p");
        body.className = "msg-body";
        appendRichText(body, displayText);

        content.append(head);
        if (chips.childElementCount > 0) content.append(chips);
        content.append(body);

        if (isLong) {
          const toggleBtn = document.createElement("button");
          toggleBtn.type = "button";
          toggleBtn.className = "expand-btn";
          toggleBtn.setAttribute("aria-expanded", String(isExpanded));
          toggleBtn.textContent = isExpanded ? "Ringkas" : "Lihat lengkap";
          toggleBtn.addEventListener("click", () => {
            if (state.expandedSeqs.has(m.seq)) {
              state.expandedSeqs.delete(m.seq);
            } else {
              state.expandedSeqs.add(m.seq);
            }
            renderBoard(false, true);
          });
          content.appendChild(toggleBtn);
        }

        row.append(img, content);
        feed.appendChild(row);
      }
    }

    state.knownSeqs = new Set(allMsgs.map((x) => x.seq));
    if (preserveScroll) {
      feed.scrollTop = prevScrollTop;
    } else if (wasNearBottom || !animateNew) {
      feed.scrollTop = feed.scrollHeight;
    }

    // Members
    const membersObj = snap.members || {};
    const mEntries = Object.values(membersObj);
    $("memberCount").textContent = String(mEntries.length);
    const mList = $("membersList");
    mList.textContent = "";
    for (const mem of mEntries) {
      const mr = document.createElement("div");
      mr.className = "member-row";
      const av = document.createElement("img");
      av.className = "avatar-sm";
      av.src = avatarFor(mem.name, mem.role, mem.status);
      av.alt = mem.name;
      const info = document.createElement("div");
      info.className = "member-info";
      const top = document.createElement("div");
      top.className = "member-top";
      const nm = document.createElement("span");
      nm.className = "member-name";
      nm.textContent = mem.name;
      const st = document.createElement("span");
      const stVal = mem.status || "waiting";
      st.className = `status-pill st-${stVal === "done" || stVal === "working" || stVal === "blocked" ? stVal : "waiting"}`;
      st.textContent = stVal;
      top.append(nm, st);

      const sub = document.createElement("div");
      sub.className = "member-sub";
      const mode = document.createElement("span");
      mode.className = "mode-badge";
      mode.textContent = mem.mode === "task" || mem.role !== "coordinator" ? "mode: Tugas" : "coordinator";
      const sseq = document.createElement("span");
      sseq.textContent = `seq #${mem.last_seen_seq || 0}`;
      if (mem.worktree) {
        const wt = document.createElement("span");
        wt.className = "wt-badge";
        wt.title = `git worktree: ${mem.worktree} (${mem.branch || ""})`;
        wt.textContent = "wt";
        sseq.appendChild(wt);
      }
      sub.append(mode, sseq);
      info.append(top, sub);

      // Live worker task progress & expandable checklist
      const tasks = Array.isArray(mem.tasks) ? mem.tasks : [];
      const curTask = (mem.current_task || "").trim();
      if (tasks.length > 0 || curTask) {
        const prog = mem.progress || {
          done: tasks.filter((t) => t.status === "done" || t.status === "skipped").length,
          total: tasks.length,
        };
        const tWrap = document.createElement("div");
        tWrap.className = "member-task-summary";
        if (prog.total > 0) {
          const pct = Math.round((prog.done / prog.total) * 100);
          const pRow = document.createElement("div");
          pRow.className = "member-progress-row";
          const track = document.createElement("div");
          track.className = "member-progress-track";
          const fill = document.createElement("div");
          fill.className = "member-progress-fill" + (stVal === "done" || pct === 100 ? " done" : stVal === "blocked" ? " blocked" : "");
          fill.style.width = `${pct}%`;
          track.appendChild(fill);
          const pLbl = document.createElement("span");
          pLbl.className = "member-progress-label";
          pLbl.textContent = `${prog.done}/${prog.total}`;
          pRow.append(track, pLbl);
          tWrap.appendChild(pRow);
        }
        const labelText = curTask || (tasks.length ? `${prog.done}/${prog.total} tugas selesai` : "");
        if (labelText) {
          const isExp = state.expandedMembers.has(mem.name);
          const ctBtn = document.createElement("button");
          ctBtn.type = "button";
          ctBtn.className = "member-current-task";
          ctBtn.title = tasks.length ? "Klik untuk buka/tutup checklist" : labelText;
          ctBtn.textContent = (tasks.length ? (isExp ? "▾ " : "▸ ") : "• ") + labelText;
          if (tasks.length) {
            ctBtn.addEventListener("click", () => {
              if (state.expandedMembers.has(mem.name)) state.expandedMembers.delete(mem.name);
              else state.expandedMembers.add(mem.name);
              renderBoard(false, true);
            });
          }
          tWrap.appendChild(ctBtn);
        }
        if (tasks.length && state.expandedMembers.has(mem.name)) {
          const cl = document.createElement("div");
          cl.className = "member-checklist";
          for (const t of tasks) {
            const ti = document.createElement("div");
            const tst = t.status || "pending";
            ti.className = `task-item ${tst}`;
            const gl = document.createElement("span");
            gl.className = `task-glyph ${tst}`;
            gl.textContent = tst === "done" ? "✓" : tst === "in_progress" ? "●" : tst === "blocked" ? "✗" : tst === "skipped" ? "–" : "○";
            const tx = document.createElement("span");
            tx.textContent = t.title || "";
            ti.append(gl, tx);
            cl.appendChild(ti);
          }
          tWrap.appendChild(cl);
        }
        info.appendChild(tWrap);
      }

      if (mem.chat_title) {
        const cb = document.createElement("button");
        cb.type = "button";
        cb.className = "member-chat-btn";
        cb.title = `Pindah ke chat: ${mem.chat_title}`;
        cb.textContent = `Buka Chat · ${mem.chat_title}`;
        cb.addEventListener("click", async () => {
          try {
            const res = await fetch("/api/desktop/switch", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ title: mem.chat_title }),
            });
            const data = await res.json();
            showToast(data.ok ? `Beralih ke "${mem.chat_title}"` : (data.error || "Gagal pindah chat"));
          } catch {
            showToast("Gagal menghubungi bridge lokal");
          }
        });
        info.appendChild(cb);
      }
      mr.append(av, info);
      mList.appendChild(mr);
    }

    // Locks
    const locks = Object.values(snap.locks || {});
    $("lockCount").textContent = String(locks.length);
    const lList = $("locksList");
    lList.textContent = "";
    if (!locks.length) {
      const le = document.createElement("div");
      le.className = "lock-empty";
      le.innerHTML = `${ICONS.lock}<span>No locks held</span>`;
      lList.appendChild(le);
    } else {
      for (const lk of locks) {
        const li = document.createElement("div");
        li.className = "lock-item";
        const iconWrap = document.createElement("span");
        iconWrap.className = "lock-item-icon";
        iconWrap.setAttribute("aria-hidden", "true");
        iconWrap.innerHTML = ICONS.lock;
        const meta = document.createElement("div");
        meta.className = "lock-item-meta";
        const lp = document.createElement("span");
        lp.className = "lock-path";
        lp.title = lk.path || "";
        lp.textContent = (lk.path || "").split(/[\\/]/).pop() || lk.path;
        const lo = document.createElement("span");
        lo.className = "lock-owner";
        lo.textContent = `Held by ${lk.owner}`;
        meta.append(lp, lo);
        li.title = `Klik untuk preview git diff / isi: ${lk.path || ""}`;
        li.addEventListener("click", () => openFilePreview(lk.path || ""));
        li.append(iconWrap, meta);
        lList.appendChild(li);
      }
    }

    renderFilterPopover();
  }

  async function loadSwarms(selectFirst = false) {
    const res = await fetch("/api/swarms");
    const data = await res.json();
    state.swarms = data.swarms || [];
    if (selectFirst && !state.activeId && state.swarms.length) {
      state.activeId = state.swarms[0].swarm_id;
    }
    renderRooms();
    if (selectFirst && state.activeId) await selectRoom(state.activeId);
  }

  async function selectRoom(id) {
    const changedRoom = state.activeId !== id;
    state.activeId = id;
    state.knownSeqs = new Set();
    if (changedRoom) state.expandedSeqs = new Set();
    renderRooms();
    const res = await fetch(`/api/swarms/${encodeURIComponent(id)}`);
    if (!res.ok) return;
    state.snapshot = await res.json();
    renderBoard(false);
    connectSSE(id);
  }

  function connectSSE(swarmId) {
    if (state.es) state.es.close();
    const es = new EventSource(`/api/events?swarm_id=${encodeURIComponent(swarmId)}`);
    state.es = es;
    es.onopen = () => {
      $("sseDot").className = "status-dot live";
      $("sseText").textContent = `Live SSE · ${location.port || "8765"}`;
    };
    es.onmessage = (ev) => {
      try {
        const payload = JSON.parse(ev.data);
        if (payload.swarms) {
          state.swarms = payload.swarms;
          renderRooms();
        }
        if (payload.snapshot && state.activeId === payload.snapshot.swarm?.swarm_id) {
          state.snapshot = payload.snapshot;
          renderBoard(true);
        }
      } catch {}
    };
    es.onerror = () => {
      $("sseDot").className = "status-dot amber";
      $("sseText").textContent = "Reconnecting…";
    };
  }

  async function createNewRoom() {
    const inp = $("newRoomTitle");
    const title = inp.value.trim();
    if (!title) {
      inp.focus();
      return;
    }
    const btn = $("btnCreateRoom");
    btn.disabled = true;
    try {
      const res = await fetch("/api/swarms", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title }),
      });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "Gagal membuat room");
      inp.value = "";
      $("newRoomPopover").classList.remove("open");
      await loadSwarms(false);
      await selectRoom(data.swarm_id);
      showToast(`Room "${title}" dibuat — ketik tugasmu di bawah!`);
      $("composerInput").focus();
    } catch (e) {
      showToast(String(e));
    } finally {
      btn.disabled = false;
    }
  }

  async function sendMessage() {
    if (!state.activeId) return;
    const input = $("composerInput");
    let text = input.value.trim();
    if (!text) return;
    if ($("chkDone").checked && !/^\[done\]/i.test(text)) {
      text = `[done] ${text}`;
    }
    const sendToDesktop = Boolean($("chkGemini") && $("chkGemini").checked);
    $("btnSend").disabled = true;
    if (sendToDesktop) showToast("Membuka / mengirim ke Coordinator di Gemini Desktop…");
    try {
      const res = await fetch(`/api/swarms/${encodeURIComponent(state.activeId)}/post`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sender: "coordinator",
          text,
          channel: state.channel === "*" ? "main" : state.channel,
          send_to_desktop: sendToDesktop,
          mode: "task",
        }),
      });
      const data = await res.json();
      if (!res.ok || data.ok === false) throw new Error(data.error || "Gagal mengirim pesan");
      input.value = "";
      input.style.height = "auto";
      $("chkDone").checked = false;
      if (sendToDesktop) {
        if (data.reused_chat) showToast(`Terkirim ke Coordinator (${data.chat_title})`);
        else if (data.launched_coordinator) showToast(data.chat_title ? `Coordinator dibuka: ${data.chat_title}` : "Coordinator dibuka di Gemini Desktop!");
        else showToast("Tercatat di board (buka Gemini Desktop secara manual)");
      }
    } catch (e) {
      showToast(String(e));
    } finally {
      $("btnSend").disabled = false;
      input.focus();
    }
  }

  // Events
  $("btnTheme").addEventListener("click", toggleTheme);
  $("btnDotTheme").addEventListener("click", toggleTheme);
  $("btnDotFocus").addEventListener("click", () => $("macWindow").classList.toggle("compact"));
  $("btnRefresh").addEventListener("click", () => loadSwarms(false).then(() => state.activeId && selectRoom(state.activeId)));
  $("btnDotRefresh").addEventListener("click", () => loadSwarms(false).then(() => state.activeId && selectRoom(state.activeId)));
  $("roomSearch").addEventListener("input", (e) => { state.roomQuery = e.target.value; renderRooms(); });

  $("channelSeg").querySelectorAll(".seg-btn").forEach((btn, idx) => {
    btn.addEventListener("click", () => {
      state.channel = btn.dataset.channel;
      $("channelSeg").dataset.index = String(idx);
      renderBoard(false);
    });
  });

  $("btnFilter").addEventListener("click", (e) => {
    e.stopPropagation();
    $("newRoomPopover").classList.remove("open");
    $("filterPopover").classList.toggle("open");
  });
  $("btnNewRoom").addEventListener("click", (e) => {
    e.stopPropagation();
    $("filterPopover").classList.remove("open");
    const pop = $("newRoomPopover");
    pop.classList.toggle("open");
    if (pop.classList.contains("open")) setTimeout(() => $("newRoomTitle").focus(), 40);
  });
  $("newRoomPopover").addEventListener("click", (e) => e.stopPropagation());
  $("btnCreateRoom").addEventListener("click", createNewRoom);
  $("newRoomTitle").addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      createNewRoom();
    } else if (e.key === "Escape") {
      $("newRoomPopover").classList.remove("open");
    }
  });
  $("chkGemini").addEventListener("change", () => renderBoard(false, true));
  document.addEventListener("click", () => {
    $("filterPopover").classList.remove("open");
    $("newRoomPopover").classList.remove("open");
  });
  $("filterPopover").addEventListener("click", (e) => e.stopPropagation());

  $("btnSend").addEventListener("click", sendMessage);
  $("composerInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });
  $("composerInput").addEventListener("input", (e) => {
    e.target.style.height = "auto";
    e.target.style.height = Math.min(e.target.scrollHeight, 120) + "px";
  });

  async function refreshGhostLabel() {
    try {
      const res = await fetch("/api/desktop/ghost", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      const data = await res.json();
      if (data.ok) {
        $("ghostLabel").textContent = data.ghost ? "Mode Hantu: ON" : "Sembunyikan";
      }
    } catch {}
  }

  $("btnGhost").addEventListener("click", async () => {
    try {
      const isOn = $("ghostLabel").textContent.includes("ON");
      const res = await fetch("/api/desktop/ghost", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ enabled: !isOn }),
      });
      const data = await res.json();
      if (data.ok) {
        $("ghostLabel").textContent = data.ghost ? "Mode Hantu: ON" : "Sembunyikan";
        showToast(data.ghost ? "Gemini Desktop disembunyikan (Ghost Mode)" : "Gemini Desktop ditampilkan kembali");
      } else {
        showToast(data.error || "Gagal toggle Ghost Mode");
      }
    } catch {
      showToast("Gagal menghubungi bridge lokal");
    }
  });

  $("btnBringGemini").addEventListener("click", async () => {
    try {
      const res = await fetch("/api/desktop/focus", { method: "POST" });
      const data = await res.json();
      if (data.ok) $("ghostLabel").textContent = "Sembunyikan";
      showToast(data.ok ? "Gemini Desktop ditampilkan" : (data.error || "Gagal membuka Gemini"));
    } catch {
      showToast("Gagal menghubungi bridge lokal");
    }
  });
  refreshGhostLabel();

  async function openFilePreview(filePath) {
    if (!filePath) return;
    $("previewTitle").textContent = filePath;
    $("previewMode").textContent = "loading…";
    $("previewBody").textContent = "";
    $("previewModal").classList.add("open");
    try {
      const res = await fetch(`/api/file-preview?path=${encodeURIComponent(filePath)}`);
      const data = await res.json();
      if (!data.ok) {
        $("previewMode").textContent = "error";
        $("previewBody").textContent = data.error || "Gagal memuat file";
        return;
      }
      $("previewMode").textContent = data.mode === "diff" ? "git diff" : "file";
      const body = $("previewBody");
      body.textContent = "";
      if (data.mode === "diff") {
        for (const line of String(data.content || "").split(/\r?\n/)) {
          const sp = document.createElement("span");
          if (line.startsWith("+") && !line.startsWith("+++")) sp.className = "diff-add";
          else if (line.startsWith("-") && !line.startsWith("---")) sp.className = "diff-del";
          else if (line.startsWith("@@") || line.startsWith("diff ") || line.startsWith("index ")) sp.className = "diff-hdr";
          sp.textContent = line + "\n";
          body.appendChild(sp);
        }
      } else {
        body.textContent = data.content || "(file kosong)";
      }
    } catch {
      $("previewMode").textContent = "error";
      $("previewBody").textContent = "Gagal menghubungi server lokal";
    }
  }

  $("btnClosePreview").addEventListener("click", () => $("previewModal").classList.remove("open"));
  $("previewModal").addEventListener("click", (e) => {
    if (e.target === $("previewModal")) $("previewModal").classList.remove("open");
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") $("previewModal").classList.remove("open");
  });
  $("roomTabs").querySelectorAll(".room-tab-btn").forEach((tb) => {
    tb.addEventListener("click", () => {
      state.roomStateFilter = tb.dataset.state;
      $("roomTabs").querySelectorAll(".room-tab-btn").forEach((x) => x.classList.toggle("active", x === tb));
      renderRooms();
    });
  });

  // Electron frameless macOS window integration
  if (window.swarmWindow && window.swarmWindow.isElectron) {
    document.documentElement.classList.add("is-electron");
    $("btnDotRefresh").title = "Tutup jendela";
    $("btnDotTheme").title = "Minimize";
    $("btnDotFocus").title = "Maximize / Restore";
    $("btnDotRefresh").addEventListener("click", (e) => { e.stopImmediatePropagation(); window.swarmWindow.close(); }, true);
    $("btnDotTheme").addEventListener("click", (e) => { e.stopImmediatePropagation(); window.swarmWindow.minimize(); }, true);
    $("btnDotFocus").addEventListener("click", (e) => { e.stopImmediatePropagation(); window.swarmWindow.toggleMaximize(); }, true);
  }

  // Boot
  const savedTheme = localStorage.getItem("swarm-theme") || "light";
  applyTheme(savedTheme);
  loadSwarms(true);
})();
</script>
</body>
</html>
"""
