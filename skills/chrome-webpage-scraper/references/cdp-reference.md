# Chrome DevTools Protocol 参考

## 常用 CDP 域和命令

### Page 域 — 页面生命周期

| 命令 | 参数 | 说明 |
|------|------|------|
| `Page.enable` | 无 | 启用 Page 域事件通知 |
| `Page.navigate` | `url: string` | 导航到指定 URL |
| `Page.reload` | `ignoreCache?: bool` | 刷新页面 |
| `Page.captureScreenshot` | `format?: "jpeg"\|"png"` | 截取页面截图（返回 base64） |
| `Page.getResourceTree` | 无 | 获取页面资源树 |

### Runtime 域 — JavaScript 执行

| 命令 | 参数 | 说明 |
|------|------|------|
| `Runtime.evaluate` | `expression: string, returnByValue?: bool` | 执行 JS 表达式 |
| `Runtime.callFunctionOn` | `functionDeclaration: string, objectId: string` | 在指定对象上调用函数 |
| `Runtime.getProperties` | `objectId: string` | 获取对象属性 |

### DOM 域 — DOM 操作

| 命令 | 参数 | 说明 |
|------|------|------|
| `DOM.getDocument` | `depth?: int` | 获取文档根节点 |
| `DOM.querySelector` | `nodeId: int, selector: string` | CSS 选择器查找 |
| `DOM.querySelectorAll` | `nodeId: int, selector: string` | CSS 选择器查找全部 |
| `DOM.getOuterHTML` | `nodeId: int` | 获取节点 HTML |
| `DOM.getAttributes` | `nodeId: int` | 获取节点属性 |
| `DOM.setAttributeValue` | `nodeId, name, value` | 设置节点属性 |

### Network 域 — 网络监控

| 命令 | 参数 | 说明 |
|------|------|------|
| `Network.enable` | 无 | 启用网络事件 |
| `Network.disable` | 无 | 关闭网络事件 |
| `Network.getResponseBody` | `requestId: string` | 获取响应体内容 |
| `Network.setCacheDisabled` | `cacheDisabled: bool` | 禁用缓存 |
| `Network.setExtraHTTPHeaders` | `headers: object` | 设置额外请求头 |
| `Network.setUserAgentOverride` | `userAgent: string` | 覆盖 User-Agent |

### Emulation 域 — 设备模拟

| 命令 | 参数 | 说明 |
|------|------|------|
| `Emulation.setDeviceMetricsOverride` | `width, height, deviceScaleFactor, mobile` | 模拟设备分辨率 |
| `Emulation.setUserAgentOverride` | `userAgent: string` | 模拟 User-Agent |
| `Emulation.setGeolocationOverride` | `latitude, longitude, accuracy` | 模拟地理位置 |

## 实用代码片段

### 等待页面加载完成（监听事件）

```python
async def wait_for_load(ws):
    """等待 Page.loadEventFired 事件，确保页面完全加载"""
    await send_cdp(ws, "Page.enable", msg_id=1)
    while True:
        msg = json.loads(await ws.recv())
        if msg.get("method") == "Page.loadEventFired":
            break
```

### 监听网络请求

```python
async def monitor_network(ws, duration=10):
    """监听指定时间内的所有网络请求"""
    await send_cdp(ws, "Network.enable", msg_id=1)
    end_time = asyncio.get_event_loop().time() + duration
    requests_log = []

    while asyncio.get_event_loop().time() < end_time:
        try:
            msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=1))
            if msg.get("method") == "Network.requestWillBeSent":
                req = msg["params"]["request"]
                requests_log.append({"url": req["url"], "method": req["method"]})
        except asyncio.TimeoutError:
            continue

    return requests_log
```

### 截取页面截图

```python
async def take_screenshot(ws, output_path="screenshot.png"):
    """截取当前页面截图并保存为文件"""
    import base64
    result = await send_cdp(ws, "Page.captureScreenshot", {
        "format": "png",
        "quality": 100
    }, msg_id=20)
    img_data = base64.b64decode(result["data"])
    with open(output_path, "wb") as f:
        f.write(img_data)
```

### 模拟移动设备

```python
async def emulate_mobile(ws):
    """模拟 iPhone 12 Pro 设备"""
    await send_cdp(ws, "Emulation.setDeviceMetricsOverride", {
        "width": 390,
        "height": 844,
        "deviceScaleFactor": 3,
        "mobile": True
    }, msg_id=30)
    await send_cdp(ws, "Network.setUserAgentOverride", {
        "userAgent": "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1"
    }, msg_id=31)
```

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| 无法连接端口 9222 | 确认 Chrome 已以 `--remote-debugging-port=9222` 启动 |
| WebSocket 连接被拒 | 检查是否有其他程序占用端口：`lsof -i :9222` |
| 页面内容为空 | 增加 `--wait` 等待时间，等待 JS 动态渲染 |
| 元素选择器无结果 | 确认选择器正确，可先在浏览器 Console 中测试 |
| 中文乱码 | 确保终端编码为 UTF-8 |

## 官方文档

- Chrome DevTools Protocol 完整文档：https://chromedevtools.github.io/devtools-protocol/
