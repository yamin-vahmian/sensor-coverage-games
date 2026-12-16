# Do Learning Algorithms Avoid Inefficient Nash Equilibria in Sensor Coverage Games?

**Yamin Vahmian**  
CS 5730 – Algorithmic Game Theory  
University of Colorado Colorado Springs · Fall 2026

In a sensor coverage game, each sensor chooses which targets to cover. Sensors can settle into a Nash equilibrium where no sensor can improve its own payoff by switching alone, yet a different allocation would cover targets of greater total value. I compared Best Response (BR) with a uniform version of approximate best response (ABRA) to study how allowing near-best actions affects welfare and time spent at inefficient equilibria.

## Research questions

1. How does mean normalized welfare under ABRA compare with that under ordinary Best Response?
2. How does changing the payoff tolerance affect mean normalized welfare?
3. How does welfare under BR and ABRA compare with the worst and best pure Nash equilibria and the social optimum?

## Model and experiments

Sensors that cover the same target split its value equally. Each sensor's payoff is the sum of its shares, and welfare counts each covered target's value once. I normalize welfare by the maximum attainable welfare in each game.

At each update, one sensor is selected uniformly at random. BR chooses uniformly among its best actions. Uniform ABRA chooses uniformly among actions whose payoffs are within $\beta_g = \lambda U_g$ of the best payoff, where $U_g$ is the largest individual payoff attainable in game $g$. I use a simplified uniform rule inspired by Singh and Brown's ABRA, which has separate noise and rationality parameters.

I tested these rules on 160 random games with 3–6 sensors and 2 or 3 actions per sensor.

## Main findings

Allowing sensors to choose actions slightly below their best payoff improved average welfare in games with inefficient Nash equilibria. The sensors spent fewer of the final updates at a worst equilibrium, even though a larger fraction of runs reached it at least once. Across all 160 games, the highest mean normalized welfare was 97.13% at $\lambda = 0.06$, compared with 96.64% under best response. Larger tolerances reduced welfare.

## Running the code

- `src/` contains the game model, equilibrium analysis, and simulations.
- `results/` contains the saved CSVs for both sweeps.
- `plots/` contains the plotting scripts, and `figures/` contains the report figures.

From the repository root, use CPython 3.9 as `python3` for the simulations. The first two commands show the baseline and equilibrium analyses. The last two rerun the sweeps and regenerate the CSVs in `results/`.

```sh
python3 -B src/baseline.py
python3 -B src/random_game_analysis.py
python3 -Bu src/supplemental_analysis.py
python3 -Bu src/low_tolerance.py
```

Use Python 3.13 and Matplotlib to generate the figures from the existing CSVs. These commands do not rerun the simulations.

```sh
plot_env="$(mktemp -d)"
python3.13 -m venv "$plot_env"
"$plot_env/bin/python" -m pip install -r requirements.txt
MPLBACKEND=Agg "$plot_env/bin/python" -B plots/plot_welfare_vs_lambda.py
MPLBACKEND=Agg "$plot_env/bin/python" -B plots/plot_welfare_vs_sensors.py
MPLBACKEND=Agg "$plot_env/bin/python" -B plots/plot_supplement.py
MPLBACKEND=Agg "$plot_env/bin/python" -B plots/plot_low_tolerance.py
```

## References

- R. W. Rosenthal. A class of games possessing pure-strategy Nash equilibria. *International Journal of Game Theory*, 2, 65–67, 1973. [DOI](https://doi.org/10.1007/BF01737559)
- V. Singh and P. N. Brown. ABRA: An algorithm which cannot converge to low-quality Nash equilibria. arXiv:2609.11889, 2026. [arXiv](https://arxiv.org/abs/2609.11889)
