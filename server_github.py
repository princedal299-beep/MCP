from mcp.server import MCPServer
from github_api import get_repositories

mcp = MCPServer("GitHub MCP")


@mcp.tool()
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


if __name__ == "__main__":
    mcp.run()