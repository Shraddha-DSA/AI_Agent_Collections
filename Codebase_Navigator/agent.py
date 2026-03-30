import asyncio
from json import tool
from typing import TypedDict
from langgraph.graph import StateGraph, END
from mcp import ClientSession
from mcp.client.stdio import stdio_client,StdioServerParameters

class State(TypedDict):
    query: str
    action: str
    result: str
def router(state: State):
    query = state["query"].lower().strip()
    if query.startswith("list"):
        return {"action":"list"}
    elif query.startswith("open"):
        return {"action":"open"}
    elif query.startswith("tree"):
        return {"action":"tree"}
    elif query.startswith("find"):
        return {"action":"search"}
    return {"action":"unknown"}
async def tool_node(state: State):
    query = state["query"]
    action = state["action"]
    server = StdioServerParameters(
        command="python",
        args=["server.py"],
    )
    async with stdio_client(server) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            if action=="list":
                result = await session.call_tool(
                    "list_files",{"path":"."}
                )
            elif action=="open":
                file = query.replace("open","").strip()
                result = await session.call_tool(
                    "read_file",{"file_path":file}
                )
            elif action=="search":
                keyword = query.replace("find","").strip()
                result  = await session.call_tool(
                    "search_in_code",
                    {"keyword":keyword,"path":"."}
                )
            elif action=="tree":
                result = await session.call_tool(
                    "show_tree",{"path":"."}
                )
            else:
                return {"result":"Unknown command"}
            if hasattr(result,"content") and result.content:
                texts = [c.text for c in result.content]
                return {"result":str(texts)}
            return {"result":str(result)}
        
workflow = StateGraph(State)
workflow.add_node("router",router)
workflow.add_node("tool",tool_node)
workflow.set_entry_point("router")
workflow.add_edge("router","tool")
workflow.add_edge("tool",END)
app = workflow.compile()

async def main():
    state = {"query":""}
    while True:
        user = input("You: ")
        if user =="q":
            break
        state["query"] = user
        state = await app.ainvoke(state)
        print("Bot:",state["result"])
if __name__ == "__main__":
    asyncio.run(main())