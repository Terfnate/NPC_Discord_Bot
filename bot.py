# bot.py
import discord
from discord.ext import commands
import os
from config import DISCORD_BOT_TOKEN
# Remove: from cogs.opendata_commands import OpenDataCommands
from cogs.commands.datasets import DatasetsCommands # Import the Datasets cog
from cogs.commands.search import SearchCommands   # Import the Search cog
from cogs.commands.download_guide import DownloadGuideCommands # Import the new Download Guide cog
from cogs.commands.suggest import SuggestCommands # Import the new Suggest cog


# --- Discord Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True 

bot = commands.Bot(command_prefix='!', intents=intents)

# --- Bot Events ---

@bot.event
async def on_ready():
    """
    This event fires when the bot successfully connects to Discord.
    It's a good place to confirm the bot is online and load cogs.
    """
    print(f'Bot is logged in as {bot.user}')
    print('Ready to fetch data from Qatar Open Data Soft!')
    
    # Load the Datasets commands cog
    try:
        await bot.add_cog(DatasetsCommands(bot))
        print("DatasetsCommands cog loaded successfully.")
    except Exception as e:
        print(f"Failed to load DatasetsCommands cog: {e}")

    # Load the Search commands cog
    try:
        await bot.add_cog(SearchCommands(bot))
        print("SearchCommands cog loaded successfully.")
    except Exception as e:
        print(f"Failed to load SearchCommands cog: {e}")

    # Load the new Download Guide commands cog
    try:
        await bot.add_cog(DownloadGuideCommands(bot))
        print("DownloadGuideCommands cog loaded successfully.")
    except Exception as e:
        print(f"Failed to load DownloadGuideCommands cog: {e}")

    # Load the new Suggest commands cog
    try:
        await bot.add_cog(SuggestCommands(bot))
        print("SuggestCommands cog loaded successfully.")
    except Exception as e:
        print(f"Failed to load SuggestCommands cog: {e}")


    # --- Sync slash commands ---
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands globally.")
    except Exception as e:
        print(f"Failed to sync slash commands: {e}")


@bot.event
async def on_command_error(ctx, error):
    """
    This event handles errors that occur when a prefix command is executed.
    """
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("Oops! You're missing some information for that command. "
                       f"Please check the command usage (e.g., `!help {ctx.command}`).")
    elif isinstance(error, commands.CommandNotFound):
        await ctx.send("Sorry, I don't recognize that command. Try `!help` to see available commands.")
    else:
        print(f"An error occurred: {error}")
        await ctx.send("An unexpected error occurred while processing your request. Please try again later.")

# --- Run the Bot ---
if __name__ == '__main__':
    if DISCORD_BOT_TOKEN == 'YOUR_BOT_TOKEN' or not DISCORD_BOT_TOKEN:
        print("WARNING: Please set your Discord bot token in the 'DISCORD_BOT_TOKEN' "
              "environment variable or replace 'YOUR_BOT_TOKEN' in the script.")
        print("The bot will not run without a valid token.")
    else:
        bot.run(DISCORD_BOT_TOKEN)
