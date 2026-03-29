import asyncio
from typing import TypedDict
from langgraph.graph import StateGraph,END
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.stdio import stdio_client, StdioServerParameters

class State(TypedDict):
    query: str
    action: str
    result: str
def router(state: State):
    query = state["query"].lower()
    if  query.startswith("add note"):
        return {"action":"add"}
    elif query.startswith("search notes"):
        return {"action":"ssearch"}
    elif query.startswith("show notes"):
        return {"action":"show"}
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
            if action =="add":
                text = query.replace("add note","").strip()
                result = await session.call_tool(
                    "add_note",{"text":text}
                )
            if action == "search":
                keyword = query.replace("search notes","").strip()
                result = await session.call_tool(
                    "search_notes_semantic",{"query":keyword}
                )
            elif action=="show":
                result  = await session.call_tool("show_notes",{})
            else:
                return {"result":"Unknown command"}
            if hasattr(result,"content") and result.content:
                texts = [c.text for c in result.content]
                return {"result":str(texts)}
            return {"results":str(result)}
        
workflow = StateGraph(State)
workflow.add_node(router)
workflow.add_node("tool",tool_node)
workflow.set_entry_point("router")
workflow.add_edge("router","tool")
workflow.add_edge("tool",END)
app = workflow.compile()

async def main():
    state = {"query":""}
    while True:
        user = input("You:")
        if user == "q":
            break
        state["query"] = user
        state = await app.ainvoke(state)
        print("Bot:",state["result"])
if __name__ == "__main__":
    asyncio.run(main())