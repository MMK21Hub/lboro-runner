from .game import Game


def game_start(game: Game):
    game.messages += [
        "[dim]You open your eyes.[/dim]",
        "Motion-activated lights turn on.",
    ]
    game.available_actions = ["Look up"]
