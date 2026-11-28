from enum import Enum

from blessed import Terminal
from blessed.keyboard import Keystroke

# from rich import print
from rich.console import Console, ConsoleRenderable, Group
from rich.live import Live
from rich.panel import Panel


class Action(Enum):
    LOOK_UP = "Look up at the room"
    CHECK_WATCH = "Check your watch"


location_str = "?????"
messages = [
    "[dim]You open your eyes.[/dim]",
    "Motion-activated lights turn on.",
]
available_actions = [Action.LOOK_UP, Action.CHECK_WATCH]


def main() -> None:
    term = Terminal()
    con = Console()

    def render() -> ConsoleRenderable:
        actions_widget = "\n".join(
            [
                f"[magenta]{i + 1}[/magenta]. {action.value}"
                for i, action in enumerate(available_actions)
            ]
        )
        return Group(
            Panel("\n".join(messages), title=location_str),
            actions_widget,
        )

    with (
        term.cbreak(),
        Live(render(), console=con, screen=True, auto_refresh=False) as live,
    ):
        while True:
            key = term.inkey(timeout=0.05)
            if key:
                handle_keystroke(key)
                live.update(render(), refresh=True)


def handle_keystroke(key: Keystroke):
    if key.isdigit():
        action_index = int(key) - 1
        if 0 <= action_index < len(available_actions):
            action = available_actions[action_index]
            messages.append(f"You chose to [bold]{action}[/bold]")
            return
    messages.append(f"You pressed [bold]{key!r}[/bold]")
