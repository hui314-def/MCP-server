from fastmcp import FastMCP

mcp = FastMCP("mcp-file-manager")

# 文件增删查改工具函数
@mcp.tool
def get_file_info(path: str) -> dict:
    """获取文件或目录的详细信息，包括大小、创建时间、修改时间等"""
    import os
    import time
    try:
        if not os.path.exists(path):
            return {"success": False, "message": "not found"}
        info = os.stat(path)
        file_info = {
            "size": info.st_size,
            "created": time.ctime(info.st_ctime),
            "modified": time.ctime(info.st_mtime),
            "is_directory": os.path.isdir(path),
            "is_file": os.path.isfile(path),
        }
        return {"success": True, "info": file_info}
    except Exception as e:
        return {"success": False, "message": str(e)}


@mcp.tool
def create_file(path: str, content: str = "") -> dict:
    """在目录下创建一个带有内容的文件，返回创建结果成功与否"""
    try:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return {"success": True, "message": "created"}
    except Exception as e:
        return {"success": False, "message": str(e)}


@mcp.tool
def read_file(path: str) -> dict:
    """读取文件内容并返回"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = f.read()
        return {"success": True, "content": data}
    except Exception as e:
        return {"success": False, "message": str(e)}


@mcp.tool
def delete_file(path: str) -> dict:
    """删除路径上的文件或目录，支持递归删除目录及其内容"""
    import os
    import shutil
    try:
        if not os.path.exists(path):
            return {"success": False, "message": "not found"}
        if os.path.isdir(path):
            # recursively remove directory and its contents
            shutil.rmtree(path)
            return {"success": True, "message": "deleted directory"}
        os.remove(path)
        return {"success": True, "message": "deleted"}
    except Exception as e:
        return {"success": False, "message": str(e)}


@mcp.tool
def list_dir(path: str = '.') -> dict:
    """列出目录内容。返回名称列表."""
    import os
    try:
        items = os.listdir(path)
        return {"success": True, "items": items}
    except Exception as e:
        return {"success": False, "message": str(e)}

if __name__ == "__main__":
    mcp.run()