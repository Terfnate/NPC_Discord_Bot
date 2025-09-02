# config.py
import os

# Replace 'YOUR_BOT_TOKEN' with your actual Discord bot token.
# It's highly recommended to store your token in an environment variable
# for security.
DISCORD_BOT_TOKEN = os.getenv('DISCORD_BOT_TOKEN', 'MTQxMDQ0ODE2NTIwNzAxNTQ3NA.GMYYGs.1VTzsYjiEl1hARoJBPIsdyYpxvjnyzvNqPnEY4')

# Base URL for the Qatar Open Data Soft API
# This URL is used to fetch a list of datasets from the catalog.
OPEN_DATA_API_BASE_URL = "https://qatar.opendatasoft.com/api/explore/v2.1/catalog/datasets"


GEMINI_API_KEY = "AIzaSyAAtoq0m45vGa1ZnMTkmgKb29GVyK3b9fY"
        