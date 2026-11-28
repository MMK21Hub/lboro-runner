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


# Game state
current_time = "12:00"
has_looked_at_watch = False

# Game state that is also UI state
location_str = "?????"
messages = [
    "[dim]You open your eyes.[/dim]",
    "Motion-activated lights turn on.",
]
available_actions = [Action.LOOK_UP, Action.CHECK_WATCH]

# UI state only
MAX_MESSAGES_TO_SHOW = 10
messages_scroll_position = 0  # messages scrolled up from the newest message


def stringify_time() -> str:
    return f"[dark_orange]{current_time}[/dark_orange]"


def max_messages_scroll_position() -> int:
    return max(0, len(messages) - MAX_MESSAGES_TO_SHOW)


def visible_messages() -> list[str]:
    newest_shown = len(messages) - messages_scroll_position
    oldest_shown = max(0, newest_shown - MAX_MESSAGES_TO_SHOW)
    return messages[oldest_shown:newest_shown]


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

        messages_widget = Panel(
            "\n".join(visible_messages()),
            title=location_str,
            subtitle="[dim]More messages below[/dim]"
            if messages_scroll_position > 0
            else None,
        )

        return Group(
            messages_widget,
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
    global messages_scroll_position
    if key.isdigit():
        action_index = int(key) - 1
        if 0 <= action_index < len(available_actions):
            action = available_actions[action_index]
            # messages.append(f"You chose to [bold]{action}[/bold]")
            handle_action(action)
            return
    elif key.name == "KEY_UP":
        messages_scroll_position = min(
            messages_scroll_position + 1, max_messages_scroll_position()
        )
    elif key.name == "KEY_DOWN":
        messages_scroll_position = max(messages_scroll_position - 1, 0)
    elif key.name == "KEY_HOME":
        messages_scroll_position = max_messages_scroll_position()
    elif key.name == "KEY_END":
        messages_scroll_position = 0
    elif key.name == "KEY_PGUP":
        messages_scroll_position = min(
            messages_scroll_position + MAX_MESSAGES_TO_SHOW,
            max_messages_scroll_position(),
        )
    elif key.name == "KEY_PGDOWN":
        messages_scroll_position = max(
            messages_scroll_position - MAX_MESSAGES_TO_SHOW, 0
        )
    else:
        pass
        # messages.append(f"You pressed [bold]{key!r}[/bold]")


def handle_action(action: Action):
    global has_looked_at_watch
    match action:
        case Action.CHECK_WATCH:
            messages.append("[dim]You look at your watch.[/dim]")
            message = (
                f"The time hasn't moved at all. It's still {stringify_time()}."
                if has_looked_at_watch
                else f"The watch's 1.3″ IPS captive touchscreen is dim, but you can see that it's {stringify_time()}."
            )
            messages.append(message)
            has_looked_at_watch = True
        case Action.LOOK_UP:
            messages.append("[dim]You look at the room you're in.[/dim]")
            messages.append("You realise that you are in [magenta]Wavy Top[/magenta].")
            available_actions.remove(Action.LOOK_UP)
