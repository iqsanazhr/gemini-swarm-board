"""CLI-Anything Click CLI & REPL for Google Gemini Desktop (Windows UIA)."""

from __future__ import annotations

import json
import shlex
import sys
from pathlib import Path
from typing import Any, Callable

import click

from cli_anything.gemini_desktop import __version__
from cli_anything.gemini_desktop.core import desktop
from cli_anything.gemini_desktop.utils.repl_skin import ReplSkin

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _emit(ctx: click.Context, payload: dict[str, Any], human: Callable[[dict[str, Any]], None]) -> None:
    if ctx.obj and ctx.obj.get("json"):
        click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        human(payload)


def _run_safely(ctx: click.Context, fn: Callable[[], dict[str, Any]], human: Callable[[dict[str, Any]], None]) -> None:
    try:
        payload = fn()
        _emit(ctx, payload, human)
    except Exception as exc:
        err_payload = {"ok": False, "error": str(exc), "error_type": type(exc).__name__}
        if ctx.obj and ctx.obj.get("json"):
            click.echo(json.dumps(err_payload, indent=2, ensure_ascii=False))
        else:
            click.echo(f"Error: {exc}", err=True)
        sys.exit(1)


@click.group(invoke_without_command=True)
@click.option("--json", "as_json", is_flag=True, help="Output machine-readable JSON.")
@click.version_option(version=__version__, prog_name="gemini-desktop")
@click.pass_context
def cli(ctx: click.Context, as_json: bool) -> None:
    """Agent-native CLI wrapper for Google Gemini Desktop (Windows UIA)."""
    ctx.ensure_object(dict)
    ctx.obj["json"] = as_json
    if ctx.invoked_subcommand is None:
        ctx.invoke(repl)


@cli.command()
@click.option("--timeout", default=2.0, type=float, help="Wait timeout for UIA discovery (seconds).")
@click.pass_context
def status(ctx: click.Context, timeout: float) -> None:
    """Check Gemini Desktop process, version, and UIA readiness."""

    def _human(d: dict[str, Any]) -> None:
        rt = d["runtime"]
        ui = d["ui"]
        click.echo(f"Version     : {rt['installed_version']}")
        click.echo(f"Running     : {rt['running']} (PID={rt['main_pid']}, procs={rt['process_count']})")
        click.echo(f"A11y Flag   : {rt['has_a11y_flag']}")
        click.echo(f"WebArea     : {ui.get('web_area_ready')} (nodes={ui.get('descendant_count')})")
        click.echo(f"New Chat    : {ui.get('has_new_chat')} | Prompt Edit: {ui.get('has_prompt_edit')}")
        click.echo(f"Sidebar Chat: {ui.get('chat_count')}")
        click.echo(f"Ready       : {d['ready_for_automation']}")

    _run_safely(ctx, lambda: desktop.get_status(window_timeout=timeout, web_timeout=timeout), _human)


@cli.command()
@click.option("--force-restart", is_flag=True, help="Restart Gemini Desktop if running without a11y flag.")
@click.option("--no-wait", is_flag=True, help="Do not wait for RootWebArea after launch.")
@click.option("--timeout", default=25.0, type=float, help="Wait timeout for readiness (seconds).")
@click.pass_context
def launch(ctx: click.Context, force_restart: bool, no_wait: bool, timeout: float) -> None:
    """Launch latest Gemini.exe with --force-renderer-accessibility."""

    def _human(d: dict[str, Any]) -> None:
        if d.get("launched"):
            click.echo(f"Launched Gemini {d.get('version')} ({d.get('exe_path')})")
        else:
            click.echo(f"Already running ({d.get('reason')})")
        if d.get("warning"):
            click.echo(f"Warning: {d['warning']}")

    _run_safely(
        ctx,
        lambda: desktop.launch_desktop(
            force_restart=force_restart, wait_ready=not no_wait, timeout=timeout
        ),
        _human,
    )


@cli.command("chats")
@click.option("--filter", "filter_text", default=None, help="Case-insensitive title substring filter.")
@click.option("--timeout", default=15.0, type=float)
@click.pass_context
def chats_cmd(ctx: click.Context, filter_text: str | None, timeout: float) -> None:
    """List visible chat titles from the Gemini Desktop sidebar."""

    def _human(d: dict[str, Any]) -> None:
        click.echo(f"Chats ({d['count']}):")
        for idx, c in enumerate(d["chats"], 1):
            click.echo(f"  {idx:>2}. {c['name']}")

    _run_safely(ctx, lambda: desktop.list_chats(filter_text=filter_text, timeout=timeout), _human)


@cli.command("new-chat")
@click.option("--prompt", default=None, help="Optional initial prompt text.")
@click.option("--prompt-file", type=click.Path(exists=True, dir_okay=False), default=None)
@click.option(
    "--mode",
    type=click.Choice(["task", "chat"], case_sensitive=False),
    default=None,
    help="Select Gemini Desktop mode ('task' = Tugas, 'chat' = Obrolan).",
)
@click.option("--no-send", is_flag=True, help="Paste prompt without pressing Enter.")
@click.option("--dry-run", is_flag=True, help="Open chat and paste prompt without submitting.")
@click.option("--timeout", default=15.0, type=float)
@click.pass_context
def new_chat_cmd(
    ctx: click.Context,
    prompt: str | None,
    prompt_file: str | None,
    mode: str | None,
    no_send: bool,
    dry_run: bool,
    timeout: float,
) -> None:
    """Open a new chat/task in Gemini Desktop and optionally submit a prompt."""
    if prompt_file:
        prompt = Path(prompt_file).read_text(encoding="utf-8")

    def _human(d: dict[str, Any]) -> None:
        click.echo(f"Opened new chat via '{d.get('clicked_control')}' ({d.get('click_method')})")
        if d.get("mode"):
            click.echo(f"Mode selected: '{d.get('mode_button')}' ({d.get('mode')})")
        if d.get("prompt_provided"):
            click.echo(f"Prompt pasted={d.get('pasted')} submitted={d.get('submitted')} chars={d.get('chars')}")

    _run_safely(
        ctx,
        lambda: desktop.new_chat(
            prompt=prompt, mode=mode, send=not no_send, dry_run=dry_run, timeout=timeout
        ),
        _human,
    )


@cli.command("switch")
@click.option("--title", required=True, help="Chat title (exact or substring).")
@click.option("--exact", is_flag=True, help="Require exact case-insensitive match.")
@click.option("--timeout", default=15.0, type=float)
@click.pass_context
def switch_cmd(ctx: click.Context, title: str, exact: bool, timeout: float) -> None:
    """Switch to an existing chat in the Gemini Desktop sidebar."""

    def _human(d: dict[str, Any]) -> None:
        click.echo(f"Switched to '{d.get('title')}' ({d.get('click_method')})")

    _run_safely(ctx, lambda: desktop.switch_chat(title=title, exact=exact, timeout=timeout), _human)


@cli.command("send")
@click.option("--text", default=None, help="Prompt text to send.")
@click.option("--file", "text_file", type=click.Path(exists=True, dir_okay=False), default=None)
@click.option("--title", "chat_title", default=None, help="Optional chat title to switch to first.")
@click.option("--dry-run", is_flag=True, help="Paste prompt without pressing Enter.")
@click.option("--timeout", default=15.0, type=float)
@click.pass_context
def send_cmd(
    ctx: click.Context,
    text: str | None,
    text_file: str | None,
    chat_title: str | None,
    dry_run: bool,
    timeout: float,
) -> None:
    """Send a prompt to the active (or specified) Gemini Desktop chat."""
    if text_file:
        text = Path(text_file).read_text(encoding="utf-8")
    if not text:
        raise click.UsageError("Provide --text or --file")

    def _human(d: dict[str, Any]) -> None:
        click.echo(f"Prompt pasted={d.get('pasted')} submitted={d.get('submitted')} chars={d.get('chars')}")

    _run_safely(
        ctx,
        lambda: desktop.send_prompt(text=text, chat_title=chat_title, dry_run=dry_run, timeout=timeout),
        _human,
    )


@cli.command("read-visible")
@click.option("--max-chars", default=4000, type=int)
@click.option("--timeout", default=15.0, type=float)
@click.pass_context
def read_visible_cmd(ctx: click.Context, max_chars: int, timeout: float) -> None:
    """Read visible text chunks from the active Gemini Desktop UIA tree."""

    def _human(d: dict[str, Any]) -> None:
        click.echo(d.get("text", ""))

    _run_safely(ctx, lambda: desktop.read_visible(max_chars=max_chars, timeout=timeout), _human)


@cli.command("ghost")
@click.argument("state", type=click.Choice(["on", "off", "status"], case_sensitive=False), default="status")
@click.pass_context
def ghost_cmd(ctx: click.Context, state: str) -> None:
    """Toggle invisible click-through Ghost Mode (alpha=1 + HWND_BOTTOM) for Gemini Desktop."""
    val = None if state.lower() == "status" else (state.lower() == "on")

    def _human(d: dict[str, Any]) -> None:
        click.echo(f"Ghost mode: {d.get('ghost')} (hwnd={d.get('hwnd')})")

    _run_safely(ctx, lambda: desktop.set_ghost_mode(enabled=val), _human)


@cli.command("notify")
@click.option("--title", required=True)
@click.option("--message", required=True)
@click.pass_context
def notify_cmd(ctx: click.Context, title: str, message: str) -> None:
    """Show a Windows Toast Notification."""

    def _human(d: dict[str, Any]) -> None:
        click.echo(f"Toast sent={d.get('ok')} ({d.get('detail')})")

    _run_safely(ctx, lambda: desktop.notify(title=title, message=message), _human)


@cli.command()
def repl() -> None:
    """Start interactive REPL session."""
    skin = ReplSkin("gemini_desktop", version=__version__)
    skin.print_banner()
    commands_help = {
        "status": "Show Gemini Desktop version & UIA status",
        "launch [--force-restart]": "Launch Gemini.exe with --force-renderer-accessibility",
        "chats [--filter TEXT]": "List sidebar chats",
        "new-chat [--prompt TEXT] [--dry-run]": "Open a new chat",
        "switch --title TEXT": "Switch to a sidebar chat",
        "send --text TEXT [--dry-run]": "Send prompt to active chat",
        "read-visible": "Read visible chat text chunks",
        "notify --title T --message M": "Show Windows toast notification",
        "exit / quit": "Exit REPL",
    }
    session = skin.create_prompt_session()
    while True:
        try:
            line = skin.get_input(session)
        except (EOFError, KeyboardInterrupt):
            break
        raw = line.strip()
        if not raw:
            continue
        if raw in ("exit", "quit", "q"):
            break
        if raw in ("help", "?"):
            skin.help(commands_help)
            continue
        try:
            args = shlex.split(raw, posix=False)
            cli.main(args=args, standalone_mode=False)
        except SystemExit:
            pass
        except Exception as exc:
            skin.error(str(exc))
    skin.print_goodbye()


def main() -> None:
    cli(obj={})


if __name__ == "__main__":
    main()
