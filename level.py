import random

from dish import RECIPES
from order import Order


class Level:
    """Manages the tickets for one level.

    Three tickets appear together after the initial 3-second delay. Once all
    currently active tickets have been served or have expired, the next
    ticket appears. Level 1 contains 4 tickets, level 2 contains 5, etc.
    """

    MAX_WAITING = 3
    FIRST_ORDER_FRAME = 90
    ORDER_SPAWN_INTERVAL = 10 * 30

    def __init__(self, number, service_frames, recipes=None):
        if not isinstance(number, int) or number < 1:
            raise ValueError("Level number must be a positive integer")
        if service_frames < 1:
            raise ValueError("Service duration must be positive")

        self.number = number
        self.order_count = 4 + number - 1
        self.recipes = tuple(recipes or RECIPES.keys())
        self.orders = []
        self.spawned_count = 0
        self.elapsed_frames = 0
        self.next_order_frame = self.FIRST_ORDER_FRAME
        self.initial_batch_spawned = False
        self.next_order_frame = 3 * 30

    @property
    def tickets_left(self):
        return (self.order_count - self.spawned_count) + len(self.orders)

    def update(self):
        """Update ticket timers and spawn tickets when the current wave clears.

        Returns a list of tickets that expired this frame.
        """
        expired = []
        for order in self.orders[:]:
            if order.update():
                self.orders.remove(order)
                expired.append(order)

        self.elapsed_frames += 1

        if self.spawned_count >= self.order_count:
            return expired

        if self.elapsed_frames < self.FIRST_ORDER_FRAME:
            return expired

        if self.elapsed_frames >= self.next_order_frame:
            if self.spawned_count < self.order_count and len(self.orders) < self.MAX_WAITING:
                self.orders.append(Order(random.choice(self.recipes)))
                self.spawned_count += 1
        # Schedule the next order 10 seconds later
                self.next_order_frame += self.ORDER_SPAWN_INTERVAL
        elif not self.orders:
            # After the first three have cleared, show remaining tickets
            # one at a time. The same rule works for levels with >4 tickets.
            self.orders.append(Order(random.choice(self.recipes)))
            self.spawned_count += 1

        return expired

    def is_over(self):
        """True when all tickets have appeared and none remain active."""
        return self.spawned_count >= self.order_count and not self.orders
