from fastmcp import FastMCP

mcp = FastMCP("mcp-system-info")

def _get_times() -> dict:
    import datetime
    
    now = datetime.datetime.now()
    return {
        "local_time": now.strftime("%Y年%m月%d日%H时%M分%S秒")
    }


def _get_cpu_info() -> dict:
    """获取 CPU 详细信息"""
    import platform
    import psutil

    cpu_info = {
        "model": platform.processor() or "Unknown",
        "architecture": platform.machine(),
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "usage_percent": psutil.cpu_percent(interval=0.3),
    }

    # CPU 频率
    try:
        freq = psutil.cpu_freq()
        if freq:
            cpu_info["frequency_current_mhz"] = round(freq.current, 1) if freq.current else None
            cpu_info["frequency_max_mhz"] = round(freq.max, 1) if freq.max else None
    except Exception:
        cpu_info["frequency_current_mhz"] = None
        cpu_info["frequency_max_mhz"] = None

    # CPU 温度（部分平台不支持）
    cpu_info["temperature"] = None
    try:
        temps = psutil.sensors_temperatures()
        if temps:
            for entries in temps.values():
                if entries and entries[0].current:
                    cpu_info["temperature"] = round(entries[0].current, 1)
                    break
    except Exception:
        pass

    # 每核使用率
    try:
        per_cpu = psutil.cpu_percent(interval=0.1, percpu=True)
        cpu_info["per_core_usage"] = per_cpu
    except Exception:
        cpu_info["per_core_usage"] = []

    return cpu_info


def _get_memory_info() -> dict:
    """获取内存和交换分区信息"""
    import psutil

    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()

    def fmt_bytes(b):
        """字节转可读格式"""
        if b is None:
            return None
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if abs(b) < 1024:
                return f"{b:.1f} {unit}"
            b /= 1024
        return f"{b:.1f} PB"

    return {
        "total": mem.total,
        "total_readable": fmt_bytes(mem.total),
        "available": mem.available,
        "available_readable": fmt_bytes(mem.available),
        "used": mem.used,
        "used_readable": fmt_bytes(mem.used),
        "free": mem.free,
        "free_readable": fmt_bytes(mem.free),
        "percent": mem.percent,
        "swap_total": swap.total,
        "swap_total_readable": fmt_bytes(swap.total),
        "swap_used": swap.used,
        "swap_used_readable": fmt_bytes(swap.used),
        "swap_percent": swap.percent,
    }


def _get_disk_info() -> list:
    """获取所有磁盘分区信息"""
    import psutil

    disks = []
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            disks.append({
                "device": part.device,
                "mountpoint": part.mountpoint,
                "fstype": part.fstype,
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": usage.percent,
            })
        except (PermissionError, OSError):
            # 某些分区可能无法访问（如 CD-ROM 空驱动器）
            disks.append({
                "device": part.device,
                "mountpoint": part.mountpoint,
                "fstype": part.fstype,
                "total": None,
                "used": None,
                "free": None,
                "percent": None,
                "error": "access_denied",
            })
    return disks


def _get_gpu_info() -> list:
    """获取 GPU 信息，优先使用 pynvml，其次 nvidia-smi，再次 wmic"""
    gpu_list = []

    # 方式2：nvidia-smi 命令行
    try:
        import subprocess
        result = subprocess.run(
            ["nvidia-smi",
             "--query-gpu=index,name,memory.total,memory.used,memory.free,temperature.gpu,utilization.gpu,utilization.memory,driver_version",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            for line in result.stdout.strip().split("\n"):
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 9:
                    try:
                        mem_total = int(parts[2]) * 1024 * 1024
                        mem_used = int(parts[3]) * 1024 * 1024
                        mem_free = int(parts[4]) * 1024 * 1024
                    except ValueError:
                        mem_total = mem_used = mem_free = None

                    def _parse_int(s):
                        try:
                            return int(s)
                        except ValueError:
                            return None

                    gpu_list.append({
                        "index": _parse_int(parts[0]),
                        "name": parts[1],
                        "driver_version": parts[8],
                        "memory_total": mem_total,
                        "memory_used": mem_used,
                        "memory_free": mem_free,
                        "memory_percent": round(mem_used / mem_total * 100, 1) if mem_total and mem_total > 0 else 0,
                        "utilization_gpu": _parse_int(parts[6]),
                        "utilization_memory": _parse_int(parts[7]),
                        "temperature": _parse_int(parts[5]),
                    })
        if gpu_list:
            return gpu_list
    except Exception:
        pass

    # 方式3：Windows wmic
    try:
        import subprocess
        result = subprocess.run(
            ["wmic", "path", "win32_VideoController", "get", "Name,DriverVersion,AdapterRAM,CurrentHorizontalResolution,CurrentVerticalResolution", "/format:csv"],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            lines = result.stdout.strip().split("\n")
            for idx, line in enumerate(lines[1:], start=0):  # 跳过表头
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 3:
                    gpu_list.append({
                        "index": idx,
                        "name": parts[2] if len(parts) > 2 else parts[1],
                        "driver_version": parts[3] if len(parts) > 3 else None,
                        "memory_total": int(parts[4]) if len(parts) > 4 and parts[4] else None,
                        "memory_used": None,
                        "memory_free": None,
                        "memory_percent": None,
                        "utilization_gpu": None,
                        "utilization_memory": None,
                        "temperature": None,
                    })
    except Exception:
        pass

    return gpu_list


def _get_network_info() -> dict:
    """获取网络接口和连接信息"""
    import socket
    import psutil

    # 本机 IP
    hostname = socket.gethostname()
    try:
        ip_address = socket.gethostbyname(hostname)
    except Exception:
        ip_address = "127.0.0.1"

    net_info = {
        "hostname": hostname,
        "ip_address": ip_address,
        "interfaces": [],
    }

    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        io_counters = psutil.net_io_counters(pernic=True)

        for name, addr_list in addrs.items():
            iface = {"name": name, "addresses": []}
            for addr in addr_list:
                family_name = {
                    getattr(socket, "AF_INET", 2): "IPv4",
                    getattr(socket, "AF_INET6", 23): "IPv6",
                }.get(addr.family, f"family_{addr.family}")
                iface["addresses"].append({
                    "family": family_name,
                    "address": addr.address,
                    "netmask": addr.netmask,
                    "broadcast": addr.broadcast,
                })
            # 状态和速率
            if name in stats:
                iface["is_up"] = stats[name].isup
                iface["speed_mbps"] = stats[name].speed
            # 流量统计
            if name in io_counters:
                iface["bytes_sent"] = io_counters[name].bytes_sent
                iface["bytes_recv"] = io_counters[name].bytes_recv
                iface["packets_sent"] = io_counters[name].packets_sent
                iface["packets_recv"] = io_counters[name].packets_recv

            net_info["interfaces"].append(iface)
    except Exception:
        pass

    return net_info


def _get_user_info() -> dict:
    """获取当前用户和系统运行信息"""
    import getpass
    import socket
    import datetime
    import psutil

    return {
        "username": getpass.getuser(),
        "hostname": socket.gethostname(),
        "ip_address": socket.gethostbyname(socket.gethostname()),
        "boot_time": datetime.datetime.fromtimestamp(psutil.boot_time()).isoformat(),
    }


@mcp.tool
def get_system_info(info: list = None) -> dict:
    """获取系统信息，包括操作系统版本、CPU型号、核心数、利用率和温度、
    内存大小和容量、GPU型号、利用率、显存容量和温度、不同磁盘容量和利用率、
    网络连接情况、ip地址、用户名、系统时间等等。支持传参查询指定信息，不写参数默认全部返回
    Args:
        info: 可选，指定要查询的信息类别列表。可选值：
              ["os", "cpu", "memory", "disks", "gpu", "network", "user", "time"]
              不传或传 None 则返回全部信息。也兼容传入单个字符串如 "cpu"
    """
    import platform

    # 所有可查询的类别及其工厂函数
    CATEGORIES = {
        "os": lambda: {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "python_version": platform.python_version(),
        },
        "cpu": _get_cpu_info,
        "memory": _get_memory_info,
        "disks": _get_disk_info,
        "gpu": _get_gpu_info,
        "network": _get_network_info,
        "user": _get_user_info,
        "time": _get_times,
    }

    try:
        # 未传参 —— 查询全部
        if not info:
            system_info = {k: factory() for k, factory in CATEGORIES.items()}
            return {"success": True, "info": system_info}

        # 兼容单个字符串
        keys = info if isinstance(info, list) else [info]

        # 按需查询
        result = {}
        unknown = []
        for raw_key in keys:
            key = raw_key.strip().lower()
            if key in CATEGORIES:
                result[key] = CATEGORIES[key]()
            else:
                # 尝试模糊匹配
                matched = False
                for k in CATEGORIES:
                    if k.startswith(key):
                        result[k] = CATEGORIES[k]()
                        matched = True
                        break
                if not matched:
                    unknown.append(raw_key)

        if unknown:
            return {
                "success": False,
                "message": f"未知的信息类别: {unknown}，可选: {', '.join(CATEGORIES.keys())}",
            }

        return {"success": True, "info": result}

    except Exception as e:
        return {"success": False, "message": str(e)}

if __name__ == "__main__":
    mcp.run()