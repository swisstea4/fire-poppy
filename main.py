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
async def setup_hook():
    await bot.tree.sync()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')

gameId = 1
class Card:
    def __init__(self, color, number):
        self.color = color
        self.number = str(number)

class Game:
    def __init__(self):
        global gameId
        self.id = gameId
        self.challengeTime = 0
        self.channel = None

        self.deck = []
        self.players = []
        self.interactions = []
        self.pendingPlayers = []
        self.currentPlayer = 0
        self.hands = {}
        self.selfHand = {}
        self.moveDone = False
        self.running = True
        self.lastPlayer = None

        self.clueTokens = 8
        self.fuseTokens = 3

        self.fireworks = {}
        self.discardPile = []

        gameId += 1

        colors = ["red", "yellow", "green", "blue", "white"]
        numbers = ["1", "1", "1", "2", "2", "3", "3", "4", "4", "5"]
        for i in range(5):
            for j in range(10):
                self.deck.append(Card(colors[i], numbers[j]))
        random.shuffle(self.deck)

        for c in colors:
            self.fireworks[c] = 0

    def genFirstPlayer(self):
        self.currentPlayer = random.randint(0, len(self.players)-1)

async def notYourTurn(interaction: discord.Interaction):
    await interaction.response.send_message("It's not your turn.", ephemeral=True)

def cardToEmoji(card):
    emojiIds = [
        "<:blue0:1584913551691219065>",
    "<:blue1:1584873974532284558>",
    "<:blue2:1584874015837659156>",
    "<:blue3:1584874142107439204>",
    "<:blue4:1584874166778200086>",
    "<:blue5:1584874192736751746>",
    "<:blueunknown:1584892598454190121>",
    "<:green0:1584913602958336131>",
    "<:green1:1584874241000742932>",
    "<:green2:1584874269064691824>",
    "<:green3:1584874306460975115>",
    "<:green4:1584874337163280405>",
    "<:green5:1584874364963397664>",
    "<:greenunknown:1584892638035972147>",
    "<:red0:1584913633580949514>",
    "<:red1:1584874397645148231>",
    "<:red2:1584874430260322374>",
    "<:red3:1584874464968052746>",
    "<:red4:1584874495632605204>",
    "<:red5:1584874526234116097>",
    "<:redunknown:1584892673435631706>",
    "<:white0:1584913670671044729>",
    "<:white1:1584874557368696955>",
    "<:white2:1584874586015666176>",
    "<:white3:1584874706019029094>",
    "<:white4:1584874734166999040>",
    "<:white5:1584874759370313748>",
    "<:whiteunknown:1584892762875236492>",
    "<:yellow0:1584913723263422564>",
    "<:yellow1:1584874784255123546>",
    "<:yellow2:1584874814529871992>",
    "<:yellow3:1584874846859432048>",
    "<:yellow4:1584874875280171008>",
    "<:yellow5:1584874905533677709>",
    "<:yellowunknown:1584892796421283963>",
    "<:unknown1:1584889861666509000>",
    "<:unknown2:1584889942297935922>",
    "<:unknown3:1584890072765964452>",
    "<:unknown4:1584890172351184996>",
    "<:unknown5:1584890256514220154>",
    "<:unknownunknown:1584892715185868930>"
    ]
    cardId = "emoji ID could not be found"
    for id in emojiIds:
        idColor = id[2]
        if idColor == card.color[0]:
            start = 2 + len(card.color)
            end = start + len(card.number)
            if id[start:end] == str(card.number):
                cardId = id
                break
    return cardId

async def endGame(game, reason):

    score = 0
    for number in game.fireworks.values():
        score = score+number

    scoreMessage = [None]*26
    for i in range(6):
        scoreMessage[i] = "Better luck next time."
    for i in range(6, 11):
        scoreMessage[i] = "Not bad."
    for i in range(11, 16):
        scoreMessage[i] = "A decent performance."
    for i in range(16, 21):
        scoreMessage[i] = "Excellent!"
    for i in range(21, 25):
        scoreMessage[i] = "Spectacular!"
    scoreMessage[25] = "Perfect!"

    message = f"Game {game.id} is over, because {reason}.\n"

    # message += gameState(game) + '\n'
    message += f'\nYour final score was {score}. {scoreMessage[score]}'

    await game.channel.send(message)
    game.running = False

class ClueInfo(discord.ui.View):
    def __init__(self, currentPlayer, clueTo, game):
        super().__init__(timeout=None)
        self.currentPlayer = currentPlayer
        self.clueTo = clueTo
        self.game = game

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user == self.currentPlayer:
            i = self.game.players.index(interaction.user)
            self.game.interactions[i] = interaction
        return True

    async def giveClue(self, interaction: discord.Interaction, clue):
        clueTo = self.clueTo
        game = self.game
        for i in range(len(game.hands[clueTo])):
            if game.hands[clueTo][i].color == clue:
                game.selfHand[clueTo][i].color = clue
            elif game.hands[clueTo][i].number == clue:
                game.selfHand[clueTo][i].number = clue  

        message = ""
        for card in game.selfHand[clueTo]:
            message += cardToEmoji(card) + ' '
        await interaction.response.edit_message(content=f"{self.currentPlayer.mention} clued {self.clueTo.mention} with {clue}. {self.clueTo.mention} now knows:\n{message}", view=None)
        await sendGameState(game)
        game.moveDone = True

    @discord.ui.button(label="1", row=0, style=discord.ButtonStyle.secondary)
    async def one(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "1")
    @discord.ui.button(label="2", row=0, style=discord.ButtonStyle.secondary)
    async def two(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "2")
    @discord.ui.button(label="3", row=0, style=discord.ButtonStyle.secondary)
    async def three(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "3")
    @discord.ui.button(label="4", row=0, style=discord.ButtonStyle.secondary)
    async def four(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "4")
    @discord.ui.button(label="5", row=0, style=discord.ButtonStyle.secondary)
    async def five(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "5")
    @discord.ui.button(label="🟥Red", row=1, style=discord.ButtonStyle.secondary)
    async def red(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "red")
    @discord.ui.button(label="🟨Yellow", row=1, style=discord.ButtonStyle.secondary)
    async def yellow(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "yellow")
    @discord.ui.button(label="🟩Green", row=1, style=discord.ButtonStyle.secondary)
    async def green(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "green")
    @discord.ui.button(label="🟦Blue", row=1, style=discord.ButtonStyle.secondary)
    async def blue(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "blue")
    @discord.ui.button(label="⬜White", row=1, style=discord.ButtonStyle.secondary)
    async def white(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await self.giveClue(interaction, "white")

    
class PlayerButton(discord.ui.Button):
    def __init__(self, player, currentPlayer, game):
        super().__init__(label=player.name, style=discord.ButtonStyle.secondary)
        self.player = player
        self.currentPlayer = currentPlayer
        self.game = game

    async def callback(self, interaction: discord.Interaction):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        await interaction.response.edit_message(content=f"Pick a color or a number to clue {self.player.name}:", view=ClueInfo(self.currentPlayer, self.player, self.game))
class CluePlayer(discord.ui.View):
    def __init__(self, currentPlayer, players, game):
        super().__init__(timeout=None)
        self.game = game
        self.currentPlayer = currentPlayer
        for p in players:
            if (p == currentPlayer):
                continue
            self.add_item(PlayerButton(p, currentPlayer, game))

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user == self.currentPlayer:
            i = self.game.players.index(interaction.user)
            self.game.interactions[i] = interaction
        return True

class playCard(discord.ui.View):
    def __init__(self, game):
        super().__init__(timeout=None)
        self.game = game
        self.currentPlayer = game.players[game.currentPlayer]
        for button in self.children[len(game.hands[self.currentPlayer]):]:
            self.remove_item(button)

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user == self.currentPlayer:
            i = self.game.players.index(interaction.user)
            self.game.interactions[i] = interaction
        return True

    async def playACard(self, interaction: discord.Interaction, button: discord.ui.Button, cardId):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        game = self.game
        currentNumber = game.fireworks[game.hands[self.currentPlayer][cardId].color]
        if str(currentNumber+1) == game.hands[self.currentPlayer][cardId].number:
            if currentNumber+1 == 5:
                await interaction.response.edit_message(content=f"{self.currentPlayer.name} played {cardToEmoji(game.hands[self.currentPlayer][cardId])}. That is the correct card and a firework has been completed!", view=None)
                if game.clueTokens < 8: 
                    game.clueTokens += 1
            else:
                await interaction.response.edit_message(content=f"{self.currentPlayer.name} played {cardToEmoji(game.hands[self.currentPlayer][cardId])}. That is the correct card!", view=None)
            game.fireworks[game.hands[self.currentPlayer][cardId].color] += 1
            if list(game.fireworks.values()).count(5) == 5:
                await endGame(game, "all fireworks were completed!")
        else:
            await interaction.response.edit_message(content=f"{self.currentPlayer.name} played {cardToEmoji(game.hands[self.currentPlayer][cardId])}. Unfortunately, that was not the correct card, so it has been discarded. Also, you lost a fuse token :(", view=None)
            game.discardPile.append(game.hands[self.currentPlayer][cardId])
            game.fuseTokens -= 1
            if game.fuseTokens == 0:
                await endGame(game, "The bomb exploded 💥💥💥💥💥")

        if len(game.deck) > 0:
            game.hands[self.currentPlayer][cardId] = game.deck.pop()
            game.selfHand[self.currentPlayer][cardId] = Card('unknown', 'unknown')
            if len(game.deck) == 0:
                game.lastPlayer = self.currentPlayer
                await interaction.followup.send(f"Deck has been exhausted. Game will end after one more round, after {game.lastPlayer} plays.")
        else:
            del game.hands[self.currentPlayer][cardId]
            del game.selfHand[self.currentPlayer][cardId]

        game.moveDone = True
        if game.running:
            await sendGameState(game)

    @discord.ui.button(label="1", style=discord.ButtonStyle.secondary)
    async def one(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.playACard(interaction, button, 0)
    @discord.ui.button(label="2", style=discord.ButtonStyle.secondary)
    async def two(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.playACard(interaction, button, 1)
    @discord.ui.button(label="3", style=discord.ButtonStyle.secondary)
    async def three(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.playACard(interaction, button, 2)
    @discord.ui.button(label="4", style=discord.ButtonStyle.secondary)
    async def four(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.playACard(interaction, button, 3)    
    @discord.ui.button(label="5", style=discord.ButtonStyle.secondary)
    async def five(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.playACard(interaction, button, 4)

class discardCard(discord.ui.View):
    def __init__(self, game):
        super().__init__(timeout=None)
        self.game = game
        self.currentPlayer = game.players[game.currentPlayer]
        for button in self.children[len(game.hands[self.currentPlayer]):]:
            self.remove_item(button)

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user == self.currentPlayer:
            i = self.game.players.index(interaction.user)
            self.game.interactions[i] = interaction
        return True

    async def discardACard(self, interaction: discord.Interaction, button: discord.ui.Button, cardId):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        game = self.game
        await interaction.response.edit_message(content=f"{self.currentPlayer.name} discarded {cardToEmoji(game.hands[self.currentPlayer][cardId])}.", view=None)
        game.discardPile.append(game.hands[self.currentPlayer][cardId])
        if len(game.deck) > 0:
            game.hands[self.currentPlayer][cardId] = game.deck.pop()
            game.selfHand[self.currentPlayer][cardId] = Card('unknown', 'unknown')
            if len(game.deck) == 0:
                game.lastPlayer = self.currentPlayer
                await interaction.followup.send(f"Deck has been exhausted. Game will end after one more round, after {game.lastPlayer} plays.")
        else:
            del game.hands[self.currentPlayer][cardId]
            del game.selfHand[self.currentPlayer][cardId]
        if game.clueTokens < 8:
            game.clueTokens += 1
        game.moveDone = True

        if game.running:
            await sendGameState(game)

    @discord.ui.button(label="1", style=discord.ButtonStyle.secondary)
    async def one(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.discardACard(interaction, button, 0)

    @discord.ui.button(label="2", style=discord.ButtonStyle.secondary)
    async def two(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.discardACard(interaction, button, 1)

    @discord.ui.button(label="3", style=discord.ButtonStyle.secondary)
    async def three(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.discardACard(interaction, button, 2)

    @discord.ui.button(label="4", style=discord.ButtonStyle.secondary)
    async def four(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.discardACard(interaction, button, 3)

    @discord.ui.button(label="5", style=discord.ButtonStyle.secondary)
    async def five(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.discardACard(interaction, button, 4)

class Move(discord.ui.View):
    def __init__(self, currentPlayer, players, game):
        super().__init__(timeout=None)
        self.currentPlayer = currentPlayer
        self.players = players
        self.game = game
    
    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user == self.currentPlayer:
            i = self.game.players.index(interaction.user)
            self.game.interactions[i] = interaction
        return True

    @discord.ui.button(label="Clue", style=discord.ButtonStyle.secondary)
    async def clue(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        if self.game.clueTokens == 0:
            await interaction.response.send_message("No clue tokens left. Choose a different move.")
            return
        self.game.clueTokens -= 1
        await interaction.response.edit_message(content="Pick the player you want to clue:", view=CluePlayer(self.currentPlayer, self.players, self.game))
    @discord.ui.button(label="Play", style=discord.ButtonStyle.secondary)
    async def play(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        message = ""
        for card in self.game.selfHand[self.currentPlayer]:
            message += cardToEmoji(card) + ' '
        await interaction.response.edit_message(content=f"Pick a card to play:\n{message}", view=playCard(self.game))
    @discord.ui.button(label="Discard", style=discord.ButtonStyle.secondary)
    async def discard(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.currentPlayer:
            await notYourTurn(interaction)
            return
        if self.game.clueTokens == 8:
            await interaction.response.send_message("You cannot discard a card right now because you have 8 clue tokens.\n")
            return
        message = ""
        for card in self.game.selfHand[self.currentPlayer]:
            message += cardToEmoji(card) + ' '
        await interaction.response.edit_message(content=f"Pick a card to discard:\n{message}", view=discardCard(self.game))

def embedGameState(game, player=None):
    desc = f"# Game {game.id}\n"
    if player is not None:
        desc = f"# {player.name}'s Game {game.id}\n"

    desc += "##  Table:\n"
    for color, number in game.fireworks.items():
        card = Card(color, str(number))
        desc += cardToEmoji(card) + " "

    desc += "\n"

    if player in game.players:
        desc += "## Your cards:\n"
        for card in game.selfHand[player]:
            desc += cardToEmoji(card) + " "
        desc += '\n'

    for p in game.players:
        if p == player:
            continue
        desc += f"## {p.name}'s cards:\n"
        for card in game.hands[p]:
            desc += cardToEmoji(card) + " "
        desc += "\n"

    desc += "## Tokens:\n"
    for i in range(game.clueTokens):
        desc += "<:cluetoken:1584907838067581058> "
    desc += "\n"
    for i in range(game.fuseTokens):
        desc += "💣 "
    desc += "\n"

    class discardButton(discord.ui.View):
        @discord.ui.button(label="Discard Pile", style=discord.ButtonStyle.secondary)
        async def discardpile(self, interaction: discord.Interaction, button: discord.Button):
            if len(game.discardPile) == 0:
                await interaction.response.send_message("No card has been discarded yet.", ephemeral=True)
                return
            discardPile = ""
            for card in game.discardPile:
                discardPile += cardToEmoji(card) + '\n'
            await interaction.response.send_message(discardPile, ephemeral=True)

    length = len(game.discardPile)
    if length > 0:
        desc += "## Discard pile:\n"
        for i in range(length-1, max(-1, length-5), -1):
            desc += cardToEmoji(game.discardPile[i]) + " "
    else:
        desc += "\n_no card has been discarded yet._"

    embed = discord.Embed(
        description=desc
    )
    return embed, discardButton(timeout=None)

async def sendGameState(game, interaction=None):
    if interaction is None:
        couldNotSend = []
        for i in range(len(game.players)):
            player = game.players[i]
            interaction = game.interactions[i]
            embed, discardButton = embedGameState(game, player)
            try:
                await interaction.followup.send(embed=embed, view=discardButton, ephemeral=True)
            except discord.HTTPException:
                couldNotSend.append(player.mention)
        if len(couldNotSend) > 0:
            message = ", ".join(couldNotSend)
            message += f", your interaction has expired. Please run `/status {game.id}` to see the up-to-date game."
            await game.channel.send(message)
    else:
        embed, discardButton = embedGameState(game, interaction.user)
        await interaction.response.send_message(embed=embed, view=discardButton, ephemeral=True)


async def startGame(game):
    stringPlayers = '\n'.join(f'- {p.name}' for p in game.players)
    await game.channel.send(f'# Game {game.id} is starting!\n## Players:\n{stringPlayers}')
    
    game.genFirstPlayer()

    if len(game.players) <= 3:
        for p in game.players:
            game.hands[p] = []
            game.selfHand[p] = []
            for i in range(5):
                game.hands[p].append(game.deck.pop())
                game.selfHand[p].append(Card('unknown', 'unknown'))
    else:
        for p in game.players:
            game.hands[p] = []
            game.selfHand[p] = []
            for i in range(4):
                game.hands[p].append(game.deck.pop())
                game.selfHand[p].append(Card('unknown', 'unknown'))

    await sendGameState(game)

    while game.running:
        currentPlayer = game.players[game.currentPlayer]
        await game.channel.send(f"It's {currentPlayer.name}'s turn! Pick one:", view=Move(currentPlayer, game.players, game))
        isFinalTurn = (currentPlayer == game.lastPlayer)

        while not game.moveDone:
            await asyncio.sleep(0.5)

        if isFinalTurn and game.running:
            await endGame(game, "you ran out of cards.")

        game.moveDone = False
        game.currentPlayer += 1
        game.currentPlayer %= len(game.players)

allGames = []
@bot.tree.command(name="challenge", description="Start a new Hanabi game")
async def challenge(interaction: discord.Interaction, player1: discord.Member, player2: Optional[discord.Member] = None, player3: Optional[discord.Member] = None, player4: Optional[discord.Member] = None):
    game = Game()
    game.players = [interaction.user]
    game.interactions = [interaction]
    game.pendingPlayers = [player1]
    game.channel = interaction.channel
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
    allGames.append(game)
    await interaction.response.send_message(f'{interaction.user.mention} is challenging {mentionPlayers} to a game of Hanabi!\n Reply with **/accept {game.id}**  to join the game, or ignore this to decline the invitation.')
    while time.time() < game.challengeTime + 60 and len(game.players) < len(game.pendingPlayers)+1:
        await asyncio.sleep(1)
    if len(game.players) == 1:
        allGames.remove(game)
        await interaction.followup.send(f'No one accepted your challenge :(')
        return
    await startGame(game)

@bot.tree.command(name="accept", description="Accept a challenge")
async def accept(interaction: discord.Interaction, id: int):
    game = next((p for p in allGames if p.id == id), None)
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

@bot.tree.command(name="status", description="Show the status of an ongoing game")
async def status(interaction: discord.Interaction, id: int):
    game = next((p for p in allGames if p.id == id), None)
    if game is None:
        await interaction.response.send_message(f"Game {id} not found. Please try again.", ephemeral=True)
        return
    if not game.hands:
        await interaction.response.send_message(f"Game {id} hasn't started yet.", ephemeral=True)
        return
    if interaction.user in game.players:
        i = game.players.index(interaction.user)
        game.interactions[i] = interaction
    await sendGameState(game, interaction)

@bot.tree.command(name="fireworks", description="See the current fireworks")
async def fireworks(interaction: discord.Interaction, id: int):
    game = next((p for p in allGames if p.id == id), None)
    if game is None:
        await interaction.response.send_message(f"Game {id} not found. Please try again.", ephemeral=True)
        return
    message = ""
    for color, number in game.fireworks.items():
        card = Card(color, str(number))
        message += cardToEmoji(card) + " "
    await interaction.response.send_message(message, ephemeral=True)

@bot.tree.command(name="clues", description="See what other people have clued you.")
async def clues(interaction: discord.Interaction, id: int):
    game = next((p for p in allGames if p.id == id), None)
    player = interaction.user
    if game is None:
        await interaction.response.send_message(f"Game {id} not found. Please try again.", ephemeral=True)
        return
    if not game.hands:
        await interaction.response.send_message(f"Game {id} hasn't started yet.", ephemeral=True)
        return
    if player not in game.players:
        await interaction.response.send_message(f"You are not playing in game {id}.", ephemeral=True)
        return

    message = ""
    for card in game.selfHand[player]:
        message += cardToEmoji(card) + " "
    await interaction.response.send_message(message, ephemeral=True)

@bot.tree.command(name="cards", description="See all the cards on the table")
async def cards(interaction: discord.Interaction, id: int):
    game = next((p for p in allGames if p.id == id), None)
    player = interaction.user
    if game is None:
        await interaction.response.send_message(f"Game {id} not found. Please try again.", ephemeral=True)
        return
    if not game.hands:
        await interaction.response.send_message(f"Game {id} hasn't started yet.", ephemeral=True)
        return
    message = ""
    if player in game.players:
        message += "## Your cards:\n"
        for card in game.selfHand[player]:
            message += cardToEmoji(card) + " "
        message += '\n'

    for p in game.players:
        if p == player:
            continue
        message += f"## {p.name}'s cards:\n"
        for card in game.hands[p]:
            message += cardToEmoji(card) + " "
        message += '\n'
    await interaction.response.send_message(message, ephemeral=True)

@bot.tree.command(name="discards", description="See the discard pile")
async def discards(interaction: discord.Interaction, id: int):
    game = next((p for p in allGames if p.id == id), None)
    if game is None:
        await interaction.response.send_message(f"Game {id} not found. Please try again.", ephemeral=True)
        return
    if not game.hands:
        await interaction.response.send_message(f"Game {id} hasn't started yet.", ephemeral=True)
        return
    if len(game.discardPile) == 0:
        await interaction.response.send_message("No card has been discarded yet.", ephemeral=True)
        return
    message = ""
    for card in game.discardPile:
        message += cardToEmoji(card)
    await interaction.response.send_message(message, ephemeral=True)

@bot.tree.command(name="help", description="Learn how to play Hanabi")
async def help(interaction: discord.Interaction):
    desc = "# Hanabi 花火\n"
    desc += "## Contents\n"
    desc += "### Cards\n"
    desc += "There are 5 suits: blue, green, red, white and yellow.\nEach suit has 10 cards: Three 1's, two 2's, two 3's, two 4's, and one 5.\n"
    desc += "### Tokens\n"
    desc += "There are 8 clue tokens (<:cluetoken:1584907838067581058>), and 3 fuse tokens (💣)\n"
    desc += "## Summary\n"
    desc += "Hanabi is a cooperative game, i.e. a game where the players do not play against each other but work together towards a common goal: building all five color firework sequences from 1 to 5 in the correct order.\n\n"
    desc += "The catch? You cannot look at your own cards. Everyone else can see your cards, but you can only see the cards of the other players.\n"
    desc += "## How to Play\n"
    desc += "The 50 cards are shuffled and distributed to all players. If there are <= 3 players, each player gets 5 cards. If there are more players, each player gets 4 cards.\n\n"
    desc += "Each player can see everyone's cards but their own.\n\n"
    desc += "A player is chosen at random to start the game. On your turn, you can do exactly one of the following:\n"
    desc += "### Give a clue\nYou can spend one clue token to give another player information about their cards.\n\nA clue must be about one color or one number. When you clue someone, they get to know all the cards they have of that color or number.\n"
    desc += "### Play a card\nChoose one card from your hand to play.\n\nA card can be played if it continues it's color's firework sequence in order: 1 → 2 → 3 → 4 → 5.\nFor example, if the blue sequence currently ends at 2, the next blue card played must be a 3.\n\nIf the card is played correctly, it becomes a part of the sequence. Otherwise, if you play a card that cannot continue the sequence, it is discarded and one fuse token is lost.\n\nAlso, if a firework is completed (i.e. you play a 5), you get a clue token back.\n\nAfter playing a card, a new card is drawn from the deck and added to your hand.\n"
    desc += "### Discard a card\nChoose one card from your hand to discard.\n\nA new card is drawn from the deck and added to your hand.\n\nDiscarding a card gives a clue token back, up to a maximum of 8.\n"
    desc += "## Ending the game\n"
    desc += "The game can end in three ways:\n"
    desc += "### All five fireworks are completed\nIf all five colors reach 5, everyone wins!\n"
    desc += "### All three fuse tokens are lost\nIf the third fuse token is lost, everyone loses.\n"
    desc += "### The deck runs out\nWhen the last card is drawn, players continue taking turns until each player has had one final turn.\n"
    desc += "## Score\n"
    desc += "To calculate the score of a game, count the highest number reached in each firework and add them together.\n"
    desc += "## Commands\n"
    desc += "`/challenge` - challenge someone to a new game\n"
    desc += "`/accept` - accept a challenge to play\n"
    desc += "`/status` - see the current state of a game\n"
    desc += "`/fireworks` - see the current fireworks in a game\n"
    desc += "`/clues` - see the clues other people have given you\n"
    desc += "`/cards` - see everyone's cards in a game\n"
    desc += "`/discards` - see the current discard pile of a game"
    embed = discord.Embed(
        description=desc,
        color=0xfdcb58
    )
    embed.set_thumbnail(url="https://cdn.discordapp.com/avatars/1581329189959766048/9d1b16d6e9a13fa90ba3d806e8848718.webp?size=1280")
    await interaction.response.send_message(embed=embed)

bot.run(TOKEN)