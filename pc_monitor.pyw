import time
import sys
import threading
import serial
import serial.tools.list_ports
import psutil
import pystray
from PIL import Image, ImageDraw

# 全局标志，用于安全退出后台线程
running = True

def create_image():
    """动态生成一个简单的系统托盘图标（蓝色方块中间一个白圆，象征水滴）"""
    width = 64
    height = 64
    color_bg = (0, 102, 204)  # 海洋蓝
    color_fg = (255, 255, 255) # 白色
    
    image = Image.new('RGB', (width, height), color_bg)
    draw = ImageDraw.Draw(image)
    draw.ellipse((16, 16, 48, 48), fill=color_fg)
    return image

def find_esp32_port():
    """自动寻找带有特定特征的串口"""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        desc = port.description.lower()
        if 'ch340' in desc or 'usb' in desc or 'serial' in desc:
            return port.device
    if ports:
        return ports[0].device
    return None

def monitor_thread(icon):
    """后台监控与串口通信线程"""
    global running
    ser = None
    
    # 初始不弹太多通知，只在连接状态改变时提示
    last_connected = False

    while running:
        cpu_percent = psutil.cpu_percent(interval=0.5)
        
        # 尝试连接/重连串口
        if ser is None or not ser.is_open:
            port_name = find_esp32_port()
            if port_name:
                try:
                    ser = serial.Serial(port_name, 115200, timeout=1)
                    if not last_connected:
                        icon.notify(f"已连接瓶子 ({port_name})", "FloatingBottle")
                        last_connected = True
                except Exception:
                    # 串口被占用或无法打开
                    pass
            else:
                if last_connected:
                    icon.notify("已断开与瓶子的连接", "FloatingBottle")
                    last_connected = False
        
        # 发送数据
        if ser and ser.is_open:
            try:
                data_str = f"{cpu_percent}\n"
                ser.write(data_str.encode('utf-8'))
                # 动态更新鼠标悬停在托盘图标上时显示的文字
                icon.title = f"FloatingBottle CPU: {cpu_percent}%"
            except Exception:
                # 发送失败（比如线被拔了），关闭句柄等待下一次重连
                ser.close()
                ser = None
                if last_connected:
                    icon.notify("连接中断", "FloatingBottle")
                    last_connected = False

        # 控制发送频率，避免占用过多 CPU
        time.sleep(0.5)

    if ser and ser.is_open:
        ser.close()

def quit_action(icon, item):
    """点击托盘退出菜单的回调"""
    global running
    running = False
    icon.stop()

def main():
    # 创建托盘右键菜单
    menu = pystray.Menu(
        pystray.MenuItem('FloatingBottle 运行中', lambda: None, enabled=False),
        pystray.MenuItem('退出 (Quit)', quit_action)
    )
    
    # 创建托盘图标实例
    icon = pystray.Icon("FloatingBottle", create_image(), "FloatingBottle 启动中...", menu)
    
    # 启动后台监控线程
    t = threading.Thread(target=monitor_thread, args=(icon,))
    t.daemon = True
    t.start()
    
    # 阻塞启动托盘图标（必须在主线程）
    icon.run()

if __name__ == "__main__":
    main()
