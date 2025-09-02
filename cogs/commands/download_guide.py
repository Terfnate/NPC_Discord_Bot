# cogs/commands/download_guide.py
import discord
from discord.ext import commands
from discord import app_commands
import requests
import re
from config import OPEN_DATA_API_BASE_URL

class DownloadGuideCommands(commands.Cog):
    """
    A Cog for Discord commands that provide guidance on how to download datasets from the Qatar Open Data Soft portal.
    This cog is intended to be located at cogs/commands/download_guide.py.
    """
    def __init__(self, bot):
        self.bot = bot

    def _strip_html_tags(self, text):
        """Removes HTML tags from a string."""
        if not isinstance(text, str):
            return text
        clean = re.compile('<.*?>')
        return re.sub(clean, '', text)

    @app_commands.command(name='download_guide', description='Teaches you how to download datasets from the Qatar Open Data portal.')
    @app_commands.describe(dataset_id='(Optional) Provide a Dataset ID for specific download instructions.')
    async def download_guide_slash(self, interaction: discord.Interaction, dataset_id: str = None):
        """
        Provides instructions and links for downloading datasets from the Qatar Open Data portal.
        """
        base_portal_url = "https://qatar.opendatasoft.com/explore"
        
        embed = discord.Embed(
            title="📥 How to Download Datasets from Qatar Open Data Portal",
            color=discord.Color.from_rgb(34, 139, 34) # Forest Green
        )

        if dataset_id:
            specific_dataset_url = f"{base_portal_url}/dataset/{dataset_id}/information/"
            embed.description = (
                f"To download the dataset with ID **`{dataset_id}`**, follow these steps:\n\n"
                f"1. **Visit the Dataset Page**: Go directly to the dataset's page: [View Dataset]({specific_dataset_url})\n"
                "2. **Find the Export/API Tab**: On the dataset's page, look for an 'Export' or 'API' tab or button.\n"
                "3. **Choose Your Format**: Select your preferred download format (e.g., CSV, JSON, Excel).\n"
                "4. **Download**: Click the download button to get your data!"
            )
            embed.add_field(
                name="🔗 Quick Link to Dataset",
                value=f"[Go to Dataset '{dataset_id}']({specific_dataset_url})",
                inline=False
            )
        else:
            embed.description = (
                "You can download datasets directly from the Qatar Open Data portal. Here's a general guide:\n\n"
                f"1. **Browse or Search**: Use the bot's `/datasets` or `/search` commands, or visit the full catalog: [Qatar Open Data Catalog]({base_portal_url})\n"
                "2. **Select a Dataset**: Click on any dataset that interests you.\n"
                "3. **Find the Export/API Tab**: On the individual dataset's page, look for an 'Export' or 'API' tab/button.\n"
                "4. **Choose Your Format**: Select your desired download format (e.g., CSV, JSON, Excel).\n"
                "5. **Download**: Click to download the data to your device!"
            )
            embed.add_field(
                name="🌐 Visit the Full Catalog",
                value=f"[Explore All Datasets Here]({base_portal_url})",
                inline=False
            )
        
        embed.set_footer(text="Happy data downloading!")
        await interaction.response.send_message(embed=embed, ephemeral=False)

