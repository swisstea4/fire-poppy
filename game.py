import random

class Card:
    def __init__(self, color, number):
        self.color = color
        self.number = number

class Game:
    def __init__(self):
        self.deck = []
        self.players = []
        self.current_player = 0

        self.clue_tokens = 8
        self.life_tokens = 3

        self.fireworks = {}
        self.discard_pile = []

        colors = ["red", "yellow", "green", "blue", "white"]
        numbers = [1, 1, 1, 2, 2, 3, 3, 4, 4, 5]
        for i in range(0,5):
            for j in range(0,10):
                self.deck.append(Card(colors[i], numbers[j]))
        random.shuffle(self.deck)