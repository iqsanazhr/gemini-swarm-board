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
  .sse-badge.is-alert {
    cursor: pointer;
    color: #FF453A;
    background: rgba(255, 69, 58, 0.14);
    border-color: rgba(255, 69, 58, 0.28);
    transition: transform 110ms cubic-bezier(0.23, 1, 0.32, 1), opacity 140ms ease;
  }
  .sse-badge.is-alert:active { transform: scale(0.97); }
  .sse-badge.is-alert .status-dot.red {
    box-shadow: 0 0 0 3px rgba(255, 69, 58, 0.22);
  }
  .sd-nav-dot.err { background: #FF453A !important; }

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
.modal-card {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", system-ui, sans-serif;
  transform: scale(0.96);
  opacity: 0;
  transition: transform 200ms cubic-bezier(0.23, 1, 0.32, 1), opacity 180ms ease-out;
  border-radius: 16px;
  overflow: hidden;
}
.modal-backdrop.open .modal-card { transform: scale(1); opacity: 1; }

@keyframes sendSpin { to { transform: rotate(360deg); } }
.send-btn .send-spin {
  width: 15px; height: 15px;
  border: 2px solid rgba(255, 255, 255, 0.35);
  border-top-color: #FFFFFF;
  border-radius: 50%;
  animation: sendSpin 650ms linear infinite;
}
.send-btn.is-loading { opacity: 0.92; cursor: wait; }

/* === Unified Spacedive Split-Pane Settings Window === */
.sd-modal {
  max-width: 780px;
  width: min(94vw, 780px);
  height: min(560px, 84vh);
  display: grid;
  grid-template-columns: 206px 1fr;
  border-radius: 18px !important;
  overflow: hidden;
  background: #FFFFFF;
  color: #1D1D1F;
  box-shadow:
    0 0 0 0.5px rgba(0, 0, 0, 0.14),
    0 24px 60px -12px rgba(15, 23, 42, 0.28),
    0 6px 16px -4px rgba(15, 23, 42, 0.10);
}
html[data-theme="dark"] .sd-modal {
  background: #1C1C1F;
  color: #F5F5F7;
  box-shadow:
    0 0 0 0.5px rgba(255, 255, 255, 0.16),
    0 28px 64px -12px rgba(0, 0, 0, 0.65);
}
.sd-sidebar {
  display: flex;
  flex-direction: column;
  padding: 14px 12px 12px;
  background: #F4F5F7;
  color: #1D1D1F;
  border-right: 1px solid rgba(0, 0, 0, 0.08);
  min-height: 0;
}
html[data-theme="dark"] .sd-sidebar {
  background: #161619;
  color: #F5F5F7;
  border-right-color: rgba(255, 255, 255, 0.08);
}
.sd-dots, .pop-dots {
  display: flex; align-items: center; gap: 7px; padding: 2px 4px 16px;
}
.pop-dots { padding: 0; }
.pop-dot {
  flex: 0 0 12px;
  width: 12px !important;
  height: 12px !important;
  min-width: 12px !important;
  min-height: 12px !important;
  border-radius: 50% !important;
  border: 0 !important;
  padding: 0 !important;
  cursor: pointer;
  display: inline-block;
  box-shadow: inset 0 0 0 0.5px rgba(0, 0, 0, 0.18);
  transition: transform 120ms cubic-bezier(0.23, 1, 0.32, 1);
}
.pop-dot:active { transform: scale(0.88); }
.pop-dot.close { background: #FF5F57 !important; }
.pop-dot.min { background: #FEBC2E !important; }
.pop-dot.zoom { background: #28C840 !important; }

.sd-sec-lbl {
  font-size: 10px; font-weight: 600; letter-spacing: 0.06em;
  text-transform: uppercase; color: #6E6E73;
  padding: 0 8px 8px;
}
html[data-theme="dark"] .sd-sec-lbl { color: #98989D; }
.sd-nav { display: flex; flex-direction: column; gap: 3px; }
.sd-nav-btn {
  display: flex; align-items: center; gap: 9px;
  width: 100%; border: 0; background: transparent;
  color: #1D1D1F;
  padding: 7px 8px; border-radius: 9px; cursor: pointer;
  font-size: 12.5px; font-weight: 500; text-align: left;
  transition: background-color 140ms ease-out, transform 120ms cubic-bezier(0.23, 1, 0.32, 1);
}
html[data-theme="dark"] .sd-nav-btn { color: #F5F5F7; }
.sd-nav-btn:active { transform: scale(0.98); }
@media (hover: hover) and (pointer: fine) {
  .sd-nav-btn:hover { background: rgba(0, 0, 0, 0.05); }
  html[data-theme="dark"] .sd-nav-btn:hover { background: rgba(255, 255, 255, 0.06); }
}
.sd-nav-btn.active { background: rgba(0, 0, 0, 0.08); font-weight: 600; color: #1D1D1F; }
html[data-theme="dark"] .sd-nav-btn.active { background: rgba(255, 255, 255, 0.12); color: #F5F5F7; }
.sd-sq {
  width: 22px; height: 22px; border-radius: 6px;
  display: grid; place-items: center; color: #FFFFFF; flex-shrink: 0;
  font-size: 11px; font-weight: 700;
}
.sd-sq.blue { background: linear-gradient(180deg, #1E90FF, #0066D6); }
.sd-sq.slate { background: linear-gradient(180deg, #64748B, #475569); }
.sd-sq.purple { background: linear-gradient(180deg, #8B5CF6, #6D28D9); }
.sd-nav-lbl { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.sd-nav-meta { font-size: 11px; color: #6E6E73; font-variant-numeric: tabular-nums; }
html[data-theme="dark"] .sd-nav-meta { color: #98989D; }
.sd-nav-dot { width: 7px; height: 7px; border-radius: 50%; background: rgba(120, 120, 128, 0.35); flex-shrink: 0; }
.sd-nav-dot.on { background: #28CD41; }

.sd-active-card {
  margin-top: auto;
  padding: 10px 11px; border-radius: 10px;
  background: #FFFFFF; color: #1D1D1F;
  box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.07);
}
html[data-theme="dark"] .sd-active-card {
  background: #222226; color: #F5F5F7;
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.08);
}
.sd-ac-k { font-size: 9.5px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: #6E6E73; }
html[data-theme="dark"] .sd-ac-k { color: #98989D; }
.sd-ac-v { font-size: 12.5px; font-weight: 600; color: #1D1D1F; margin-top: 2px; }
html[data-theme="dark"] .sd-ac-v { color: #F5F5F7; }
.sd-ac-s { font-size: 10.5px; color: #6E6E73; margin-top: 1px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
html[data-theme="dark"] .sd-ac-s { color: #98989D; }
.sd-ac-foot {
  display: flex; align-items: center; gap: 5px; font-size: 10.5px; font-weight: 500;
  margin-top: 8px; padding-top: 7px; border-top: 1px solid rgba(0, 0, 0, 0.06); color: #248A3D;
}
html[data-theme="dark"] .sd-ac-foot { border-top-color: rgba(255, 255, 255, 0.08); color: #30D158; }

.sd-main {
  display: flex; flex-direction: column; min-width: 0; min-height: 0;
  background: #FFFFFF; color: #1D1D1F;
}
html[data-theme="dark"] .sd-main { background: #1C1C1F; color: #F5F5F7; }
.sd-main-head {
  height: 48px; padding: 0 18px;
  display: flex; align-items: center; justify-content: space-between;
  border-bottom: 1px solid rgba(0, 0, 0, 0.07);
  flex-shrink: 0;
}
html[data-theme="dark"] .sd-main-head { border-bottom-color: rgba(255, 255, 255, 0.08); }
.sd-main-title { font-size: 14px; font-weight: 600; letter-spacing: -0.01em; color: #1D1D1F; }
html[data-theme="dark"] .sd-main-title { color: #F5F5F7; }
.sd-main-badge { display: inline-flex; align-items: center; gap: 6px; font-size: 11.5px; font-weight: 500; color: #6E6E73; }
html[data-theme="dark"] .sd-main-badge { color: #98989D; }
.sd-main-body {
  flex: 1; min-height: 0; overflow-y: auto; padding: 16px 18px;
  display: flex; flex-direction: column; gap: 12px;
  scrollbar-width: thin; scrollbar-color: rgba(120, 120, 128, 0.28) transparent;
}
.sd-main-body::-webkit-scrollbar { width: 6px; }
.sd-main-body::-webkit-scrollbar-thumb { background: rgba(120, 120, 128, 0.28); border-radius: 999px; }
.sd-pane { display: none; flex-direction: column; gap: 12px; }
.sd-pane.active { display: flex; }

.sd-card {
  border-radius: 12px; padding: 13px 14px;
  background: #F5F5F7; color: #1D1D1F;
  box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.06);
  display: flex; flex-direction: column; gap: 10px;
}
html[data-theme="dark"] .sd-card {
  background: #232327; color: #F5F5F7;
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.08);
}
.sd-row-split { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }
.sd-seg {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 3px;
  padding: 3px; border-radius: 9px;
  background: rgba(0, 0, 0, 0.06);
}
html[data-theme="dark"] .sd-seg { background: rgba(255, 255, 255, 0.07); }
.sd-seg-btn {
  border: 0; background: transparent; color: #1D1D1F;
  padding: 6px 8px; border-radius: 7px; font-size: 12px; font-weight: 500;
  cursor: pointer; transition: background-color 140ms ease-out, transform 120ms ease-out;
}
html[data-theme="dark"] .sd-seg-btn { color: #F5F5F7; }
.sd-seg-btn:active { transform: scale(0.97); }
.sd-seg-btn.active {
  background: #FFFFFF; font-weight: 600;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.08), 0 0 0 0.5px rgba(0, 0, 0, 0.06);
}
html[data-theme="dark"] .sd-seg-btn.active {
  background: #333338;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.35), 0 0 0 0.5px rgba(255, 255, 255, 0.10);
}
.sd-btn-blue, .omni-primary-btn {
  padding: 7px 14px; border-radius: 8px; border: 0;
  background: #0071E3; color: #FFFFFF; font-size: 12.5px; font-weight: 500;
  cursor: pointer; transition: transform 140ms cubic-bezier(0.23, 1, 0.32, 1), opacity 140ms ease-out;
}
.sd-btn-blue:active, .omni-primary-btn:active { transform: scale(0.97); }
@media (hover: hover) and (pointer: fine) {
  .sd-btn-blue:hover, .omni-primary-btn:hover { opacity: 0.92; }
}

/* === Liquid Glass Transcript Modal === */
.omni-modal-card {
  max-width: 720px; width: min(94vw, 720px); max-height: 86vh;
  display: flex; flex-direction: column;
  border-radius: 20px !important;
  background: #FFFFFF; color: #1D1D1F;
  box-shadow: 0 0 0 0.5px rgba(0,0,0,0.14), 0 24px 56px -12px rgba(15,23,42,0.26);
}
html[data-theme="dark"] .omni-modal-card {
  background: #1C1C1F; color: #F5F5F7;
  box-shadow: 0 0 0 0.5px rgba(255,255,255,0.16), 0 24px 56px -12px rgba(0,0,0,0.65);
}
.omni-modal-card .modal-head {
  height: 44px; padding: 0 14px 0 16px;
  display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 8px;
  border-bottom: 1px solid rgba(0,0,0,0.07); flex-shrink: 0;
}
html[data-theme="dark"] .omni-modal-card .modal-head { border-bottom-color: rgba(255,255,255,0.08); }
.omni-modal-card .modal-head .modal-title {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", system-ui, sans-serif;
  font-size: 13.5px; font-weight: 600; justify-self: center;
}
.omni-modal-card .modal-head .pop-head-right { justify-self: end; display: inline-flex; align-items: center; gap: 6px; }
.omni-body {
  padding: 14px 16px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px;
  flex: 1; min-height: 0; scrollbar-width: thin; scrollbar-color: rgba(120,120,128,0.28) transparent;
}
.omni-body::-webkit-scrollbar { width: 6px; }
.omni-body::-webkit-scrollbar-thumb { background: rgba(120,120,128,0.28); border-radius: 999px; }

/* === Inputs, Grouped Cards, Account Cards, Apple Switches === */
.sd-modal input[type="text"],
.sd-modal input[type="number"],
.sd-modal select,
.omni-limits input[type="number"] {
  outline: none;
  border: 1px solid rgba(0, 0, 0, 0.14);
  background: #FFFFFF;
  color: #1D1D1F;
  border-radius: 8px;
  transition: border-color 140ms ease-out, box-shadow 140ms ease-out;
}
html[data-theme="dark"] .sd-modal input[type="text"],
html[data-theme="dark"] .sd-modal input[type="number"],
html[data-theme="dark"] .sd-modal select,
html[data-theme="dark"] .omni-limits input[type="number"] {
  border-color: rgba(255, 255, 255, 0.14);
  background: #2C2C2E;
  color: #F5F5F7;
}
.sd-modal input[type="text"]:focus,
.sd-modal input[type="number"]:focus,
.sd-modal select:focus,
.omni-limits input[type="number"]:focus {
  border-color: #0071E3;
  box-shadow: 0 0 0 3px rgba(0, 113, 227, 0.20);
}
.omni-card {
  border-radius: 12px; padding: 13px 14px;
  background: #F5F5F7; color: #1D1D1F;
  box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.06);
  display: flex; flex-direction: column; gap: 10px;
}
html[data-theme="dark"] .omni-card {
  background: #232327; color: #F5F5F7;
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.08);
}
.omni-card-head { display: flex; align-items: center; gap: 10px; }
.omni-avatar {
  width: 32px; height: 32px; border-radius: 9px;
  display: grid; place-items: center; font-weight: 700; font-size: 12px;
  background: linear-gradient(135deg, #0071E3, #5856D6); color: #FFFFFF; flex-shrink: 0;
}
.omni-meta { flex: 1; min-width: 0; }
.omni-name { font-weight: 600; font-size: 13px; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.omni-sub { font-size: 11px; color: #6E6E73; margin-top: 2px; }
html[data-theme="dark"] .omni-sub { color: #98989D; }
.omni-badge {
  font-size: 10px; font-weight: 600; padding: 2px 7px; border-radius: 999px;
  letter-spacing: 0.02em; text-transform: uppercase;
  background: rgba(0, 113, 227, 0.12); color: #0071E3;
}
.omni-badge.st-active { background: rgba(40, 205, 65, 0.14); color: #248A3D; }
.omni-badge.st-cooldown { background: rgba(255, 149, 0, 0.16); color: #B25000; }
.omni-badge.st-disabled { background: rgba(142, 142, 147, 0.18); color: #636366; }
html[data-theme="dark"] .omni-badge.st-active { color: #30D158; }
.omni-bars { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.omni-bar-box { display: flex; flex-direction: column; gap: 4px; }
.omni-bar-label { display: flex; justify-content: space-between; font-size: 11px; color: #6E6E73; font-variant-numeric: tabular-nums; }
html[data-theme="dark"] .omni-bar-label { color: #98989D; }
.omni-bar-track { height: 6px; border-radius: 999px; background: rgba(120, 120, 128, 0.18); overflow: hidden; }
.omni-bar-fill { height: 100%; border-radius: 999px; background: #28CD41; transition: width 220ms cubic-bezier(0.23, 1, 0.32, 1), background-color 180ms ease-out; }
.omni-bar-fill.warn { background: #FF9500; }
.omni-bar-fill.crit { background: #FF3B30; }
.omni-limits { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; font-size: 11.5px; color: #6E6E73; padding-top: 9px; border-top: 1px solid rgba(0,0,0,0.06); }
html[data-theme="dark"] .omni-limits { color: #98989D; border-top-color: rgba(255,255,255,0.07); }
.omni-limits input[type="number"] { width: 70px; padding: 4px 6px; font-size: 12px; }
.omni-danger-btn { padding: 5px 10px; border-radius: 8px; border: 1px solid rgba(255,59,48,0.28); background: transparent; color: #FF3B30; font-size: 11.5px; font-weight: 500; cursor: pointer; }
.omni-empty {
  text-align: center; padding: 28px 18px; border-radius: 12px;
  background: #F5F5F7; color: #6E6E73;
  box-shadow: 0 0 0 1px rgba(0,0,0,0.05); font-size: 12.5px; line-height: 1.55;
}
html[data-theme="dark"] .omni-empty { background: #232327; color: #98989D; box-shadow: 0 0 0 1px rgba(255,255,255,0.07); }

.set-section { display: flex; flex-direction: column; gap: 6px; }
.set-title { font-size: 10.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; color: #6E6E73; padding: 0 4px; }
html[data-theme="dark"] .set-title { color: #98989D; }
.set-group {
  background: #F5F5F7; border-radius: 12px; overflow: hidden;
  box-shadow: 0 0 0 1px rgba(0,0,0,0.06);
}
html[data-theme="dark"] .set-group { background: #232327; box-shadow: 0 0 0 1px rgba(255,255,255,0.08); }
.set-svc-row {
  display: flex; align-items: center; gap: 11px; padding: 10px 14px;
  border-bottom: 1px solid rgba(0,0,0,0.06);
}
html[data-theme="dark"] .set-svc-row { border-bottom-color: rgba(255,255,255,0.07); }
.set-svc-row:last-child { border-bottom: 0; }
.set-svc-dot { width: 8px; height: 8px; border-radius: 50%; background: rgba(120,120,128,0.38); flex-shrink: 0; }
.set-svc-dot.on { background: #28CD41; box-shadow: 0 0 0 3px rgba(40,205,65,0.18); }
.set-svc-info { flex: 1; min-width: 0; }
.set-svc-name { font-size: 12.5px; font-weight: 600; }
.set-svc-sub { font-size: 11px; color: #6E6E73; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
html[data-theme="dark"] .set-svc-sub { color: #98989D; }
.set-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 10px 12px; padding: 13px 14px;
  background: #F5F5F7; border-radius: 12px; box-shadow: 0 0 0 1px rgba(0,0,0,0.06);
}
html[data-theme="dark"] .set-grid { background: #232327; box-shadow: 0 0 0 1px rgba(255,255,255,0.08); }
.set-field { display: flex; flex-direction: column; gap: 4px; font-size: 11px; font-weight: 500; color: #6E6E73; }
html[data-theme="dark"] .set-field { color: #98989D; }
.set-field input, .set-field select { padding: 6px 9px; font-size: 12.5px; }
.set-toggle {
  display: flex; align-items: center; justify-content: space-between;
  font-size: 12.5px; padding: 10px 14px;
  border-bottom: 1px solid rgba(0,0,0,0.06); cursor: pointer; user-select: none;
}
html[data-theme="dark"] .set-toggle { border-bottom-color: rgba(255,255,255,0.07); }
.set-toggle:last-child { border-bottom: 0; }
.set-toggle input[type="checkbox"] {
  appearance: none; -webkit-appearance: none;
  width: 36px; height: 21px; border-radius: 999px;
  background: rgba(120,120,128,0.28);
  position: relative; cursor: pointer; flex-shrink: 0; border: 0; outline: none;
  transition: background-color 180ms cubic-bezier(0.23, 1, 0.32, 1);
}
.set-toggle input[type="checkbox"]::after {
  content: ""; position: absolute; top: 2px; left: 2px;
  width: 17px; height: 17px; border-radius: 50%; background: #FFFFFF;
  box-shadow: 0 2px 4px rgba(0,0,0,0.18);
  transition: transform 180ms cubic-bezier(0.23, 1, 0.32, 1);
}
.set-toggle input[type="checkbox"]:checked { background: #28CD41; }
.set-toggle input[type="checkbox"]:checked::after { transform: translateX(15px); }
.titlebar-right { gap: 6px; }
.titlebar-right .pill-btn { height: 28px; padding: 0 10px; font-size: 12px; font-weight: 500; border-radius: 8px; }
.titlebar-right .icon-btn { width: 28px; height: 28px; border-radius: 8px; }
.cmp-select {
  appearance: none; -webkit-appearance: none;
  border: 0; border-radius: 7px;
  background: rgba(120, 120, 128, 0.12);
  color: inherit; font-size: 11px; font-weight: 500;
  padding: 4px 8px; cursor: pointer; outline: none;
  max-width: 124px; flex-shrink: 0;
  transition: background-color 140ms ease-out, box-shadow 140ms ease-out;
}
.cmp-select:focus-visible { box-shadow: 0 0 0 2.5px rgba(0, 113, 227, 0.28); }
html[data-theme="dark"] .cmp-select { background: rgba(255, 255, 255, 0.10); color: #F5F5F7; }
/* === Spacedive 1:1 MacBook Model Picker === */
.sd-mp-wrap { position: relative; flex-shrink: 0; }
.sd-mp-btn {
  height: 29px; padding: 0 8px 0 9px; border-radius: 8.5px;
  border: 0.5px solid rgba(0, 0, 0, 0.13);
  background: rgba(15, 23, 42, 0.042);
  box-shadow: inset 0 0.5px 0 rgba(255, 255, 255, 0.72);
  color: inherit; font-size: 11.5px; font-weight: 500; letter-spacing: -0.01em;
  display: inline-flex; align-items: center; gap: 6px;
  cursor: pointer; outline: none; white-space: nowrap;
  transition: transform 120ms cubic-bezier(0.23, 1, 0.32, 1), border-color 140ms ease-out, background-color 140ms ease-out;
}
.sd-mp-btn:active { transform: scale(0.97); }
.sd-mp-btn[aria-expanded="true"] { border-color: rgba(0, 113, 227, 0.55); background: rgba(0, 113, 227, 0.07); }
html[data-theme="dark"] .sd-mp-btn {
  background: rgba(255, 255, 255, 0.075); border-color: rgba(255, 255, 255, 0.14);
  box-shadow: inset 0 0.5px 0 rgba(255, 255, 255, 0.10); color: #F5F5F7;
}
@media (hover: hover) and (pointer: fine) {
  .sd-mp-btn:hover { background: rgba(15, 23, 42, 0.072); border-color: rgba(0, 0, 0, 0.20); }
  html[data-theme="dark"] .sd-mp-btn:hover { background: rgba(255, 255, 255, 0.12); border-color: rgba(255, 255, 255, 0.24); }
}
.sd-mp-dot {
  width: 6.5px; height: 6.5px; border-radius: 50%; flex-shrink: 0;
  background: linear-gradient(135deg, #38BDF8 0%, #2563EB 100%);
  box-shadow: 0 0 0 1.5px rgba(37, 99, 235, 0.14);
}
.sd-mp-dot[data-fam="neon"] { background: linear-gradient(135deg, #A855F7 0%, #4F46E5 100%); box-shadow: 0 0 0 1.5px rgba(79, 70, 229, 0.16); }
.sd-mp-dot[data-fam="auto"] { background: linear-gradient(135deg, #34D399 0%, #059669 100%); box-shadow: 0 0 0 1.5px rgba(5, 150, 105, 0.16); }
.sd-mp-chev { width: 11px; height: 11px; opacity: 0.72; flex-shrink: 0; }
.sd-mp-menu {
  position: absolute; bottom: calc(100% + 8px); right: -36px; width: 248px;
  padding: 6px; border-radius: 13px; z-index: 99;
  background: rgba(255, 255, 255, 0.96); backdrop-filter: blur(22px) saturate(160%);
  box-shadow: 0 0 0 0.5px rgba(0, 0, 0, 0.12), 0 14px 32px -8px rgba(15, 23, 42, 0.22), inset 0 1px 0 rgba(255,255,255,0.9);
  transform-origin: bottom center;
  opacity: 0; transform: scale(0.95) translateY(4px); pointer-events: none;
  transition: opacity 140ms cubic-bezier(0.23, 1, 0.32, 1), transform 160ms cubic-bezier(0.23, 1, 0.32, 1);
}
.sd-th-stops {
  display: flex; justify-content: space-between; align-items: center;
  padding: 2px 6px 1px; font-size: 9.5px; font-weight: 500;
  color: #6E6E73; user-select: none;
}
html[data-theme="dark"] .sd-th-stops { color: #98989D; }
.sd-th-stops span { cursor: pointer; transition: color 120ms ease-out; }
.sd-th-stops span.active { color: #1D1D1F; font-weight: 700; }
html[data-theme="dark"] .sd-th-stops span.active { color: #F5F5F7; }
html[data-theme="dark"] .sd-mp-menu {
  background: rgba(30, 32, 38, 0.95);
  box-shadow: 0 0 0 0.5px rgba(255, 255, 255, 0.16), 0 18px 36px -8px rgba(0, 0, 0, 0.62);
}
.sd-mp-menu.open { opacity: 1; transform: scale(1) translateY(0); pointer-events: auto; }
.sd-mp-glabel {
  padding: 4px 8px 3px; font-size: 9.5px; font-weight: 600;
  letter-spacing: 0.05em; text-transform: uppercase; color: #6E6E73;
}
html[data-theme="dark"] .sd-mp-glabel { color: #98989D; }
.sd-mp-item {
  width: 100%; border: 0; background: transparent; color: inherit;
  min-height: 28px; padding: 5px 8px; border-radius: 7px;
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  font-size: 12px; font-weight: 500; cursor: pointer; text-align: left;
  transition: background-color 110ms ease-out;
}
@media (hover: hover) and (pointer: fine) {
  .sd-mp-item:hover { background: rgba(0, 0, 0, 0.055); }
  html[data-theme="dark"] .sd-mp-item:hover { background: rgba(255, 255, 255, 0.08); }
}
.sd-mp-item.selected { font-weight: 600; }
.sd-mp-item-l { display: inline-flex; align-items: center; gap: 7px; }
.sd-mp-check { width: 12px; color: #0071E3; font-weight: 700; opacity: 0; text-align: center; }
.sd-mp-item.selected .sd-mp-check { opacity: 1; }
.sd-mp-hint { font-size: 10.5px; color: #6E6E73; font-weight: 400; }
html[data-theme="dark"] .sd-mp-hint { color: #98989D; }
.sd-mp-sep { height: 0.5px; background: rgba(0, 0, 0, 0.08); margin: 5px 6px; }
html[data-theme="dark"] .sd-mp-sep { background: rgba(255, 255, 255, 0.10); }
/* === Spacedive 1:1 Cosmic Plasma & Liquid-Chrome Thinking Bar === */
.sd-th-block { padding: 4px 4px 2px; display: flex; flex-direction: column; gap: 6px; }
.sd-th-head { display: flex; align-items: center; justify-content: space-between; font-size: 10.5px; font-weight: 600; padding: 0 3px; }
.sd-th-lvl { font-size: 10.5px; font-weight: 700; transition: color 160ms ease-out; }
.sd-th-lvl[data-tier="low"] { color: #2563EB; }
.sd-th-lvl[data-tier="medium"] { color: #4F46E5; }
.sd-th-lvl[data-tier="high"] { color: #9333EA; }
.sd-th-lvl[data-tier="auto"] { color: #475569; }
html[data-theme="dark"] .sd-th-lvl[data-tier="low"] { color: #60A5FA; }
html[data-theme="dark"] .sd-th-lvl[data-tier="medium"] { color: #818CF8; }
html[data-theme="dark"] .sd-th-lvl[data-tier="high"] { color: #C084FC; text-shadow: 0 0 10px rgba(192,132,252,0.55); }
html[data-theme="dark"] .sd-th-lvl[data-tier="auto"] { color: #E2E8F0; }

.sd-th-shell {
  position: relative; height: 22px; border-radius: 999px;
  background: rgba(15, 23, 42, 0.10);
  border: 0.5px solid rgba(15, 23, 42, 0.12);
  box-shadow: inset 0 1.5px 3px rgba(15, 23, 42, 0.15);
  overflow: hidden; cursor: pointer; user-select: none;
}
html[data-theme="dark"] .sd-th-shell {
  background: rgba(8, 10, 16, 0.85); border-color: rgba(148, 163, 184, 0.22);
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.72);
}
.sd-th-shell.is-auto { cursor: default; }

@keyframes sdPlasmaFlow {
  0% { background-position: 0% 50%; }
  100% { background-position: 100% 50%; }
}
@keyframes sdChromeSweep {
  0% { transform: translateX(0); opacity: 0; }
  12% { opacity: 1; }
  55% { transform: translateX(460%); opacity: 1; }
  68% { transform: translateX(520%); opacity: 0; }
  100% { transform: translateX(520%); opacity: 0; }
}
.sd-th-fill {
  position: absolute; top: 0; bottom: 0; left: 0; width: 54%; border-radius: 999px;
  transition: width 220ms cubic-bezier(0.23, 1, 0.32, 1), box-shadow 180ms ease-out;
  background-size: 240% 100%;
  overflow: hidden;
  animation: sdPlasmaFlow 2.6s ease-in-out infinite alternate;
}
@keyframes sdSparkleDrift {
  0% { transform: translateX(-10px); opacity: 0.72; }
  50% { opacity: 1; }
  100% { transform: translateX(10px); opacity: 0.72; }
}
.sd-th-fill[data-tier="low"] {
  background: linear-gradient(90deg, #1E3A8A 0%, #2563EB 36%, #60A5FA 68%, #1D4ED8 100%);
  box-shadow: inset 0 1px 1.5px rgba(255,255,255,0.45), 0 0 12px rgba(59,130,246,0.52);
}
.sd-th-fill[data-tier="medium"] {
  background: linear-gradient(90deg, #312E81 0%, #4F46E5 35%, #818CF8 66%, #4338CA 100%);
  box-shadow: inset 0 1px 1.5px rgba(255,255,255,0.45), 0 0 14px rgba(99,102,241,0.55);
}
.sd-th-fill[data-tier="high"] {
  background: linear-gradient(90deg, #2E1065 0%, #6D28D9 30%, #A855F7 64%, #D8B4FE 88%, #7C3AED 100%);
  box-shadow: inset 0 1px 2px rgba(255,255,255,0.55), 0 0 18px rgba(168,85,247,0.72);
}
.sd-th-fill[data-tier="auto"] {
  width: 100% !important;
  background:
    linear-gradient(122deg, rgba(255,255,255,0.92) 0%, rgba(203,213,225,0.45) 14%, rgba(30,41,59,0.55) 26%, rgba(248,250,252,0.95) 39%, rgba(100,116,139,0.52) 52%, rgba(241,245,249,0.94) 68%, rgba(51,65,85,0.50) 80%, rgba(255,255,255,0.90) 93%, rgba(71,85,105,0.68) 100%),
    linear-gradient(180deg, #F8FAFC 0%, #CBD5E1 42%, #475569 52%, #94A3B8 82%, #E2E8F0 100%);
  box-shadow: inset 0 1.5px 2px rgba(255,255,255,0.92), inset 0 -2px 4px rgba(15,23,42,0.55);
  animation: none;
}
.sd-th-dust {
  position: absolute; inset: 0 -14px; pointer-events: none;
  background-image:
    radial-gradient(1.6px 1.6px at 10% 36%, rgba(255,255,255,0.96), transparent),
    radial-gradient(1.8px 1.8px at 26% 68%, rgba(224,242,254,0.92), transparent),
    radial-gradient(1.4px 1.4px at 44% 30%, rgba(233,213,255,0.94), transparent),
    radial-gradient(2.0px 2.0px at 62% 52%, rgba(255,255,255,0.98), transparent),
    radial-gradient(1.5px 1.5px at 78% 34%, rgba(245,208,254,0.92), transparent),
    radial-gradient(1.7px 1.7px at 91% 66%, rgba(255,255,255,0.94), transparent);
  animation: sdSparkleDrift 3.2s ease-in-out infinite alternate;
}
.sd-th-fill[data-tier="auto"] .sd-th-dust { opacity: 0; }
.sd-th-sheen {
  position: absolute; top: -4px; bottom: -4px; left: -38%; width: 34%;
  background: linear-gradient(108deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.28) 35%, rgba(255,255,255,0.90) 50%, rgba(224,242,254,0.28) 65%, rgba(255,255,255,0) 100%);
  pointer-events: none; opacity: 0;
}
.sd-mp-menu.open .sd-th-fill[data-tier="auto"] .sd-th-sheen {
  opacity: 1; animation: sdChromeSweep 3.2s cubic-bezier(0.25, 0.8, 0.25, 1) infinite;
}
.sd-th-lock {
  position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
  color: #1E293B; opacity: 0; pointer-events: none; transition: opacity 160ms ease-out;
}
.sd-th-shell.is-auto .sd-th-lock { opacity: 0.9; }
.sd-th-orb {
  position: absolute; top: 2px; width: 18px; height: 18px; border-radius: 50%;
  background: #FFFFFF; box-shadow: 0 2px 6px rgba(0,0,0,0.32), 0 0 8px rgba(255,255,255,0.75);
  transform: translateX(-50%); transition: left 200ms cubic-bezier(0.23, 1, 0.32, 1), opacity 140ms ease-out;
  pointer-events: none;
}
.sd-th-shell.is-auto .sd-th-orb { opacity: 0; }
.sd-mp-think { display: grid; grid-template-columns: repeat(3, 1fr); gap: 3px; padding: 2px 3px 3px; }
.sd-mp-think-btn {
  border: 0; border-radius: 6.5px; padding: 5px 0; font-size: 11px; font-weight: 500;
  background: rgba(120, 120, 128, 0.12); color: inherit; cursor: pointer;
  transition: background-color 120ms ease-out, color 120ms ease-out, transform 120ms ease-out;
}
.sd-mp-think-btn:active { transform: scale(0.96); }
.sd-mp-think-btn.active { background: #0071E3; color: #FFFFFF; font-weight: 600; }
.tb-divider { width: 1px; height: 16px; background: rgba(120,120,128,0.22); margin: 0 2px; }
.mode-pill-seg {
  display: inline-flex; align-items: center; padding: 2px; gap: 2px;
  border-radius: 8px; background: rgba(120, 120, 128, 0.14);
  flex-shrink: 0;
}
.mode-pill-btn {
  border: 0; background: transparent; color: inherit;
  font-size: 11px; font-weight: 500; padding: 4px 8px; border-radius: 6px;
  cursor: pointer; white-space: nowrap; opacity: 0.72;
  transition: background-color 140ms ease-out, opacity 140ms ease-out, transform 120ms ease-out;
}
.mode-pill-btn:active { transform: scale(0.96); }
.mode-pill-btn.active {
  opacity: 1; font-weight: 600;
  background: #FFFFFF; color: #1D1D1F;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.10);
}
html[data-theme="dark"] .mode-pill-btn.active {
  background: #333338; color: #F5F5F7;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.35);
}

.toast {
  position: fixed;
  bottom: 20px;
  right: 20px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  max-width: min(360px, calc(100vw - 32px));
  padding: 10px 14px;
  border-radius: 14px;
  font-size: 12.5px;
  font-weight: 500;
  line-height: 1.35;
  color: #1D1D1F;
  background: rgba(255, 255, 255, 0.84);
  backdrop-filter: saturate(180%) blur(20px);
  -webkit-backdrop-filter: saturate(180%) blur(20px);
  border: 1px solid rgba(0, 0, 0, 0.08);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.14), 0 2px 6px rgba(0, 0, 0, 0.06);
  transform: translateY(10px) scale(0.95);
  opacity: 0;
  pointer-events: none;
  z-index: 120;
  transition: opacity 180ms cubic-bezier(0.23, 1, 0.32, 1), transform 220ms cubic-bezier(0.23, 1, 0.32, 1);
}
html[data-theme="dark"] .toast {
  color: #F5F5F7;
  background: rgba(40, 40, 45, 0.86);
  border-color: rgba(255, 255, 255, 0.12);
  box-shadow: 0 16px 38px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08);
}
.toast.show {
  opacity: 1;
  transform: translateY(0) scale(1);
}
.toast-dot {
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background: #0071E3;
  flex-shrink: 0;
  box-shadow: 0 0 0 3px rgba(0, 113, 227, 0.18);
}

/* macOS Alert Sheet (replaces native confirm/alert) */
.mac-alert-backdrop {
  position: fixed;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.28);
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
  z-index: 200;
  opacity: 0;
  pointer-events: none;
  transition: opacity 160ms cubic-bezier(0.23, 1, 0.32, 1);
}
.mac-alert-backdrop.open {
  opacity: 1;
  pointer-events: auto;
}
.mac-alert {
  width: 288px;
  padding: 20px 18px 16px;
  border-radius: 18px;
  text-align: center;
  background: rgba(252, 252, 254, 0.9);
  backdrop-filter: saturate(180%) blur(28px);
  -webkit-backdrop-filter: saturate(180%) blur(28px);
  border: 1px solid rgba(0, 0, 0, 0.09);
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.24), 0 4px 12px rgba(0, 0, 0, 0.08);
  transform: scale(0.95) translateY(6px);
  opacity: 0;
  transition: transform 200ms cubic-bezier(0.23, 1, 0.32, 1), opacity 160ms cubic-bezier(0.23, 1, 0.32, 1);
}
html[data-theme="dark"] .mac-alert {
  background: rgba(38, 38, 43, 0.9);
  border-color: rgba(255, 255, 255, 0.14);
  box-shadow: 0 26px 64px rgba(0, 0, 0, 0.58), inset 0 1px 0 rgba(255, 255, 255, 0.08);
}
.mac-alert-backdrop.open .mac-alert {
  transform: scale(1) translateY(0);
  opacity: 1;
}
.mac-alert-icon {
  width: 44px;
  height: 44px;
  margin: 0 auto 12px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  background: rgba(255, 59, 48, 0.12);
  color: #FF3B30;
}
.mac-alert-icon.info {
  background: rgba(0, 113, 227, 0.12);
  color: #0071E3;
}
.mac-alert-title {
  margin: 0 0 6px;
  font-size: 14px;
  font-weight: 700;
  letter-spacing: -0.01em;
  color: var(--text-primary);
}
.mac-alert-msg {
  margin: 0 0 16px;
  font-size: 12px;
  line-height: 1.45;
  color: var(--text-secondary);
}
.mac-alert-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
.mac-alert-btn {
  height: 32px;
  border-radius: 9px;
  border: 1px solid var(--border-subtle);
  background: var(--bg-subtle);
  color: var(--text-primary);
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 110ms cubic-bezier(0.23, 1, 0.32, 1), background-color 140ms ease, opacity 140ms ease;
}
.mac-alert-btn:active { transform: scale(0.97); }
.mac-alert-btn.danger {
  background: #FF3B30;
  border-color: transparent;
  color: #FFFFFF;
}
.mac-alert-btn.primary {
  background: #0071E3;
  border-color: transparent;
  color: #FFFFFF;
}
@media (hover: hover) and (pointer: fine) {
  .mac-alert-btn:hover { opacity: 0.9; }
}

/* Chat bubble alignment (User right, AI left) */
.msg-row.is-chat {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  padding: 6px 20px;
}
.msg-row.is-chat::after {
  display: none !important;
}
.msg-row.is-user {
  flex-direction: row-reverse;
}
.msg-row.is-chat .msg-bubble {
  max-width: min(76%, 560px);
  padding: 10px 13px;
  border-radius: 16px;
  background: var(--bg-subtle);
  border: 1px solid var(--border-subtle);
}
.msg-row.is-ai .msg-bubble {
  border-bottom-left-radius: 6px;
}
/* Live AI typing / working indicator bubble */
.msg-row.is-typing .msg-bubble {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  min-height: 38px;
}
.typing-label {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
}
.typing-dots {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.typing-dots span {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: var(--text-tertiary, #8E8E93);
  opacity: 0.45;
  animation: aiTypingBounce 1.15s cubic-bezier(0.23, 1, 0.32, 1) infinite;
}
.typing-dots span:nth-child(2) { animation-delay: 140ms; }
.typing-dots span:nth-child(3) { animation-delay: 280ms; }
@keyframes aiTypingBounce {
  0%, 60%, 100% { transform: translateY(0) scale(0.95); opacity: 0.4; }
  30% { transform: translateY(-4px) scale(1.08); opacity: 1; }
}
@media (prefers-reduced-motion: reduce) {
  .typing-dots span {
    animation: none !important;
    opacity: 0.7;
  }
}
.msg-row.is-user .msg-bubble {
  background: #0071E3;
  border-color: transparent;
  color: #FFFFFF;
  border-bottom-right-radius: 6px;
  box-shadow: 0 2px 8px rgba(0, 113, 227, 0.22);
}
.msg-row.is-user .msg-head {
  flex-direction: row-reverse;
  margin-bottom: 3px;
}
.msg-row.is-user .sender-name,
.msg-row.is-user .msg-ts,
.msg-row.is-user .seq-pill {
  color: rgba(255, 255, 255, 0.78);
  background: transparent;
  border-color: transparent;
}
.msg-row.is-user .msg-body {
  color: #FFFFFF;
}
.avatar-img, .avatar-sm {
  overflow: hidden;
  background: transparent !important;
  border: none !important;
  padding: 0 !important;
  display: block;
  object-fit: cover;
}
@media (prefers-reduced-motion: reduce) {
  .toast, .mac-alert-backdrop, .mac-alert, .mac-alert-btn {
    transition-duration: 0.01ms !important;
  }
}

  @media (max-width: 960px) {
    .app-frame { padding: 0; }
    .mac-window {
      border-radius: 0;
      grid-template-columns: 204px minmax(0, 1fr);
    }
    .sidebar-right { display: none; }
  }

  .sess-msg {
  border-radius: 12px; padding: 10px 13px; font-size: 12.5px; line-height: 1.5;
  white-space: pre-wrap; word-break: break-word;
  background: rgba(255, 255, 255, 0.72);
  box-shadow: 0 0 0 0.5px rgba(0, 0, 0, 0.06);
}
[data-theme="dark"] .sess-msg {
  background: rgba(255, 255, 255, 0.06);
  box-shadow: 0 0 0 0.5px rgba(255, 255, 255, 0.09);
}
.sess-msg.role-user { background: rgba(0, 113, 227, 0.10); }
.sess-msg.role-tool {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 11px; opacity: 0.88;
  background: rgba(0, 0, 0, 0.04);
}
[data-theme="dark"] .sess-msg.role-tool { background: rgba(0, 0, 0, 0.30); }
.sess-msg.role-system { opacity: 0.65; font-size: 11.5px; }
.sess-role {
  font-size: 10px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.05em; opacity: 0.62; margin-bottom: 4px;
}
.member-row { cursor: pointer; }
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
        <button class="pill-btn" id="btnGateway" type="button" title="Status gemini-omni Web2API Gateway (klik untuk cek ulang)">
          <span id="gwDot" style="display:inline-block;width:7px;height:7px;border-radius:50%;background:#C7C7CC;margin-right:2px;transition:background-color 160ms ease-out;"></span>
          <span id="gwLabel">Web2API</span>
        </button>
        <button class="pill-btn" id="btnAccounts" type="button" title="Multi-Akun Google &amp; Usage Limit" style="display:none;">
          <svg class="lucide" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
          <span id="accBtnLabel">Akun</span>
        </button>
        <span class="tb-divider" aria-hidden="true"></span>
        <button class="icon-btn" id="btnGhost" type="button" title="Sembunyikan Gemini Desktop (Ghost Mode)" aria-label="Sembunyikan Gemini Desktop">
          <svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"/><path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/><path d="M6.61 6.61A13.526 13.526 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/><line x1="2" y1="2" x2="22" y2="22"/></svg>
          <span id="ghostLabel" style="display:none;">Sembunyikan</span>
        </button>
        <button class="icon-btn" id="btnBringGemini" type="button" title="Tampilkan jendela Gemini Desktop" aria-label="Buka Jendela Gemini">
          <svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M10 4v4"/><path d="M2 8h20"/><path d="M6 4v4"/></svg>
        </button>
        <button class="icon-btn" id="btnTheme" type="button" title="Ganti tema Light / Dark" aria-label="Ganti tema Light / Dark">
          <span id="themeIcon" aria-hidden="true"></span>
          <span id="themeLabel" style="display:none;">Dark</span>
        </button>
        <button class="icon-btn" id="btnSettings" type="button" title="Pengaturan Sistem (Web2API, Bridge &amp; Limit)" aria-label="Pengaturan">
          <svg class="lucide" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.01a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.01a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
        </button>
        <button class="icon-btn" id="btnRefresh" type="button" title="Muat ulang" aria-label="Muat ulang" style="display:none;">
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
          <textarea id="composerInput" class="composer-input" rows="1" placeholder="Tulis tugas untuk Swarm…"></textarea>
          <div class="sd-mp-wrap" id="sdModelPicker">
            <button type="button" class="sd-mp-btn" id="sdMpBtn" aria-haspopup="menu" aria-expanded="false" title="Pilih Model &amp; Thinking Level">
              <span class="sd-mp-dot" id="sdMpDot" data-fam="helium"></span>
              <span id="sdMpLabel">Auto</span>
              <svg class="sd-mp-chev" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 6 3-3 3 3"/><path d="m5 10 3 3 3-3"/></svg>
            </button>
            <div class="sd-mp-menu" id="sdMpMenu" role="menu">
              <div class="sd-mp-glabel">Gemini Models</div>
              <div id="sdMpList"></div>
              <div class="sd-mp-sep"></div>
              <div class="sd-th-block" id="sdThBlock">
                <div class="sd-th-head">
                  <span>Thinking</span>
                  <span class="sd-th-lvl" id="sdThLbl" data-tier="medium">Med</span>
                </div>
                <div class="sd-th-shell" id="sdThShell" title="Klik untuk atur Thinking Level (terkunci di mode Auto)">
                  <div class="sd-th-fill" id="sdThFill" data-tier="medium">
                    <div class="sd-th-dust" aria-hidden="true"></div>
                    <div class="sd-th-sheen" aria-hidden="true"></div>
                  </div>
                  <div class="sd-th-orb" id="sdThOrb" style="left:60%;"></div>
                  <span class="sd-th-lock" aria-hidden="true">
                    <svg width="11" height="11" viewBox="0 0 12 12" fill="none">
                      <rect x="2.5" y="5.5" width="7" height="5" rx="1.4" stroke="currentColor" stroke-width="1.35"/>
                      <path d="M4.2 5.5V4a1.8 1.8 0 0 1 3.6 0v1.5" stroke="currentColor" stroke-width="1.35" stroke-linecap="round"/>
                    </svg>
                  </span>
                </div>
                <div class="sd-th-stops" id="sdThStops">
                  <span data-think="low">Low</span>
                  <span data-think="medium" class="active">Med</span>
                  <span data-think="high">High</span>
                </div>
                <div class="sd-mp-think" id="sdMpThink" style="display:none;">
                  <button type="button" class="sd-mp-think-btn" data-think="low">Low</button>
                  <button type="button" class="sd-mp-think-btn active" data-think="medium">Med</button>
                  <button type="button" class="sd-mp-think-btn" data-think="high">High</button>
                </div>
              </div>
            </div>
          </div>
          <select id="quickModelSel" style="display:none;"><option value="">auto</option></select>
          <select id="quickThinkSel" style="display:none;"><option value="low">Low</option><option value="medium" selected>Med</option><option value="high">High</option></select>
          <div class="mode-pill-seg" id="quickModeSeg" role="group" aria-label="Mode Eksekusi Swarm" style="display:none;">
            <button type="button" class="mode-pill-btn active" data-qmode="web2api">Web2API</button>
            <button type="button" class="mode-pill-btn" data-qmode="task">Win UI</button>
          </div>
          <label class="composer-toggle" style="display:none;">
            <input type="checkbox" id="chkGemini" checked />
            <span>Gemini</span>
          </label>
          <label class="composer-toggle" style="display:none;">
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

<div class="modal-backdrop" id="accountsModal" role="dialog" aria-modal="true" style="display:none;"></div>

<div class="modal-backdrop" id="settingsModal" role="dialog" aria-modal="true" aria-label="Pengaturan Swarm">
  <div class="modal-card sd-modal">
    <aside class="sd-sidebar">
      <div class="sd-dots">
        <button class="pop-dot close" id="btnCloseSettings" type="button" title="Tutup (ESC)" aria-label="Tutup"></button>
        <span class="pop-dot min" aria-hidden="true"></span>
        <span class="pop-dot zoom" aria-hidden="true"></span>
      </div>
      <div class="sd-sec-lbl">Pengaturan</div>
      <nav class="sd-nav" aria-label="Kategori Pengaturan">
        <button class="sd-nav-btn active" type="button" data-sd-tab="accounts">
          <span class="sd-sq blue">G</span>
          <span class="sd-nav-lbl">Akun &amp; Kuota</span>
          <span class="sd-nav-dot" id="sdNavAccDot"></span>
        </button>
        <button class="sd-nav-btn" type="button" data-sd-tab="services">
          <span class="sd-sq slate">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v6"/><path d="m4.93 10.93 1.41 1.41"/><path d="M2 18h2"/><path d="M20 18h2"/><path d="m19.07 10.93-1.41 1.41"/><path d="M22 22H2"/><path d="M8 22a4 4 0 0 1 8 0"/></svg>
          </span>
          <span class="sd-nav-lbl">Layanan &amp; Bridge</span>
          <span class="sd-nav-meta" id="sdNavSvcBadge">1/2</span>
        </button>
        <button class="sd-nav-btn" type="button" data-sd-tab="workers">
          <span class="sd-sq purple">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>
          </span>
          <span class="sd-nav-lbl">Worker &amp; Limit</span>
          <span class="sd-nav-meta" id="sdNavModeBadge">2</span>
        </button>
      </nav>
      <div class="sd-active-card">
        <div class="sd-ac-k">Active Engine</div>
        <div class="sd-ac-v" id="sdAcEngine">web2api</div>
        <div class="sd-ac-s" id="sdAcUrl">http://127.0.0.1:8081</div>
        <div class="sd-ac-foot"><span class="sd-nav-dot on" id="sdAcDot"></span><span id="sdAcStatus">Gateway Online</span></div>
      </div>
    </aside>

    <div class="sd-main">
      <div class="sd-main-head">
        <span class="sd-main-title" id="sdPaneTitle">Akun &amp; Kuota</span>
        <span class="sd-main-badge">
          <span class="sd-nav-dot" id="sdHeadDot"></span>
          <span id="omniModalGw">checking...</span>
        </span>
      </div>
      <div class="sd-main-body">
        <!-- Pane 1: Akun & Kuota -->
        <div class="sd-pane active" data-sd-pane="accounts">
          <div class="sd-card">
            <div class="sd-row-split">
              <div style="font-size:12px;font-weight:600;">Tambah Akun Google (Browser Biasa)</div>
              <button class="pill-btn" id="btnOmniAdmin" type="button">Admin :8768 ↗</button>
            </div>
            <div class="sd-row-split">
              <input type="text" id="omniNewLabel" placeholder="Label akun (opsional, mis. Akun Utama)" style="flex:1;min-width:180px;padding:7px 10px;font-size:12.5px;" />
              <button class="sd-btn-blue" id="btnOmniLogin" type="button">Buka Gemini (Browser)</button>
              <button class="pill-btn" id="btnOmniRefresh" type="button" style="display:none;">Refresh</button>
            </div>
            <div style="font-size:11px;color:#6E6E73;line-height:1.45;">
              Login di Edge/Chrome normal Anda, lalu klik <b>Sync</b> di ekstensi <code>%LOCALAPPDATA%\GeminiOmni\extension</code> agar tidak ditolak Google.
            </div>
          </div>
          <div id="omniAccountsBody" style="display:flex;flex-direction:column;gap:10px;">
            <div class="omni-empty">Memuat daftar akun Web2API...</div>
          </div>
        </div>

        <!-- Pane 2: Layanan & Bridge -->
        <div class="sd-pane" data-sd-pane="services">
          <div class="set-section">
            <div class="set-title">Layanan Terbundel</div>
            <div class="set-group">
              <div class="set-svc-row">
                <span class="set-svc-dot on"></span>
                <div class="set-svc-info">
                  <div class="set-svc-name">Gemini Swarm Board</div>
                  <div class="set-svc-sub">http://127.0.0.1:8765</div>
                </div>
                <span class="omni-badge st-active">online</span>
              </div>
              <div class="set-svc-row">
                <span class="set-svc-dot" id="setOmniDot"></span>
                <div class="set-svc-info">
                  <div class="set-svc-name">gemini-omni Web2API Gateway</div>
                  <div class="set-svc-sub" id="setOmniSub">http://127.0.0.1:8081</div>
                </div>
                <button class="pill-btn" id="btnSetOmniToggle" type="button">Start</button>
              </div>
              <div class="set-svc-row">
                <span class="set-svc-dot" id="setBridgeDot"></span>
                <div class="set-svc-info">
                  <div class="set-svc-name">AGY Omni MCP Bridge (/bridge-mcp-agy)</div>
                  <div class="set-svc-sub" id="setBridgeSub">Port 8085 · offline</div>
                </div>
                <button class="pill-btn" id="btnCopyMcpUrl" type="button" style="display:none;">Salin /mcp</button>
                <button class="pill-btn" id="btnSetBridgeToggle" type="button">Start</button>
              </div>
            </div>
          </div>
          <div class="set-section">
            <div class="set-title">Auto-Start saat Aplikasi Dibuka</div>
            <div class="set-group">
              <label class="set-toggle"><span>Auto-nyalakan gemini-omni Web2API</span><input type="checkbox" id="chkAutoOmni" /></label>
              <label class="set-toggle"><span>Auto-nyalakan AGY Omni MCP Bridge</span><input type="checkbox" id="chkAutoBridge" /></label>
              <label class="set-toggle"><span>Auto Ghost Mode Gemini Desktop</span><input type="checkbox" id="chkAutoGhost" /></label>
            </div>
          </div>
        </div>

        <!-- Pane 3: Worker & Limit -->
        <div class="sd-pane" data-sd-pane="workers">
          <div class="sd-card">
            <div style="font-size:12px;font-weight:600;">Default Worker Mode</div>
            <div class="sd-seg" role="group" aria-label="Default Worker Mode">
              <button type="button" class="sd-seg-btn active" data-mode="web2api">web2api</button>
              <button type="button" class="sd-seg-btn" data-mode="omni_agent">omni_agent</button>
              <button type="button" class="sd-seg-btn" data-mode="task">task (UIA)</button>
            </div>
            <select id="selDefaultMode" style="display:none;">
              <option value="web2api">web2api</option>
              <option value="omni_agent">omni_agent</option>
              <option value="task">task</option>
            </select>
          </div>
          <div class="set-grid">
            <label class="set-field"><span>Gateway URL</span>
              <input type="text" id="inpGwUrl" placeholder="http://127.0.0.1:8081" />
            </label>
            <label class="set-field"><span>Default Model (opsional)</span>
              <input type="text" id="inpDefaultModel" placeholder="otomatis dari /v1/models" />
            </label>
            <label class="set-field"><span>Max Steps Tool Loop</span>
              <input type="number" id="inpMaxSteps" min="1" max="50" value="12" />
            </label>
            <label class="set-field"><span>Jeda antar Step (detik)</span>
              <input type="number" id="inpStepDelay" min="0" max="60" step="0.5" value="2" />
            </label>
            <label class="set-field" style="grid-column:span 2;"><span>Maks Worker Web2API Paralel</span>
              <input type="number" id="inpMaxConc" min="1" max="10" value="2" />
            </label>
          </div>
          <div style="display:flex;justify-content:flex-end;">
            <button class="pill-btn" id="btnRefreshServices" type="button" style="display:none;">Cek Status</button>
            <button class="sd-btn-blue" id="btnSaveSettings" type="button">Simpan Pengaturan</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="sessionModal" role="dialog" aria-modal="true" aria-label="Transkrip Chat AI Worker">
  <div class="modal-card omni-modal-card" style="max-width:740px;">
    <div class="modal-head">
      <div class="pop-dots">
        <button class="pop-dot close" id="btnCloseSession" type="button" title="Tutup (ESC)" aria-label="Tutup"></button>
        <span class="pop-dot min" aria-hidden="true"></span>
        <span class="pop-dot zoom" aria-hidden="true"></span>
      </div>
      <span class="modal-title" id="sessionTitle">Transkrip Chat AI</span>
      <div class="pop-head-right">
        <span class="meta-pill" id="sessionMeta">—</span>
      </div>
    </div>
    <div class="omni-body" id="sessionBody">
      <div class="omni-empty">Pilih worker untuk melihat riwayat chat lengkap.</div>
    </div>
  </div>
</div>

<div class="toast" id="toast" role="status" aria-live="polite"><span class="toast-dot" aria-hidden="true"></span><span id="toastText"></span></div>

<div class="mac-alert-backdrop" id="macConfirmOverlay" role="alertdialog" aria-modal="true" aria-labelledby="macAlertTitle" aria-describedby="macAlertMsg">
  <div class="mac-alert">
    <div class="mac-alert-icon" id="macAlertIcon" aria-hidden="true">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/></svg>
    </div>
    <h3 class="mac-alert-title" id="macAlertTitle">Konfirmasi</h3>
    <p class="mac-alert-msg" id="macAlertMsg"></p>
    <div class="mac-alert-actions">
      <button type="button" class="mac-alert-btn" id="macAlertCancel">Batal</button>
      <button type="button" class="mac-alert-btn danger" id="macAlertOk">Hapus</button>
    </div>
  </div>
</div>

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
    if (name === "user" || role === "user") return "/assets/avatars/user.svg";
    if (status === "blocked") return "/assets/avatars/blocked.svg";
    const key = `${name || ""} ${role || ""}`.toLowerCase();
    if (/(coord|lead|manager|orchestr)/.test(key)) return "/assets/avatars/coordinator.svg";
    if (/(verif|qa|review|test|ping|audit)/.test(key)) return "/assets/avatars/verifier.svg";
    if (/(research|scout|explor|doc|search)/.test(key)) return "/assets/avatars/researcher.svg";
    return "/assets/avatars/writer.svg";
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
    const txt = $("toastText");
    if (txt) txt.textContent = msg;
    else el.textContent = msg;
    el.classList.add("show");
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove("show"), 2600);
  }

  function macConfirm({ title = "Konfirmasi", message = "", confirmText = "Hapus", cancelText = "Batal", destructive = true } = {}) {
    return new Promise((resolve) => {
      const ov = $("macConfirmOverlay");
      const okBtn = $("macAlertOk");
      const cancelBtn = $("macAlertCancel");
      const icon = $("macAlertIcon");
      if (!ov || !okBtn || !cancelBtn) return resolve(false);
      $("macAlertTitle").textContent = title;
      $("macAlertMsg").textContent = message;
      okBtn.textContent = confirmText;
      cancelBtn.textContent = cancelText;
      okBtn.className = "mac-alert-btn " + (destructive ? "danger" : "primary");
      if (icon) icon.classList.toggle("info", !destructive);

      const finish = (val) => {
        ov.classList.remove("open");
        okBtn.removeEventListener("click", onOk);
        cancelBtn.removeEventListener("click", onCancel);
        ov.removeEventListener("click", onBg);
        document.removeEventListener("keydown", onKey);
        resolve(val);
      };
      const onOk = () => finish(true);
      const onCancel = () => finish(false);
      const onBg = (e) => { if (e.target === ov) finish(false); };
      const onKey = (e) => {
        if (e.key === "Escape") finish(false);
        else if (e.key === "Enter") finish(true);
      };
      okBtn.addEventListener("click", onOk);
      cancelBtn.addEventListener("click", onCancel);
      ov.addEventListener("click", onBg);
      document.addEventListener("keydown", onKey);
      ov.classList.add("open");
      cancelBtn.focus();
    });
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
        const ok = await macConfirm({
          title: `Hapus room "${r.title || r.swarm_id}"?`,
          message: "Seluruh riwayat pesan dan sesi worker pada room ini akan dihapus permanen.",
          confirmText: "Hapus",
          destructive: true,
        });
        if (!ok) return;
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
    const activeMode = ($("selDefaultMode") && $("selDefaultMode").value) || "web2api";
    if (!toGemini) {
      $("composerInput").placeholder = "Tulis catatan ke board.jsonl saja…";
    } else if (activeMode === "web2api" || activeMode === "omni_agent") {
      $("composerInput").placeholder = "Tulis pesan atau tugas untuk Swarm…";
    } else if (coordMem.chat_title) {
      $("composerInput").placeholder = `Kirim instruksi / revisi ke Coordinator (${coordMem.chat_title})…`;
    } else {
      $("composerInput").placeholder = "Jelaskan tugas untuk Coordinator (Win UI Tugas)…";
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
        const rawTextOrig = m.text || "";
        const isDoneOrBlocker = /^(?:@[a-z0-9_-]+\s+)*\[(?:done|blocker)\]/i.test(rawTextOrig);
        const isSelfCoordFollowup =
          m.sender === coordName &&
          !isDoneOrBlocker &&
          new RegExp(`^@${coordName}\\b`, "i").test(rawTextOrig);
        const isUserMsg =
          m.origin === "user" ||
          m.sender === "user" ||
          (m.sender === coordName && !isDoneOrBlocker && /^\[task\]\s*/i.test(rawTextOrig)) ||
          isSelfCoordFollowup;

        const row = document.createElement("article");
        row.className = "msg-row is-chat " + (isUserMsg ? "is-user" : "is-ai") + (isNew ? " is-new" : "");
        row.dataset.seq = String(m.seq);

        const img = document.createElement("img");
        img.className = "avatar-img";
        img.src = isUserMsg
          ? "/assets/avatars/user.svg"
          : avatarFor(m.sender, mem.role, /^(?:@[a-z0-9_-]+\s+)*\[blocker\]/i.test(rawTextOrig) ? "blocked" : "");
        img.alt = isUserMsg ? "Anda" : m.sender;

        const content = document.createElement("div");
        content.className = "msg-bubble";
        const head = document.createElement("div");
        head.className = "msg-head";
        const sLine = document.createElement("div");
        sLine.className = "msg-sender-line";
        const sName = document.createElement("span");
        sName.className = "sender-name";
        sName.textContent = isUserMsg ? "Anda" : m.sender;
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
        if (!isUserMsg) {
          if (/^(?:@[a-z0-9_-]+\s+)*\[done\]/i.test(rawTextOrig)) {
            const c = document.createElement("span");
            c.className = "chip chip-done";
            c.textContent = "[done]";
            chips.appendChild(c);
          } else if (/^(?:@[a-z0-9_-]+\s+)*\[blocker\]/i.test(rawTextOrig)) {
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
          const refMatch = rawTextOrig.match(/Ref\s+#(\d+)/i);
          if (refMatch) {
            const rb = document.createElement("button");
            rb.type = "button";
            rb.className = "chip chip-ref";
            rb.textContent = `Ref #${refMatch[1]}`;
            rb.addEventListener("click", () => jumpToSeq(Number(refMatch[1])));
            chips.appendChild(rb);
          }
        }

        const rawText = isUserMsg
          ? rawTextOrig.replace(/^\[task\]\s*/i, "").replace(new RegExp(`^@${coordName}\\s+`, "i"), "")
          : rawTextOrig.replace(/^(?:@[a-z0-9_-]+\s+)*\[(?:done|blocker)\]\s*/i, "");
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

    // Live AI typing / working indicator bubbles for genuinely active agents only
    const activeMembers = Object.values(snap.members || {}).filter(
      (mem) =>
        mem &&
        mem.status === "working" &&
        (Boolean(mem.worker_pid) || Boolean((mem.current_task || "").trim()) || allMsgs.length > 0)
    );
    if (activeMembers.length && (state.filterKey === "all" || !state.filterKey)) {
      for (const am of activeMembers) {
        const trow = document.createElement("article");
        trow.className = "msg-row is-chat is-ai is-typing is-new";
        trow.setAttribute("role", "status");
        trow.setAttribute("aria-live", "polite");

        const av = document.createElement("img");
        av.className = "avatar-img";
        av.src = avatarFor(am.name, am.role, am.status);
        av.alt = am.name || "agent";

        const bubble = document.createElement("div");
        bubble.className = "msg-bubble";
        const dots = document.createElement("span");
        dots.className = "typing-dots";
        dots.setAttribute("aria-hidden", "true");
        dots.innerHTML = "<span></span><span></span><span></span>";
        bubble.appendChild(dots);
        const taskHint = (am.current_task || "").trim();
        if (taskHint && taskHint !== "Selesai") {
          const lbl = document.createElement("span");
          lbl.className = "typing-label";
          lbl.textContent = taskHint;
          bubble.appendChild(lbl);
        }
        trow.append(av, bubble);
        feed.appendChild(trow);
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
      mr.title = "Klik untuk lihat transkrip chat AI lengkap";
      mr.addEventListener("click", () => openWorkerSession(mem.name));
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
      const eng = (mem.engine || mem.mode || "").toLowerCase();
      if (eng === "web2api") {
        mode.textContent = mem.model ? `WEB2API · ${mem.model}` : "WEB2API";
      } else if (eng === "omni_agent") {
        mode.textContent = "OMNI AGENT";
      } else {
        mode.textContent = mem.mode === "task" || mem.role !== "coordinator" ? "mode: Tugas" : "coordinator";
      }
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
      state.sseLive = true;
      updateSseBadge();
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
      state.sseLive = false;
      updateSseBadge();
    };
  }

  function updateSseBadge() {
    const badge = $("sseBadge");
    const dot = $("sseDot");
    const txt = $("sseText");
    if (!badge || !dot || !txt) return;
    const errInfo = state.accErrInfo || { count: 0, labels: [] };
    if (errInfo.count > 0) {
      badge.classList.add("is-alert");
      badge.title = `Akun error: ${errInfo.labels.join(", ")}. Klik untuk buka Akun & Kuota.`;
      dot.className = "status-dot red";
      txt.textContent = errInfo.count === 1
        ? "1 akun error · Cek"
        : `${errInfo.count} akun error · Cek`;
      return;
    }
    badge.classList.remove("is-alert");
    badge.title = "";
    if (state.sseLive === false) {
      dot.className = "status-dot amber";
      txt.textContent = "Reconnecting…";
    } else {
      dot.className = "status-dot live";
      txt.textContent = `Live SSE · ${location.port || "8765"}`;
    }
  }

  if ($("sseBadge")) {
    $("sseBadge").addEventListener("click", () => {
      if (state.accErrInfo && state.accErrInfo.count > 0) {
        if (typeof selectSettingsTab === "function") selectSettingsTab("accounts");
        if ($("settingsModal")) $("settingsModal").classList.add("open");
      }
    });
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
    const btn = $("btnSend");
    if (btn.disabled) return;
    const input = $("composerInput");
    const rawDraft = input.value;
    let text = rawDraft.trim();
    if (!text) return;
    const wasDone = Boolean($("chkDone").checked);
    if (wasDone && !/^\[done\]/i.test(text)) {
      text = `[done] ${text}`;
    }
    const sendToDesktop = Boolean($("chkGemini") && $("chkGemini").checked);
    const activeMode = ($("selDefaultMode") && $("selDefaultMode").value) || "web2api";
    const activeModel = ($("quickModelSel") && $("quickModelSel").value) || ($("inpDefaultModel") && $("inpDefaultModel").value) || "";
    const activeThink = ($("quickThinkSel") && $("quickThinkSel").value) || "low";
    const isHeadless = activeMode === "web2api" || activeMode === "omni_agent";
    const origHtml = btn.innerHTML;

    // Optimistic UI: clear input immediately & switch send button to spinner
    input.value = "";
    input.style.height = "auto";
    $("chkDone").checked = false;
    btn.disabled = true;
    btn.classList.add("is-loading");
    btn.setAttribute("aria-busy", "true");
    btn.innerHTML = `<span class="send-spin" aria-hidden="true"></span>`;
    if (sendToDesktop) {
      showToast(isHeadless ? "Mengirim ke Coordinator (Web2API)…" : "Membuka / mengirim ke Coordinator di Gemini Desktop…");
    }
    try {
      const res = await fetch(`/api/swarms/${encodeURIComponent(state.activeId)}/post`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sender: "coordinator",
          text,
          channel: state.channel === "*" ? "main" : state.channel,
          send_to_desktop: sendToDesktop,
          mode: activeMode,
          model: activeModel,
          thinking_level: activeThink,
        }),
      });
      const data = await res.json();
      if (!res.ok || data.ok === false) throw new Error(data.error || "Gagal mengirim pesan");
      if (sendToDesktop) {
        if (data.reused_session) showToast("Lanjutan dikirim ke Coordinator (Web2API)…");
        else if (data.spawned_headless) showToast(`Coordinator Web2API bekerja${data.model ? " (" + data.model + ")" : ""}…`);
        else if (data.reused_chat) showToast(`Terkirim ke Coordinator (${data.chat_title})`);
        else if (data.launched_coordinator) showToast(data.chat_title ? `Coordinator dibuka: ${data.chat_title}` : "Coordinator dibuka di Gemini Desktop!");
        else showToast(isHeadless ? "Gagal menjalankan Web2API worker" : "Tercatat di board (buka Gemini Desktop secara manual)");
      }
    } catch (e) {
      // Restore draft only if sending failed so user never loses text
      if (!input.value) input.value = rawDraft;
      $("chkDone").checked = wasDone;
      showToast(String(e));
    } finally {
      btn.disabled = false;
      btn.classList.remove("is-loading");
      btn.removeAttribute("aria-busy");
      btn.innerHTML = origHtml;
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
  async function refreshGatewayStatus(notify = false) {
    try {
      const res = await fetch("/api/gateway/status");
      const data = await res.json();
      const online = Boolean(data.online);
      $("gwDot").style.background = online ? "#28CD41" : "#C7C7CC";
      $("gwLabel").textContent = online ? `Web2API` : "Web2API";
      const modalPill = $("omniModalGw");
      if (modalPill) modalPill.textContent = online ? `${data.account_tier || "online"} · ${(data.models || []).length} model` : "offline";
      const qm = $("quickModelSel");
      if (qm && Array.isArray(data.models) && data.models.length) {
        const cur = qm.value;
        qm.innerHTML = data.models.map((m) => `<option value="${m}">${m.replace(/^gemini-/, "")}</option>`).join("");
        if (cur && data.models.includes(cur)) qm.value = cur;
        if (window._renderSdModelMenu) window._renderSdModelMenu(data.models, qm.value || data.models[0]);
      }
      const headDot = $("sdHeadDot");
      if (headDot) headDot.className = `sd-nav-dot ${online ? "on" : ""}`;
      const acDot = $("sdAcDot");
      if (acDot) acDot.className = `sd-nav-dot ${online ? "on" : ""}`;
      const acSt = $("sdAcStatus");
      if (acSt) acSt.textContent = online ? "Gateway Online" : "Gateway Offline";
      $("btnGateway").title = online
        ? `Web2API online (${data.url}) · ${(data.models || []).length} models`
        : `Web2API offline (${data.url || "http://127.0.0.1:8081"}) — klik untuk cek ulang`;
      if (notify) {
        showToast(online ? `Web2API Gateway online (${data.url})` : `Web2API Gateway offline: ${data.error || data.url}`);
      }
    } catch {
      $("gwDot").style.background = "#9ca3af";
      $("gwLabel").textContent = "Web2API: OFF";
    }
  }

  function _barClass(pct) {
    if (pct >= 95) return "crit";
    if (pct >= 75) return "warn";
    return "";
  }

  async function apiListOmniAccounts() {
    // Always use Swarm Board proxy so realtime_quota from /api/usage is merged (works in Electron & browser)
    const r = await fetch("/api/omni/accounts");
    return r.json();
  }

  async function apiPatchOmniAccount(id, patch) {
    if (window.omniBridge && window.omniBridge.isAvailable) {
      return window.omniBridge.patchAccount(id, patch);
    }
    const r = await fetch(`/api/omni/accounts/${encodeURIComponent(id)}/patch`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(patch),
    });
    return r.json();
  }

  async function apiDeleteOmniAccount(id) {
    if (window.omniBridge && window.omniBridge.isAvailable) {
      return window.omniBridge.deleteAccount(id);
    }
    const r = await fetch(`/api/omni/accounts/${encodeURIComponent(id)}/delete`, { method: "POST" });
    return r.json();
  }

  function renderOmniAccounts(accounts, errorMsg = "") {
    const errAccounts = (accounts || []).filter(
      (a) => a && a.enabled !== false && /error|expired|invalid|fail/i.test(String(a.status || ""))
    );
    state.accErrInfo = {
      count: errAccounts.length,
      labels: errAccounts.map((a) => a.label || a.id || "account"),
    };
    updateSseBadge();
    const body = $("omniAccountsBody");
    const btnLabel = $("accBtnLabel");
    if (btnLabel) btnLabel.textContent = accounts.length ? `Akun (${accounts.length})` : "Akun";
    const navDot = $("sdNavAccDot");
    if (navDot) {
      navDot.className = errAccounts.length
        ? "sd-nav-dot err"
        : `sd-nav-dot ${accounts.length ? "on" : ""}`;
    }
    if (!body) return;
    body.innerHTML = "";
    if (errorMsg) {
      const e = document.createElement("div");
      e.className = "omni-empty";
      e.textContent = `Gagal memuat akun dari gemini-omni: ${errorMsg}`;
      body.appendChild(e);
      return;
    }
    if (!accounts.length) {
      const e = document.createElement("div");
      e.className = "omni-empty";
      e.textContent = "Belum ada akun Google tersinkron. Klik \"+ Login Google (Tanpa Ekstensi)\" di atas (di aplikasi Electron Gemini Swarm) untuk langsung menambahkan akun & mengaktifkan kuota Web2API.";
      body.appendChild(e);
      return;
    }
    for (const acc of accounts) {
      const card = document.createElement("div");
      card.className = "omni-card";
      const hLim = Number(acc.soft_limit_hourly || 0);
      const dLim = Number(acc.soft_limit_daily || 0);
      const r1h = Number(acc.requests_1h || 0);
      const r24h = Number(acc.requests_24h || 0);
      const hPct = hLim > 0 ? Math.min(100, Math.round((r1h / hLim) * 100)) : 0;
      const dPct = dLim > 0 ? Math.min(100, Math.round((r24h / dLim) * 100)) : 0;
      const stRaw = !acc.enabled ? "disabled" : (acc.status || "active");
      const stCls = stRaw === "active" ? "st-active" : stRaw === "cooldown" ? "st-cooldown" : "st-disabled";
      const cdText = acc.cooldown_remaining_secs > 0 ? ` · cooldown ${acc.cooldown_remaining_secs}s` : "";

      const head = document.createElement("div");
      head.className = "omni-card-head";
      head.innerHTML = `
        <div class="omni-avatar">${(acc.initials || "G").slice(0, 2)}</div>
        <div class="omni-meta">
          <div class="omni-name"></div>
          <div class="omni-sub"></div>
        </div>
      `;
      const nameEl = head.querySelector(".omni-name");
      nameEl.textContent = acc.label || acc.id;
      const tierBadge = document.createElement("span");
      tierBadge.className = "omni-badge";
      tierBadge.textContent = acc.tier || "free";
      const stBadge = document.createElement("span");
      stBadge.className = `omni-badge ${stCls}`;
      stBadge.textContent = stRaw;
      nameEl.append(tierBadge, stBadge);
      head.querySelector(".omni-sub").textContent = `models: ${acc.available_models_count || 0} · 429: ${acc.consecutive_429 || 0}${cdText}`;

      const toggleBtn = document.createElement("button");
      toggleBtn.type = "button";
      toggleBtn.className = "pill-btn";
      toggleBtn.textContent = acc.enabled ? "Nonaktifkan" : "Aktifkan";
      toggleBtn.addEventListener("click", async () => {
        const res = await apiPatchOmniAccount(acc.id, { enabled: !acc.enabled });
        showToast(res.ok ? `Akun ${acc.label} diperbarui` : "Gagal mengubah status akun");
        loadOmniAccounts();
      });
      head.appendChild(toggleBtn);

      const bars = document.createElement("div");
      bars.className = "omni-bars";
      const rq = acc.realtime_quota || null;
      const hasRq = rq && ((rq.five_hourly_pct !== null && rq.five_hourly_pct !== undefined) || (rq.weekly_pct !== null && rq.weekly_pct !== undefined));
      const rqHtml = hasRq
        ? `
          <div class="omni-bar-box">
            <div class="omni-bar-label"><span>Kuota 5 Jam (Google)</span><span>${rq.five_hourly_pct ?? 0}%${rq.five_hourly_remaining ? ` · ${rq.five_hourly_remaining}` : ""}</span></div>
            <div class="omni-bar-track"><div class="omni-bar-fill ${_barClass(rq.five_hourly_pct || 0)}" style="width:${Math.min(100, rq.five_hourly_pct || 0)}%"></div></div>
          </div>
          <div class="omni-bar-box">
            <div class="omni-bar-label"><span>Kuota Mingguan (Google)</span><span>${rq.weekly_pct ?? 0}%${rq.weekly_remaining ? ` · ${rq.weekly_remaining}` : ""}</span></div>
            <div class="omni-bar-track"><div class="omni-bar-fill ${_barClass(rq.weekly_pct || 0)}" style="width:${Math.min(100, rq.weekly_pct || 0)}%"></div></div>
          </div>
        `
        : `
          <div class="omni-bar-box" style="grid-column:span 2;font-size:11px;color:#6E6E73;padding:2px 0;">
            Kuota Google (/usage): menunggu sinkronisasi otomatis dari gemini-omni…
          </div>
        `;
      bars.innerHTML = `
        ${rqHtml}
        <div class="omni-bar-box">
          <div class="omni-bar-label"><span>Usage Lokal 1 Jam</span><span>${r1h} / ${hLim > 0 ? hLim : "∞"}</span></div>
          <div class="omni-bar-track"><div class="omni-bar-fill ${_barClass(hPct)}" style="width:${hLim > 0 ? hPct : 0}%"></div></div>
        </div>
        <div class="omni-bar-box">
          <div class="omni-bar-label"><span>Usage Lokal 24 Jam</span><span>${r24h} / ${dLim > 0 ? dLim : "∞"}</span></div>
          <div class="omni-bar-track"><div class="omni-bar-fill ${_barClass(dPct)}" style="width:${dLim > 0 ? dLim : 0}%"></div></div>
        </div>
      `;

      const limits = document.createElement("div");
      limits.className = "omni-limits";
      limits.innerHTML = `
        <label>Limit/jam <input type="number" min="0" value="${hLim}" class="inp-hl" /></label>
        <label>Limit/hari <input type="number" min="0" value="${dLim}" class="inp-dl" /></label>
      `;
      const saveBtn = document.createElement("button");
      saveBtn.type = "button";
      saveBtn.className = "pill-btn";
      saveBtn.textContent = "Simpan Limit";
      saveBtn.addEventListener("click", async () => {
        const sh = Number(limits.querySelector(".inp-hl").value || 0);
        const sd = Number(limits.querySelector(".inp-dl").value || 0);
        const res = await apiPatchOmniAccount(acc.id, { soft_limit_hourly: sh, soft_limit_daily: sd });
        showToast(res.ok ? `Limit ${acc.label} disimpan` : "Gagal menyimpan limit");
        loadOmniAccounts();
      });
      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "omni-danger-btn";
      delBtn.textContent = "Hapus";
      delBtn.addEventListener("click", async () => {
        const ok = await macConfirm({
          title: `Hapus akun "${acc.label}"?`,
          message: "Akun akan dihapus dari pool Web2API gemini-omni.",
          confirmText: "Hapus",
          destructive: true,
        });
        if (!ok) return;
        const res = await apiDeleteOmniAccount(acc.id);
        showToast(res.ok ? `Akun ${acc.label} dihapus` : "Gagal menghapus akun");
        loadOmniAccounts();
      });
      limits.append(saveBtn, delBtn);

      card.append(head, bars, limits);
      body.appendChild(card);
    }
  }

  async function openWorkerSession(workerName) {
    if (!state.activeId) return;
    $("sessionTitle").textContent = `Chat AI · ${workerName}`;
    $("sessionMeta").textContent = "loading...";
    $("sessionBody").innerHTML = `<div class="omni-empty">Memuat transkrip percakapan...</div>`;
    $("sessionModal").classList.add("open");
    try {
      const res = await fetch(
        `/api/swarms/${encodeURIComponent(state.activeId)}/workers/${encodeURIComponent(workerName)}/session`
      );
      const data = await res.json();
      const body = $("sessionBody");
      body.innerHTML = "";
      const msgs = data.messages || [];
      const meta = data.meta || {};
      $("sessionMeta").textContent = meta.model
        ? `${meta.engine || "web2api"} · ${meta.model}`
        : (data.exists ? `${msgs.length} pesan` : "tidak ada sesi Web2API");
      if (!data.exists || !msgs.length) {
        const emp = document.createElement("div");
        emp.className = "omni-empty";
        emp.textContent = "Belum ada transkrip sesi Web2API untuk worker ini. Untuk worker mode Tugas (UIA), klik \"Buka Jendela Gemini\" di titlebar.";
        body.appendChild(emp);
        return;
      }
      for (const m of msgs) {
        const role = m.role || "assistant";
        const box = document.createElement("div");
        box.className = `sess-msg role-${role}`;
        const label = document.createElement("div");
        label.className = "sess-role";
        label.textContent = role === "tool" ? `tool · ${m.name || "call"}` : role;
        box.appendChild(label);
        if (m.reasoning_content) {
          const det = document.createElement("details");
          det.style.cssText = "margin:4px 0 8px;padding:6px 10px;border-radius:10px;background:var(--bg-subtle);border:1px solid var(--border-subtle);font-size:11.5px;color:var(--text-secondary);";
          const sum = document.createElement("summary");
          sum.style.cssText = "cursor:pointer;font-weight:600;user-select:none;";
          sum.textContent = "Proses berpikir";
          const rt = document.createElement("pre");
          rt.style.cssText = "margin:6px 0 0;white-space:pre-wrap;font-family:inherit;line-height:1.45;";
          rt.textContent = String(m.reasoning_content);
          det.append(sum, rt);
          box.appendChild(det);
        }
        const txt = document.createElement("div");
        let content = typeof m.content === "string" ? m.content : JSON.stringify(m.content || "");
        if (m.tool_calls && Array.isArray(m.tool_calls) && m.tool_calls.length) {
          const tcText = m.tool_calls.map((tc) => `→ ${tc.function?.name}(${tc.function?.arguments || "{}"})`).join("\n");
          content = content ? `${content}\n\n${tcText}` : tcText;
        }
        txt.textContent = content || "(kosong)";
        box.appendChild(txt);
        body.appendChild(box);
      }
      body.scrollTop = body.scrollHeight;
    } catch (err) {
      $("sessionBody").innerHTML = `<div class="omni-empty">Gagal memuat transkrip: ${err}</div>`;
    }
  }
  window.openWorkerSession = openWorkerSession;
  $("btnCloseSession").addEventListener("click", () => $("sessionModal").classList.remove("open"));
  $("sessionModal").addEventListener("click", (e) => {
    if (e.target === $("sessionModal")) $("sessionModal").classList.remove("open");
  });

  async function loadOmniAccounts() {
    try {
      const data = await apiListOmniAccounts();
      renderOmniAccounts(data.accounts || [], data.ok ? "" : (data.error || "offline"));
    } catch (err) {
      renderOmniAccounts([], String(err));
    }
  }

  function selectSettingsTab(tabName) {
    const titles = { accounts: "Akun & Kuota", services: "Layanan & Bridge", workers: "Worker & Limit" };
    document.querySelectorAll(".sd-nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.sdTab === tabName));
    document.querySelectorAll(".sd-pane").forEach((p) => p.classList.toggle("active", p.dataset.sdPane === tabName));
    const t = $("sdPaneTitle");
    if (t) t.textContent = titles[tabName] || "Pengaturan";
  }
  document.querySelectorAll(".sd-nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectSettingsTab(btn.dataset.sdTab);
      if (btn.dataset.sdTab === "accounts") loadOmniAccounts();
      else refreshServicesPanel();
    });
  });
  document.querySelectorAll(".sd-seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".sd-seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
      $("selDefaultMode").value = btn.dataset.mode;
      if ($("sdAcEngine")) $("sdAcEngine").textContent = btn.dataset.mode;
    });
  });

  $("btnAccounts").addEventListener("click", () => {
    selectSettingsTab("accounts");
    $("settingsModal").classList.add("open");
    refreshGatewayStatus(false);
    loadOmniAccounts();
  });
  const _btnCloseAcc = $("btnCloseAccounts");
  if (_btnCloseAcc) _btnCloseAcc.addEventListener("click", () => $("settingsModal").classList.remove("open"));
  $("btnGateway").addEventListener("click", () => {
    selectSettingsTab("accounts");
    $("settingsModal").classList.add("open");
    refreshGatewayStatus(true);
    loadOmniAccounts();
  });
  $("btnOmniRefresh").addEventListener("click", () => {
    refreshGatewayStatus(false);
    loadOmniAccounts();
  });
  $("btnOmniAdmin").addEventListener("click", () => {
    if (window.omniBridge && window.omniBridge.isAvailable) window.omniBridge.openAdmin();
    else window.open("http://127.0.0.1:8768/", "_blank");
  });
  $("btnOmniLogin").addEventListener("click", async () => {
    if (window.omniBridge && window.omniBridge.isAvailable) {
      await window.omniBridge.loginGoogle({ label: ($("omniNewLabel").value || "").trim() });
    } else {
      window.open("https://gemini.google.com/app", "_blank");
    }
    showToast("Gemini dibuka di browser default — silakan login & klik Sync di ekstensi Gemini Omni!");
    setTimeout(loadOmniAccounts, 4000);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      $("accountsModal").classList.remove("open");
      $("settingsModal").classList.remove("open");
      $("sessionModal").classList.remove("open");
    }
  });

  let _lastMcpUrl = "";
  let _omniOnline = false;
  let _bridgeOnline = false;

  async function refreshServicesPanel() {
    try {
      const res = await fetch("/api/services/status");
      const data = await res.json();
      const gw = data.gemini_omni || {};
      const br = data.agy_bridge || {};
      const st = data.settings || {};

      _omniOnline = Boolean(gw.online);
      $("setOmniDot").className = `set-svc-dot ${_omniOnline ? "on" : ""}`;
      $("setOmniSub").textContent = _omniOnline
        ? `${gw.url} · ${gw.account_tier || "online"} · ${(gw.models || []).length} model`
        : `${gw.url || "http://127.0.0.1:8081"} · offline`;
      $("btnSetOmniToggle").textContent = _omniOnline ? "Stop" : "Start";

      _bridgeOnline = Boolean(br.online);
      _lastMcpUrl = br.mcp_url || "";
      $("setBridgeDot").className = `set-svc-dot ${_bridgeOnline ? "on" : ""}`;
      $("setBridgeSub").textContent = _bridgeOnline
        ? (_lastMcpUrl || `Port ${br.port} · online`)
        : `Port ${br.port || 8085} · offline`;
      $("btnSetBridgeToggle").textContent = _bridgeOnline ? "Stop" : "Start";
      $("btnCopyMcpUrl").style.display = _lastMcpUrl ? "inline-flex" : "none";

      $("chkAutoOmni").checked = Boolean(st.auto_start_omni);
      $("chkAutoBridge").checked = Boolean(st.auto_start_bridge);
      $("chkAutoGhost").checked = Boolean(st.auto_ghost);
      const svcOn = (_omniOnline ? 1 : 0) + (_bridgeOnline ? 1 : 0);
      if ($("sdNavSvcBadge")) $("sdNavSvcBadge").textContent = `${svcOn}/2`;
      if ($("sdNavModeBadge")) $("sdNavModeBadge").textContent = String(Number(st.max_concurrent_workers || 2));
      if ($("sdAcEngine")) $("sdAcEngine").textContent = st.default_worker_mode || "web2api";
      if ($("sdAcUrl")) $("sdAcUrl").textContent = st.gateway_url || "http://127.0.0.1:8081";
      const modeVal = st.default_worker_mode || "web2api";
      document.querySelectorAll(".sd-seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.mode === modeVal));
      document.querySelectorAll(".mode-pill-btn").forEach((b) => {
        const isW2a = modeVal === "web2api" || modeVal === "omni_agent";
        b.classList.toggle("active", (b.dataset.qmode === "web2api" && isW2a) || (b.dataset.qmode === "task" && !isW2a));
      });
      $("selDefaultMode").value = modeVal;
      $("inpGwUrl").value = st.gateway_url || "http://127.0.0.1:8081";
      $("inpDefaultModel").value = st.default_model || "";
      if ($("quickModelSel") && st.default_model) $("quickModelSel").value = st.default_model;
      if ($("quickThinkSel") && st.thinking_level) $("quickThinkSel").value = st.thinking_level;
      $("inpMaxSteps").value = Number(st.max_steps || 12);
      $("inpStepDelay").value = st.step_delay_sec !== undefined ? Number(st.step_delay_sec) : 2;
      $("inpMaxConc").value = Number(st.max_concurrent_workers || 2);
    } catch {}
  }

  $("btnSettings").addEventListener("click", () => {
    $("settingsModal").classList.add("open");
    refreshGatewayStatus(false);
    loadOmniAccounts();
    refreshServicesPanel();
  });
  document.querySelectorAll(".mode-pill-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const m = btn.dataset.qmode || "web2api";
      document.querySelectorAll(".mode-pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll(".sd-seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.mode === m));
      if ($("selDefaultMode")) $("selDefaultMode").value = m;
      if ($("sdAcEngine")) $("sdAcEngine").textContent = m;
      try {
        await fetch("/api/settings", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ default_worker_mode: m }),
        });
        showToast(m === "web2api" ? "Mode Web2API aktif (headless, 0 UI scan)" : "Mode Win UI aktif (Gemini Desktop UIA)");
      } catch {}
    });
  });
  if ($("quickModelSel")) {
    $("quickModelSel").addEventListener("change", async () => {
      const model = $("quickModelSel").value;
      if ($("inpDefaultModel")) $("inpDefaultModel").value = model;
      try {
        await fetch("/api/settings", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ default_model: model }),
        });
        showToast(`Model: ${model}`);
      } catch {}
    });
  }
  if ($("quickThinkSel")) {
    $("quickThinkSel").addEventListener("change", async () => {
      const lvl = $("quickThinkSel").value;
      try {
        await fetch("/api/settings", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ thinking_level: lvl }),
        });
        showToast(`Thinking: ${lvl}`);
      } catch {}
    });
  }

  // Spacedive 1:1 Floating Model Picker Logic
  (function initSdModelPicker() {
    const btn = $("sdMpBtn");
    const menu = $("sdMpMenu");
    const list = $("sdMpList");
    const labelEl = $("sdMpLabel");
    const dotEl = $("sdMpDot");
    if (!btn || !menu || !list) return;

    const famOf = (id) => {
      const s = String(id || "").toLowerCase();
      if (s.includes("neon")) return "neon";
      if (s.includes("auto")) return "auto";
      return "helium";
    };
    const niceName = (id) => {
      const s = String(id || "").replace(/^gemini-/, "");
      return s.split("-").map((w) => w ? w[0].toUpperCase() + w.slice(1) : "").join(" ") || "Auto";
    };
    const hintOf = (id) => {
      const s = String(id || "").toLowerCase();
      if (s.includes("helium")) return "Everyday";
      if (s.includes("neon")) return "Deep";
      if (s.includes("auto")) return "Smart";
      return "";
    };

    function syncThinkBar(modelId, thinkLvl) {
      const shell = $("sdThShell");
      const fill = $("sdThFill");
      const lbl = $("sdThLbl");
      const orb = $("sdThOrb");
      if (!shell || !fill || !lbl || !orb) return;
      const isAuto = String(modelId || "").toLowerCase().includes("auto");
      const tier = isAuto ? "auto" : (thinkLvl || "medium");
      shell.classList.toggle("is-auto", isAuto);
      fill.dataset.tier = tier;
      lbl.dataset.tier = tier;
      if (isAuto) {
        lbl.textContent = "Auto · Locked";
        fill.style.width = "100%";
        document.querySelectorAll("#sdThStops span").forEach((s) => s.classList.remove("active"));
        document.querySelectorAll(".sd-mp-think-btn").forEach((x) => { x.disabled = true; x.classList.remove("active"); });
      } else {
        const w = tier === "low" ? "16%" : tier === "high" ? "100%" : "50%";
        const orbLeft = tier === "low" ? "calc(16% - 2px)" : tier === "high" ? "calc(100% - 11px)" : "50%";
        lbl.textContent = tier === "low" ? "Low" : tier === "high" ? "High" : "Med";
        fill.style.width = w;
        orb.style.left = orbLeft;
        document.querySelectorAll("#sdThStops span").forEach((s) => s.classList.toggle("active", s.dataset.think === tier));
        document.querySelectorAll(".sd-mp-think-btn").forEach((x) => {
          x.disabled = false;
          x.classList.toggle("active", x.dataset.think === tier);
        });
      }
    }
    window._syncThinkBar = syncThinkBar;

    window._renderSdModelMenu = (models, activeModel) => {
      const act = activeModel || models[0] || "";
      labelEl.textContent = niceName(act);
      dotEl.dataset.fam = famOf(act);
      syncThinkBar(act, ($("quickThinkSel") && $("quickThinkSel").value) || "medium");
      list.innerHTML = "";
      for (const m of models) {
        const it = document.createElement("button");
        it.type = "button";
        it.className = `sd-mp-item${m === act ? " selected" : ""}`;
        it.innerHTML = `
          <span class="sd-mp-item-l">
            <span class="sd-mp-check">✓</span>
            <span class="sd-mp-dot" data-fam="${famOf(m)}"></span>
            <span>${niceName(m)}</span>
          </span>
          <span class="sd-mp-hint">${hintOf(m)}</span>
        `;
        it.addEventListener("click", async () => {
          if ($("quickModelSel")) $("quickModelSel").value = m;
          if ($("inpDefaultModel")) $("inpDefaultModel").value = m;
          window._renderSdModelMenu(models, m);
          menu.classList.remove("open");
          btn.setAttribute("aria-expanded", "false");
          try {
            await fetch("/api/settings", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ default_model: m }),
            });
            showToast(`Model: ${niceName(m)}`);
          } catch {}
        });
        list.appendChild(it);
      }
    };

    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const willOpen = !menu.classList.contains("open");
      menu.classList.toggle("open", willOpen);
      btn.setAttribute("aria-expanded", String(willOpen));
    });
    document.addEventListener("click", (e) => {
      if (!menu.contains(e.target) && e.target !== btn) {
        menu.classList.remove("open");
        btn.setAttribute("aria-expanded", "false");
      }
    });
    const thShell = $("sdThShell");
    if (thShell) {
      thShell.addEventListener("click", (e) => {
        if (thShell.classList.contains("is-auto")) return;
        const rect = thShell.getBoundingClientRect();
        const ratio = (e.clientX - rect.left) / rect.width;
        const lvl = ratio < 0.36 ? "low" : ratio > 0.68 ? "high" : "medium";
        const btn = document.querySelector(`.sd-mp-think-btn[data-think="${lvl}"]`);
        if (btn) btn.click();
      });
    }
    document.querySelectorAll("#sdThStops span").forEach((sp) => {
      sp.addEventListener("click", () => {
        if (thShell && thShell.classList.contains("is-auto")) return;
        const btn = document.querySelector(`.sd-mp-think-btn[data-think="${sp.dataset.think}"]`);
        if (btn) btn.click();
      });
    });
    document.querySelectorAll(".sd-mp-think-btn").forEach((tb) => {
      tb.addEventListener("click", async () => {
        if (tb.disabled) return;
        const lvl = tb.dataset.think || "medium";
        if ($("quickThinkSel")) $("quickThinkSel").value = lvl;
        syncThinkBar(($("quickModelSel") && $("quickModelSel").value) || "", lvl);
        try {
          await fetch("/api/settings", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ thinking_level: lvl }),
          });
          showToast(`Thinking: ${lvl}`);
        } catch {}
      });
    });
  })();
  $("btnCloseSettings").addEventListener("click", () => $("settingsModal").classList.remove("open"));
  $("settingsModal").addEventListener("click", (e) => {
    if (e.target === $("settingsModal")) $("settingsModal").classList.remove("open");
  });
  $("btnRefreshServices").addEventListener("click", refreshServicesPanel);
  $("btnCopyMcpUrl").addEventListener("click", async () => {
    if (!_lastMcpUrl) return;
    try {
      await navigator.clipboard.writeText(_lastMcpUrl);
      showToast("URL /mcp berhasil disalin!");
    } catch {
      showToast(_lastMcpUrl);
    }
  });
  $("btnSetOmniToggle").addEventListener("click", async () => {
    const action = _omniOnline ? "stop" : "start";
    showToast(action === "start" ? "Menyalakan gemini-omni..." : "Menghentikan gemini-omni...");
    await fetch("/api/services/omni", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action }),
    });
    setTimeout(() => { refreshServicesPanel(); refreshGatewayStatus(false); }, 1800);
  });
  $("btnSetBridgeToggle").addEventListener("click", async () => {
    const action = _bridgeOnline ? "stop" : "start";
    showToast(action === "start" ? "Menyalakan AGY Omni MCP Bridge..." : "Menghentikan MCP Bridge...");
    await fetch("/api/services/bridge", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action }),
    });
    setTimeout(refreshServicesPanel, 2500);
  });
  $("btnSaveSettings").addEventListener("click", async () => {
    const payload = {
      auto_start_omni: $("chkAutoOmni").checked,
      auto_start_bridge: $("chkAutoBridge").checked,
      auto_ghost: $("chkAutoGhost").checked,
      default_worker_mode: $("selDefaultMode").value,
      gateway_url: ($("inpGwUrl").value || "http://127.0.0.1:8081").trim(),
      default_model: ($("inpDefaultModel").value || "").trim(),
      max_steps: Number($("inpMaxSteps").value || 12),
      step_delay_sec: Math.max(0, Number($("inpStepDelay").value || 0)),
      max_concurrent_workers: Math.max(1, Number($("inpMaxConc").value || 2)),
    };
    const r = await fetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const d = await r.json();
    showToast(d.ok ? "Pengaturan disimpan!" : "Gagal menyimpan pengaturan");
    if (d.ok) refreshServicesPanel();
  });

  $("btnGateway").addEventListener("click", () => refreshGatewayStatus(true));
  refreshGatewayStatus(false);
  loadOmniAccounts();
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
  if (typeof loadOmniAccounts === "function") {
    setTimeout(() => loadOmniAccounts(), 600);
    setInterval(() => loadOmniAccounts(), 25000);
  }
})();
</script>
</body>
</html>
"""
