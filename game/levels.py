from config import *

class Level:
    def __init__(self):
        # Define a simple path: Start -> Right -> Down -> Right -> Up -> Right -> End
        self.path = [
            (0, 100),
            (200, 100),
            (200, 400),
            (500, 400),
            (500, 200),
            (800, 200)
        ]
        
        # Define waves: list of (num_enemies, interval_ms)
        self.waves = [
            {'count': 5, 'interval': 1000},
            {'count': 10, 'interval': 800},
            {'count': 15, 'interval': 600},
        ]
        
    def get_path(self):
        return self.path

    def get_wave(self, wave_num):
        if 0 <= wave_num < len(self.waves):
            return self.waves[wave_num]
        return None

