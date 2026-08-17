import asyncio

from dotenv import load_dotenv

from open_ai import main as run_openai_integration

load_dotenv()


async def main() -> None:
    print("Starting chatbot with the OpenAI ...\n")
    await run_openai_integration()


if __name__ == "__main__":
    asyncio.run(main())