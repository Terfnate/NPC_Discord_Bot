# cogs/commands/datasets.py
import discord
from discord.ext import commands
from discord import app_commands
import requests
import re
from config import OPEN_DATA_API_BASE_URL # Still imported but not used by this command

class DatasetsCommands(commands.Cog):
    """
    A Cog for Discord commands related to listing datasets from the Qatar Open Data Soft portal.
    This cog is intended to be located at cogs/commands/datasets.py.
    """
    def __init__(self, bot):
        self.bot = bot

    # The _strip_html_tags function is no longer needed for this simplified command,
    # but I will keep it commented out for reference in case future commands require it.
    # def _strip_html_tags(self, text):
    #     """Removes HTML tags from a string."""
    #     if not isinstance(text, str):
    #         return text
    #     clean = re.compile('<.*?>')
    #     return re.sub(clean, '', text)

    @app_commands.command(name='datasets', description='Takes you to the main Qatar Open Data catalog page.')
    async def datasets_slash(self, interaction: discord.Interaction):
        """
        Provides a creative message and a direct link to the Qatar Open Data catalog.
        """
        catalog_url = "https://qatar.opendatasoft.com/explore"
        
        embed = discord.Embed(
            title="✨ Explore Qatar's Open Data Catalog! ✨",
            description=(
                "Dive into a world of information! Click the link below to visit the official Qatar Open Data portal "
                "and explore a vast collection of datasets on various topics, from imports to economic activities and more."
            ),
            url=catalog_url, # Makes the title a clickable link
            color=discord.Color.from_rgb(0, 150, 255) # A nice blue color
        )
        embed.add_field(
            name="🔗 Direct Link to Catalog",
            value=f"[Click Here to Explore]({catalog_url})",
            inline=False
        )
        embed.set_footer(text="Happy data exploring!")
        
        await interaction.response.send_message(embed=embed, ephemeral=False)

