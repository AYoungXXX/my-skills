#!/usr/bin/env python3
"""
Chrome DevTools Protocol (CDP) 网页抓取脚本

通过 CDP 连接到已启动的 Chrome 浏览器实例，导航到目标页面并提取内容。
支持多种模式：HTML源码、纯文本、CSS选择器提取、链接提取、自定义JS执行。

前置条件：
  1. Chrome 已以 --remote-debugging-port=9222 启动
  2. pip install websockets requests

用法：
  python scrape.py --url <URL> --mode <MODE> [--selector <CSS>] [--js <EXPR>] [--port <PORT>] [--wait <SEC>]
"""

import argparse
import asyncio
import json
import sys
import requests
import websockets


# ==================== CDP 连接管理 ====================

def get_ws_url(port: int) -> str:
    """
    获取 Chrome 调试 WebSocket 地址。
    通过 HTTP 端点 /json 获取当前打开的标签页信息，
    返回第一个标签页的 webSocketDebuggerUrl。
    """
    try:
        resp = requests.get(f"http://localhost:{port}/json", timeout=5)
        resp.raise_for_status()
        targets = resp.json()
        # 优先选择 page 类型的目标
        for target in targets:
            if target.get("type") == "page":
                return target["webSocketDebuggerUrl"]
        # 如果没有 page 类型，返回第一个目标
        if targets:
            return targets[0]["webSocketDebuggerUrl"]
        raise RuntimeError("没有找到可用的调试目标")
    except requests.ConnectionError:
        print("错误：无法连接到 Chrome 调试端口。请确认 Chrome 已以 --remote-debugging-port 启动。", file=sys.stderr)
        sys.exit(1)


async def send_cdp(ws, method: str, params: dict = None, msg_id: int = 1) -> dict:
    """
    发送 CDP 命令并等待对应的响应。
    msg_id 用于匹配请求和响应，确保收到正确的回复。
    """
    payload = {"id": msg_id, "method": method}
    if params:
        payload["params"] = params
    await ws.send(json.dumps(payload))

    # 循环接收消息，直到收到匹配 id 的响应
    while True:
        raw = await ws.recv()
        data = json.loads(raw)
        if data.get("id") == msg_id:
            if "error" in data:
                raise RuntimeError(f"CDP 错误: {data['error']}")
            return data.get("result", {})


# ==================== 抓取模式实现 ====================

async def fetch_html(ws) -> str:
    """
    获取页面完整 HTML 源码。
    通过 Runtime.evaluate 执行 document.documentElement.outerHTML。
    """
    result = await send_cdp(ws, "Runtime.evaluate", {
        "expression": "document.documentElement.outerHTML",
        "returnByValue": True
    }, msg_id=10)
    return result["result"]["value"]


async def fetch_text(ws) -> str:
    """
    获取页面纯文本内容。
    通过 Runtime.evaluate 执行 document.body.innerText。
    """
    result = await send_cdp(ws, "Runtime.evaluate", {
        "expression": "document.body.innerText",
        "returnByValue": True
    }, msg_id=11)
    return result["result"]["value"]


async def fetch_by_selector(ws, selector: str) -> str:
    """
    通过 CSS 选择器提取匹配元素的 outerHTML。
    使用 querySelectorAll 获取所有匹配元素，返回每个元素的 outerHTML（换行分隔）。
    """
    js = f"""
    (() => {{
        const els = document.querySelectorAll('{selector}');
        return Array.from(els).map(e => e.outerHTML).join('\\n---SEPARATOR---\\n');
    }})()
    """
    result = await send_cdp(ws, "Runtime.evaluate", {
        "expression": js,
        "returnByValue": True
    }, msg_id=12)
    return result["result"]["value"]


async def fetch_links(ws) -> str:
    """
    提取页面中所有 <a> 标签的 href 和文本内容。
    返回 JSON 数组格式：[{"href": "...", "text": "..."}, ...]
    """
    js = """
    (() => {
        const links = document.querySelectorAll('a[href]');
        return JSON.stringify(
            Array.from(links).map(a => ({
                href: a.href,
                text: a.innerText.trim()
            })),
            null, 2
        );
    })()
    """
    result = await send_cdp(ws, "Runtime.evaluate", {
        "expression": js,
        "returnByValue": True
    }, msg_id=13)
    return result["result"]["value"]


async def eval_js(ws, expression: str) -> str:
    """
    执行自定义 JavaScript 表达式并返回结果。
    支持任意 JS 表达式，结果通过 JSON.stringify 序列化。
    """
    # 包装表达式，确保复杂对象也能正确返回
    js = f"""
    (() => {{
        const result = {expression};
        if (typeof result === 'object') return JSON.stringify(result, null, 2);
        return String(result);
    }})()
    """
    result = await send_cdp(ws, "Runtime.evaluate", {
        "expression": js,
        "returnByValue": True
    }, msg_id=14)
    return result["result"]["value"]


# ==================== 主流程 ====================

async def main(args):
    """
    主流程：
    1. 获取 Chrome WebSocket 调试地址
    2. 连接 WebSocket
    3. 导航到目标 URL 并等待加载
    4. 根据 mode 参数执行不同的抓取逻辑
    5. 输出结果到 stdout
    """
    ws_url = get_ws_url(args.port)
    print(f"[*] 连接到: {ws_url}", file=sys.stderr)

    async with websockets.connect(ws_url, max_size=50 * 1024 * 1024) as ws:
        # 启用 Page 域（导航需要）
        await send_cdp(ws, "Page.enable", msg_id=1)

        # 导航到目标 URL
        print(f"[*] 导航到: {args.url}", file=sys.stderr)
        await send_cdp(ws, "Page.navigate", {"url": args.url}, msg_id=2)

        # 等待页面加载完成
        await asyncio.sleep(args.wait)

        # 根据模式执行抓取
        if args.mode == "html":
            output = await fetch_html(ws)
        elif args.mode == "text":
            output = await fetch_text(ws)
        elif args.mode == "selector":
            if not args.selector:
                print("错误：selector 模式需要 --selector 参数", file=sys.stderr)
                sys.exit(1)
            output = await fetch_by_selector(ws, args.selector)
        elif args.mode == "links":
            output = await fetch_links(ws)
        elif args.mode == "eval":
            if not args.js:
                print("错误：eval 模式需要 --js 参数", file=sys.stderr)
                sys.exit(1)
            output = await eval_js(ws, args.js)
        else:
            print(f"错误：未知模式 '{args.mode}'", file=sys.stderr)
            sys.exit(1)

        print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="通过 Chrome DevTools Protocol 抓取网页内容"
    )
    parser.add_argument("--url", required=True, help="目标网页 URL")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["html", "text", "selector", "links", "eval"],
        help="抓取模式: html(源码), text(纯文本), selector(CSS选择器), links(链接), eval(执行JS)"
    )
    parser.add_argument("--selector", help="CSS 选择器（mode=selector 时必填）")
    parser.add_argument("--js", help="JavaScript 表达式（mode=eval 时必填）")
    parser.add_argument("--port", type=int, default=9222, help="Chrome 调试端口（默认 9222）")
    parser.add_argument("--wait", type=float, default=2.0, help="页面加载等待时间/秒（默认 2）")

    args = parser.parse_args()
    asyncio.run(main(args))
