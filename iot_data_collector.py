"""
IoT数据采集 + AI分析系统
模拟ESP32传感器数据采集 + AI智能分析
"""

import json
import sys
import io
import random
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

# Windows UTF-8支持
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


@dataclass
class SensorData:
    """传感器数据结构"""
    device_id: str
    sensor_type: str
    value: float
    unit: str
    timestamp: str
    location: str = "室内"
    
    def to_dict(self):
        return asdict(self)


class IoTDataCollector:
    """
    IoT数据采集器
    
    功能：
    1. 模拟传感器数据采集
    2. 数据清洗和格式化
    3. 异常检测
    4. AI分析建议
    """
    
    def __init__(self, device_id: str = "ESP32_001"):
        self.device_id = device_id
        self.data_buffer: List[SensorData] = []
        self.alert_threshold = {
            "temperature": {"min": 15, "max": 35, "unit": "C"},
            "humidity": {"min": 30, "max": 80, "unit": "%"},
            "co2": {"min": 0, "max": 1000, "unit": "ppm"},
            "light": {"min": 0, "max": 1000, "unit": "lux"}
        }
        print(f"[IoT] 设备 {device_id} 初始化完成")
    
    def collect_data(self, sensor_type: str = None) -> SensorData:
        """采集单个传感器数据"""
        if sensor_type is None:
            sensor_type = random.choice(["temperature", "humidity", "co2", "light"])
        
        # 模拟数据生成
        if sensor_type == "temperature":
            value = round(random.uniform(18, 32), 1)
            unit = "C"
        elif sensor_type == "humidity":
            value = round(random.uniform(40, 75), 1)
            unit = "%"
        elif sensor_type == "co2":
            value = round(random.uniform(400, 900), 0)
            unit = "ppm"
        else:  # light
            value = round(random.uniform(100, 800), 0)
            unit = "lux"
        
        data = SensorData(
            device_id=self.device_id,
            sensor_type=sensor_type,
            value=value,
            unit=unit,
            timestamp=datetime.now().isoformat(),
            location="办公室"
        )
        
        self.data_buffer.append(data)
        return data
    
    def collect_all(self) -> List[SensorData]:
        """采集所有传感器数据"""
        return [self.collect_data(st) for st in ["temperature", "humidity", "co2", "light"]]
    
    def check_anomalies(self, data: SensorData) -> Optional[str]:
        """检测数据异常"""
        threshold = self.alert_threshold.get(data.sensor_type)
        if not threshold:
            return None
        
        if data.value < threshold["min"]:
            return f"[警告] {data.sensor_type}过低: {data.value}{data.unit} (最低: {threshold['min']})"
        elif data.value > threshold["max"]:
            return f"[警告] {data.sensor_type}过高: {data.value}{data.unit} (最高: {threshold['max']})"
        
        return None
    
    def analyze_environment(self, data_list: List[SensorData] = None) -> Dict:
        """AI环境分析"""
        if data_list is None:
            data_list = self.collect_all()
        
        # 提取数据
        temp = next((d.value for d in data_list if d.sensor_type == "temperature"), 0)
        humidity = next((d.value for d in data_list if d.sensor_type == "humidity"), 0)
        co2 = next((d.value for d in data_list if d.sensor_type == "co2"), 0)
        light = next((d.value for d in data_list if d.sensor_type == "light"), 0)
        
        # 智能分析
        analysis = {
            "summary": "",
            "comfort_score": 0,
            "suggestions": [],
            "alerts": [],
            "raw_data": [d.to_dict() for d in data_list]
        }
        
        # 计算舒适度评分 (0-100)
        score = 100
        
        # 温度评估
        if 20 <= temp <= 26:
            analysis["suggestions"].append("温度适宜")
        elif temp < 20:
            analysis["suggestions"].append("温度偏低，建议开启暖气")
            score -= 15
        else:
            analysis["suggestions"].append("温度偏高，建议开启空调或通风")
            score -= 15
        
        # 湿度评估
        if 40 <= humidity <= 60:
            analysis["suggestions"].append("湿度舒适")
        elif humidity < 40:
            analysis["suggestions"].append("空气干燥，建议使用加湿器")
            score -= 10
        else:
            analysis["suggestions"].append("空气潮湿，建议除湿")
            score -= 10
        
        # CO2评估
        if co2 < 600:
            analysis["suggestions"].append("空气质量优秀")
        elif co2 < 800:
            analysis["suggestions"].append("空气质量良好，建议适度通风")
            score -= 10
        elif co2 < 1000:
            analysis["suggestions"].append("CO2浓度偏高，建议开窗通风")
            analysis["alerts"].append("CO2警告")
            score -= 20
        else:
            analysis["suggestions"].append("CO2浓度过高，请立即通风！")
            analysis["alerts"].append("CO2危险")
            score -= 30
        
        # 光照评估
        if 300 <= light <= 700:
            analysis["suggestions"].append("光照强度适中")
        elif light < 300:
            analysis["suggestions"].append("光照不足，建议增加照明")
            score -= 5
        else:
            analysis["suggestions"].append("光照过强，注意遮阳")
            score -= 5
        
        analysis["comfort_score"] = max(0, min(100, score))
        
        # 总体评价
        if analysis["comfort_score"] >= 80:
            analysis["summary"] = "环境舒适，适合工作"
        elif analysis["comfort_score"] >= 60:
            analysis["summary"] = "环境一般，有改善空间"
        else:
            analysis["summary"] = "环境较差，建议改善"
        
        return analysis
    
    def generate_report(self) -> str:
        """生成分析报告"""
        data_list = self.collect_all()
        analysis = self.analyze_environment(data_list)
        
        report_lines = [
            "=" * 60,
            "IoT环境监测报告",
            "=" * 60,
            f"设备: {self.device_id}",
            f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "-" * 60,
            "【传感器数据】",
        ]
        
        for d in data_list:
            status = ""
            anomaly = self.check_anomalies(d)
            if anomaly:
                status = anomaly
                analysis["alerts"].append(anomaly)
            report_lines.append(f"  {d.sensor_type:12} : {d.value:8.2f} {d.unit}  {status}")
        
        report_lines.extend([
            "-" * 60,
            "【AI分析结果】",
            f"  舒适度评分: {analysis['comfort_score']}/100",
            f"  总体评价: {analysis['summary']}",
            "-" * 60,
            "【建议】",
        ])
        
        for i, suggestion in enumerate(analysis["suggestions"], 1):
            report_lines.append(f"  {i}. {suggestion}")
        
        if analysis["alerts"]:
            report_lines.append("-" * 60)
            report_lines.append("【警报】")
            for alert in analysis["alerts"]:
                report_lines.append(f"  ! {alert}")
        
        report_lines.append("=" * 60)
        
        return "\n".join(report_lines)


# ============================================
# IoT + AI记忆系统集成
# ============================================

class SmartIoTAssistant:
    """
    智能IoT助手
    将IoT数据采集 + AI记忆系统结合
    """
    
    def __init__(self, device_id: str = "ESP32_001", user_id: str = "iot_user"):
        self.collector = IoTDataCollector(device_id)
        self.user_id = user_id
        self.user_preferences = {}
        self.analysis_history = []
        print(f"[SmartIoT] 智能IoT助手初始化完成")
    
    def learn_user_preferences(self, preference_type: str, preference_value):
        """学习用户偏好"""
        self.user_preferences[preference_type] = preference_value
        print(f"[偏好] 学习用户偏好: {preference_type} = {preference_value}")
    
    def personalized_analysis(self) -> Dict:
        """个性化分析（结合用户偏好）"""
        analysis = self.collector.analyze_environment()
        
        # 结合用户偏好调整建议
        if self.user_preferences.get("temp_preference"):
            pref_temp = self.user_preferences["temp_preference"]
            temp_data = next(
                (d for d in analysis["raw_data"] if d["sensor_type"] == "temperature"),
                None
            )
            if temp_data and abs(temp_data["value"] - pref_temp) > 3:
                analysis["suggestions"].append(
                    f"您偏好温度{pref_temp}C，当前{temp_data['value']}C有差异"
                )
        
        # 保存分析历史
        self.analysis_history.append({
            "timestamp": datetime.now().isoformat(),
            "score": analysis["comfort_score"],
            "alerts": analysis["alerts"]
        })
        
        return analysis
    
    def query_status(self, query: str) -> str:
        """自然语言查询状态"""
        data_list = self.collector.collect_all()
        
        if "温度" in query:
            temp = next((d for d in data_list if d.sensor_type == "temperature"), None)
            if temp:
                return f"当前温度是{temp.value}{temp.unit}"
        
        if "湿度" in query:
            hum = next((d for d in data_list if d.sensor_type == "humidity"), None)
            if hum:
                return f"当前湿度是{hum.value}{hum.unit}"
        
        if "co2" in query.lower() or "二氧化碳" in query:
            co2 = next((d for d in data_list if d.sensor_type == "co2"), None)
            if co2:
                status = "正常" if co2.value < 800 else "偏高"
                return f"当前CO2浓度是{co2.value}{co2.unit}，{status}"
        
        if "舒适" in query or "怎么样" in query:
            analysis = self.collector.analyze_environment()
            return f"环境舒适度评分：{analysis['comfort_score']}/100，{analysis['summary']}"
        
        return "请具体询问温度、湿度、CO2或环境状况"
    
    def get_insights(self) -> str:
        """获取历史洞察"""
        if not self.analysis_history:
            return "暂无历史数据"
        
        scores = [h["score"] for h in self.analysis_history]
        avg_score = sum(scores) / len(scores)
        
        insights = [
            f"过去{len(self.analysis_history)}次分析中，",
            f"平均舒适度评分: {avg_score:.1f}/100",
        ]
        
        # 统计警报
        all_alerts = []
        for h in self.analysis_history:
            all_alerts.extend(h.get("alerts", []))
        
        if all_alerts:
            insights.append(f"共出现{len(all_alerts)}次警报")
            # 最常见问题
            alert_types = {}
            for a in all_alerts:
                key = a.split("]")[1].strip() if "]" in a else a
                alert_types[key] = alert_types.get(key, 0) + 1
            most_common = max(alert_types.items(), key=lambda x: x[1])
            insights.append(f"最常见问题: {most_common[0]}（{most_common[1]}次）")
        
        return "，".join(insights)


# ============================================
# 演示
# ============================================

def demo():
    """IoT + AI系统演示"""
    
    print("\n" + "=" * 70)
    print("  IoT数据采集 + AI智能分析系统")
    print("=" * 70)
    
    # 创建智能IoT助手
    iot = SmartIoTAssistant(device_id="ESP32_LAB_001", user_id="demo_user")
    
    # 学习用户偏好
    print("\n--- 学习用户偏好 ---")
    iot.learn_user_preferences("temp_preference", 24)
    iot.learn_user_preferences("hate_humid", True)
    
    # 采集并分析数据
    print("\n--- 实时数据采集 ---")
    data = iot.collector.collect_all()
    for d in data:
        print(f"  {d.sensor_type}: {d.value}{d.unit}")
    
    # 自然语言查询
    print("\n--- 自然语言查询 ---")
    queries = [
        "现在温度多少？",
        "环境怎么样？",
        "CO2浓度如何？"
    ]
    for q in queries:
        print(f"  Q: {q}")
        print(f"  A: {iot.query_status(q)}\n")
    
    # 多次分析收集历史
    print("\n--- 历史数据分析 ---")
    for i in range(3):
        iot.personalized_analysis()
    
    insights = iot.get_insights()
    print(f"  洞察: {insights}")
    
    # 生成完整报告
    print("\n--- 完整环境报告 ---")
    report = iot.collector.generate_report()
    print(report)
    
    print("\n" + "=" * 70)
    print("演示完成！")
    print("=" * 70)


if __name__ == "__main__":
    demo()
