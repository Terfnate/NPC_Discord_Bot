# cogs/commands/suggest.py
import discord
from discord.ext import commands
from discord import app_commands
import requests
import json
import re
from config import OPEN_DATA_API_BASE_URL
from config import GEMINI_API_KEY # Import the Gemini API key

def fetch_llm_response(prompt):
    """
    Calls a free large language model (LLM) API to generate a structured JSON response.
    """
    api_key = GEMINI_API_KEY
    if not api_key:
        print("ERROR: GEMINI_API_KEY not found in config.py. Cannot generate project idea.")
        return {"error": "Sorry, I cannot generate a project idea at this time. The required API key is missing."}

    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={api_key}"
    
    payload = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }],
        "tools": [{"google_search": {}}],
        "systemInstruction": {
            "parts": [{
                "text": "Act as a world-class data analyst and project manager. Your goal is to generate a creative and actionable data project idea."
            }]
        }
    }

    try:
        response = requests.post(
            url=api_url,
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload)
        )
        response.raise_for_status()
        
        result = response.json()
        
        if (
            result and
            'candidates' in result and
            len(result['candidates']) > 0 and
            'content' in result['candidates'][0] and
            'parts' in result['candidates'][0]['content'] and
            len(result['candidates'][0]['content']['parts']) > 0
        ):
            json_text = result['candidates'][0]['content']['parts'][0]['text']
            
            # Find the first and last curly braces to extract the JSON object
            start_index = json_text.find('{')
            end_index = json_text.rfind('}')
            if start_index != -1 and end_index != -1 and end_index > start_index:
                json_string = json_text[start_index:end_index + 1]
                return json.loads(json_string)
            else:
                return {"error": "The LLM response did not contain a valid JSON object."}

        else:
            return {"error": "Could not generate a project idea. The API response was empty or malformed."}

    except requests.exceptions.RequestException as e:
        print(f"An error occurred while communicating with the LLM API: {e}")
        return {"error": f"An error occurred while communicating with the LLM API: {e}"}
    except json.JSONDecodeError as e:
        print(f"Failed to decode JSON from LLM API: {e}")
        return {"error": "Failed to decode the project idea from the LLM. The response was not valid JSON."}

class SuggestCommands(commands.Cog):
    """
    A Cog for Discord commands that suggest creative projects based on keywords and datasets.
    This cog is intended to be located at cogs/commands/suggest.py.
    """
    def __init__(self, bot):
        self.bot = bot

    def _strip_html_tags(self, text):
        """Removes HTML tags from a string."""
        if not isinstance(text, str):
            return text
        clean = re.compile('<.*?>')
        return re.sub(clean, '', text)

    async def _fetch_relevant_datasets(self, keyword: str):
        """
        Fetches relevant datasets from the API based on a keyword.
        Returns a formatted string of titles and descriptions.
        """
        base = OPEN_DATA_API_BASE_URL
        params = {
            "where": f"title like '%{keyword}%' OR description like '%{keyword}%'",
            "select": "dataset_id,title,description",
            "limit": 5, # Fetch a few top results
        }
        
        try:
            response = requests.get(base, params=params)
            response.raise_for_status()
            data = response.json()
            
            datasets = data.get('results', [])
            if not datasets:
                return "No relevant datasets found."

            formatted_data = "Found datasets:\n"
            for dataset in datasets:
                title = dataset.get('title', 'No Title Available')
                description = self._strip_html_tags(dataset.get('description', 'No Description Available')).strip()
                formatted_data += f"- **Title:** {title}\n  **Description:** {description}\n\n"
            
            return formatted_data
        except requests.exceptions.RequestException as e:
            return f"Error fetching data from the Open Data portal: {e}"
    
    @app_commands.command(name='suggest', description='Generates a project idea based on a keyword and available datasets.')
    @app_commands.describe(keyword='The keyword to get a project idea for.')
    async def suggest_slash(self, interaction: discord.Interaction, keyword: str):
        """
        Generates a creative project idea for a given keyword using datasets from the Qatar Open Data portal.
        """
        await interaction.response.defer(ephemeral=False, thinking=True)
        
        relevant_datasets_info = await self._fetch_relevant_datasets(keyword)
        
        if "No relevant datasets found." in relevant_datasets_info:
            await interaction.followup.send(f"Sorry, I couldn't find any datasets related to '{keyword}' to generate an idea from.")
            return

        # Modified the prompt to explicitly ask for JSON output.
        prompt = (
            f"Given the keyword '{keyword}' and the following dataset information from the Qatar Open Data portal, "
            f"generate a creative and actionable data project idea in the form of a JSON object with 'idea', 'description', and 'dataset_components' as keys. "
            f"The 'dataset_components' value should be a list of strings representing the dataset titles. "
            f"Only output the JSON object and nothing else. "
            f"Here are the datasets:\n\n{relevant_datasets_info}"
        )
        
        project_idea = fetch_llm_response(prompt)

        if "error" in project_idea:
            await interaction.followup.send(project_idea["error"])
            return

        # Format the response into a structured embed
        components_list = "\n".join([f"- {comp}" for comp in project_idea['dataset_components']])
        description_text = (
            f"**Idea:** {project_idea['idea']}\n\n"
            f"**Description:** {project_idea['description']}\n\n"
            f"**Dataset Components:**\n{components_list}"
        )

        embed = discord.Embed(
            title=f"💡 Project Idea for '{keyword}'",
            description=description_text,
            color=discord.Color.blue()
        )
        embed.set_footer(text="Idea generated using Gemini API and Qatar Open Data.")
        
        await interaction.followup.send(embed=embed)
