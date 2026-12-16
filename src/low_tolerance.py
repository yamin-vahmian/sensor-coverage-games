import csv
from math import isclose
from pathlib import Path
from random import Random
from statistics import mean

from random_game_analysis import analyze_game, has_inefficient_equilibrium, welfare_summary
from random_games import generate_game_groups
from supplemental_analysis import LAMBDAS as ORIGINAL_LAMBDAS
from supplemental_analysis import SUMMARY_COLUMNS, eligible_profiles, save_csv, simulate


EXTRA_LAMBDAS = ("0.01", "0.02", "0.03", "0.04", "0.06", "0.07", "0.08", "0.09")
LAMBDAS = tuple(sorted(ORIGINAL_LAMBDAS + EXTRA_LAMBDAS, key=float))
GAME_COLUMNS = ("seed", "sensors", "actions", "inefficient", "tolerance", "welfare", "occupancy", "reach")
METRICS = ("welfare", "occupancy", "reach")
TRIALS = 100


def run_game(game, rows, seed):
    lowest, _, w_opt, _ = welfare_summary(rows)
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
    extra_rng = Random(10000 + seed)
    for _ in range(TRIALS):
        starting_profile = tuple(master_rng.randrange(count) for count in action_counts)
        update_seeds = {value: master_rng.getrandbits(128) for value in ORIGINAL_LAMBDAS}
        update_seeds.update((value, extra_rng.getrandbits(128)) for value in EXTRA_LAMBDAS)

        for value in LAMBDAS:
            history = simulate(starting_profile, transitions[value], Random(update_seeds[value]))
            final_profiles = history[1500:2000]
            normalized_welfare = (sum(welfare[p] for p in final_profiles) / len(final_profiles)) / w_opt
            occupancy = sum(p in worst_equilibria for p in final_profiles) / len(final_profiles)
            reach = any(p in worst_equilibria for p in history)
            scores[value].append((normalized_welfare, occupancy, reach))
    return scores


def collect_results():
    groups = generate_game_groups()
    games = [
        (sensors, actions, game)
        for (sensors, actions), group in groups.items()
        for game in group
    ]
    metrics = []
    trajectory_counts = dict.fromkeys(LAMBDAS, 0)
    for seed, (sensors, actions, game) in enumerate(games):
        rows = analyze_game(game)
        inefficient = has_inefficient_equilibrium(rows)
        for value, trials in run_game(game, rows, seed).items():
            trajectory_counts[value] += len(trials)
            welfare, occupancy, reach = map(mean, zip(*trials))
            metrics.append(dict(zip(GAME_COLUMNS, (
                seed, sensors, actions, inefficient, value, welfare, occupancy, reach,
            ))))
        if (seed + 1) % 10 == 0 or seed + 1 == len(games):
            print(f"Completed {seed + 1}/{len(games)} games", flush=True)
    return metrics, trajectory_counts


def summarize(metrics):
    summary = []
    for value in LAMBDAS:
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


def verify_original_results(results, metrics, summary):
    original = {
        (str(row["seed"]), row["tolerance"]): row
        for row in metrics if row["tolerance"] in ORIGINAL_LAMBDAS
    }
    with (results / "game_metrics.csv").open(newline="", encoding="utf-8") as source:
        previous = {(row["seed"], row["tolerance"]): row for row in csv.DictReader(source)}
    if original.keys() != previous.keys():
        raise ValueError("Original game and lambda keys differ from game_metrics.csv")
    exact = True
    for key, row in original.items():
        for field in ("sensors", "actions", "inefficient"):
            if str(row[field]) != previous[key][field]:
                raise ValueError(f"Original classification or group changed for {key}")
        for field in METRICS:
            saved = float(previous[key][field])
            exact &= row[field] == saved
            if not isclose(row[field], saved, rel_tol=0, abs_tol=3e-14):
                raise ValueError(f"Original {field} changed for {key}")

    original_summary = {row["tolerance"]: row for row in summary if row["tolerance"] in ORIGINAL_LAMBDAS}
    with (results / "summary.csv").open(newline="", encoding="utf-8") as source:
        previous = {row["tolerance"]: row for row in csv.DictReader(source)}
    if original_summary.keys() != previous.keys():
        raise ValueError("Original lambda keys differ from summary.csv")
    for value, row in original_summary.items():
        for field in SUMMARY_COLUMNS[1:]:
            saved = float(previous[value][field])
            exact &= row[field] == saved
            if not isclose(row[field], saved, rel_tol=0, abs_tol=3e-14):
                raise ValueError(f"Original {field} changed at lambda {value}")
    return "exactly" if exact else "within floating-point roundoff"


def print_results(summary):
    print("\nLambda | Welfare, all 160 (%) | Welfare, inefficient PNE (%) | Welfare, only optimal PNE (%) | Worst-PNE reach (%) | Worst-PNE occupancy (%)")
    for row in summary:
        percentages = " | ".join(f"{row[field]:.2%}" for field in SUMMARY_COLUMNS[1:])
        print(f'{row["tolerance"]} | {percentages}')

    print("\nHighest mean normalized welfare")
    for label, field in (
        ("All games", "welfare_160"),
        ("Games with an inefficient PNE", "welfare_65"),
        ("Games with only optimal PNE", "welfare_95"),
    ):
        best = max(row[field] for row in summary)
        values = ", ".join(row["tolerance"] for row in summary if row[field] == best)
        print(f"{label} | λ = {values} | {best:.2%}")


if __name__ == "__main__":
    results = Path(__file__).resolve().parents[1] / "results"
    metrics, trajectory_counts = collect_results()
    summary = summarize(metrics)
    match = verify_original_results(results, metrics, summary)
    save_csv("sweep_games.csv", GAME_COLUMNS, metrics)
    save_csv("sweep_summary.csv", SUMMARY_COLUMNS, summary)
    print_results(summary)

    games = {row["seed"]: row["inefficient"] for row in metrics}
    inefficient_count = sum(games.values())
    extra_count = sum(trajectory_counts[value] for value in EXTRA_LAMBDAS)
    print(f"\n{len(games)} games | {inefficient_count} with inefficient PNE | {len(games) - inefficient_count} with only optimal PNE")
    print(f"{len(summary)} lambda settings | {len(metrics)} game-lambda rows")
    print(f"{sum(trajectory_counts.values()):,} total trajectories | {extra_count:,} at added lambda settings")
    print(f"Original game-level and aggregate results matched {match}.")
