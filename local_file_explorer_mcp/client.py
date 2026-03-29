import asyncio
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


async def run_agent():
    server = StdioServerParameters(
        command="python",
        args=["server.py"],
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            while True:
                user = input("You: ")

                if user.lower() == "q":
                    break

                if "list" in user:
                    result = await session.call_tool(
                        "list_files", {"path": "."}
                    )

                elif "open" in user:
                    filename = user.replace("open", "").strip()
                    result = await session.call_tool(
                        "read_file", {"file_path": filename}
                    )
                elif "search" in user:
                    keyword = user.replace("search","").strip()
                    result = await session.call_tool(
                        "search_files",
                        {"keyword":keyword,"path":"."}
                    )
                elif user.startswith("search text"):
                    keyword = user.replace("search.text","").strip()
                    result = await session.call_tool(
                        "search_in_files",
                        {"keyword":keyword,"path":"."}
                    )

                else:
                    result = "Unknown command"

                print("Bot:", result)


if __name__ == "__main__":
    asyncio.run(run_agent())