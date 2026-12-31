
import pytest
from monitor import FridgeMonitor


@pytest.fixture
def setup():
    alerts = []
    fridge = FridgeMonitor(
        "F1",
        lambda _id, level, minute: alerts.append((level, minute))
    )
    return fridge, alerts


# Test safe temperatures
@pytest.mark.parametrize("temperature", [2.0, 5.0, 8.0])
def test_safe_temperature(setup, temperature):
    fridge, alerts = setup
    fridge.add_reading(0, temperature)
    assert alerts == []


# Test warning after 30 minutes
def test_warning_after_30_minutes(setup):
    fridge, alerts = setup

    fridge.add_reading(0, 9.0)
    fridge.add_reading(29, 9.0)
    assert alerts == []

    fridge.add_reading(30, 9.0)
    assert alerts == [("WARNING", 30)]


# Test critical alert immediately
def test_critical_alert(setup):
    fridge, alerts = setup
    fridge.add_reading(0, -0.1)
    assert alerts == [("CRITICAL", 0)]


# Test sensor lost
def test_sensor_lost(setup):
    fridge, alerts = setup

    fridge.add_reading(0, 5.0)
    fridge.check_sensor(29)
    assert alerts == []

    fridge.check_sensor(30)
    assert alerts == [("SENSOR LOST", 30)]


# Test duplicate alerts are prevented
def test_no_repeated_warning(setup):
    fridge, alerts = setup

    for minute in [0, 10, 20, 30, 40]:
        fridge.add_reading(minute, 9.0)

    assert alerts == [("WARNING", 30)]


# Test safe reading resets the unsafe period
def test_safe_reading_resets_timer(setup):
    fridge, alerts = setup

    fridge.add_reading(0, 9.0)
    fridge.add_reading(20, 5.0)
    fridge.add_reading(30, 9.0)
    fridge.add_reading(59, 9.0)

    assert alerts == []

    fridge.add_reading(60, 9.0)
    assert alerts == [("WARNING", 60)]
