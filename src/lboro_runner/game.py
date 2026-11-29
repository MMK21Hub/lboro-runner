import getpass
import os
import platform
import subprocess
from enum import Enum, auto

from blessed import Terminal
from blessed.keyboard import Keystroke
from rich import print as rich_print
from rich.console import Console, ConsoleRenderable, Group
from rich.live import Live
from rich.markup import escape
from rich.panel import Panel

from lboro_runner.map import MAP, AnyPlace, Cardinal, Place


class ActionLabel(Enum):
    LOOK_UP = "Look up at the room"
    CHECK_WATCH = "Check your watch"
    GO_AHEAD = "Walk forwards"
    GO_LEFT = "Walk left"
    GO_RIGHT = "Walk right"
    GO_BACK = "Turn around and go back"
    ATTEMPT_ENTER_STUDY_ROOM = "Attempt to enter a study room"
    SPIN_CHAIR = "Spin on a chair"
    PICK_UP_BAR = "Pick up the chocolate bar"
    LOG_ON = "Attempt to log on to a computer"


class Action(Enum):
    LOOK_UP = auto()
    CHECK_WATCH = auto()
    GO_NORTH = auto()
    GO_EAST = auto()
    GO_SOUTH = auto()
    GO_WEST = auto()
    STUDY_ROOM_LOCKED = auto()
    SPIN_CHAIR = auto()
    PICK_UP_BAR = auto()
    USE_COMPUTER = auto()


type ActionsMap = dict[ActionLabel, Action]

# Game state
current_time: int = 12 * 60  # Start at 12:00 (midday)
last_seen_time: int | None = None
current_building: type[AnyPlace] = Place.WavyTop
current_location: AnyPlace = Place.WavyTop.LOBBY
facing_direction: Cardinal = Cardinal.WEST
picked_up_bar = False
current_weather = "a foggy day"
chair_spins = 0

# Game state that is also UI state
location_str = "?????"
messages = [
    "[dim]You open your eyes.[/dim]",
    "Motion-activated lights turn on.",
]
available_actions: dict[str, ActionsMap] = {
    "movement": {ActionLabel.LOOK_UP: Action.LOOK_UP},
    "other": {ActionLabel.CHECK_WATCH: Action.CHECK_WATCH},
}
computer_mode = False
computer_shall_lines: list[str] = []  # already rich-escaped
shell_input = ""

# UI state only
MAX_MESSAGES_TO_SHOW = 10
messages_scroll_position = 0  # messages scrolled up from the newest message


def system_os() -> str:
    match platform.system():
        case "Windows":
            return "Windows 11"
        case "Darwin":
            return "macOS"
        case "Linux":
            return "Linux"
        case _:
            return "Windows 11"


def shell_prompt() -> str:
    try:
        username = getpass.getuser()
    except OSError:
        username = "user"
    hostname = platform.node() or "lab-pc"
    cwd = os.getcwd() or "~"
    if platform.system() == "Windows":
        return f"{cwd}>"
    elif platform.system() == "Linux":
        return f"[{username}@{hostname} {cwd}]$"
    else:
        return f"{username}@{hostname}:{cwd}$"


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


def actions_mapping() -> dict[str, tuple[ActionLabel, Action]]:
    """Map keys to actions and labels"""
    mapping = {}
    i = 1
    for label, action in (
        available_actions["movement"] | available_actions["other"]
    ).items():
        if action == Action.CHECK_WATCH:
            mapping["t"] = (label, action)
        elif label == ActionLabel.GO_AHEAD:
            mapping["w"] = (label, action)
        elif label == ActionLabel.GO_LEFT:
            mapping["a"] = (label, action)
        elif label == ActionLabel.GO_RIGHT:
            mapping["d"] = (label, action)
        elif label == ActionLabel.GO_BACK:
            mapping["s"] = (label, action)
        else:
            mapping[str(i)] = (label, action)
            i += 1
    return mapping


def action_line(key: str, label: ActionLabel) -> str:
    if key.isdigit():
        return f"[magenta]{key}[/magenta]. {label.value}"
    else:
        return f"[magenta]{key}[/magenta]  {label.value}"


term = Terminal()
con = Console()


def main() -> None:
    def render() -> ConsoleRenderable:
        actions_widget = "\n".join(
            [
                action_line(key, label)
                for key, (label, action) in actions_mapping().items()
            ]
        )

        level = -1 if current_location == Place.WavyTop.BASEMENT else 0
        messages_widget = Panel(
            "\n".join(visible_messages()),
            title=f"{location_str} • level {level} • [dim]facing {facing_direction.name.lower()}[/dim]",
            subtitle=(
                "[dim]more messages below...[/dim]"
                if messages_scroll_position > 0
                else None
            ),
        )

        if computer_mode:
            shell_lines = computer_shall_lines[-MAX_MESSAGES_TO_SHOW:]
            prompt_line = escape(f"{shell_prompt()} {shell_input}") + "█"
            computer_shell_widget = Panel(
                "\n".join([*shell_lines, prompt_line]), title="WAV001 PC 1"
            )
            return Group(messages_widget, computer_shell_widget)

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


def handle_shell_keystroke(key: Keystroke):
    global shell_input
    if key.name == "KEY_ENTER":
        command = shell_input.strip()
        computer_shall_lines.append(escape(f"{shell_prompt()} {shell_input}"))
        shell_input = ""
        if command == "exit":
            computer_log_out()
        elif command:
            # On Windows the child process resets the console input mode, so
            # re-enter cbreak around it to keep keystrokes unbuffered.
            with term.cbreak():
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    errors="replace",
                )
            output = (result.stdout + result.stderr).rstrip("\n")
            if output:
                computer_shall_lines.extend(escape(line) for line in output.split("\n"))
    elif key.name in ("KEY_BACKSPACE", "KEY_DELETE"):
        shell_input = shell_input[:-1]
    elif str(key) == "\x04":  # Ctrl+D
        computer_log_out()
    elif not key.is_sequence and key.isprintable():
        shell_input += str(key)


def computer_log_out():
    global computer_mode, shell_input
    computer_mode = False
    shell_input = ""
    computer_shall_lines.clear()
    messages.append("[dim]You log out and grab your rucksack.[/dim]")


def handle_keystroke(key: Keystroke):
    global messages_scroll_position
    if computer_mode:
        return handle_shell_keystroke(key)
    action = actions_mapping().get(key)
    if action:
        _, action = action
        # messages.append(f"You chose to [bold]{action}[/bold]")
        handle_action(action)
        return
    if key.name == "KEY_UP":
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
        messages.append(
            f"[dim]Location: {current_location}, Facing: {facing_direction}[/dim]"
        )
    else:
        pass
        # messages.append(f"You pressed [bold]{key!r}[/bold]")


def handle_action(action: Action):
    global has_looked_at_watch, current_time, last_seen_time, location_str, picked_up_bar, current_weather, chair_spins, computer_mode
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
        case Action.LOOK_UP:
            messages.append("[dim]You look at the room you're in.[/dim]")
            messages.append(
                "You realise that you are in [magenta]Wavy Top[/magenta]. There are corridors and rooms all around you. There are stairs in front of you."
            )
            location_str = "[bold]Wavy Top[/bold]"
            go_to_place(Place.WavyTop.LOBBY, Cardinal.WEST)
        case Action.GO_NORTH | Action.GO_EAST | Action.GO_SOUTH | Action.GO_WEST:
            # 1 minute passes on every move
            current_time += 1
            handle_movement(action)
        case Action.STUDY_ROOM_LOCKED:
            messages.append(
                "You try to open a study room door. Unfortunately, it's locked."
            )
        case Action.SPIN_CHAIR:
            chair_spins += 1
            messages.append("[bold]Weeeeeeeee![/bold]")
            messages.append(r"\[spin.gif]")
            if chair_spins < 3:
                messages.append("[dim]That was quite fun.[/dim]")
            elif chair_spins < 6:
                messages.append("[dim]You feel a bit dizzy.[/dim]")
            else:
                messages.append("[dim]You feel very dizzy.[/dim]")
                available_actions["movement"].pop(ActionLabel.SPIN_CHAIR)
        case Action.PICK_UP_BAR:
            if picked_up_bar:
                return messages.append("[red]Wait, t-that's no longer allowed![/red]")
            messages.append("[dim]You pick up the item.[/dim]")
            messages.append(
                "Congrats! You got [dark_orange]1x[/dark_orange] [magenta]Cadbury Brunch Chunky Choc Chips[/magenta]."
            )
            messages.append(
                "[dim]You put it in your fleece pocket so it doesn't melt.[/dim]"
            )
            picked_up_bar = True
            current_weather = "slightly sunny"  # pathetic pathetic fallacy
            available_actions["movement"].pop(ActionLabel.PICK_UP_BAR)
        case Action.USE_COMPUTER:
            messages.append(
                "[dim]You drop your rucksack and sit down in front of a computer.[/dim]"
            )
            messages.append(
                f"It's running [magenta]{system_os()}[/magenta], your preferred OS."
            )
            log_in = (
                "hit Ctrl+Shift+Esc and log in"
                if system_os() == "Windows 11"
                else "log in"
            )
            messages.append(f"[dim]You {log_in}.[/dim]")
            computer_mode = True


def handle_movement(action: Action):
    # Actually update the game state
    previous_location = current_location
    new_direction = action_to_cardinal(action)
    new_location = MAP[current_building][current_location].get(new_direction)
    if not new_location:
        messages.append("[red]That move is illegal! (you should never see this)[/red]")
        return
    go_to_place(new_location, new_direction)

    # The messages we print are split into two parts:
    # 1. A description of what you've just done "you walk up the stairs"
    #    it's usually printed in dim text
    #    (the fallback for this is "you walk [cardinal]")
    # 2. A description of what you see in this new location
    #    (the fallback for this is "you're now in [location]")

    # Print flavour text/messages based on their previous location, if applicable
    printed_flavour_message = True
    if previous_location == Place.WavyTop.LOBBY:
        if action == Action.GO_WEST:
            # Going up the WAV stairs
            messages.append("[dim]You walk up the stairs.[/dim]")
            messages.append(
                "You're slightly higher now. There's a corridor to the left and rooms to the right."
            )
        if action == Action.GO_EAST:
            messages.append("[dim]You turn around to face the other way.[/dim]")
            messages.append(
                f"Double doors are in front of you. They don't budge. It's {current_weather} outside."
            )
        if action == Action.GO_SOUTH:
            messages.append(
                "[dim]You walk past an accessible lift and into an enclosed hallway.[/dim]"
            )
    elif previous_location == Place.WavyTop.LOBBY_HALFWAY_UPSTAIRS:
        if action == Action.GO_EAST:
            messages.append("[dim]You walk back down the stairs.[/dim]")
        if action == Action.GO_SOUTH:
            pass
    elif previous_location == Place.WavyTop.FACING_MAIN_DOORS:
        if action == Action.GO_WEST:
            messages.append("[dim]You turn around to face the other way.[/dim]")
    elif new_location == Place.WavyTop.BASEMENT_STAIRS_1:
        if facing_direction == Cardinal.EAST:
            messages.append(
                "You walk through some doors and see a staircase going downwards. It's really dark."
            )
        else:
            messages.append(
                "[dim]You walk back through the staircase doors and into the corridor.[/dim]"
            )
    elif new_location == Place.WavyTop.BASEMENT_STAIRS_2:
        if previous_location == Place.WavyTop.BASEMENT_STAIRS_1:
            messages.append(
                "[dim]You walk halfway down the stairs and turn a corner.[/dim]"
            )
    elif new_location == Place.WavyTop.BASEMENT:
        if facing_direction == Cardinal.EAST:
            messages.append("[dim]You get to the bottom of the stairs.[/dim]")
    elif new_location == Place.WavyTop.COMPUTER_LAB:
        messages.append("[dim]You step into the computer lab area.[/dim]")
    # Or print a generic message for the direction they travelled in
    else:
        # TODO
        printed_flavour_message = False
        messages.append(f"[dim]You walk {action.name.split('_')[1].lower()}.[/dim]")

    # Print messages based on the new location, if applicable
    # Also add any room-specific actions, because I lied about game state only being updated above
    if new_location == Place.WavyTop.STUDY_ROOMS_NR_MAIN_ENTRANCE:
        messages.append(
            "You see a sofa, a table, some spinny chairs, and some medium-sized study rooms."
        )
        available_actions["movement"] = {
            ActionLabel.ATTEMPT_ENTER_STUDY_ROOM: Action.STUDY_ROOM_LOCKED,
            ActionLabel.SPIN_CHAIR: Action.SPIN_CHAIR,
            **available_actions["movement"],
        }
    elif new_location == Place.WavyTop.SOUTH_CORRIDOR_1:
        if facing_direction == Cardinal.SOUTH:
            messages.append(
                "You can see even more corridor ahead of you. There seem to be some small study rooms to the right of you."
            )
        elif facing_direction == Cardinal.NORTH:
            messages.append(
                "There seem to be some small study rooms to the left of you. You can see the lobby up ahead."
            )
        else:
            messages.append(
                "Rooms line both sides of this section of the corridor. You can go left or right."
            )
    elif new_location == Place.WavyTop.SMALL_STUDY_ROOMS:
        messages.append("This hallway section has a number of small study rooms.")
        messages.append("[dim]You walk to the end of the corridor.[/dim]")
        messages.append(
            "You see something on a windowsill at the end of the corridor. It looks like some sort of [magenta]Cereal Bar With Milk Chocolate Chips, Bran Flakes And Rice Crispies, Half Covered With Milk Chocolate.[/magenta]"
        )
        available_actions["movement"] = {
            ActionLabel.PICK_UP_BAR: Action.PICK_UP_BAR,
            **available_actions["movement"],
        }
    elif new_location == Place.WavyTop.SOUTH_CORRIDOR_2:
        if facing_direction == Cardinal.SOUTH:
            messages.append(
                "Rooms line both sides of this section of the corridor. The area ahead looks a bit more open."
            )
        elif facing_direction == Cardinal.NORTH:
            messages.append(
                "Rooms line both sides of this section of the corridor. You can see even more corridor ahead of you."
            )
        else:
            messages.append(
                "Rooms line both sides of this section of the corridor. You can go left or right."
            )
    elif new_location == Place.WavyTop.COMPUTER_LAB_AREA:
        directions = {
            "computers": "right" if facing_direction == Cardinal.SOUTH else "left",
            "classrooms": "left" if facing_direction == Cardinal.SOUTH else "right",
        }
        if facing_direction in (Cardinal.NORTH, Cardinal.SOUTH):
            messages.append(
                f"This area's a bit more open. There's a lot of computers to the {directions['computers']} of you, and some classrooms to the {directions['classrooms']} of you."
            )
        else:
            messages.append(
                "This area feels open, and you remember seeing computers somewhere here."
            )
    elif new_location == Place.WavyTop.SOUTH_EXIT:
        wish = (
            " You wish you could go outside to enjoy some food in the fresh air."
            if picked_up_bar
            else " You wish you had something to eat."
        )
        messages.append(
            f"You look out through the fire exit. Outside, it's {current_weather}.{wish}"
        )
    elif new_location == Place.WavyTop.BASEMENT_STAIRS_2:
        if facing_direction == Cardinal.EAST:
            messages.append(
                "The stairs below are even darker, but you can see a red glow coming from the bottom."
            )
        else:
            messages.append("[dim]You start to walk back up the stairs.[/dim]")
    elif new_location == Place.WavyTop.BASEMENT:
        if facing_direction == Cardinal.EAST:
            messages.append(
                "You realise that you're in [magenta]WAVB01[/magenta]. "
                "It's dark and you can't find a light switch, but you can make out 107 tiered seats with wooden desks. "
                "Unfortunately, there's nothing to do in here."
            )
        else:
            messages.append("[dim]You enter [magenta]WAVB01[/magenta].[/dim]")
    elif new_location == Place.WavyTop.COMPUTER_LAB:
        messages.append(
            "There are a lot of computers here. You wonder if you could log on to one of them."
        )
        available_actions["movement"] = {
            ActionLabel.LOG_ON: Action.USE_COMPUTER,
            **available_actions["movement"],
        }
    else:
        if not printed_flavour_message:
            # Fallback for if I haven't written a message for this location yet
            messages.append(f"[dim]You're now in {new_location.value.lower()}.[/dim]")


def bearing_to_label(bearing: int) -> ActionLabel:
    match bearing:
        case 0:
            return ActionLabel.GO_AHEAD
        case 90:
            return ActionLabel.GO_RIGHT
        case 180:
            return ActionLabel.GO_BACK
        case 270:
            return ActionLabel.GO_LEFT
        case _:
            raise ValueError(f"Unexpected bearing value: {bearing}")


def action_to_cardinal(action: Action) -> Cardinal:
    match action:
        case Action.GO_NORTH:
            return Cardinal.NORTH
        case Action.GO_EAST:
            return Cardinal.EAST
        case Action.GO_SOUTH:
            return Cardinal.SOUTH
        case Action.GO_WEST:
            return Cardinal.WEST
        case _:
            raise ValueError(f"Cannot convert {action} to cardinal direction")


def cardinal_to_action(cardinal: Cardinal) -> Action:
    match cardinal:
        case Cardinal.NORTH:
            return Action.GO_NORTH
        case Cardinal.EAST:
            return Action.GO_EAST
        case Cardinal.SOUTH:
            return Action.GO_SOUTH
        case Cardinal.WEST:
            return Action.GO_WEST


def go_to_place(place: AnyPlace, facing: Cardinal):
    global current_location, facing_direction
    current_location = place
    facing_direction = facing
    destinations = MAP[current_building][current_location]
    new_actions = {}
    # Ensure the order of directions in the UI is always consistent
    for direction in [
        ActionLabel.GO_AHEAD,
        ActionLabel.GO_LEFT,
        ActionLabel.GO_RIGHT,
        ActionLabel.GO_BACK,
    ]:
        # Lil' linear search to see if we can go in this direction
        for cardinal in destinations:
            current_label = bearing_to_label(
                (cardinal.value - facing_direction.value) % 360
            )
            # ...if we can, then, add it to the actions list
            if direction == current_label:
                new_actions[current_label] = cardinal_to_action(cardinal)
    available_actions["movement"] = new_actions
