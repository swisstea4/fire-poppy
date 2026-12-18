import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
import random
import time
import asyncio
from typing import Optional

intents = discord.Intents.default()
intents.message_content = True

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

bot = commands.Bot(command_prefix='!', intents=intents)
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f'Logged in as {bot.user}')

gameId = 1
class Card:
    def __init__(self, color, number):
        self.color = color
        self.number = number

class Game:
    def __init__(self):
        global gameId
        self.id = gameId
        self.challengeTime = 0

        self.deck = []
        self.players = []
        self.interactions = []
        self.pendingPlayers = []
        self.current_player = 0
        self.hands = {}

        self.clue_tokens = 8
        self.life_tokens = 3

        self.fireworks = {}
        self.discard_pile = []

        gameId += 1

        colors = ["red", "yellow", "green", "blue", "white"]
        numbers = [1, 1, 1, 2, 2, 3, 3, 4, 4, 5]
        for i in range(5):
            for j in range(10):
                self.deck.append(Card(colors[i], numbers[j]))
        random.shuffle(self.deck)
    def genFirstPlayer(self):
        self.current_player = random.randint(0, len(self.players)-1)

class ClueInfo(discord.ui.View):
    def __init__(self, current_player):
        super().__init__()
        self.current_player = current_player

    @discord.ui.button(label="1", row=0, style=discord.ButtonStyle.secondary)
    async def one(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
    @discord.ui.button(label="2", row=0, style=discord.ButtonStyle.secondary)
    async def two(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
    @discord.ui.button(label="3", row=0, style=discord.ButtonStyle.secondary)
    async def three(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
    @discord.ui.button(label="4", row=0, style=discord.ButtonStyle.secondary)
    async def four(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
    @discord.ui.button(label="5", row=0, style=discord.ButtonStyle.secondary)
    async def five(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
    @discord.ui.button(label="🟥Red", row=1, style=discord.ButtonStyle.secondary)
    async def red(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
    @discord.ui.button(label="🟨Yellow", row=1, style=discord.ButtonStyle.secondary)
    async def yellow(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
    @discord.ui.button(label="🟩Green", row=1, style=discord.ButtonStyle.secondary)
    async def green(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
    @discord.ui.button(label="🟦Blue", row=1, style=discord.ButtonStyle.secondary)
    async def blue(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
    @discord.ui.button(label="⬜White", row=1, style=discord.ButtonStyle.secondary)
    async def white(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return

    
class PlayerButton(discord.ui.Button):
    def __init__(self, player, current_player):
        super().__init__(label=player.name, style=discord.ButtonStyle.secondary)
        self.player = player
        self.current_player = current_player

    async def callback(self, interaction: discord.Interaction):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
        await interaction.response.edit_message(content=f"Pick a color or a number to clue {self.player.name}:", view=ClueInfo(self.current_player))
class CluePlayer(discord.ui.View):
    def __init__(self, current_player, players):
        super().__init__()
        for p in players:
            if (p == current_player):
                continue
            self.add_item(PlayerButton(p, current_player))
    
class Move(discord.ui.View):
    def __init__(self, current_player, players):
        super().__init__()
        self.current_player = current_player
        self.players = players
    @discord.ui.button(label="Clue", style=discord.ButtonStyle.secondary)
    async def clue(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
        await interaction.response.edit_message(content="Pick the player you want to clue:", view=CluePlayer(self.current_player, self.players))
    @discord.ui.button(label="Play", style=discord.ButtonStyle.secondary)
    async def play(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
        await interaction.response.send_message("Play")
    @discord.ui.button(label="Discard", style=discord.ButtonStyle.secondary)
    async def discard(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.current_player:
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return
        await interaction.response.send_message("Discard")

def cardToString(card):
    return f'({card.color}, {card.number})'
async def startGame(game):
    hostInteraction = game.interactions[0]
    stringPlayers = '\n'.join(f'- {p.name}' for p in game.players)
    await hostInteraction.followup.send(f'# Game {game.id} is starting!\n## Players:\n{stringPlayers}')
    
    game.genFirstPlayer()

    if len(game.players) <= 3:
        for p in game.players:
            game.hands[p] = []
            for i in range(5):
                game.hands[p].append(game.deck.pop())
    else:
        for p in game.players:
                    game.hands[p] = []
                    for i in range(4):
                        game.hands[p].append(game.deck.pop())

    for interaction in game.interactions:
        message = ""
        for p, hand in game.hands.items():
            if p == interaction.user:
                continue
            message += f'# {p.name}:\n'
            for card in hand:
                message += cardToString(card) + ' '
            message += '\n'
        await interaction.followup.send(message, ephemeral=True)
        
    current_player = game.players[game.current_player]
    await game.interactions[game.current_player].followup.send(f"It's {current_player.name}'s turn! Pick one:", view=Move(current_player, game.players))

currentGames = []
@bot.tree.command(name="challenge", description="Start a new Hanabi game")
async def challenge(interaction: discord.Interaction, player1: discord.Member, player2: Optional[discord.Member] = None, player3: Optional[discord.Member] = None, player4: Optional[discord.Member] = None):
    game = Game()
    game.players = [interaction.user]
    game.interactions = [interaction]
    game.pendingPlayers = [player1]
    if player2 is not None:
        game.pendingPlayers.append(player2)
    if player3 is not None:
        game.pendingPlayers.append(player3)
    if player4 is not None:
        game.pendingPlayers.append(player4)
    if interaction.user in game.pendingPlayers or len(game.pendingPlayers) != len(set(game.pendingPlayers)):
        await interaction.response.send_message("Command could not be executed because you have challenged the same person multiple times.")
        return

    mentionPlayers = ",".join(p.mention for p in game.pendingPlayers)
    game.challengeTime = time.time()
    currentGames.append(game)
    await interaction.response.send_message(f'{interaction.user.mention} is challenging {mentionPlayers} to a game of Hanabi!\n Reply with **/accept {game.id}**  to join the game, or ignore this to decline the invitation.')
    while time.time() < game.challengeTime + 60 and len(game.players) < len(game.pendingPlayers)+1:
        await asyncio.sleep(1)
    if len(game.players) == 1:
        currentGames.remove(game)
        await interaction.followup.send(f'No one accepted your challenge :(')
        return
    await startGame(game)

@bot.tree.command(name="accept", description="Accept a challenge")
async def accept(interaction: discord.Interaction, id: int):
    game = next((p for p in currentGames if p.id == id), None)
    if game is None:
        await interaction.response.send_message(f'Game {id} not found. Please try again.')
        return
    if interaction.user not in game.pendingPlayers:
        await interaction.response.send_message(f'You were not challenged in game {id}. Ask the host to create a new game and challenge you.')
        return
    if game.challengeTime + 60 < time.time():
        await interaction.response.send_message('It has been more than 60 seconds since you were challenged. You cannot accept the challenge now. Please make a new game instead.')
        return
    if interaction.user in game.players:
        await interaction.response.send_message(f'You have already joined this game.')
        return
    game.players.append(interaction.user)
    game.interactions.append(interaction)
    await interaction.response.send_message(f'Joined game {id} successfully.')

bot.run(TOKEN)