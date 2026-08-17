import os
from pathlib import Path
from dotenv import load_dotenv
import requests


env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


def get_repositories():
    url = "https://api.github.com/user/repos"

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=10
    )

    if response.status_code != 200:
        raise Exception(
            f"GitHub API Error: {response.status_code}\n{response.text}"
        )

    return response.json()


def list_repositories():
    try:
        repos = get_repositories()
    except Exception as e:
        return f"Error fetching repositories: {e}"

    if not repos:
        return "No repositories found."

    output = []
    for repo in repos:
        output.append(
            f"Repository: {repo['name']} | "
            f"Private: {repo['private']} | "
            f"Language: {repo.get('language', 'Unknown')}"
        )

    return "\n".join(output)