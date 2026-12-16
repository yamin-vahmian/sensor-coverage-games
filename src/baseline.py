from fractions import Fraction
from itertools import product


def evaluate_profile(profile):
    sensor_count = len(profile)
    if sensor_count == 0:
        return (), Fraction(0)

    common_count = sum(action == "common" for action in profile)
    private_value = Fraction(1, sensor_count)
    payoffs = tuple(
        Fraction(1, common_count) if action == "common" else private_value
        for action in profile
    )
    welfare = int(common_count > 0) + (sensor_count - common_count) * private_value
    return payoffs, welfare


def is_nash_equilibrium(profile, payoffs):
    for index, action in enumerate(profile):
        other_action = "private" if action == "common" else "common"
        switched_profile = profile[:index] + (other_action,) + profile[index + 1:]
        switched_payoffs, _ = evaluate_profile(switched_profile)
        if switched_payoffs[index] > payoffs[index]:
            return False
    return True


def print_analysis(sensor_count):
    print(f"Sensors = {sensor_count}")
    all_welfare = []
    equilibrium_welfare = []

    for profile in product(("common", "private"), repeat=sensor_count):
        payoffs, welfare = evaluate_profile(profile)
        equilibrium = is_nash_equilibrium(profile, payoffs)
        all_welfare.append(welfare)
        if equilibrium:
            equilibrium_welfare.append(welfare)

        payoff_text = ", ".join(map(str, payoffs))
        print(f"{profile} | Payoffs = ({payoff_text}) | W = {welfare} | Nash equilibrium = {equilibrium}")

    print(f"Number of equilibria = {len(equilibrium_welfare)}")
    print(f"Lowest W among equilibria = {min(equilibrium_welfare)}")
    print(f"Highest W among equilibria = {max(equilibrium_welfare)}")
    print(f"Highest W among all profiles = {max(all_welfare)}")


if __name__ == "__main__":
    print_analysis(3)
    print()
    print_analysis(4)
