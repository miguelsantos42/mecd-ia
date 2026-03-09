import time
import random
import os
from copy import deepcopy
from loader import load_all_files


# -----------------------------
# Utilities
# -----------------------------
def get_dist(p1, p2):
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])


def evaluate_fleet(fleet, rides, bonus_val):
    total_score = 0

    for route in fleet:
        curr_pos = (0, 0)
        curr_time = 0

        for ride_id in route:
            ride = rides[ride_id]
            arrival = curr_time + get_dist(curr_pos, ride.start)
            start_time = max(arrival, ride.earliest)
            finish_time = start_time + ride.distance

            if finish_time <= ride.latest:
                total_score += ride.distance
                if arrival <= ride.earliest:
                    total_score += bonus_val
                curr_pos = ride.end
                curr_time = finish_time

    return total_score


def route_end_state(route, rides):
    """
    Returns the final (position, time) after executing a route.
    If some ride becomes infeasible, returns the state up to the last feasible ride.
    """
    curr_pos = (0, 0)
    curr_time = 0

    for ride_id in route:
        ride = rides[ride_id]
        arrival = curr_time + get_dist(curr_pos, ride.start)
        start_time = max(arrival, ride.earliest)
        finish_time = start_time + ride.distance

        if finish_time > ride.latest:
            break

        curr_pos = ride.end
        curr_time = finish_time

    return curr_pos, curr_time


def candidate_value(route, ride, rides, bonus):
    """
    Greedy value for appending a ride to the end of a route.
    Higher is better.
    """
    curr_pos, curr_time = route_end_state(route, rides)

    arrival = curr_time + get_dist(curr_pos, ride.start)
    waiting = max(0, ride.earliest - arrival)
    start_time = max(arrival, ride.earliest)
    finish_time = start_time + ride.distance

    if finish_time > ride.latest:
        return -10**9  # infeasible

    bonus_gain = bonus if arrival <= ride.earliest else 0

    # simple greedy value
    value = ride.distance + bonus_gain - get_dist(curr_pos, ride.start) - waiting
    return value


# -----------------------------
# Greedy Baseline
# -----------------------------
def solve_greedy(instance):
    fleet = [[] for _ in range(instance.num_vehicles)]
    v_states = [[(0, 0), 0] for _ in range(instance.num_vehicles)]

    sorted_rides = sorted(instance.rides, key=lambda x: x.earliest)

    for ride in sorted_rides:
        best_v = -1
        min_wait = float("inf")

        for v_id in range(instance.num_vehicles):
            pos, t = v_states[v_id]
            arrival = t + get_dist(pos, ride.start)

            if max(arrival, ride.earliest) + ride.distance <= ride.latest:
                wait = max(0, ride.earliest - arrival)
                if wait < min_wait:
                    min_wait = wait
                    best_v = v_id

        if best_v != -1:
            fleet[best_v].append(ride.id)
            pos, t = v_states[best_v]
            arrival = t + get_dist(pos, ride.start)
            v_states[best_v] = [ride.end, max(arrival, ride.earliest) + ride.distance]

    return fleet


# -----------------------------
# GRASP Construction
# -----------------------------
def build_grasp_solution(instance, rcl_size=3):
    """
    Greedy randomized construction:
    - generate feasible candidates
    - sort by greedy value
    - build RCL
    - randomly pick one
    """
    fleet = [[] for _ in range(instance.num_vehicles)]
    remaining_rides = set(ride.id for ride in instance.rides)
    max_steps = 100
    steps = 0

    while remaining_rides and steps < max_steps:
        candidates = []

        # To keep this first version light, sample only part of remaining rides when very large
        remaining_list = list(remaining_rides)
        if len(remaining_list) > 30:
            remaining_list = random.sample(remaining_list, 30)

        for ride_id in remaining_list:
            ride = instance.rides[ride_id]

            for v_id in range(instance.num_vehicles):
                value = candidate_value(fleet[v_id], ride, instance.rides, instance.bonus)

                if value > -10**9:
                    candidates.append((value, v_id, ride_id))

        if not candidates:
            break

        candidates.sort(reverse=True, key=lambda x: x[0])

        rcl = candidates[:min(rcl_size, len(candidates))]
        _, chosen_v, chosen_ride = random.choice(rcl)

        fleet[chosen_v].append(chosen_ride)
        if chosen_ride in remaining_rides:
            remaining_rides.remove(chosen_ride)
        steps += 1

    return fleet


# -----------------------------
# Local Search
# -----------------------------
def local_search(instance, initial_sol, max_iter=50):
    curr_sol = deepcopy(initial_sol)
    curr_score = evaluate_fleet(curr_sol, instance.rides, instance.bonus)

    for _ in range(max_iter):
        improved = False

        for _ in range(10):
            candidate = deepcopy(curr_sol)

            v1, v2 = random.sample(range(instance.num_vehicles), 2)
            if not candidate[v1]:
                continue

            idx = random.randrange(len(candidate[v1]))
            ride_id = candidate[v1].pop(idx)

            insert_pos = random.randint(0, len(candidate[v2]))
            candidate[v2].insert(insert_pos, ride_id)

            candidate_score = evaluate_fleet(candidate, instance.rides, instance.bonus)

            if candidate_score > curr_score:
                curr_sol = candidate
                curr_score = candidate_score
                improved = True
                break

        if not improved:
            break

    return curr_sol, curr_score


# -----------------------------
# GRASP Main
# -----------------------------
def run_grasp(instance, duration=1, rcl_size=3):
    best_sol = None
    best_score = -1
    end_t = time.time() + duration

    iteration = 0
    while time.time() < end_t:
        iteration += 1
        if iteration % 200 == 0:
            print(f"  GRASP iteration {iteration} | current best = {best_score:,}")

        sol = build_grasp_solution(instance, rcl_size=rcl_size)
        sol, score = local_search(instance, sol, max_iter=5)

        if score > best_score:
            best_sol = deepcopy(sol)
            best_score = score

    return best_sol, best_score


# -----------------------------
# Execution
# -----------------------------
if __name__ == "__main__":
    base_dir = os.path.dirname(__file__)
    data_path = os.path.normpath(os.path.join(base_dir, "..", "data"))

    print(f"Searching for data in: {data_path}")

    datasets = load_all_files(data_path)

    for name, instance in datasets.items():
        # only small/medium datasets for first test
        if name not in ["c_no_hurry.in"]:
            continue

        print("\n" + "=" * 55)
        print(f" EXPERIMENT: {name}")
        print("=" * 55)

        t0 = time.time()
        greedy_sol = solve_greedy(instance)
        greedy_score = evaluate_fleet(greedy_sol, instance.rides, instance.bonus)
        print(f"Greedy Score: {greedy_score:,} (Time: {time.time()-t0:.2f}s)")

        t1 = time.time()
        grasp_sol, grasp_score = run_grasp(instance, duration=0.1, rcl_size=3)
        improvement = ((grasp_score - greedy_score) / greedy_score * 100) if greedy_score > 0 else 0

        print(f"GRASP Score : {grasp_score:,} (Time: {time.time()-t1:.2f}s)")
        print(f"Improvement : {improvement:+.2f}%")
