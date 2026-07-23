from fastmcp import FastMCP


mcp = FastMCP("mcp-python-executor")

@mcp.tool
def run_python_code(code: str) -> dict:
    """运行Python代码并返回结果"""
    try:
        # 使用exec执行代码，并捕获输出
        local_vars = {}
        exec(code, {}, local_vars)
        return {"success": True, "result": local_vars}
    except Exception as e:
        return {"success": False, "message": str(e)}
    
@mcp.tool
def run_python_file(file_path: str) -> dict:
    """运行指定路径的Python文件并返回结果"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        return run_python_code(code)
    except Exception as e:
        return {"success": False, "message": str(e)}
    
@mcp.tool
def run_python_with_input(code: str, input_data: dict) -> dict:
    """运行Python代码并传入输入数据，返回结果"""
    try:
        local_vars = {}
        local_vars.update(input_data)
        exec(code, {}, local_vars)
        return {"success": True, "result": local_vars}
    except Exception as e:
        return {"success": False, "message": str(e)}
    
@mcp.tool
def setup_python_environment(packages: list) -> dict:
    """设置Python环境，安装指定的包"""
    import subprocess
    try:
        for package in packages:
            subprocess.check_call(["pip", "install", package])
        return {"success": True, "message": "Packages installed"}
    except Exception as e:
        return {"success": False, "message": str(e)}

@mcp.tool
def list_installed_packages() -> dict:
    """列出已安装的Python包"""
    import pkg_resources
    try:
        installed_packages = [d.project_name for d in pkg_resources.working_set]
        return {"success": True, "packages": installed_packages}
    except Exception as e:
        return {"success": False, "message": str(e)}
    
@mcp.tool
def get_python_version() -> dict:
    """获取当前Python版本"""
    import sys
    try:
        version = sys.version
        return {"success": True, "version": version}
    except Exception as e:
        return {"success": False, "message": str(e)}
    
@mcp.tool
def get_conda_environments() -> dict:
    """获取当前系统中所有的conda环境"""
    import subprocess
    try:
        result = subprocess.run(["conda", "env", "list"], capture_output=True, text=True)
        if result.returncode != 0:
            return {"success": False, "message": "无法找到conda或执行失败：" + result.stderr.strip()}
        
        envs = []
        for line in result.stdout.splitlines():
            if line.strip() and not line.startswith("#"):
                parts = line.split()
                env_name = parts[0]
                env_path = parts[-1]
                envs.append({"name": env_name, "path": env_path})
        
        return {"success": True, "environments": envs}
    except Exception as e:
        return {"success": False, "message": str(e)}

@mcp.tool
def switch_conda_environment(env_name: str) -> dict:
    """切换到指定的conda环境"""
    import os
    import subprocess

    try:
        conda_executable = "conda"
        result = subprocess.run([conda_executable, "env", "list"], capture_output=True, text=True)
        if result.returncode != 0:
            return {"success": False, "message": "无法找到conda或执行失败：" + result.stderr.strip()}

        env_path = None
        for line in result.stdout.splitlines():
            if env_name in line and line.strip() and not line.startswith("#"):
                parts = line.split()
                env_path = parts[-1]
                break

        if not env_path:
            return {"success": False, "message": f"环境 {env_name} 不存在"}

        os.environ["CONDA_DEFAULT_ENV"] = env_name
        os.environ["CONDA_PREFIX"] = env_path
        scripts_path = os.path.join(env_path, "Scripts") if os.name == "nt" else os.path.join(env_path, "bin")
        os.environ["PATH"] = os.pathsep.join([scripts_path, env_path, os.environ.get("PATH", "")])

        return {
            "success": True,
            "message": f"已尝试切换到conda环境 {env_name}",
            "env_name": env_name,
            "env_path": env_path,
        }
    except Exception as e:
        return {"success": False, "message": str(e)}

if __name__ == "__main__":
    mcp.run()