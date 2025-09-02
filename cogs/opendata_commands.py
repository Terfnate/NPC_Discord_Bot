# cogs/opendata_commands.py
import discord
from discord.ext import commands
from discord import app_commands # Import app_commands for slash commands
import requests
import re # Import the regular expression module
from config import OPEN_DATA_API_BASE_URL

class OpenDataCommands(commands.Cog):
    """
    A Cog for Discord commands that interact with the Qatar Open Data Soft portal.
    """
    def __init__(self, bot):
        self.bot = bot

    def _strip_html_tags(self, text):
        """Removes HTML tags from a string."""
        if not isinstance(text, str):
            return text
        clean = re.compile('<.*?>')
        return re.sub(clean, '', text)

    # --- Commands will be added here ---
    # This section is now empty, ready for new commands.

