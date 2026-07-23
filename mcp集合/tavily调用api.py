from fastmcp import FastMCP
from tavily import TavilyClient
import os
from typing import Union, List, Optional, Dict, Any

# ---------- 搜索引擎 ----------
# 需要在环境变量中设置 TAVILY_API_KEY 才能使用 Tavily 搜索和提取功能

mcp = FastMCP("mcp-tavily")

@mcp.tool
def tavily_search(
    query: str,
    search_depth: str = "basic",
    max_results: int = 5,
    include_images: bool = False,
    include_raw_content: bool = False,
) -> Dict[str, Any]:
    """
    使用 Tavily 搜索引擎进行网络搜索，返回最相关的网页结果。

    Args:
        query: 搜索关键词（必填）。
        search_depth: 搜索深度，可选 "basic", "fast", "ultra-fast", "advanced"。
                      advanced 消耗 2 积分，其余 1 积分。
        max_results: 返回结果数量（1-20），默认 5。
        include_images: 是否包含图片结果。
        include_raw_content: 是否返回清洗后的网页纯文本内容。

    Returns:
        dict: 包含 success 状态和 result 数据，或错误信息。
              成功时 result 包含 query, results, images, response_time 等字段。
    """
    try:
        client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        response = client.search(
            query=query,
            search_depth=search_depth,
            max_results=max_results,
            include_images=include_images,
            include_raw_content=include_raw_content,
        )
        return {"success": True, "result": response}
    except Exception as e:
        return {"success": False, "message": str(e)}

# ---------- 网页内容提取工具 ----------
@mcp.tool
def tavily_extract(
    urls: Union[str, List[str]],
    query: Optional[str] = None,
    extract_depth: str = "basic",
    chunks_per_source: Optional[int] = None,
    include_images: bool = False,
    include_favicon: bool = False,
    format: str = "markdown",
    timeout: Optional[float] = None,
) -> Dict[str, Any]:
    """
    使用 Tavily Extract 从指定 URL 提取清洗后的网页内容（适合 LLM 处理）。

    Args:
        urls: 要提取内容的 URL，可以是单个字符串或字符串列表（最多 20 个）。
        query: 用户意图描述，用于对提取的内容块进行重排序，返回最相关的片段。
        extract_depth: 提取深度，"basic"（1 积分/5个成功URL）或 "advanced"（2 积分/5个成功URL）。
                       advanced 可提取表格和嵌入内容，但延迟更高。
        chunks_per_source: 每个 URL 返回的片段数量（1-5），仅当提供了 query 时生效，默认 3。
        include_images: 是否在结果中包含提取的图片 URL 列表。
        include_favicon: 是否包含网站的 favicon URL。
        format: 返回内容的格式，"markdown" 或 "text"，默认 markdown。
        timeout: 超时时间（秒），范围 1-60。默认 basic 10秒，advanced 30秒。

    Returns:
        dict: 包含 success 状态和 result 数据，或错误信息。
              成功时 result 包含 results（成功列表）、failed_results（失败列表）等。
    """
    try:
        client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        
        # 构建参数（仅传递非 None 的值以使用默认值）
        kwargs = {
            "extract_depth": extract_depth,
            "include_images": include_images,
            "include_favicon": include_favicon,
            "format": format,
        }
        if query is not None:
            kwargs["query"] = query
        if chunks_per_source is not None:
            kwargs["chunks_per_source"] = chunks_per_source
        if timeout is not None:
            kwargs["timeout"] = timeout
        
        # 调用 SDK 的 extract 方法（支持单个字符串或列表）
        response = client.extract(urls, **kwargs)
        
        return {"success": True, "result": response}
    except Exception as e:
        return {"success": False, "message": str(e)}

# ---------- 网站爬取工具 ----------
@mcp.tool
def tavily_crawl(
    url: str,
    instructions: Optional[str] = None,
    chunks_per_source: Optional[int] = None,
    max_depth: int = 1,
    max_breadth: int = 20,
    limit: int = 50,
    select_paths: Optional[List[str]] = None,
    select_domains: Optional[List[str]] = None,
    exclude_paths: Optional[List[str]] = None,
    exclude_domains: Optional[List[str]] = None,
    allow_external: bool = True,
    include_images: bool = False,
    extract_depth: str = "basic",
    format: str = "markdown",
    include_favicon: bool = False,
    timeout: Optional[float] = None,
) -> Dict[str, Any]:
    """
    使用 Tavily Crawl 从起始 URL 开始对网站进行图遍历，智能发现并提取相关页面内容。

    Args:
        url: 起始 URL（必填），如 "docs.tavily.com" 或 "https://example.com"。
        instructions: 自然语言指令，例如 "找到所有关于 Python SDK 的页面"。
                      提供后，映射成本会增加至每10个成功页面消耗2积分（而非1积分）。
        chunks_per_source: 每个来源返回的片段数量（1-5），仅当提供了 instructions 时生效，默认 3。
        max_depth: 最大爬取深度（从起始 URL 开始算），范围 1-5，默认 1。
        max_breadth: 每层最多跟随的链接数（即每个页面最多提取的链接数），范围 1-500，默认 20。
        limit: 爬取停止前处理的总链接数，默认 50。
        select_paths: 正则表达式列表，只包含匹配特定路径模式的 URL（如 ["/docs/.*", "/api/v1.*"]）。
        select_domains: 正则表达式列表，只爬取匹配的域名或子域名（如 ["^docs\\.example\\.com$"]）。
        exclude_paths: 正则表达式列表，排除匹配特定路径模式的 URL（如 ["/private/.*", "/admin/.*"]）。
        exclude_domains: 正则表达式列表，排除匹配的域名或子域名（如 ["^private\\.example\\.com$"]）。
        allow_external: 是否在最终结果中包含外部域名的链接，默认 True。
        include_images: 是否在结果中包含图片列表。
        extract_depth: 提取深度，"basic"（1积分/5个成功URL）或 "advanced"（2积分/5个成功URL），默认 basic。
        format: 返回内容的格式，"markdown" 或 "text"，默认 markdown。
        include_favicon: 是否包含 favicon URL。
        timeout: 超时时间（秒），范围 10-150，默认 150。

    Returns:
        dict: 包含 success 状态和 result 数据，或错误信息。
              成功时 result 包含 base_url, results（列表）, response_time, usage, request_id 等。
    """
    try:
        client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        
        # 构建参数字典（仅传递非 None 值）
        kwargs = {
            "max_depth": max_depth,
            "max_breadth": max_breadth,
            "limit": limit,
            "allow_external": allow_external,
            "include_images": include_images,
            "extract_depth": extract_depth,
            "format": format,
            "include_favicon": include_favicon,
        }
        if instructions is not None:
            kwargs["instructions"] = instructions
        if chunks_per_source is not None:
            kwargs["chunks_per_source"] = chunks_per_source
        if select_paths is not None:
            kwargs["select_paths"] = select_paths
        if select_domains is not None:
            kwargs["select_domains"] = select_domains
        if exclude_paths is not None:
            kwargs["exclude_paths"] = exclude_paths
        if exclude_domains is not None:
            kwargs["exclude_domains"] = exclude_domains
        if timeout is not None:
            kwargs["timeout"] = timeout
        
        # 调用 SDK 的 crawl 方法
        response = client.crawl(url, **kwargs)
        
        return {"success": True, "result": response}
    except Exception as e:
        return {"success": False, "message": str(e)}

if __name__ == "__main__":
    mcp.run()