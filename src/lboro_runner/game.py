from blessed import Terminal

# from rich import print
from rich.console import Console
from rich.live import Live
from rich.panel import Panel


def main() -> None:
    term = Terminal()
    con = Console()

    last_key = None
    messages = [
        "[dim]You open your eyes.[/dim]",
        "Motion-activated lights turn on.",
    ]

    def render() -> Panel:
        return Panel("\n".join(messages), title="?????")

    with (
        term.cbreak(),
        Live(render(), console=con, screen=True, auto_refresh=False) as live,
    ):
        while True:
            key = term.inkey(timeout=0.05)
            if key:
                messages.append(f"You pressed [bold]{key!r}[/bold]")
                live.update(render(), refresh=True)
