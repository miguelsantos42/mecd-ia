import random
from copy import deepcopy

def move_random_ride(fleet):
    """
    Move one random ride from one vehicle to another.
    Returns a NEW fleet solution.

    Example:

    fleet = [                       fleet = [
        [4, 8, 2],                      [4, 2],
        [1, 7],            =>           [1, 8, 7],
        [3]                             [3]
    ]                               ]


    """
    new_fleet = deepcopy(fleet)

    non_empty_vehicles = [i for i, route in enumerate(new_fleet) if route]
    if not non_empty_vehicles:
        return new_fleet

    v1 = random.choice(non_empty_vehicles)
    possible_targets = [i for i in range(len(new_fleet)) if i != v1]
    if not possible_targets:
        return new_fleet

    v2 = random.choice(possible_targets)

    ride_idx = random.randrange(len(new_fleet[v1]))
    ride_id = new_fleet[v1].pop(ride_idx)

    insert_pos = random.randint(0, len(new_fleet[v2]))
    new_fleet[v2].insert(insert_pos, ride_id)

    return new_fleet


def swap_random_rides(fleet):
    """
    Swap one random ride between two different vehicles.
    Returns a NEW fleet solution.

    Example:

    fleet = [                   fleet = [
        [4, 8, 2],                    [4, 7, 2],
        [1, 7],         =>            [1, 8],
        [3]                           [3]
    ]                           ]


    """
    new_fleet = deepcopy(fleet)

    non_empty_vehicles = [i for i, route in enumerate(new_fleet) if route]
    if len(non_empty_vehicles) < 2:
        return new_fleet

    v1, v2 = random.sample(non_empty_vehicles, 2)

    idx1 = random.randrange(len(new_fleet[v1]))
    idx2 = random.randrange(len(new_fleet[v2]))

    new_fleet[v1][idx1], new_fleet[v2][idx2] = new_fleet[v2][idx2], new_fleet[v1][idx1]

    return new_fleet


def reorder_within_vehicle(fleet):
    """
    Change the order of rides inside one vehicle route.
    Returns a NEW fleet solution.

    Example:

    fleet = [                      fleet = [
        [4, 8, 2],                   [8, 4, 2],
        [1, 7],             =>       [1, 7],
        [3]                          [3]
    ]                              ]


    """
    new_fleet = deepcopy(fleet)

    candidate_vehicles = [i for i, route in enumerate(new_fleet) if len(route) >= 2]
    if not candidate_vehicles:
        return new_fleet

    v = random.choice(candidate_vehicles)

    i, j = sorted(random.sample(range(len(new_fleet[v])), 2))

    # simplest reorder: remove one ride and insert in another position
    ride_id = new_fleet[v].pop(j)
    new_fleet[v].insert(i, ride_id)

    return new_fleet


def generate_neighbor(fleet):
    """
    Randomly choose one neighborhood operator.
    """
    op = random.choice(["move", "swap", "reorder"])

    if op == "move":
        return move_random_ride(fleet)
    elif op == "swap":
        return swap_random_rides(fleet)
    else:
        return reorder_within_vehicle(fleet)