
SAFE_MIN = 2.0
SAFE_MAX = 8.0
FREEZING = 0.0
LIMIT = 30  # minutes


class FridgeMonitor:

    def __init__(self, fridge_id, notify, start=0):
        self.fridge_id = fridge_id
        self.notify = notify
        self.last_reading = start
        self.unsafe_since = None
        self.sent = set()

    def add_reading(self, minute, temperature):

        if minute < self.last_reading:
            raise ValueError("readings must be in time order")

        self.last_reading = minute
        self.sent.discard("SENSOR LOST")

        if SAFE_MIN <= temperature <= SAFE_MAX:
            self.unsafe_since = None
            self.sent.clear()
            return

        if self.unsafe_since is None:
            self.unsafe_since = minute

        if temperature < FREEZING:
            self._alert("CRITICAL", minute)

        elif minute - self.unsafe_since >= LIMIT and "CRITICAL" not in self.sent:
            self._alert("WARNING", minute)

    def check_sensor(self, minute):
        """Called by a timer when the sensor sends no reading."""

        if minute - self.last_reading >= LIMIT:
            self._alert("SENSOR LOST", minute)

    def _alert(self, level, minute):

        if level not in self.sent:
            self.sent.add(level)
            self.notify(self.fridge_id, level, minute)
