import os

# Each ride has a fixed start and end intersection on the grid, a time window
# defined by an earliest start step and a latest finish step, and a
# pre-computed Manhattan distance between its endpoints.
class Ride:
    def __init__(self, id, start_row, start_col, end_row, end_col, earliest, latest):
        # Pick-up and drop-off coordinates stored as (row, col) tuples
        self.id = id
        self.start = (start_row, start_col)
        
        # Time window: a vehicle must start the ride >= earliest 
        # on-time bonus, and must complete it before latest to score any points
        self.end = (end_row, end_col)
        self.earliest = earliest
        self.latest = latest
        
        # Pre-compute the Manhattan distance once at construction time 
        self.distance = abs(end_row - start_row) + abs(end_col - start_col)

# Parses a single HashCode 2018 .in file and stores the complete problem state:
# grid dimensions, fleet size, bonus value, time horizon, and all rides.
class ProblemInstance:
    def __init__(self, filename):
        with open(filename, 'r') as f:
            line1 = list(map(int, f.readline().split()))
            # R, C, F, N, B, T
            self.rows = line1[0]
            self.cols = line1[1]
            self.num_vehicles = line1[2]
            self.num_rides = line1[3]
            self.bonus = line1[4]
            self.max_steps = line1[5]
            
            self.rides = []
            for i in range(self.num_rides):
                data = list(map(int, f.readline().split()))
                # data format: a b x y s e
                self.rides.append(Ride(i, data[0], data[1], data[2], data[3], data[4], data[5]))
                
# load_all_files
# Scans a directory for every file ending in ".in", parses each one into a
# ProblemInstance, and returns them all in a dictionary keyed by filename.
def load_all_files(folder_path="."):
    """Load files .in from folder"""
    instances = {}
    for file in os.listdir(folder_path):
        if file.endswith(".in"):
            print(f"Loading {file}...")
            instances[file] = ProblemInstance(os.path.join(folder_path, file))
    return instances
    
# Resolves the data directory relative to this script's location so the loader
# Expected layout:
#   project/
#     src/   ← this file lives here
#     data/  ← .in files live here
if __name__ == "__main__":
    base_dir = os.path.dirname(__file__) 
    data_path = os.path.normpath(os.path.join(base_dir, "..", "data"))
    
    print(f"Loading data from: {data_path}")
    datasets = load_all_files(data_path)
