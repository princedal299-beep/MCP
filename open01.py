# import asyncio
# import json
# import os
# import sys
# from pathlib import Path

# from dotenv import load_dotenv
# from openai import OpenAI

# from config import config
# from mcp_use import MCPClient
# from mcp_use.agents.adapters import OpenAIMCPAdapter

# ROOT_DIR = Path(__file__).resolve().parent
# load_dotenv(ROOT_DIR / ".env")


# async def main():
#     mcp_config = {
#         "mcpServers": {}
#     }

#     for name, server in config.get("mcpServers", {}).items():
#         script_path = server["args"][0]
#         mcp_config["mcpServers"][name] = {
#             "command": sys.executable,
#             "args": [script_path],
#             "env": server.get("env", {}),
#         }

#     try:
#         client = MCPClient(config=mcp_config)

#         adapter = OpenAIMCPAdapter()
#         await adapter.create_all(client)

#         openai_tools = adapter.tools + adapter.resources + adapter.prompts

#         openai = OpenAI(
#             base_url="https://api.groq.com/openai/v1",
#             api_key=os.getenv("GROQ_API_KEY"),
#         )
#         messages = [
#             {
#                 "role": "user",
#                 "content": "Use the available MCP servers to help with the user's request.",
#             }
#         ]
#         response = openai.chat.completions.create(
#             model="llama-3.3-70b-versatile",
#             messages=messages,
#             tools=openai_tools,
#             tool_choice="auto",
#         )

#         response_message = response.choices[0].message
#         messages.append(response_message)
#         if not response_message.tool_calls:
#             print("No tool call requested by the model")
#             print(response_message.content)
#             return

#         for tool_call in response_message.tool_calls:
#             function_name = tool_call.function.name
#             arguments = json.loads(tool_call.function.arguments or "{}")

#             executor = adapter.tool_executors.get(function_name)

#             if not executor:
#                 print(f"Error: Unknown tool '{function_name}' requested by model.")
#                 content = f"Error: Tool '{function_name}' not found."
#             else:
#                 try:
#                     print(f"Executing tool: {function_name}({arguments})")
#                     tool_result = await executor(**arguments)
#                     content = adapter.parse_result(tool_result)
#                 except Exception as exc:
#                     print(f"An unexpected error occurred while executing tool {function_name}: {exc}")
#                     content = f"Error executing tool: {exc}"

#             messages.append(
#                 {
#                     "tool_call_id": tool_call.id,
#                     "role": "tool",
#                     "name": function_name,
#                     "content": content,
#                 }
#             )

#         second_response = openai.chat.completions.create(
#             model="llama-3.3-70b-versatile",
#             messages=messages,
#             tools=openai_tools,
#             tool_choice="auto",
#         )
#         final_message = second_response.choices[0].message
#         print("\n--- Final response from the model ---")
#         print(final_message.content)

#     except Exception as exc:
#         print(f"Error: {exc}")


# if __name__ == "__main__":
#     asyncio.run(main())