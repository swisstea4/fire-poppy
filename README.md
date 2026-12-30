# Fire Poppy
A discord bot for playing hanabi (the card game) in your discord server.
![screenshot](screenshot.png)
## How to use
Invite the bot to your server: https://discord.com/oauth2/authorize?client_id=1581329189959766048&permissions=274878188544&integration_type=0&scope=bot+applications.commands

## Commands
- `/challenge` - challenge someone to a new game
- `/accept` - accept a challenge to play
- `/status` - see the current state of a game
- `/fireworks` - see the current fireworks in a game
- `/clues` - see the clues other people have given you
- `/cards` - see everyone's cards in a game
- `/discards` - see the current discard pile of a game

## Run locally
### Prerequisites
- Python 3.8 or higher
- A discord bot token

### Install files
- Open this github repository (https://github.com/swisstea4/fire-poppy)
- Click on **Code**
- Select **Download ZIP**
- Extract the ZIP file into a folder
### Install dependencies
- Open a terminal in the project folder.
- Run:
```
pip install -r requirements.txt
```
### Add discord token
- Create a file named `.env` in the root directory of the project.
- Add the following:
```
DISCORD_TOKEN=your_bot_token_here
```
- Replace your_bot_token_here with your own discord bot token.
### Run
- run:
```
python main.py
```