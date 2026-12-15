import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
from game import Game, Card

intents = discord.Intents.default()
intents.message_content = True

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

bot = commands.Bot(command_prefix='!', intents=intents)
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f'Logged in as {bot.user}')

currentGames = []
@bot.tree.command(name="challenge", description="Start a new Hanabi game")
async def challenge(interaction: discord.Interaction):
    game = Game()
    await interaction.response.send_message("Mention all the people you wish to challenge!")
    def check(message):
        return (message.author == interaction.user and message.channel == interaction.channel)
    try:
        message = await bot.wait_for("message", check=check, timeout=60)
        if len(message.mentions) == 0:
            await interaction.followup.send(f"You didn't ping anyone!")
            return
        
        game.players.append(interaction.user)
        game.players.extend(message.mentions)
        currentGames.append(game)

        users = ", ".join(p.mention for p in message.mentions)
        
        await interaction.followup.send(f'{interaction.user.mention} has challenged {users} to a new game!')
    except TimeoutError:
        await interaction.followup.send("Challenge could not be created. Please try again.")


bot.run(TOKEN)