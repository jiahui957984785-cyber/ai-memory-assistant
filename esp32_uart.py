"""
ESP32 IoT数据采集模块
从真实传感器获取数据并接入AI分析系统
"""

import json
import sys
import io
import time
import threading
from datetime import datetime
from typing import Callable, Optional

# Windows UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

try:
    import serial
    import serial.tools.list_ports
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False
    print("需要安装: pip install pyserial")


class ESP32DataCollector:
    """ESP32传感器数据采集器"""
    
    def __init__(
        self,
        port: str = "COM10",
        baudrate: int = 115200,
        timeout: float = 1.0
    ):
        self.port = port
        self.baudrate = baudrate
        self.serial_conn = None
        self.running = False
        self.data_buffer = []
        self.callback = None
        
        print("=" * 60)
        print("ESP32 IoT数据采集系统")
        print("=" * 60)
        
        if not SERIAL_AVAILABLE:
            print("[错误] pyserial未安装")
            return
        
        self._connect()
    
    def _connect(self) -> bool:
        """连接ESP32"""
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=0.1,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE
            )
            print(f"[连接] {self.port} @ {self.baudrate} bps - OK")
            return True
        except Exception as e:
            print(f"[错误] 无法连接 {self.port}: {e}")
            print(f"[提示] 请确认: 1) ESP32已连接 2) 串口未被占用 3) 驱动已安装")
            return False
    
    def start(self, callback: Callable[[dict], None] = None):
        """开始采集数据"""
        self.callback = callback
        self.running = True
        
        print("[开始] 数据采集启动...")
        print("-" * 60)
        
        self._read_thread = threading.Thread(target=self._read_loop, daemon=True)
        self._read_thread.start()
    
    def _read_loop(self):
        """读取数据循环"""
        buffer = ""
        
        while self.running:
            try:
                if self.serial_conn and self.serial_conn.in_waiting:
                    line = self.serial_conn.readline().decode('utf-8', errors='ignore').strip()
                    
                    if line:
                        # 尝试解析JSON
                        data = self._parse_line(line)
                        if data:
                            self.data_buffer.append(data)
                            if len(self.data_buffer) > 100:
                                self.data_buffer.pop(0)
                            
                            # 调用回调
                            if self.callback:
                                self.callback(data)
                
                time.sleep(0.01)
            except Exception as e:
                print(f"[读取错误] {e}")
                time.sleep(1)
    
    def _parse_line(self, line: str) -> Optional[dict]:
        """解析数据行"""
        # 尝试JSON格式
        if line.startswith('{'):
            try:
                return json.loads(line)
            except:
                pass
        
        # 尝试键值对格式: temp=25.5,humidity=60
        if '=' in line and ',' in line:
            try:
                parts = line.split(',')
                data = {"timestamp": datetime.now().isoformat()}
                for part in parts:
                    if '=' in part:
                        key, value = part.split('=', 1)
                        try:
                            data[key.strip()] = float(value.strip())
                        except:
                            data[key.strip()] = value.strip()
                return data
            except:
                pass
        
        # 尝试简单CSV: 25.5,60,1000
        if ',' in line:
            try:
                values = [float(v) for v in line.split(',')]
                return {
                    "timestamp": datetime.now().isoformat(),
                    "temp": values[0] if len(values) > 0 else None,
                    "humidity": values[1] if len(values) > 1 else None,
                    "pressure": values[2] if len(values) > 2 else None
                }
            except:
                pass
        
        return None
    
    def read_once(self) -> Optional[dict]:
        """读取单次数据"""
        if self.serial_conn and self.serial_conn.in_waiting:
            line = self.serial_conn.readline().decode('utf-8', errors='ignore').strip()
            return self._parse_line(line)
        return None
    
    def get_latest(self, count: int = 10) -> list:
        """获取最新的N条数据"""
        return self.data_buffer[-count:] if self.data_buffer else []
    
    def analyze_comfort(self, data: dict) -> str:
        """分析舒适度"""
        temp = data.get('temp') or data.get('temperature')
        humidity = data.get('humidity') or data.get('humid')
        
        if temp is None or humidity is None:
            return "数据不足"
        
        # 简单舒适度算法
        score = 100
        
        # 温度评估 (舒适区 20-26°C)
        if temp < 18:
            score -= (18 - temp) * 3
        elif temp > 28:
            score -= (temp - 28) * 3
        
        # 湿度评估 (舒适区 40-60%)
        if humidity < 30:
            score -= (30 - humidity) * 1.5
        elif humidity > 70:
            score -= (humidity - 70) * 1.5
        
        if score >= 80:
            return "非常舒适 😊"
        elif score >= 60:
            return "比较舒适 🙂"
        elif score >= 40:
            return "一般 😐"
        else:
            return "不舒适 😓"
    
    def stop(self):
        """停止采集"""
        self.running = False
        if self.serial_conn:
            self.serial_conn.close()
        print("[停止] 数据采集已停止")
    
    def __del__(self):
        self.stop()


def simulate_sensor_data():
    """模拟传感器数据（无ESP32时使用）"""
    import random
    
    data = {
        "timestamp": datetime.now().isoformat(),
        "temp": round(20 + random.random() * 10, 1),  # 20-30°C
        "humidity": round(40 + random.random() * 30, 1),  # 40-70%
        "pressure": round(990 + random.random() * 20, 1),  # hPa
        "light": round(random.random() * 1000, 0),  # lux
        "co2": round(400 + random.random() * 500, 0)  # ppm
    }
    return data


def demo_with_esp32():
    """使用真实ESP32的演示"""
    
    # 列出可用串口
    print("\n检测到的串口:")
    ports = list(serial.tools.list_ports.comports())
    for i, p in enumerate(ports):
        print(f"  {i+1}. {p.device}: {p.description}")
    
    # 创建采集器
    collector = ESP32DataCollector(port="COM10", baudrate=115200)
    
    if collector.serial_conn:
        # 定义回调函数
        def on_data(data):
            comfort = collector.analyze_comfort(data)
            temp = data.get('temp', 'N/A')
            humidity = data.get('humidity', 'N/A')
            print(f"温度: {temp}°C | 湿度: {humidity}% | 舒适度: {comfort}")
        
        collector.start(callback=on_data)
        
        # 运行30秒
        print("\n实时数据监控中... (30秒后自动停止)")
        try:
            time.sleep(30)
        except KeyboardInterrupt:
            print("\n用户中断")
        
        collector.stop()
    else:
        print("\n使用模拟数据继续演示...")
        demo_simulation()


def demo_simulation():
    """使用模拟数据的演示"""
    
    print("\n" + "=" * 60)
    print("ESP32 模拟数据演示")
    print("=" * 60)
    
    collector = ESP32DataCollector(port="SIMULATE")
    
    for i in range(10):
        data = simulate_sensor_data()
        comfort = collector.analyze_comfort(data)
        
        print(f"\n[{i+1}/10] 模拟传感器数据:")
        print(f"  温度: {data['temp']}°C")
        print(f"  湿度: {data['humidity']}%")
        print(f"  气压: {data['pressure']} hPa")
        print(f"  光照: {data['light']:.0f} lux")
        print(f"  CO2: {data['co2']:.0f} ppm")
        print(f"  舒适度: {comfort}")
        
        collector.data_buffer.append(data)
        time.sleep(1)
    
    print("\n" + "-" * 60)
    print("数据统计:")
    if collector.data_buffer:
        temps = [d['temp'] for d in collector.data_buffer]
        humidities = [d['humidity'] for d in collector.data_buffer]
        print(f"  平均温度: {sum(temps)/len(temps):.1f}°C")
        print(f"  平均湿度: {sum(humidities)/len(humidities):.1f}%")
        print(f"  数据条数: {len(collector.data_buffer)}")


if __name__ == "__main__":
    # 尝试真实连接，失败则模拟
    try:
        demo_with_esp32()
    except Exception as e:
        print(f"\n真实连接失败: {e}")
        print("切换到模拟模式...")
        demo_simulation()
