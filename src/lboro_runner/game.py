from blessed import Terminal

# from rich import print
from rich.console import Console


def main() -> None:
    term = Terminal()
    con = Console()

    print(term.home + term.clear + term.move_down(term.height // 2))
    con.print("[bold black on yellow] hey world ")

    with term.cbreak(), term.hidden_cursor():
        inp = term.inkey()

    print(term.move_down(2))
    con.print(f"You pressed [bold]{repr(inp)}[/bold] ")
