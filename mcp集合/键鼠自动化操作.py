from fastmcp import FastMCP
import pyautogui as pa
import time

mcp = FastMCP("mcp-ui-automation")

# ========== 安全配置 ==========
pa.FAILSAFE = True   # 鼠标移到屏幕左上角可紧急中断

# ========== 键盘相关 ==========
@mcp.tool
def auto_keyboard_input(buttons: list, interval: float = 0.1) -> dict:
    '''模拟键盘输入操作
    args:
        buttons: list, 按键列表，列表内存放的是字符串，例如 ['a', 'c']，表示分别按下 'a' 和 'c' 键。
                 支持组合键，例如 ['ctrl+c', 'win+alt+del'] 表示按下 'ctrl' 和 'c' 键，
                 之后间隔0.1秒后按下 'win', 'alt' 和 'del' 键。
        interval: float, 按键间隔时间，单位秒，默认 0.1 秒
    return:
        dict, 包含 success 状态和 message 信息
    '''
    if not isinstance(buttons, list):
        return {"success": False, "message": "buttons must be a list"}
    try:
        for button in buttons:
            if not isinstance(button, str):
                return {"success": False, "message": "each button must be a string"}
            if '+' in button:
                # 组合键：用 hotkey 方式按下
                keys = [k.strip() for k in button.split('+')]
                pa.hotkey(*keys)
            else:
                pa.press(button, interval=interval)
        return {"success": True, "message": "Keyboard input performed successfully"}
    except Exception as e:
        return {"success": False, "message": f"Error occurred while processing buttons: {str(e)}"}


@mcp.tool
def auto_key_press(key: str, presses: int = 1, interval: float = 0.1) -> dict:
    '''按下单个按键（支持连续按压多次）
    args:
        key: str, 按键名称，如 'enter', 'tab', 'a' 等
        presses: int, 按压次数，默认 1
        interval: float, 按压间隔时间，单位秒，默认 0.1 秒
    return:
        dict, 包含 success 状态和 message 信息
    '''
    if not isinstance(key, str):
        return {"success": False, "message": "key must be a string"}
    try:
        pa.press(key, presses=presses, interval=interval)
        return {"success": True, "message": f"Key '{key}' pressed {presses} time(s)"}
    except Exception as e:
        return {"success": False, "message": f"Error pressing key '{key}': {str(e)}"}


@mcp.tool
def auto_hotkey(keys: list) -> dict:
    '''模拟组合键操作（所有键同时按下再释放）
    args:
        keys: list, 按键列表，如 ['ctrl', 'c'] 表示 Ctrl+C，['win', 'shift', 's'] 表示 Win+Shift+S
    return:
        dict, 包含 success 状态和 message 信息
    '''
    if not isinstance(keys, list):
        return {"success": False, "message": "keys must be a list"}
    try:
        pa.hotkey(*keys)
        return {"success": True, "message": f"Hotkey '{'+'.join(keys)}' pressed"}
    except Exception as e:
        return {"success": False, "message": f"Error pressing hotkey: {str(e)}"}


@mcp.tool
def auto_text_type(text: str, interval: float = 0.1) -> dict:
    '''模拟键盘输入文本（逐字符输入）
    args:
        text: str, 要输入的文本内容
        interval: float, 每个字符之间的间隔时间，单位秒，默认 0.1 秒
    return:
        dict, 包含 success 状态和 message 信息
    '''
    if not isinstance(text, str):
        return {"success": False, "message": "text must be a string"}
    try:
        pa.typewrite(text, interval=interval)
        return {"success": True, "message": f"Text typed: '{text}'"}
    except Exception as e:
        return {"success": False, "message": f"Error typing text: {str(e)}"}


# ========== 鼠标相关 ==========
@mcp.tool
def auto_mouse_click(
    x: int = None,
    y: int = None,
    button: str = 'left',
    clicks: int = 1,
    interval: float = 0.1,
    hold_duration: float = 0.0
) -> dict:
    '''模拟鼠标点击操作，支持长按，屏幕左上角为坐标原点，竖直向下为y轴正方向，水平向右为x轴正方向（调用该工具前建议先调用auto_screenshot获取屏幕内容）
    args:
        x: int, 可选，点击的屏幕 x 坐标，不传则点击当前位置
        y: int, 可选，点击的屏幕 y 坐标，不传则点击当前位置
        button: str, 点击按钮，'left' / 'right' / 'middle'，默认 'left'
        clicks: int, 点击次数，默认 1
        interval: float, 多次点击时每次之间的间隔，单位秒，默认 0.1 秒
        hold_duration: float, 可选，按住时长（秒），默认 0.0，长按时仅支持单次点击
    return:
        dict, 包含 success 状态和 message 信息
    '''
    if button not in ('left', 'right', 'middle'):
        return {"success": False, "message": "button must be 'left', 'right' or 'middle'"}
    if hold_duration < 0:
        return {"success": False, "message": "hold_duration must be non-negative"}
    if hold_duration > 0 and clicks != 1:
        return {"success": False, "message": "hold_duration only supported when clicks is 1"}
    try:
        if hold_duration > 0:
            if x is not None and y is not None:
                pa.mouseDown(x=x, y=y, button=button)
                time.sleep(hold_duration)
                pa.mouseUp(x=x, y=y, button=button)
                return {"success": True, "message": f"Mouse pressed and held at ({x}, {y}) with {button} button for {hold_duration} second(s)"}
            else:
                pa.mouseDown(button=button)
                time.sleep(hold_duration)
                pa.mouseUp(button=button)
                return {"success": True, "message": f"Mouse pressed and held at current position with {button} button for {hold_duration} second(s)"}
        if x is not None and y is not None:
            pa.click(x=x, y=y, button=button, clicks=clicks, interval=interval)
            return {"success": True, "message": f"Mouse clicked at ({x}, {y}) with {button} button {clicks} time(s)"}
        else:
            pa.click(button=button, clicks=clicks, interval=interval)
            return {"success": True, "message": f"Mouse clicked at current position with {button} button {clicks} time(s)"}
    except Exception as e:
        return {"success": False, "message": f"Error performing mouse click: {str(e)}"}


@mcp.tool
def auto_mouse_move(x: int, y: int, duration: float = 0.0) -> dict:
    '''移动鼠标到指定坐标
    args:
        x: int, 目标 x 坐标（必填）
        y: int, 目标 y 坐标（必填）
        duration: float, 移动耗时，单位秒，默认 0.0（瞬间移动），设为正数则可看到鼠标移动轨迹
    return:
        dict, 包含 success 状态、当前坐标和 message 信息
    '''
    if not isinstance(x, int) or not isinstance(y, int):
        return {"success": False, "message": "x and y must be integers"}
    try:
        pa.moveTo(x, y, duration=duration)
        return {"success": True, "message": f"Mouse moved to ({x}, {y})", "position": {"x": x, "y": y}}
    except Exception as e:
        return {"success": False, "message": f"Error moving mouse: {str(e)}"}


@mcp.tool
def auto_mouse_scroll(clicks: int = 1, x: int = None, y: int = None) -> dict:
    '''模拟鼠标滚轮滚动
    args:
        clicks: int, 滚动单位，正数向上滚，负数向下滚，默认 1
        x: int, 可选，执行滚动的屏幕 x 坐标，不传则在当前位置滚动
        y: int, 可选，执行滚动的屏幕 y 坐标，不传则在当前位置滚动
    return:
        dict, 包含 success 状态和 message 信息
    '''
    try:
        if x is not None and y is not None:
            pa.scroll(clicks, x=x, y=y)
            return {"success": True, "message": f"Mouse scrolled {clicks} units at ({x}, {y})"}
        else:
            pa.scroll(clicks)
            return {"success": True, "message": f"Mouse scrolled {clicks} units"}
    except Exception as e:
        return {"success": False, "message": f"Error scrolling: {str(e)}"}


@mcp.tool
def auto_mouse_drag(
    end_x: int,
    end_y: int,
    start_x: int = None,
    start_y: int = None,
    duration: float = 0.2,
    button: str = 'left'
) -> dict:
    '''模拟鼠标拖拽操作（按住按钮从一个位置拖到另一个位置）
    args:
        end_x: int, 拖拽终点 x 坐标（必填）
        end_y: int, 拖拽终点 y 坐标（必填）
        start_x: int, 可选，拖拽起点 x 坐标，不传则从当前位置开始拖拽
        start_y: int, 可选，拖拽起点 y 坐标，不传则从当前位置开始拖拽
        duration: float, 拖拽耗时，单位秒，默认 0.2 秒
        button: str, 拖拽时按住的鼠标键，'left' / 'right' / 'middle'，默认 'left'
    return:
        dict, 包含 success 状态和 message 信息
    '''
    if button not in ('left', 'right', 'middle'):
        return {"success": False, "message": "button must be 'left', 'right' or 'middle'"}
    try:
        if start_x is not None and start_y is not None:
            pa.moveTo(start_x, start_y)
            time.sleep(0.1)
        pa.dragTo(end_x, end_y, duration=duration, button=button)
        start_desc = f"({start_x}, {start_y})" if start_x is not None else "current position"
        return {"success": True, "message": f"Mouse dragged from {start_desc} to ({end_x}, {end_y})"}
    except Exception as e:
        return {"success": False, "message": f"Error dragging mouse: {str(e)}"}


@mcp.tool
def auto_mouse_position() -> dict:
    '''获取当前鼠标坐标位置
    return:
        dict, 包含 success 状态、当前鼠标 x/y 坐标和 message 信息
    '''
    try:
        pos = pa.position()
        return {"success": True, "message": f"Current mouse position: ({pos.x}, {pos.y})",
                "position": {"x": pos.x, "y": pos.y}}
    except Exception as e:
        return {"success": False, "message": f"Error getting mouse position: {str(e)}"}


# ========== 屏幕相关 ==========
@mcp.tool
def auto_screenshot(filename: str = None, region: list = None) -> dict:
    '''截取屏幕截图
    args:
        filename: str, 可选，保存的文件名，默认自动生成（如 screenshot_1620000000.png）
        region: list, 可选，截图区域 [left, top, width, height]，不传则全屏截图
    return:
        dict, 包含 success 状态、文件路径和 message 信息
    '''
    import os

    if filename is None:
        filename = f"screenshot_{int(time.time())}.png"
    try:
        if region is not None:
            pa.screenshot(filename, region=tuple(region))
        else:
            pa.screenshot(filename)
        return {"success": True, "message": f"Screenshot saved", "filepath": os.path.abspath(filename)}
    except Exception as e:
        return {"success": False, "message": f"Error taking screenshot: {str(e)}"}


@mcp.tool
def auto_get_screen_size() -> dict:
    '''获取当前屏幕分辨率
    return:
        dict, 包含 success 状态、屏幕宽高和 message 信息
    '''
    try:
        size = pa.size()
        return {"success": True, "message": f"Screen size: {size.width}x{size.height}",
                "size": {"width": size.width, "height": size.height}}
    except Exception as e:
        return {"success": False, "message": f"Error getting screen size: {str(e)}"}

if __name__ == "__main__":
    mcp.run()