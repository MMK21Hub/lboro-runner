from enum import Enum

from blessed import Terminal
from blessed.keyboard import Keystroke
from rich import print as rich_print
from rich.console import Console, ConsoleRenderable, Group
from rich.live import Live
from rich.panel import Panel


class Action(Enum):
    LOOK_UP = "Look up at the room"
    CHECK_WATCH = "Check your watch"
    GO_AHEAD = "Walk forwards"
    GO_LEFT = "Walk left"
    GO_RIGHT = "Walk right"
    GO_BACK = "Turn around and go back"


class Place:
    class WavyTop(Enum):
        LOBBY = "Lobby"
        LOBBY_HALFWAY_UPSTAIRS = "Lobby, halfway up stairs"
        FACING_MAIN_DOORS = "Facing main doors"


type AnyPlace = Place.WavyTop


# Game state
current_time: int = 12 * 60  # Start at 12:00 (midday)
last_seen_time: int | None = None
current_location: AnyPlace = Place.WavyTop.LOBBY

# Game state that is also UI state
location_str = "?????"
messages = [
    "[dim]You open your eyes.[/dim]",
    "Motion-activated lights turn on.",
]
available_actions: dict[str, list[Action]] = {
    "movement": [Action.LOOK_UP],
    "other": [Action.CHECK_WATCH],
}

# UI state only
MAX_MESSAGES_TO_SHOW = 10
messages_scroll_position = 0  # messages scrolled up from the newest message


def stringify_time() -> str:
    hours = current_time // 60
    minutes = current_time % 60
    return f"[dark_orange]{hours:02d}:{minutes:02d}[/dark_orange]"


def max_messages_scroll_position() -> int:
    return max(0, len(messages) - MAX_MESSAGES_TO_SHOW)


def visible_messages() -> list[str]:
    newest_shown = len(messages) - messages_scroll_position
    oldest_shown = max(0, newest_shown - MAX_MESSAGES_TO_SHOW)
    return messages[oldest_shown:newest_shown]


def actions_mapping() -> dict[str, Action]:
    """Map keys to actions"""
    mapping = {}
    i = 1
    for action in available_actions["movement"] + available_actions["other"]:
        if action == Action.CHECK_WATCH:
            mapping["t"] = action
        else:
            mapping[str(i)] = action
            i += 1
    return mapping


def action_line(key: str, action: Action) -> str:
    if key.isdigit():
        return f"[magenta]{key}[/magenta]. {action.value}"
    else:
        return f"[magenta]{key}[/magenta]  {action.value}"


def main() -> None:
    term = Terminal()
    con = Console()

    def render() -> ConsoleRenderable:
        actions_widget = "\n".join(
            [action_line(key, action) for key, action in actions_mapping().items()]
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
        action = actions_mapping().get(key)
        if action:
            # messages.append(f"You chose to [bold]{action}[/bold]")
            handle_action(action)
            return
    elif key == "t":
        handle_action(Action.CHECK_WATCH)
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
    elif key.name == "KEY_F3":
        rich_print(available_actions)
        messages.append(f"[dim]Actions: {available_actions}[/dim]")
    else:
        pass
        # messages.append(f"You pressed [bold]{key!r}[/bold]")


def handle_action(action: Action):
    global has_looked_at_watch, current_time, last_seen_time
    match action:
        case Action.CHECK_WATCH:
            messages.append("[dim]You look at your watch.[/dim]")
            message = (
                f"The time hasn't moved at all. It's still {stringify_time()}."
                if last_seen_time == current_time
                else f"The watch's 1.3″ IPS captive touchscreen is dim, but you can see that it's {stringify_time()}."
            )
            messages.append(message)
            has_looked_at_watch = True
            last_seen_time = current_time
        case (
            Action.LOOK_UP
            | Action.GO_AHEAD
            | Action.GO_LEFT
            | Action.GO_RIGHT
            | Action.GO_BACK
        ):
            # 1 minute passes on every move
            current_time += 1
            handle_movement(action)


def handle_movement(action: Action):
    global location_str
    if current_location == Place.WavyTop.LOBBY:
        if action == Action.LOOK_UP:
            messages.append("[dim]You look at the room you're in.[/dim]")
            messages.append(
                "You realise that you are in [magenta]Wavy Top[/magenta]. There are corridors and rooms all around you. There are stairs in front of you."
            )
            location_str = "[bold]Wavy Top[/bold]"
            available_actions["movement"] = [
                Action.GO_AHEAD,
                Action.GO_LEFT,
                Action.GO_RIGHT,
                Action.GO_BACK,
            ]
        if action == Action.GO_AHEAD:
            # Going up the WAV stairs
            messages.append("[dim]You walk up the stairs.[/dim]")
            messages.append(
                "You're slightly higher now. There's a corridor to the left and rooms to the right."
            )
            go_to_place(Place.WavyTop.LOBBY_HALFWAY_UPSTAIRS)
        if action == Action.GO_BACK:
            messages.append("[dim]You turn around to face the other way.[/dim]")
            messages.append(
                "Double doors are in front of you. They don't budge. It's a foggy day outside."
            )
            go_to_place(Place.WavyTop.FACING_MAIN_DOORS)
    elif current_location == Place.WavyTop.LOBBY_HALFWAY_UPSTAIRS:
        if action == Action.GO_BACK:
            messages.append("[dim]You walk back down the stairs.[/dim]")
            go_to_place(Place.WavyTop.LOBBY)
        if action == Action.GO_LEFT:
            pass
    elif current_location == Place.WavyTop.FACING_MAIN_DOORS:  # noqa: SIM102
        if action == Action.GO_BACK:
            messages.append("[dim]You turn around to face the other way.[/dim]")
            go_to_place(Place.WavyTop.LOBBY)


def go_to_place(place: AnyPlace):
    global current_location
    current_location = place
    match place:
        case Place.WavyTop.LOBBY:
            available_actions["movement"] = [
                Action.GO_AHEAD,
                Action.GO_LEFT,
                Action.GO_RIGHT,
                Action.GO_BACK,
            ]
        case Place.WavyTop.LOBBY_HALFWAY_UPSTAIRS:
            available_actions["movement"] = [
                Action.GO_LEFT,
                Action.GO_RIGHT,
                Action.GO_BACK,
            ]
        case Place.WavyTop.FACING_MAIN_DOORS:
            available_actions["movement"] = [Action.GO_BACK]
