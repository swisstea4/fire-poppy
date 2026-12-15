import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
import random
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

        self.deck = []
        self.players = []
        self.current_player = 0

        self.clue_tokens = 8
        self.life_tokens = 3

        self.fireworks = {}
        self.discard_pile = []

        gameId += 1

        colors = ["red", "yellow", "green", "blue", "white"]
        numbers = [1, 1, 1, 2, 2, 3, 3, 4, 4, 5]
        for i in range(0,5):
            for j in range(0,10):
                self.deck.append(Card(colors[i], numbers[j]))
        random.shuffle(self.deck)

currentGames = {}
@bot.tree.command(name="challenge", description="Start a new Hanabi game")
async def challenge(interaction: discord.Interaction, player1: discord.Member, player2: Optional[discord.Member] = None, player3: Optional[discord.Member] = None, player4: Optional[discord.Member] = None):
    game = Game()
    players = [player1]
    if player2 != None:
        players.append(player2)
    if player3 != None:
        players.append(player3)
    if player4 != None:
        players.append(player4)
    if interaction.user in players or len(players) != len(set(players)):
        await interaction.response.send_message("Command could not be executed because you have challenged the same person multiple times.")
        return

    mentionPlayers = ",".join(p.mention for p in players)
    await interaction.response.send_message(f'{interaction.user.mention} is challenging {mentionPlayers} to a game of Hanabi!\n Reply with **Accept** to join the game, or ignore this to decline the invitation.')
    accepted = []
    while (len(accepted) < len(players)):
        def check(message):
            return (message.author in players and message.content.lower() == "accept" and message.channel == interaction.channel)
        try:
            response = await bot.wait_for("message", check=check, timeout=60)
            if response.author not in accepted:
                accepted.append(response.author)
                await interaction.followup.send(f"{response.author.name} Accepted!")
        except TimeoutError:
            break
    if len(accepted) == 0:
        await interaction.followup.send("No one accepted your challenge :(")
        return

    game.players = [interaction.user]
    game.players.extend(accepted)

    stringPlayers = '\n'.join(p.name for p in game.players)
    await interaction.channel.send(f"New game started\nID:{game.id}\nPlayers:\n{stringPlayers}")

bot.run(TOKEN)