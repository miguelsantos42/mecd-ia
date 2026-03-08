import os

class Ride:
    def __init__(self, id, start_row, start_col, end_row, end_col, earliest, latest):
        self.id = id
        self.start = (start_row, start_col)
        self.end = (end_row, end_col)
        self.earliest = earliest
        self.latest = latest
        self.distance = abs(end_row - start_row) + abs(end_col - start_col)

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

def load_all_files(folder_path="."):
    """Carrega todos os ficheiros .in da pasta"""
    instances = {}
    for file in os.listdir(folder_path):
        if file.endswith(".in"):
            print(f"A carregar {file}...")
            instances[file] = ProblemInstance(os.path.join(folder_path, file))
    return instances

if __name__ == "__main__":
    base_dir = os.path.dirname(__file__) 
    data_path = os.path.normpath(os.path.join(base_dir, "..", "data"))
    
    print(f"A carregar dados de: {data_path}")
    datasets = load_all_files(data_path)