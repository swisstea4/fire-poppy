
@bot.tree.command(name="emojiids")
async def emojiids(interaction: discord.Interaction):
    colors = ["blue", "green", "red", "white", "yellow", "unknown"]
    numbers = ["0", "1", "2", "3", "4", "5", "unknown"]
    message = ""
    for color in colors:
        for number in numbers:
            emojiName = color + number
            message += f"\:{emojiName}:\n"
    await interaction.response.send_message(message)
