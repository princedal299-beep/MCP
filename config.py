import os

from dotenv import load_dotenv

load_dotenv()

config = {
    "mcpServers": {

        "weather": {
            "command": "python",
            "args": [
                r"C:\Users\Prince Dal\Desktop\chatbot\MCP\Weather_api.py"
            ],
            "env": {
                "WEATHER_API_KEY": os.getenv("WEATHER_API_KEY")
            }
        },

        "filesystem": {
            "command": "python",
            "args": [
                r"C:\Users\Prince Dal\Desktop\chatbot\MCP\file_system.py"
            ],
            "env": {
                "FILESYSTEM_API_KEY": os.getenv("FILESYSTEM_API_KEY")
            }
        },

        "database": {
            "command": "python",
            "args": [
                r"C:\Users\Prince Dal\Desktop\chatbot\MCP\server_dbex.py"
            ],
            "env": {
                "SERVER_API_KEY": os.getenv("SERVER_API_KEY")
            }
        },

        "github": {
            "command": "python",
            "args": [
                r"C:\Users\Prince Dal\Desktop\chatbot\MCP\server_github.py"
            ],
            "env": {
                "GITHUB_TOKEN": os.getenv("GITHUB_TOKEN")
            }
        }

    }
}