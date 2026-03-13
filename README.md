# Optimization of Autonomous Fleets with  Ant Colony Systems
### Google Hash Code 2018 — Self-Driving Rides

> **Course:** Master's in Data science and Engineering  
> **Author:** [Manju Srinivasan, Daniella Kinoshita, Miguel Santos ]
> **Date:** [13.03.2026]

---
## 1. Problem Overview

The **Google Hash Code 2018 Qualification Round** asks teams to assign
pre-booked passenger rides to a fleet of self-driving vehicles on a grid city,
maximising the total distance covered and on-time bonuses earned.

| Symbol | Meaning |
|--------|---------|
| R × C  | Grid dimensions (rows × columns) |
| F      | Fleet size — all vehicles start at (0, 0) at step 0 |
| N      | Number of pre-booked rides |
| B      | On-time bonus per ride |
| T      | Total simulation steps |

Each ride has a **start intersection**, an **end intersection**, an
**earliest start** step, and a **latest finish** step.

**Scoring formula:**

```
Score = Σ distance(ride)          for every ride finished before latest
      + B × (rides started on time, i.e. arrival ≤ earliest)
```

Fleet assignment under time windows is NP-hard, making metaheuristics the
only practical approach for large instances.

---

## 2. Project Structure

```
project/
│
├── data/                            # Input datasets (.in files)
│   ├── a_example.in                 # Very small  —    2 vehicles,    3 rides
│   ├── b_should_be_easy.in          # Moderate    —  100 vehicles, 1000 rides
│   ├── c_no_hurry.in                # Large       —  100 vehicles, 10000 rides
│   ├── d_metropolis.in              # Very large  — 2000 vehicles, 10000 rides
│   └── e_high_bonus.in              # High bonus  — 1000 vehicles, 10000 rides
│
├── out/                             # Auto-created output directory
│   └── hyperparameter_analysis.csv  # ACO grid-search results (72 runs)
│
├── loader.py                        # .in file parser: Ride & ProblemInstance
├── aco_algorithm.ipynb              # ACO solver + hyperparameter grid search
├── grasp.ipynb                      # GRASP + Local Search solver
└── README.md
```

---

## 3. Installation & Requirements

The project uses **only the Python standard library** — no pip installs needed.

```
Python >= 3.10
```

Standard library modules used:

| Module | Used in |
|--------|---------|
| `os` | Path resolution, directory creation |
| `random` | Stochastic construction & operators |
| `time` | Wall-clock budget enforcement |
| `itertools` | Hyperparameter grid cartesian product (ACO) |
| `csv` | ACO results export |
| `copy.deepcopy` | Safe solution cloning in GRASP |
| `collections.defaultdict` | Sparse pheromone dictionary in ACO |

To run the Jupyter notebooks:

```bash
pip install notebook
jupyter notebook
```

---

## 4. How to Run

### Jupyter Notebooks (recommended)

```bash
jupyter notebook aco_algorithm.ipynb
jupyter notebook grasp.ipynb
```

Open each notebook and select **Kernel → Restart & Run All**.

### Convert to scripts and run from the terminal

```bash
jupyter nbconvert --to script aco_algorithm.ipynb
jupyter nbconvert --to script grasp.ipynb

python3 aco_algorithm.py
python3 grasp.py
```

> Both scripts resolve the data path automatically to `../data/` relative
> to the script location. The `out/` directory is created automatically.

### Expected console output — GRASP

```
Searching for data in: .../data
Loading b_should_be_easy.in...

=======================================================
 EXPERIMENT: b_should_be_easy.in
=======================================================
Greedy Score: 171,677 (Time: 0.01s)
  Iteration    1 | improved best = 173,752
  Iteration    2 | improved best = 174,802
  ...
  Iteration   12 | improved best = 176,877
GRASP Score : 176,877 (Time: 5.48s)
Improvement : +3.03%
```

### Expected console output — ACO

```
Loading a_example.in...

=======================================================
 EXPERIMENT: a_example.in
=======================================================
Vehicles: 2 | Rides: 3 | Bonus: 2
Greedy Score: 10 (Time: 0.00s)
============================================================
[Test 1/72] Hyperparameters: {'num_ants': 3, 'alpha': 0.8, 'beta': 1.0, 'rho': 0.1, 'Q': 1000.0}
  -> Score: 10 (Tempo: 0.04s)
```

---

## 5. Input File Format

Standard HashCode 2018 `.in` format:

```
# Line 1 — problem parameters
R C F N B T

# Lines 2 … N+1 — one ride per line
a b x y s e
```

| Field | Meaning |
|-------|---------|
| R, C  | Grid rows and columns |
| F     | Number of vehicles |
| N     | Number of rides |
| B     | On-time bonus per ride |
| T     | Simulation time horizon |
| a, b  | Pick-up intersection (row, col) |
| x, y  | Drop-off intersection (row, col) |
| s     | Earliest start step |
| e     | Latest finish step |

**Example (`a_example.in`):**
```
3 4 2 3 2 10
0 0 1 3 2 10
1 2 1 0 0 9
2 0 2 2 0 9
```

---

## 6. Algorithms

### 6.1 `loader.py` — Data Parser

Parses every `.in` file into two Python classes:

**`Ride`** — stores one ride's attributes:
- `id`, `start (row, col)`, `end (row, col)`, `earliest`, `latest`
- `distance` — Manhattan distance `|Δrow| + |Δcol|` pre-computed at load time

**`ProblemInstance`** — reads the header and all ride lines into:
- `rows`, `cols`, `num_vehicles`, `num_rides`, `bonus`, `max_steps`
- `rides` — list of `Ride` objects

**`load_all_files(folder_path)`** — scans a folder for all `.in` files and
returns `dict[filename → ProblemInstance]`.

---

### 6.2 Greedy Baseline

Shared by both notebooks as the initial construction heuristic and warm-start seed.

**Algorithm:**
1. Sort all rides by **earliest start time** (maximises bonus opportunities).
2. For each ride, find the vehicle with the **lowest assignment cost**:
   ```
   cost = travel_to_start + waiting_time − B  (if arrival ≤ earliest)
   ```
3. Skip vehicles that cannot finish the ride before `latest`.
4. Assign the ride and advance the vehicle's position and clock.

| Property | Value |
|----------|-------|
| Time complexity | O(N · F) per ride |
| Runtime | < 1 second on all datasets |
| Role | Warm-start for ACO pheromones; seed for GRASP shaking |

---

### 6.3 ACO — Ant Colony Optimisation

**File:** `aco_algorithm.ipynb` · **Class:** `ACO_Vehicle_Routing`

Based on the Ant Colony System (Dorigo & Gambardella, 1997).

**ACO parameters:**

| Symbol | Name | Role |
|--------|------|------|
| τ (tau) | Pheromone | Learned preference for ride-to-ride transitions |
| η (eta) | Heuristic | Local attractiveness of assigning a ride now |
| α (alpha) | Pheromone weight | Strength of trail-following |
| β (beta) | Heuristic weight | Greediness per construction step |
| ρ (rho) | Evaporation rate | How fast old trails fade |
| Q | Deposit scale | `deposit = score / Q` |

**Selection probability:**

```
P(i → j)  ∝  τ(i,j)^α  ×  η(i,j)^β
```

**Heuristic attractiveness `η`:**
```
η = (bonus_pts + ride.distance) / (travel_to_start + waiting + 1)
```
Returns 0 for rides that cannot be completed before `latest` or `max_steps`.

**Solution construction — `build_ant_solution()`:**
1. All vehicles start at (0, 0); unassigned rides tracked as a set.
2. Always process the vehicle with the **earliest available time**.
3. **Sample 5%** of unassigned rides (min 1) to limit inner-loop cost.
4. Compute η; discard infeasible rides (η = 0).
5. Keep **top-20 candidates by η** → Restricted Candidate List (RCL).
6. Select a ride probabilistically via τ^α · η^β weights.
7. Update vehicle state; remove ride from the unassigned set.
8. If no feasible ride exists, retire the vehicle (`time = ∞`).

**Pheromone update — `update_pheromones()`:**
- **Evaporation:** `τ(edge) ×= (1 − ρ)` for all existing edges
- **Elite deposit:** add `score / Q` to every consecutive pair in the globally best solution only

**Warm start:** greedy solution pre-seeds the pheromone matrix before iteration 1.

**Memory optimisation:** pheromone stored as a `defaultdict(lambda: 0.1)` — avoids the ~800 MB dense N×N matrix that 10,000 rides would require.

---

### 6.4 GRASP + Local Search

**File:** `grasp.ipynb`

Implements the Greedy Randomised Adaptive Search Procedure
(Feo & Resende, 1995) with four improvement operators.

**Main loop — `run_grasp()`:**

```
initialise from greedy solution
repeat until time budget exhausted or stagnation limit reached:
  1. SHAKE   — randomly relocate intensity% of rides
  2. DESTROY — remove destroy_fraction of rides from shaken solution
  3. REBUILD — fill gaps with RCL-guided greedy insertion
  4. LOCAL SEARCH — apply operators for up to 12 rounds
  5. UPDATE  — accept if score improves; else increment stagnation counter
```

**GRASP Construction — `rebuild_solution()`:**

Uses a **Restricted Candidate List** controlled by α:
```
threshold = best_value − α × (best_value − worst_value)
RCL = { (value, vehicle, ride) : value ≥ threshold }
```
- α = 0 → always picks the greedy-best candidate (deterministic)
- α = 1 → picks uniformly from all feasible candidates (fully random)
- Default: α = 0.2

**Local Search operators** (first-improvement, priority order):

| Priority | Function | Description | Attempts |
|----------|----------|-------------|---------|
| 1 | `try_insert_unassigned` | Insert rides missed during construction | 120 sampled |
| 2 | `try_relocate` | Move a ride from one vehicle to another | 220 |
| 3 | `try_swap` | Swap rides between two vehicles | 180 |
| 4 | `try_reorder` | Move a ride earlier within the same vehicle | 180 |

**Adaptive stagnation response:**

| Parameter | Formula |
|-----------|---------|
| Shake intensity | `0.02 + stagnant × 0.002` (capped at 20 iters) |
| Destroy fraction | `base + stagnant × 0.005` (capped at 15 iters) |

**Dynamic time budget:**  
170-second global pool split across datasets, clamped to [6, 32] s per instance.  
`candidate_sample_size` and `destroy_fraction` scale with `num_rides / 10,000`.

---

## 7. Experimental Results

All scores taken directly from notebook execution logs.

### GRASP

| Dataset | Greedy Score | GRASP Score | Improvement | Time (s) |
|---------|-------------|-------------|-------------|----------|
| `a_example.in` | 10 | **10** | +0.00% | 0.01 |
| `b_should_be_easy.in` | 171,677 | **176,877** | **+3.03%** | 5.48 |
| `c_no_hurry.in` | 8,188,764 | **8,683,308** | **+6.04%** | 32.18 |
| `d_metropolis.in` | 8,001,632 | 8,001,632 | +0.00% | 32.86 |
| `e_high_bonus.in` | 12,241,945 | 12,241,945 | +0.00% | 32.83 |

**Improvement iterations on `b_should_be_easy.in`:**

```
Greedy baseline  →  171,677
Iteration  1     →  173,752  (+2,075)
Iteration  2     →  174,802  (+1,050)
Iteration  3     →  175,527  (+725)
Iteration  4     →  175,952  (+425)
Iteration  6     →  176,227  (+275)
Iteration  7     →  176,302  (+75)
Iteration  8     →  176,427  (+125)
Iteration 10     →  176,652  (+225)
Iteration 11     →  176,777  (+125)
Iteration 12     →  176,877  (+100)  ← final best
```

### ACO

Evaluated on `a_example.in` across all 72 hyperparameter combinations.
The greedy baseline already achieves the optimal score on this instance,
so all ACO configurations matched it.

| Dataset | Greedy | Best ACO | Best Config |
|---------|--------|----------|-------------|
| `a_example.in` | 10 | **10** | `num_ants=3, α=0.8, β=1.0, ρ=0.1, Q=1000` |

Complete per-combination results: `out/hyperparameter_analysis.csv`

---

## 8. ACO Hyperparameter Grid Search

72 combinations tested (3 × 3 × 2 × 2 × 2), each with up to 50 iterations
and a 20-second time budget.

```python
param_grid = {
    'num_ants': [3, 5, 10],       # colony size
    'alpha':    [0.8, 1.0, 2.0],  # pheromone weight τ^α
    'beta':     [1.0, 3.0],       # heuristic weight η^β
    'rho':      [0.1, 0.3],       # evaporation rate
    'Q':        [1000.0, 10000.0] # pheromone deposit normalisation
}
```

CSV output columns:

```
Dataset, num_ants, alpha, beta, rho, Q, Score, Time_s, Improvement_vs_Greedy
```

---

## 9. Key Design Decisions

**Sparse pheromone dictionary (ACO)**  
A dense N×N matrix for 10,000 rides requires ~800 MB of RAM. Using a
`defaultdict(lambda: 0.1)` allocates entries only for visited edges,
keeping memory usage negligible on all dataset sizes.

**5% candidate sampling (ACO)**  
Evaluating all N rides per vehicle step is O(N²) per construction pass.
Randomly sampling 5% of unassigned rides and filtering to the top-20 by
heuristic value keeps each step fast without sacrificing solution quality.

**Elite pheromone update (ACO)**  
Only the globally best solution deposits pheromone each iteration,
focusing reinforcement on the most promising solution region and preventing
diffuse trail accumulation across mediocre solutions.

**First-improvement restart in Local Search (GRASP)**  
As soon as any operator finds an improvement, Local Search restarts from
operator 1 (`try_insert_unassigned`) rather than exhausting all operators.
This prioritises filling coverage gaps — the highest-leverage move in this
scoring problem — over structural rearrangements.

**Adaptive stagnation escape (GRASP)**  
Shake intensity and destroy fraction grow automatically with the number of
consecutive non-improving iterations, forcing broader diversification
without manual per-dataset tuning.

**Dynamic global time budget (GRASP)**  
A shared 170-second pool is divided across datasets proportionally,
clamped to [6, 32] seconds per instance. This prevents any single large
dataset from monopolising runtime while guaranteeing a minimum exploration
time even for small instances.

---

