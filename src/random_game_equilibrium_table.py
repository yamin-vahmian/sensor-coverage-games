from itertools import count
from statistics import mean

from random_game_analysis import analyze_game, has_inefficient_equilibrium, welfare_summary
from random_game_experiments import run_experiment
from random_games import generate_game_groups


def game_metrics(game, rows, seed):
    lowest, highest, w_opt, _ = welfare_summary(rows)
    runs_by_lambda = {
        value: runs for (value, _), runs in run_experiment(game, seed=seed).items()
    }
    br_welfare, br_occupancy = map(mean, zip(*runs_by_lambda["0"]))
    abra_welfare, abra_occupancy = map(mean, zip(*runs_by_lambda["0.05"]))
    return lowest / w_opt, highest / w_opt, br_welfare, abra_welfare, br_occupancy, abra_occupancy


def print_row(sensors, actions, scores):
    percentages = " | ".join(f"{mean(column):.2%}" for column in zip(*scores))
    print(f"{sensors} | {actions} | {len(scores)} | {percentages or 'N/A | N/A | N/A | N/A | N/A | N/A'}")


def print_table(title, groups):
    overall_scores = [score for scores in groups.values() for score in scores]
    print(f"{title} ({len(overall_scores)} games)")
    print(
        "Sensors | Actions per sensor | Games | Normalized worst PNE welfare (%) | "
        "Normalized best PNE welfare (%) | BR normalized welfare (%) | "
        "ABRA (λ = 0.05) normalized welfare (%) | BR steps at worst PNE (%) | "
        "ABRA (λ = 0.05) steps at worst PNE (%)"
    )
    for (sensors, actions), scores in groups.items():
        print_row(sensors, actions, scores)
    print_row("Overall", "", overall_scores)


if __name__ == "__main__":
    seeds = count()
    all_groups = {}
    eligible_groups = {}
    for group, games in generate_game_groups().items():
        all_scores = all_groups[group] = []
        eligible_scores = eligible_groups[group] = []
        for game, seed in zip(games, seeds):
            rows = analyze_game(game)
            metrics = game_metrics(game, rows, seed)
            all_scores.append(metrics)
            if has_inefficient_equilibrium(rows):
                eligible_scores.append(metrics)
    print_table("All random games", all_groups)
    print()
    print_table("Games with an inefficient pure Nash equilibrium", eligible_groups)
