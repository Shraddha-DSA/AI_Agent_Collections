from mcp.server import FastMCP
import os

mcp = FastMCP("File Explorer")

@mcp.tool()
def list_files(path: str="."):
    """List files in directory"""
    try:
        return os.listdir(path)
    except Exception as e:
        return str(e)
@mcp.tool()
def read_file(file_path: str):
    """Read file content"""
    try:
        with open(file_path, "r",encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return str(e)
@mcp.tool()
def search_files(keyword: str,path:str="."):
    """Search files by keyword"""
    try:
        matches = []
        for root,dirs,files in os.walk(path):
            for file in files:
                if keyword.lower() in file.lower():
                    matches.append(os.path.join(root,file))
        return matches
    except Exception as e:
        return str(e)
@mcp.tool()
def search_in_files(keyword:str,path:str="."):
    """Search keyword inside file contents"""
    try:
        matches = []
        for root,dirs,files in os.walk(path):
            for file in files:
                file_path = os.path.join(root,file)
                if file.endswith((".txt",".py",".md",".json")):
                    try:
                        with open(file_path,"r",encoding="utf-8") as f:
                            content = f.read()
                            if keyword.lower() in content.lower():
                                matches.append(file_path)
                    except:
                        pass
        return matches
    except Exception as e:
        return str(e)
if __name__ == "__main__":
    mcp.run()