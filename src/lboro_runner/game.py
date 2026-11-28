from blessed import Terminal

# from rich import print
from rich.console import Console, ConsoleRenderable, Group
from rich.live import Live
from rich.panel import Panel
from rich.text import Text


class Game:
    """Stores game state"""

    def __init__(self):
        self.term = Terminal()
        self.con = Console()
        self.location_str = "?????"
        self.messages = []
        self.available_actions = []

    def get_action(self) -> int:
        """Wait for the player to press an action key"""
        while True:
            key = self.term.inkey()
            if key:
                self.messages.append(f"You pressed [bold]{key!r}[/bold]")

                if key.isdigit():
                    action_index = int(key) - 1
                    if 0 <= action_index < len(self.available_actions):
                        action = self.available_actions[action_index]
                        self.messages.append(f"You chose to [bold]{action}[/bold]")
                    return action_index

    def _render(self) -> ConsoleRenderable:
        actions_widget = "\n".join(
            [
                f"[magenta]{i+1}[/magenta]. {action}"
                for i, action in enumerate(self.available_actions)
            ]
        )

        return Group(
            Panel("\n".join(self.messages), title=self.location_str),
            actions_widget,
        )


def main() -> None:
    term = Terminal()
    con = Console()
    game = Game()

    # Game state
    location_str = "?????"

    messages = [
        "[dim]You open your eyes.[/dim]",
        "Motion-activated lights turn on.",
    ]

    available_actions = ["Look up"]

    def render() -> ConsoleRenderable:
        actions_widget = "\n".join(
            [
                f"[magenta]{i+1}[/magenta]. {action}"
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
                messages.append(f"You pressed [bold]{key!r}[/bold]")

                if key.isdigit():
                    action_index = int(key) - 1
                    if 0 <= action_index < len(available_actions):
                        action = available_actions[action_index]
                        messages.append(f"You chose to [bold]{action}[/bold]")

                live.update(render(), refresh=True)
