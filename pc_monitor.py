import time
import sys
import serial
import serial.tools.list_ports
import psutil

def find_esp32_port():
    """自动寻找带有 CH340 或 ESP32 等特征的串口"""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        desc = port.description.lower()
        if 'ch340' in desc or 'usb' in desc or 'serial' in desc:
            return port.device
    
    # 如果没找到特定的，返回第一个可用的，如果没有则返回 None
    if ports:
        return ports[0].device
    return None

def main():
    print("🌊 FloatingBottle PC 资源监控器 🌊")
    print("=" * 40)
    
    # 允许用户通过命令行指定串口，如: python pc_monitor.py COM7
    port_name = sys.argv[1] if len(sys.argv) > 1 else find_esp32_port()
    
    if not port_name:
        print("❌ 未能自动找到串口！请确保设备已连接。")
        print("使用方法: python pc_monitor.py <串口号>")
        return

    print(f"🔌 正在连接串口: {port_name} ...")
    
    try:
        ser = serial.Serial(port_name, 115200, timeout=1)
        print("✅ 连接成功！按 Ctrl+C 退出。\n")
    except Exception as e:
        print(f"❌ 串口连接失败: {e}")
        return

    try:
        while True:
            # 获取 CPU 占用率（间隔 0.5 秒）
            cpu_percent = psutil.cpu_percent(interval=0.5)
            
            # 构建并发送数据，末尾带 \n 以便设备端 readStringUntil 解析
            data_str = f"{cpu_percent}\n"
            ser.write(data_str.encode('utf-8'))
            
            # 控制台输出一下当前状态
            bars = int(cpu_percent / 5)
            bar_str = "█" * bars + "░" * (20 - bars)
            print(f"\r💻 CPU: {cpu_percent:5.1f}% | {bar_str} ➡️ 发送至瓶子", end="")
            
            # 延时一点时间
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 监控已停止。")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()

if __name__ == "__main__":
    main()
