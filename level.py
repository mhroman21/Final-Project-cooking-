import random

from dish import RECIPES
from order import Order


class Level:
    """Schedules a fixed number of orders for one level."""

    MAX_WAITING = 3
    FIRST_ORDER_FRAME = 90  # 3 seconds at 30 FPS

    def __init__(self, number, service_frames, recipes=None):
        if not isinstance(number, int) or number < 1:
            raise ValueError("Level number must be a positive integer")
        if service_frames < 1:
            raise ValueError("Service duration must be positive")

        self.number = number
        self.order_count = 4 + number - 1
        self.spawn_interval = max(1, service_frames // self.order_count)
        self.recipes = tuple(recipes or RECIPES.keys())
        self.orders = []
        self.spawned_count = 0
        self.elapsed_frames = 0
        self.next_order_frame = self.FIRST_ORDER_FRAME

    @property
    def tickets_left(self):
        return (self.order_count - self.spawned_count) + len(self.orders)

    def update(self):
        """Update tickets and create a due order.

        Returns expired orders so the game controller can apply penalties.
        """
        expired = []
        for order in self.orders[:]:
            if order.update():
                self.orders.remove(order)
                expired.append(order)

        self.elapsed_frames += 1
        if (self.spawned_count < self.order_count
                and self.elapsed_frames >= self.next_order_frame
                and len(self.orders) < self.MAX_WAITING):
            self.orders.append(Order(random.choice(self.recipes)))
            self.spawned_count += 1
            self.next_order_frame = self.elapsed_frames + self.spawn_interval

        return expired

    def is_over(self):
        return self.spawned_count >= self.order_count and not self.orders
