from mcp.server import FastMCP
import os

mcp = FastMCP("Codebase Navigator")
@mcp.tool()
def list_files(path: str="."):
    return os.listdir(path)
@mcp.tool()
def read_file(file_path: str):
    with open(file_path,"r",encoding="utf-8",errors="ignore") as f:
        return f.read()

@mcp.tool()
def show_tree(path: str="."):
    tree = []
    for root,dirs,files in os.walk(path):
        level = root.replace(path,"").count(os.sep)
        indent = " "*2*level
        tree.append(f"{indent}{os.path.basename(root)}/")
        subindent = " "*2*(level+1)
        for file in files:
            tree.append(f"{subindent}{file}")
    return "\n".join(tree)
@mcp.tool()
def search_in_code(keyword: str, path:str="."):
    matches = []
    for root,_,files in os.walk(path):
        for file in files:
            if file.endswith((".py",".js",".ts",".java")):
                file_path = os.path.join(root,file)
                try:
                    with open(file_path,"r",encoding="utf-8",errors="ignore") as f:
                        content = f.read()
                        if keyword.lower() in content.lower():
                            matches.append(file_path)
                except:
                    pass
        return matches
if __name__ == "__main__":
    mcp.run()   
