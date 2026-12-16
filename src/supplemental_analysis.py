import csv
from collections import Counter
from math import isclose
from pathlib import Path
from random import Random
from statistics import mean

from random_game_analysis import analyze_game, has_inefficient_equilibrium, welfare_summary
from random_games import generate_game_groups


LAMBDAS = ("0", "0.05", "0.10", "0.20", "0.50", "1")
CATEGORIES = (
    "Exactly one PNE, socially optimal",
    "Multiple PNE, all socially optimal",
    "Exactly one PNE, inefficient",
    "Multiple PNE, all inefficient",
    "Multiple PNE, both efficient and inefficient",
)
GAME_COLUMNS = (
    "seed", "sensors", "actions", "inefficient", "pne_count", "worst_pne",
    "best_pne", "tolerance", "welfare", "occupancy", "reach",
)
SUMMARY_COLUMNS = (
    "tolerance", "welfare_160", "welfare_65", "welfare_95", "reach_65", "occupancy_65",
)


def eligible_profiles(payoffs, action_counts, beta):
    transitions = {}
    for profile in payoffs:
        choices_by_sensor = []
        for sensor, count in enumerate(action_counts):
            candidates = [
                profile[:sensor] + (action,) + profile[sensor + 1:]
                for action in range(count)
            ]
            candidate_payoffs = [payoffs[candidate][sensor] for candidate in candidates]
            best_payoff = max(candidate_payoffs)
            choices_by_sensor.append(tuple(
                candidate for candidate, payoff in zip(candidates, candidate_payoffs)
                if best_payoff - payoff <= beta
            ))
        transitions[profile] = choices_by_sensor
    return transitions


def simulate(starting_profile, transitions, rng):
    profile = starting_profile
    history = []
    sensor_count = len(profile)
    for _ in range(2000):
        sensor = rng.randrange(sensor_count)
        profile = rng.choice(transitions[profile][sensor])
        history.append(profile)
    return history


def run_trials(game, rows, lowest, w_opt, seed):
    action_counts = tuple(len(actions) for actions in game[1])
    payoffs = {profile: values for profile, values, _, _ in rows}
    welfare = {profile: value for profile, _, value, _ in rows}
    u_g = max(max(values) for values in payoffs.values())
    worst_equilibria = {
        profile for profile, _, value, equilibrium in rows
        if equilibrium and isclose(value, lowest, rel_tol=1e-15)
    }
    transitions = {
        value: eligible_profiles(payoffs, action_counts, float(value) * u_g)
        for value in LAMBDAS
    }
    scores = {value: [] for value in LAMBDAS}
    master_rng = Random(seed)
    for _ in range(100):
        starting_profile = tuple(master_rng.randrange(count) for count in action_counts)
        for value in LAMBDAS:
            rng = Random(master_rng.getrandbits(128))
            history = simulate(starting_profile, transitions[value], rng)
            final_profiles = history[1500:2000]
            normalized_welfare = (sum(welfare[p] for p in final_profiles) / len(final_profiles)) / w_opt
            occupancy = sum(p in worst_equilibria for p in final_profiles) / len(final_profiles)
            reach = any(p in worst_equilibria for p in history)
            scores[value].append((normalized_welfare, occupancy, reach))
    return scores


def classify_equilibria(inefficient, pne_count, highest, w_opt):
    if not inefficient:
        return CATEGORIES[0 if pne_count == 1 else 1]
    if pne_count == 1:
        return CATEGORIES[2]
    return CATEGORIES[4 if isclose(highest, w_opt, rel_tol=1e-15) else 3]


def collect_metrics():
    classifications = Counter()
    metrics = []
    seed = 0
    for (sensors, actions), games in generate_game_groups().items():
        for game in games:
            rows = analyze_game(game)
            lowest, highest, w_opt, pne_count = welfare_summary(rows)
            inefficient = has_inefficient_equilibrium(rows)
            classifications[classify_equilibria(inefficient, pne_count, highest, w_opt)] += 1
            for value, trials in run_trials(game, rows, lowest, w_opt, seed).items():
                welfare, occupancy, reach = map(mean, zip(*trials))
                metrics.append(dict(zip(GAME_COLUMNS, (
                    seed, sensors, actions, inefficient, pne_count, lowest / w_opt,
                    highest / w_opt, value, welfare, occupancy, reach,
                ))))
            seed += 1
    return classifications, metrics


def summarize(metrics, lambdas=LAMBDAS):
    summary = []
    for value in lambdas:
        games = [row for row in metrics if row["tolerance"] == value]
        inefficient = [row for row in games if row["inefficient"]]
        efficient = [row for row in games if not row["inefficient"]]
        summary.append(dict(zip(SUMMARY_COLUMNS, (
            value,
            mean(row["welfare"] for row in games),
            mean(row["welfare"] for row in inefficient),
            mean(row["welfare"] for row in efficient),
            mean(row["reach"] for row in inefficient),
            mean(row["occupancy"] for row in inefficient),
        ))))
    return summary


def save_csv(filename, columns, rows):
    path = Path(__file__).resolve().parents[1] / "results" / filename
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def print_tables(classifications, summary):
    print("Equilibrium classification")
    print("Category | Number of games")
    for category in CATEGORIES:
        print(f"{category} | {classifications[category]}")
    print(f"Total | {sum(classifications.values())}")

    print("\nMean normalized welfare")
    print("Lambda | All games | Games with inefficient PNE | Games with only efficient PNE")
    for row in summary:
        print(f'{row["tolerance"]} | {row["welfare_160"]:.2%} | {row["welfare_65"]:.2%} | {row["welfare_95"]:.2%}')

    print("\nWorst-PNE analysis for games with at least one inefficient PNE")
    print("Lambda | Mean normalized welfare | Probability of reaching a worst PNE | Time at worst PNE")
    for row in summary:
        print(f'{row["tolerance"]} | {row["welfare_65"]:.2%} | {row["reach_65"]:.2%} | {row["occupancy_65"]:.2%}')


if __name__ == "__main__":
    classifications, metrics = collect_metrics()
    summary = summarize(metrics)
    save_csv("game_metrics.csv", GAME_COLUMNS, metrics)
    save_csv("summary.csv", SUMMARY_COLUMNS, summary)
    print_tables(classifications, summary)
