from fractions import Fraction
from itertools import product
from random import Random

from baseline import evaluate_profile
from learning import update_profile


def run_simulation(starting_profile, beta, steps, rng):
    profile = starting_profile
    history = []
    for _ in range(steps):
        sensor_index, _, _, action, profile, welfare = update_profile(profile, beta, rng)
        history.append((sensor_index, action, profile, welfare))
    return history


if __name__ == "__main__":
    actions = ("common", "private")
    evaluations = [evaluate_profile(profile) for profile in product(actions, repeat=3)]
    u_g = max(max(payoffs) for payoffs, _ in evaluations)
    w_opt = max(welfare for _, welfare in evaluations)
    abra_lambda = Fraction(1, 5)

    starting_rng = Random(0)
    starting_profile = tuple(starting_rng.choice(actions) for _ in range(3))
    _, starting_welfare = evaluate_profile(starting_profile)
    print(f"Starting profile = {starting_profile}")
    print(f"Starting W = {starting_welfare}")

    methods = (("BR", Fraction(0), 1), ("ABRA", abra_lambda * u_g, 2))
    for label, beta, seed in methods:
        history = run_simulation(starting_profile, beta, 2000, Random(seed))
        print(f"\n{label} (beta = {beta})")
        for step, (sensor_index, action, profile, welfare) in enumerate(history[:5], start=1):
            print(f"Step {step} | Sensor = {sensor_index + 1} | Action = {action} | Profile = {profile} | W = {welfare}")

        final_welfare = [welfare for _, _, _, welfare in history[1500:2000]]
        mean_welfare = sum(final_welfare) / len(final_welfare)
        print(f"Mean W over steps 1501–2000 = {mean_welfare}")
        print(f"Mean W / W_opt = {mean_welfare / w_opt}")
