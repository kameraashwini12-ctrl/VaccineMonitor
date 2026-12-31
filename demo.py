
from monitor import FridgeMonitor


def show(fridge_id, level, minute):
    print(f"minute {minute:3}: {fridge_id} {level}")


fridge = FridgeMonitor("Village-07", show)

readings = [
    (0, 5.0),
    (10, 8.4),
    (20, 9.1),
    (30, 9.8),
    (40, 10.2),
    (50, 6.0),
    (60, -0.5)
]

for minute, temperature in readings:
    fridge.add_reading(minute, temperature)

fridge.check_sensor(90)
