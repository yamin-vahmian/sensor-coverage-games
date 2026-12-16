from fractions import Fraction
from random import Random

from baseline import evaluate_profile


def update_profile(profile, beta, rng, sensor_index=None):
    if sensor_index is None:
        sensor_index = rng.randrange(len(profile))

    action_profiles = {
        action: profile[:sensor_index] + (action,) + profile[sensor_index + 1:]
        for action in ("common", "private")
    }
    action_payoffs = {
        action: evaluate_profile(candidate)[0][sensor_index]
        for action, candidate in action_profiles.items()
    }
    best_payoff = max(action_payoffs.values())
    eligible_actions = tuple(
        action for action, payoff in action_payoffs.items()
        if best_payoff - payoff <= beta
    )
    chosen_action = rng.choice(eligible_actions)
    resulting_profile = action_profiles[chosen_action]
    _, welfare = evaluate_profile(resulting_profile)
    return sensor_index, action_payoffs, eligible_actions, chosen_action, resulting_profile, welfare


if __name__ == "__main__":
    profile = ("common", "private", "private")
    rng = Random(0)
    sensor_index = rng.randrange(len(profile))

    for label, beta in (("BR", Fraction(0)), ("ABRA", Fraction(1, 6))):
        result = update_profile(profile, beta, rng, sensor_index)
        index, payoffs, eligible, chosen, updated, welfare = result
        print(f"{label} (beta = {beta})")
        print(f"Selected sensor = {index + 1}")
        for action, payoff in payoffs.items():
            print(f"Payoff for {action} = {payoff}")
        print(f"Eligible actions = {eligible}")
        print(f"Chosen action = {chosen}")
        print(f"Resulting profile = {updated}")
        print(f"W = {welfare}")
