from argparse import ArgumentParser
from fractions import Fraction
from itertools import product
from random import Random

from baseline import evaluate_profile
from simulation import run_simulation


def run_experiments(sensor_count=3):
    actions = ("common", "private")
    evaluations = [evaluate_profile(profile) for profile in product(actions, repeat=sensor_count)]
    u_g = max(max(payoffs) for payoffs, _ in evaluations)
    w_opt = max(welfare for _, welfare in evaluations)
    lambda_values = ("0", "0.05", "0.10", "0.20", "0.50", "1")
    methods = tuple((value, Fraction(value) * u_g) for value in lambda_values)
    scores = {method: [] for method in methods}
    master_rng = Random(0)
    added_settings_rng = Random(1)

    for _ in range(100):
        starting_profile = tuple(master_rng.choice(actions) for _ in range(sensor_count))
        for method in methods:
            lambda_text, beta = method
            seed_rng = master_rng if lambda_text in ("0", "0.20") else added_settings_rng
            rng = Random(seed_rng.getrandbits(128))
            history = run_simulation(starting_profile, beta, 2000, rng)
            final_welfare = [welfare for _, _, _, welfare in history[1500:2000]]
            mean_welfare = sum(final_welfare) / len(final_welfare)
            scores[method].append(mean_welfare / w_opt)

    return scores


def print_table(sensor_count):
    results = run_experiments(sensor_count)
    print(f"{sensor_count} sensors")
    print("Method | Lambda | Beta | Runs | Mean normalized welfare")
    for (lambda_text, beta), scores in results.items():
        label = "BR" if lambda_text == "0" else "ABRA"
        mean_score = sum(scores) / len(scores)
        print(f"{label} | {lambda_text} | {beta} | {len(scores)} | {float(mean_score):.2%}")


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--sensors", type=int, choices=(3, 4))
    args = parser.parse_args()
    if args.sensors is None:
        print_table(3)
        print()
        print_table(4)
    else:
        print_table(args.sensors)
