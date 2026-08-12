import numpy as np
from collections import deque

class OneEuroFilter:

    def __init__(self, min_cutoff=0.6, beta=0.03, d_cutoff=1.0):
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self.x_prev = None
        self.dx_prev = 0.0
        self.t_prev = None

    def filter(self, val, timestamp):
        val = float(val)
        timestamp = float(timestamp)
        if self.x_prev is None:
            self.x_prev = val
            self.t_prev = timestamp
            return val
        dt = max(timestamp - self.t_prev, 0.0001)
        self.t_prev = timestamp
        dx = (val - self.x_prev) / dt
        alpha_d = self._alpha(dt, self.d_cutoff)
        edx = alpha_d * dx + (1.0 - alpha_d) * self.dx_prev
        self.dx_prev = edx
        cutoff = self.min_cutoff + self.beta * abs(edx)
        alpha = self._alpha(dt, cutoff)
        x_hat = alpha * val + (1.0 - alpha) * self.x_prev
        self.x_prev = x_hat
        return x_hat

    def _alpha(self, dt, cutoff):
        tau = 1.0 / (2.0 * np.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

class GestureDebouncer:

    def __init__(self, history_size=4):
        self.history = deque(maxlen=history_size)
        self.current_gesture = 'NONE'

    def update(self, raw_gesture):
        self.history.append(raw_gesture)
        if self.current_gesture in self.history:
            if self.history.count(self.current_gesture) >= 2:
                return self.current_gesture
        counts = {}
        for g in self.history:
            counts[g] = counts.get(g, 0) + 1
        most_common = max(counts, key=counts.get)
        self.current_gesture = most_common
        return most_common
