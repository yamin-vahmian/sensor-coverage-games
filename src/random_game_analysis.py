from itertools import product
from math import isclose

from random_games import generate_game_groups


def coverage_counts(game, profile):
    target_values, sensor_actions = game
    counts = [0] * len(target_values)
    for actions, choice in zip(sensor_actions, profile):
        for target in actions[choice]:
            counts[target] += 1
    return counts


def evaluate_profile(game, profile):
    target_values, sensor_actions = game
    counts = coverage_counts(game, profile)
    payoffs = tuple(
        sum(target_values[target] / counts[target] for target in actions[choice])
        for actions, choice in zip(sensor_actions, profile)
    )
    welfare = sum(value for value, count in zip(target_values, counts) if count)
    return payoffs, welfare


def is_nash_equilibrium(game, profile, payoffs):
    _, sensor_actions = game
    for sensor, actions in enumerate(sensor_actions):
        for alternative in range(len(actions)):
            if alternative == profile[sensor]:
                continue
            deviation = profile[:sensor] + (alternative,) + profile[sensor + 1:]
            deviating_payoffs, _ = evaluate_profile(game, deviation)
            if deviating_payoffs[sensor] > payoffs[sensor]:
                return False
    return True


def analyze_game(game):
    _, sensor_actions = game
    action_choices = (range(len(actions)) for actions in sensor_actions)
    rows = []
    for profile in product(*action_choices):
        payoffs, welfare = evaluate_profile(game, profile)
        equilibrium = is_nash_equilibrium(game, profile, payoffs)
        rows.append((profile, payoffs, welfare, equilibrium))
    return rows


def welfare_summary(rows):
    equilibrium_welfare = [welfare for _, _, welfare, equilibrium in rows if equilibrium]
    w_opt = max(welfare for _, _, welfare, _ in rows)
    return min(equilibrium_welfare), max(equilibrium_welfare), w_opt, len(equilibrium_welfare)


def has_inefficient_equilibrium(rows):
    lowest_welfare, _, w_opt, _ = welfare_summary(rows)
    return lowest_welfare < w_opt and not isclose(lowest_welfare, w_opt, rel_tol=1e-15)


if __name__ == "__main__":
    groups = generate_game_groups()
    first_game = groups[3, 2][0]
    rows = analyze_game(first_game)

    print("Profile | Payoffs | W | Pure Nash equilibrium")
    for profile, payoffs, welfare, equilibrium in rows:
        action_numbers = tuple(choice + 1 for choice in profile)
        payoff_text = ", ".join(f"{payoff:.2f}" for payoff in payoffs)
        print(f"{action_numbers} | ({payoff_text}) | {welfare:.2f} | {equilibrium}")

    lowest_welfare, highest_welfare, w_opt, equilibrium_count = welfare_summary(rows)
    u_g = max(max(payoffs) for _, payoffs, _, _ in rows)
    print()
    print(f"Pure Nash equilibria = {equilibrium_count}")
    print(f"Lowest equilibrium W = {lowest_welfare:.2f}")
    print(f"Highest equilibrium W = {highest_welfare:.2f}")
    print(f"W_opt = {w_opt:.2f}")
    print(f"U_g = {u_g:.2f}")

    print()
    print("Sensors | Actions per sensor | Games | Games with an inefficient pure NE")
    total_games = 0
    total_inefficient = 0
    for (sensor_count, action_count), games in groups.items():
        inefficient_count = sum(
            has_inefficient_equilibrium(rows if game is first_game else analyze_game(game))
            for game in games
        )
        total_games += len(games)
        total_inefficient += inefficient_count
        print(f"{sensor_count} | {action_count} | {len(games)} | {inefficient_count}")
    print(f"Total | | {total_games} | {total_inefficient}")
