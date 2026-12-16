# Do Learning Algorithms Avoid Inefficient Nash Equilibria in Sensor Coverage Games?

**Yamin Vahmian**  
CS 5730 – Algorithmic Game Theory  
University of Colorado Colorado Springs · Fall 2026

## Overview

This project compares Best Response (BR) and uniform approximate best response (ABRA) in sensor coverage games. I use three- and four-sensor baseline games to illustrate the dynamics and 160 random games to study how payoff tolerance affects welfare and visits to inefficient equilibria.

## Research questions

1. How does mean normalized welfare under ABRA compare with that under ordinary Best Response?
2. How does changing the payoff tolerance affect mean normalized welfare?
3. How does welfare under BR and ABRA compare with the worst and best pure Nash equilibria and the social optimum?

## Model and experiments

Each sensor selects an action that covers a subset of targets. A covered target contributes its value once to social welfare. The sensors covering that target split its value equally, and a sensor's utility is the sum of its shares. A pure Nash equilibrium (PNE) is a profile in which no sensor can improve its utility by changing its action alone. I enumerate the action profiles to find the equilibria and the welfare optimum, then normalize welfare by each game's own optimum.

Each update selects one sensor uniformly. BR samples uniformly among its best responses. The uniform ABRA rule used here samples uniformly among actions within a payoff tolerance of the best response. In game $g$, that tolerance is $\beta_g = \lambda U_g$, where $U_g$ is the largest individual payoff over the game's action profiles. This implementation is a simplified uniform rule inspired by Singh and Brown's ABRA, which has separate noise and rationality parameters.

The random-game design has 20 games for each combination of 3–6 sensors and 2 or 3 actions per sensor. Each game and setting uses 100 trials of 2,000 updates. A trial shares its starting profile across settings, with separate update streams. The original sweep tests $\lambda$ in {0, 0.05, 0.10, 0.20, 0.50, 1}. The extended sweep also tests 0.01, 0.02, 0.03, 0.04, 0.06, 0.07, 0.08, and 0.09 while preserving the original streams.

## Main findings

Of the 160 games, 65 had an inefficient PNE and 95 had only socially optimal PNE. Across all games, BR averaged 96.64% of optimal welfare. The highest observed mean among the 14 tested settings was 97.13% at $\lambda = 0.06$. On the 65 games with an inefficient PNE, that setting averaged 94.05%, compared with 91.73% under BR. BR averaged 100.00% on the games with only optimal PNE, and the largest tolerances reduced mean welfare. The mean worst and best PNE welfare benchmarks were 95.33% and 97.65% across all games, and 88.51% and 94.21% among games with an inefficient PNE.

Welfare and occupancy use updates 1501–2000. Reach measures whether a trial visits any tied worst PNE at least once during updates 1–2000. Both measures exclude the initial profile. On the 65 inefficient-PNE games, BR reached a worst PNE in 71.78% of trials and spent 71.78% of the final updates there. At $\lambda = 0.06$, reach was 74.49% and occupancy was 41.82%. In these runs, reaching a worst equilibrium and spending time there were different outcomes.

## Reproduction

- `src/` contains the model, equilibrium analysis, and simulation scripts.
- `results/` contains full-precision game-level and aggregate CSVs for both sweeps.
- `plots/` and `figures/` contain the plotting scripts and the four report figures.

Run the commands below from the repository root. The simulations use only the Python standard library. Use CPython 3.9 as `python3` for byte-for-byte CSV reproduction. Newer Python versions can differ in the last digits because of floating-point summation.

```sh
python3 -B src/baseline.py
python3 -B src/random_game_analysis.py
python3 -Bu src/supplemental_analysis.py
python3 -Bu src/low_tolerance.py
```

The last two commands rerun the six- and fourteen-setting simulations and regenerate their CSVs under `results/`. The extended sweep runs 224,000 trajectories and takes several minutes.

To regenerate the figures from the saved CSVs, use Python 3.13 and install Matplotlib in a virtual environment. These plotting commands use the saved welfare, occupancy, and reach values.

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
