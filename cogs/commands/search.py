# cogs/commands/search.py
import discord
from discord.ext import commands
from discord import app_commands, ui # Import ui for interactive components
import requests
import re
from config import OPEN_DATA_API_BASE_URL

# Define how many results per page
RESULTS_PER_PAGE = 5

class PaginatorView(ui.View):
    """
    A View for handling pagination of search results.
    """
    def __init__(self, cog_instance, keyword: str, total_results: int, initial_offset: int = 0):
        super().__init__(timeout=300) # Timeout after 5 minutes of inactivity
        self.cog = cog_instance
        self.keyword = keyword
        self.total_results = total_results
        self.current_offset = initial_offset
        self.update_buttons()

    def update_buttons(self):
        """Enable/disable buttons based on current page."""
        # Disable 'Previous' if on the first page
        self.children[0].disabled = self.current_offset == 0
        # Disable 'Next' if on the last page
        self.children[1].disabled = (self.current_offset + RESULTS_PER_PAGE) >= self.total_results

    @ui.button(label="⬅️ Previous Page", style=discord.ButtonStyle.blurple)
    async def previous_button(self, interaction: discord.Interaction, button: ui.Button):
        self.current_offset = max(0, self.current_offset - RESULTS_PER_PAGE)
        self.update_buttons()
        await self.cog._send_search_results_embed(interaction, self.keyword, self.current_offset, self.total_results, self)
        await interaction.response.defer() # Acknowledge the interaction

    @ui.button(label="Next Page ➡️", style=discord.ButtonStyle.blurple)
    async def next_button(self, interaction: discord.Interaction, button: ui.Button):
        self.current_offset = min(self.total_results - RESULTS_PER_PAGE, self.current_offset + RESULTS_PER_PAGE)
        self.update_buttons()
        await self.cog._send_search_results_embed(interaction, self.keyword, self.current_offset, self.total_results, self)
        await interaction.response.defer() # Acknowledge the interaction

    async def on_timeout(self):
        """Disable all buttons when the view times out."""
        for item in self.children:
            item.disabled = True
        # If the original message is available, edit it to reflect timeout
        if hasattr(self, 'message'):
            await self.message.edit(view=self)


class SearchCommands(commands.Cog):
    """
    A Cog for Discord commands related to searching datasets from the Qatar Open Data Soft portal.
    This cog is intended to be located at cogs/commands/search.py.
    """
    def __init__(self, bot):
        self.bot = bot

    def _strip_html_tags(self, text):
        """Removes HTML tags from a string."""
        if not isinstance(text, str):
            return text
        clean = re.compile('<.*?>')
        return re.sub(clean, '', text)

    async def _fetch_search_data(self, keyword: str, offset: int = 0):
        """
        Fetches search data from the API based on keyword and offset.
        Returns total_count and a list of datasets.
        """
        base = OPEN_DATA_API_BASE_URL
        params = {
            "where": f"title like '%{keyword}%'",
            "select": "dataset_id,title",
            "limit": RESULTS_PER_PAGE, # Fetch only what's needed for the current page
            "offset": offset # Start fetching from this offset
        }
        response = requests.get(base, params=params)
        response.raise_for_status()
        data = response.json()
        return data.get('total_count', 0), data.get('results', [])

    async def _send_search_results_embed(self, interaction: discord.Interaction, keyword: str, offset: int, total_results: int, view: PaginatorView):
        """
        Constructs and sends/edits the search results embed.
        """
        _, datasets = await self._fetch_search_data(keyword, offset)

        if datasets:
            embed = discord.Embed(
                title=f"🔍 Dataset Search Results for '{keyword}'",
                description=(
                    f"Found **{total_results}** relevant datasets in titles "
                    f"(showing results {offset + 1}-{min(offset + RESULTS_PER_PAGE, total_results)}):"
                ),
                color=discord.Color.green()
            )
            for i, dataset in enumerate(datasets):
                title = dataset.get('title', 'No Title Available')
                description = "Description not available with this search query." 
                dataset_id = dataset.get('dataset_id', 'N/A')
                dataset_url = f"https://qatar.opendatasoft.com/explore/dataset/{dataset_id}/information/"

                embed.add_field(
                    name=f"{offset + i + 1}. {title}",
                    value=f"{description}\n[View Dataset]({dataset_url})",
                    inline=False
                )
        else:
            embed = discord.Embed(
                title=f"🔍 Dataset Search Results for '{keyword}'",
                description=f"No datasets found with '{keyword}' in their titles at this page.",
                color=discord.Color.red()
            )
        
        # Edit the original message if it exists, otherwise send a new one
        if interaction.response.is_done():
            # If interaction has already been responded to (e.g., from button click), use edit_original_response
            message = await interaction.edit_original_response(embed=embed, view=view)
            view.message = message # Store message for on_timeout
        else:
            # First response to the slash command
            message = await interaction.response.send_message(embed=embed, view=view, ephemeral=False)
            view.message = message # Store message for on_timeout


    @app_commands.command(name='search', description='Searches for datasets with the keyword in their title (partial match).')
    @app_commands.describe(keyword='The keyword to search for in dataset titles.')
    async def search_slash(self, interaction: discord.Interaction, keyword: str):
        """
        Searches for datasets on the Qatar Open Data Soft portal where the title contains the keyword.
        """
        # Immediately defer the interaction to indicate processing
        await interaction.response.defer(ephemeral=False)

        total_count, _ = await self._fetch_search_data(keyword, 0) # Fetch total count first

        if total_count > 0:
            view = PaginatorView(self, keyword, total_count, 0)
            await self._send_search_results_embed(interaction, keyword, 0, total_count, view)
        else:
            await interaction.followup.send(f"No datasets found with '{keyword}' in their titles.")

