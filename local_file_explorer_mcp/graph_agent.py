import asyncio
from typing import TypedDict
from langgraph.graph import StateGraph, END
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

class AgentState(TypedDict):
    query: str
    action: str
    result: str
def router(state: AgentState):
    query = state["query"].lower()
    if query.startswith("list"):
        action = "list"
    elif query.startswith("open"):
        action = "open"
    elif query.startswith("search text"):
        action = "search_text"
    elif query.startswith("search"):
        action = "search"
    else:
        action = "unknown"
    return {"action":action}
async def mcp_tool_node(state: AgentState):
    query = state["query"]
    action = state["action"]
    server = StdioServerParameters(
        command="python",
        args=["server.py"],
    )
    async with stdio_client(server) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            if action =="list":
                result = await session.call_tool(
                    "list_files",{"path":"."}
                )
            elif action == "open":
                filename = query.replace("open","").strip()
                result = await session.call_tool(
                    "read_file",{"file_path":filename}
                )
            elif action =="search":
                keyword = query.replace("search","").strip()
                result = await session.call_tool(
                    "search_in_files",
                    {"keyword":keyword,"path":"."}
                )
            else:
                return {"result":"Unknown command"}
            if hasattr(result,"content") and result.content:
                text = [c.text for c in result.content]
                return {"result":str(result)}
            
workflow = StateGraph(AgentState)
workflow.add_node("router",router)
workflow.add_node("tool",mcp_tool_node)
workflow.set_entry_point("router")
workflow.add_edge("router","tool")
workflow.add_edge("tool",END)
app = workflow.compile()

async def main():
    state = {"query":""}
    while True:
        user = input("You: ")
        if user == "q":
            break
        state["query"] = user
        state = await app.ainvoke(state)
        print("Bot:",state["result"])
if __name__ == "__main__":
    asyncio.run(main())