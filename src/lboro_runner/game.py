from blessed import Terminal

# from rich import print
from rich.console import Console
from rich.panel import Panel


def main() -> None:
    term = Terminal()
    con = Console()

    last_key = None
    messages = [
        "[dim]You open your eyes.[/dim]",
        "Motion-activated lights turn on.",
    ]

    while True:
        con.clear()
        con.print(
            Panel(
                "\n".join(messages),
                title="?????",
                # width=con.width,
                # height=con.height - 1,
            ),
            end="",
        )

        if last_key:
            con.print(f"You pressed [bold]{repr(last_key)}[/bold] ")

        with term.cbreak(), term.hidden_cursor():
            last_key = term.inkey()
