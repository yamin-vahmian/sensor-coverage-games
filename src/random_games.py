from random import Random


def generate_game(sensor_count, actions_per_sensor, rng):
    target_count = sensor_count + 2
    max_actions = target_count + target_count * (target_count - 1) // 2
    if sensor_count < 1 or not 1 <= actions_per_sensor <= max_actions:
        raise ValueError("Invalid sensor count or number of actions per sensor")

    targets = range(target_count)
    target_values = tuple(rng.uniform(0.5, 1.5) for _ in targets)
    sensor_actions = []
    for _ in range(sensor_count):
        actions = []
        while len(actions) < actions_per_sensor:
            size = rng.choice((1, 2))
            action = tuple(sorted(rng.sample(targets, size)))
            if action not in actions:
                actions.append(action)
        sensor_actions.append(tuple(actions))
    return target_values, tuple(sensor_actions)


def generate_game_groups():
    rng = Random(0)
    return {
        (sensor_count, actions_per_sensor): [
            generate_game(sensor_count, actions_per_sensor, rng) for _ in range(20)
        ]
        for sensor_count in (3, 4, 5, 6)
        for actions_per_sensor in (2, 3)
    }


if __name__ == "__main__":
    groups = generate_game_groups()
    target_values, sensor_actions = groups[3, 2][0]
    print("First game with 3 sensors and 2 actions per sensor")
    for target, value in enumerate(target_values, start=1):
        print(f"T{target} = {value:.2f}")

    for sensor, actions in enumerate(sensor_actions, start=1):
        print(f"Sensor {sensor}")
        for number, action in enumerate(actions, start=1):
            labels = ", ".join(f"T{target + 1}" for target in action)
            print(f"  Action {number} = {{{labels}}}")

    print()
    for (sensor_count, actions_per_sensor), games in groups.items():
        print(f"{sensor_count} sensors, {actions_per_sensor} actions per sensor = {len(games)} games")
    print(f"Total = {sum(map(len, groups.values()))} games")
