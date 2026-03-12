---
name: chrome-webpage-scraper
description: 通过 Chrome DevTools Protocol (CDP) 连接 Chrome 浏览器，抓取网页内容、提取 DOM 元素和特定数据。当用户需要查看网页源码、抓取网页数据、提取页面元素或分析网页结构时使用。
---

# Chrome 网页代码抓取

通过 Chrome DevTools Protocol (CDP) 直接与 Chrome 浏览器通信，实现网页内容抓取和数据提取。

## 前置条件

1. 已安装 Chrome 或 Chromium 浏览器
2. Python 3.8+
3. 安装依赖：`pip install websockets requests`

## 快速开始

### 第一步：启动 Chrome（开启远程调试）

```bash
# macOS 默认方式
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug

# # Linux
# google-chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug

# # 无头模式（不显示窗口）
# google-chrome --headless --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug
```

### 第二步：运行抓取脚本

```bash
# 获取页面完整 HTML
python scripts/scrape.py --url "https://example.com" --mode html

# 获取页面纯文本
python scripts/scrape.py --url "https://example.com" --mode text

# 通过 CSS 选择器提取特定元素
python scripts/scrape.py --url "https://example.com" --mode selector --selector "h1.title"

# 获取页面所有链接
python scripts/scrape.py --url "https://example.com" --mode links

# 执行自定义 JavaScript 并返回结果
python scripts/scrape.py --url "https://example.com" --mode eval --js "document.title"
```

## 工作流程

### 抓取网页内容

1. 确认 Chrome 已启动并开启远程调试（端口 9222）
2. 使用 `scripts/scrape.py` 执行抓取
3. 根据需要选择合适的 mode：
   - `html`：获取完整 HTML 源码
   - `text`：获取纯文本内容
   - `selector`：通过 CSS 选择器提取元素
   - `links`：提取所有链接
   - `eval`：执行自定义 JS 表达式

### 手动 CDP 调用（高级用法）

如果脚本不能满足需求，可以直接编写 CDP 命令：

```python
import asyncio
import json
import websockets
import requests

# 获取调试目标
resp = requests.get("http://localhost:9222/json")
ws_url = resp.json()[0]["webSocketDebuggerUrl"]

async def cdp_call():
    async with websockets.connect(ws_url) as ws:
        # 导航到目标页面
        await ws.send(json.dumps({
            "id": 1,
            "method": "Page.navigate",
            "params": {"url": "https://example.com"}
        }))
        await ws.recv()

        # 等待页面加载
        await asyncio.sleep(2)

        # 获取 DOM 文档
        await ws.send(json.dumps({
            "id": 2,
            "method": "DOM.getDocument"
        }))
        result = json.loads(await ws.recv())
        print(result)

asyncio.run(cdp_call())
```

## 常用 CDP 命令速查

| 命令 | 用途 |
|------|------|
| `Page.navigate` | 导航到指定 URL |
| `Runtime.evaluate` | 执行 JavaScript |
| `DOM.getDocument` | 获取 DOM 文档根节点 |
| `DOM.querySelector` | CSS 选择器查找元素 |
| `DOM.getOuterHTML` | 获取元素 HTML |
| `Network.enable` | 启用网络监听 |
| `Page.captureScreenshot` | 截图 |

## 注意事项

- 确保 Chrome 以 `--remote-debugging-port=9222` 启动
- 使用 `--user-data-dir` 指定独立的用户数据目录，避免影响正常浏览器
- 无头模式适合服务器环境或不需要看到界面的场景
- 某些网站有反爬机制，可能需要设置 User-Agent 或添加延迟

## 更多资料

- CDP 完整命令参考：见 [references/cdp-reference.md](references/cdp-reference.md)
