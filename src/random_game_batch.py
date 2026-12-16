from statistics import mean

from random_game_analysis import analyze_game, has_inefficient_equilibrium
from random_game_experiments import run_experiment
from random_games import generate_game_groups


def run_batch():
    game_seed = 0
    for (sensor_count, action_count), games in generate_game_groups().items():
        welfare_means = {}
        worst_pne_means = {}
        eligible_count = 0

        for game in games:
            eligible = has_inefficient_equilibrium(analyze_game(game))
            eligible_count += eligible
            scores = run_experiment(game, seed=game_seed)
            game_seed += 1

            for (lambda_text, _), runs in scores.items():
                welfare_means.setdefault(lambda_text, []).append(
                    mean(welfare for welfare, _ in runs)
                )
                if eligible:
                    worst_pne_means.setdefault(lambda_text, []).append(
                        mean(fraction for _, fraction in runs)
                    )

        rows = []
        for lambda_text, game_means in welfare_means.items():
            worst_means = worst_pne_means.get(lambda_text)
            worst_mean = mean(worst_means) if worst_means else None
            rows.append((lambda_text, mean(game_means), worst_mean))
        yield sensor_count, action_count, len(games), eligible_count, rows


if __name__ == "__main__":
    for index, (sensors, actions, games, eligible, rows) in enumerate(run_batch()):
        if index:
            print()
        print(f"{sensors} sensors | {actions} actions per sensor | {games} games | {eligible} games with an inefficient pure Nash equilibrium")
        print("Method | Lambda | Mean normalized welfare (%) | Steps at worst PNE (%)")
        for lambda_text, welfare, worst_pne in rows:
            method = "BR" if lambda_text == "0" else "ABRA"
            worst_text = "N/A" if worst_pne is None else f"{worst_pne:.2%}"
            print(f"{method} | {lambda_text} | {welfare:.2%} | {worst_text}")
