from config import *

class Player:
    def __init__(self):
        self.money = STARTING_MONEY
        self.lives = STARTING_LIVES
        self.score = 0

    def can_afford(self, cost):
        return self.money >= cost

    def spend_money(self, cost):
        if self.can_afford(cost):
            self.money -= cost
            return True
        return False

    def earn_money(self, amount):
        self.money += amount

    def lose_life(self):
        self.lives -= 1
        return self.lives <= 0  # Returns True if game over

    def add_score(self, points):
        self.score += points

