from pathlib import Path
from fastmcp import FastMCP
from fastmcp.server.providers import FileSystemProvider

# 指定扫描 './mcp集合' 目录
mcp = FastMCP("tools", providers=[FileSystemProvider(Path(__file__).parent / "mcp集合")])

if __name__ == "__main__":
    mcp.run()