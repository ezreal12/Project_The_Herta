import random

def get_sleep_time(base_time):
    random_offset = random.uniform(0.5, 1.5)
    return base_time + random_offset
