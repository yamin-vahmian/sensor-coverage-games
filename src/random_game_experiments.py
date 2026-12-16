from math import isclose
from random import Random

from random_game_analysis import analyze_game, welfare_summary
from random_games import generate_game_groups


def simulate(starting_profile, beta, action_counts, payoffs_by_profile, rng):
    profile = starting_profile
    history = []
    for _ in range(2000):
        sensor = rng.randrange(len(profile))
        candidates = [
            profile[:sensor] + (action,) + profile[sensor + 1:]
            for action in range(action_counts[sensor])
        ]
        payoffs = [payoffs_by_profile[candidate][sensor] for candidate in candidates]
        best_payoff = max(payoffs)
        eligible = [
            candidate for candidate, payoff in zip(candidates, payoffs)
            if best_payoff - payoff <= beta
        ]
        profile = rng.choice(eligible)
        history.append(profile)
    return history


def run_experiment(game, seed=0):
    _, sensor_actions = game
    action_counts = tuple(len(actions) for actions in sensor_actions)
    rows = analyze_game(game)
    payoffs_by_profile = {profile: payoffs for profile, payoffs, _, _ in rows}
    welfare_by_profile = {profile: welfare for profile, _, welfare, _ in rows}
    lowest_welfare, _, w_opt, _ = welfare_summary(rows)
    u_g = max(max(payoffs) for payoffs in payoffs_by_profile.values())
    worst_equilibria = {
        profile for profile, _, welfare, equilibrium in rows
        if equilibrium and isclose(welfare, lowest_welfare, rel_tol=1e-15)
    }

    lambda_values = ("0", "0.05", "0.10", "0.20", "0.50", "1")
    scores = {(value, float(value) * u_g): [] for value in lambda_values}
    master_rng = Random(seed)
    for _ in range(100):
        starting_profile = tuple(master_rng.randrange(count) for count in action_counts)
        for setting, runs in scores.items():
            _, beta = setting
            rng = Random(master_rng.getrandbits(128))
            history = simulate(starting_profile, beta, action_counts, payoffs_by_profile, rng)
            final_profiles = history[1500:2000]
            mean_welfare = sum(welfare_by_profile[profile] for profile in final_profiles) / len(final_profiles)
            worst_fraction = sum(profile in worst_equilibria for profile in final_profiles) / len(final_profiles)
            runs.append((mean_welfare / w_opt, worst_fraction))
    return scores


if __name__ == "__main__":
    game = generate_game_groups()[3, 2][0]
    results = run_experiment(game)
    print("Method | Lambda | Beta | Runs | Mean normalized welfare (%) | Steps at worst PNE (%)")
    for (lambda_text, beta), runs in results.items():
        method = "BR" if lambda_text == "0" else "ABRA"
        mean_welfare = sum(welfare for welfare, _ in runs) / len(runs)
        mean_worst_fraction = sum(fraction for _, fraction in runs) / len(runs)
        print(f"{method} | {lambda_text} | {beta:.4f} | {len(runs)} | {mean_welfare:.2%} | {mean_worst_fraction:.2%}")
