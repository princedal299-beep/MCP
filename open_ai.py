import asyncio
import json
import os
import sys
from pathlib import Path
from contextlib import AsyncExitStack
from dotenv import load_dotenv
from openai import OpenAI
from mcp import Client
from mcp.client.stdio import stdio_client, StdioServerParameters
from config import config

ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")


def build_mcp_params():
    """Dynamically builds official StdioServerParameters for MCP."""
    servers = {}
    for name, server in config.get("mcpServers", {}).items():
        server_env = os.environ.copy()
        if "env" in server and isinstance(server["env"], dict):
            for key, value in server["env"].items():
                if value is not None:
                    server_env[key] = str(value)
            
            
        servers[name] = StdioServerParameters(
            command=sys.executable,
            args=server.get("args", []),
            env=server_env
        )
    return servers


async def main():
    server_params = build_mcp_params()
    
    async with AsyncExitStack() as stack:
        openai_tools = []
        tool_executor_map = {}
        
        print("Initializing the MCP Chatbot...")
        
    
        for server_name, params in server_params.items():
            try:
                client = await stack.enter_async_context(Client(stdio_client(params)))
                tools_result = await client.list_tools()
                
                for tool in tools_result.tools:
                    safe_tool_name = f"{server_name}__{tool.name}"
                    openai_tools.append({
                        "type": "function",
                        "function": {
                            "name": safe_tool_name,
                            "description": tool.description,
                            "parameters": tool.input_schema
                        }
                    })
                    tool_executor_map[safe_tool_name] = {
                        "client": client,
                        "original_name": tool.name
                    }
                print(f" Connected to {server_name} and loaded {len(tools_result.tools)} tools.")
            except Exception as e:
                print(f" Failed to connect to {server_name}: {e}")

        if not openai_tools:
            print("Warning: No tools were loaded from the MCP servers. Exiting.")
            return

        
        openai = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=os.getenv("GROQ_API_KEY"),
        )
        model_name = "llama-3.3-70b-versatile"
        
        
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful assistant with access to Weather, Filesystem, Database, and GitHub tools.\n\n"
                    "STRICT TOOL USAGE RULES:\n"
                    "1. ONLY call a tool if the user's request explicitly requires external action or data.\n"
                    "2. If the user's message is a greeting, general question, or clarification, DO NOT call any tools.\n"
                    "3. FILESYSTEM DIRECTORY RULES:\n"
                    "   - The filesystem root directory is restricted to the local project folder.\n"
                    "   - When listing or reading files, ALWAYS pass '.' or '' for the main folder, or relative subfolder paths.\n"
                    "   - DO NOT use absolute Linux paths like '/home/user/Documents' or '/'.\n"
                    "4. Output clean tool calls without adding conversational commentary inside the function arguments."
                ),
            }
        ]

        print("\n" + "="*50)
        print(" MCP Chatbot Ready! Type 'exit' to quit.")
        print("="*50)

        
        while True:
            try:
                user_input = input("\nYou: ")
                if user_input.strip().lower() in ["exit", "quit"]:
                    
                    break
                if not user_input.strip():
                    continue

                messages.append({"role": "user", "content": user_input})

                
                max_iterations = 3
                iteration_count = 0

                while iteration_count < max_iterations:
                    iteration_count += 1

                    response = openai.chat.completions.create(
                        model=model_name,
                        messages=messages,
                        tools=openai_tools,
                        tool_choice="auto",
                    )

                    response_message = response.choices[0].message
                    
                    messages.append(response_message)

                    if not response_message.tool_calls:
                        if response_message.content:
                            print(f"\nAssistant: {response_message.content}")
                        break

                    for tool_call in response_message.tool_calls:
                        function_name = tool_call.function.name
                        arguments = json.loads(tool_call.function.arguments or "{}")

                        mapping = tool_executor_map.get(function_name)
                        
                        if not mapping:
                            content = f"Error: Tool '{function_name}' not found."
                        else:
                            try:
                                print(f" Executing: {function_name}({arguments})")
                                result = await mapping["client"].call_tool(
                                    mapping["original_name"], 
                                    arguments=arguments
                                )
                                
                                content = ""
                                for item in result.content:
                                    if item.type == "text":
                                        content += item.text + "\n"
                                    else:
                                        content += f"[{item.type} content]\n"
                            except Exception as e:
                                content = f"Error executing tool: {e}"

                        messages.append(
                            {
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "content": str(content).strip(),
                            }
                        )

            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"\nAn error occurred: {e}")


if __name__ == "__main__":
    asyncio.run(main())