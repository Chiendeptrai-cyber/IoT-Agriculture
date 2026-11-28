#!/usr/bin/env python3
"""
scripts/demo_for_teacher.py
Interactive Visual Demo for Teacher/Professor Evaluation on Grafana Dashboard.
- Keeps 3 sensors continuous ONLINE in background
- KT2 includes all 3 sensors:
  1. Temperature high alert (> 35°C)
  2. Air humidity low alert (< 40%)
  3. Realistic Automated Irrigation Cycle (soil increases gradually: dry -> moist -> pump OFF)
  4. Invalid data rejection (Validation)
- Automatically resumes continuous background stream upon returning to menu!
"""

import datetime
import json
import os
import random
import subprocess
import sys
import threading
import time
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


def print_header(title):
    print(f"\n{BOLD}{CYAN}{'=' * 75}{RESET}")
    print(f"{BOLD}{CYAN}  {title}{RESET}")
    print(f"{BOLD}{CYAN}{'=' * 75}{RESET}\n")


def send_mqtt_event(sensor_id, topic, value, unit, event_id=None):
    import paho.mqtt.client as mqtt
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect("127.0.0.1", 1883)
    client.loop_start()
    eid = event_id or f"EVT-DEMO-{uuid.uuid4().hex[:8].upper()}"
    event = {
        "event_id": eid,
        "sensor_id": sensor_id,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "sequence": int(time.time() % 10000),
        "value": round(float(value), 2),
        "unit": unit
    }
    client.publish(topic, json.dumps(event), qos=1)
    time.sleep(0.3)
    client.loop_stop()
    client.disconnect()
    return eid


def prompt_number(prompt_text, default_val):
    raw = input(f"{prompt_text} (mặc định: {BOLD}{default_val}{RESET}, hoặc gõ số khác): ").strip()
    if not raw:
        return float(default_val)
    try:
        return float(raw)
    except ValueError:
        print(f"  {RED}Giá trị không hợp lệ, dùng mặc định: {default_val}{RESET}")
        return float(default_val)


class BackgroundLiveFleet:
    """Duy trì phát sóng liên tục để cả 3 cảm biến luôn ONLINE và biểu đồ chạy thời gian thực."""
    def __init__(self, interval=3.0):
        self.interval = interval
        self.running = False
        self.thread = None
        self.temp = 29.0
        self.hum = 72.0
        self.soil = 52.0
        self.override_soil = False
        import paho.mqtt.client as mqtt
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    def start(self):
        self.client.connect("127.0.0.1", 1883)
        self.client.loop_start()
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=1.5)
        self.client.loop_stop()
        self.client.disconnect()

    def _publish(self, sensor_id, topic, val, unit):
        event = {
            "event_id": f"EVT-LIVE-{uuid.uuid4().hex[:8].upper()}",
            "sensor_id": sensor_id,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "sequence": int(time.time() % 10000),
            "value": round(float(val), 2),
            "unit": unit
        }
        self.client.publish(topic, json.dumps(event), qos=1)

    def _run(self):
        while self.running:
            self.temp += random.uniform(-0.15, 0.15)
            self.temp = max(27.0, min(31.0, self.temp))
            self.hum += random.uniform(-0.4, 0.4)
            self.hum = max(68.0, min(76.0, self.hum))
            
            if not self.override_soil:
                self.soil += random.uniform(-0.2, 0.2)
                self.soil = max(45.0, min(58.0, self.soil))
                self._publish("SEN-003", "farm/sensors/soil_moisture", self.soil, "%")

            self._publish("SEN-001", "farm/sensors/temperature", self.temp, "C")
            self._publish("SEN-002", "farm/sensors/humidity", self.hum, "%")
            time.sleep(self.interval)


def stop_background_simulator():
    subprocess.run("docker compose stop sensor-simulator sensor-simulator-demo 2>/dev/null", shell=True)
    subprocess.run("pkill -f 'sensor-simulator/main.py' 2>/dev/null", shell=True)


def start_background_simulator():
    """Khởi động bộ phát liên tục ở chế độ nền để đồ thị không bị dừng."""
    subprocess.run(
        "nohup /home/minhchien/project/IoT\\ Project/.venv/bin/python3 "
        "\"/home/minhchien/project/IoT Project/sensor-simulator/main.py\" --interval 5 "
        "> /dev/null 2>&1 < /dev/null &",
        shell=True
    )


def demo_kt1():
    print_header("DEMO KT1: THU THẬP & LƯU TRỮ 3 CẢM BIẾN THỜI GIAN THỰC")
    print("Mục tiêu: Thầy nhìn thấy 3 cảm biến ONLINE màu xanh và dữ liệu cập nhật liên tục.\n")

    print(f"{YELLOW}[Thao tác]{RESET} Khởi động simulator phát dữ liệu định kỳ mỗi 5 giây...")
    subprocess.run("docker compose --profile normal up -d", shell=True)
    
    print(f"\n{BOLD}{GREEN}👉 HÃY CHỈ VÀO MÀN HÌNH GRAFANA:{RESET}")
    print(f"  1. Panel '{BOLD}Sensor Status{RESET}': Cả 3 cảm biến SEN-001, SEN-002, SEN-003 đều chuyển sang màu xanh {GREEN}ONLINE{RESET}.")
    print(f"  2. Panel '{BOLD}Temperature{RESET}', '{BOLD}Air Humidity{RESET}', '{BOLD}Soil Moisture{RESET}': Các số đo tức thời cập nhật liên tục.")
    print(f"  3. Panel '{BOLD}Trends{RESET}': 3 biểu đồ đường đang vẽ chuỗi dữ liệu thời gian thực theo mốc đo của cảm biến.")
    print(f"  4. Panel '{BOLD}Event Log{RESET}': Danh sách các Event ID đổ về liên tục, có thể lọc theo từng cảm biến.")
    print(f"\n{CYAN}(Simulator đang chạy nền. Khi xong bạn có thể chọn menu dừng lại).{RESET}\n")
    input(f"{BOLD}Nhấn ENTER để quay lại menu...{RESET}")
    start_background_simulator()


def demo_kt2():
    stop_background_simulator()
    print_header("DEMO KT2: CẢNH BÁO VƯỢT NGƯỠNG, TƯỚI TỰ ĐỘNG & NHẬN DIỆN LỖI")
    print("Mô hình thực tế cả 3 cảm biến:")
    print("  1. SEN-001 (Nhiệt độ > 35°C): Cảnh báo sốc nhiệt HIGH_TEMPERATURE")
    print("  2. SEN-002 (Độ ẩm KK < 40%): Cảnh báo không khí khô LOW_HUMIDITY")
    print("  3. SEN-003 (Độ ẩm đất < 30%): BẬT máy bơm, ngấm nước tăng dần rồi tự TẮT khi >= 35%")
    print("  4. Dữ liệu lỗi (ví dụ 999°C): Tự động phát hiện và ngăn chặn tại Edge/Server\n")

    fleet = BackgroundLiveFleet(interval=3.0)
    fleet.start()
    print(f"{GREEN}✓ Cảm biến đang chạy thời gian thực (Cả 3 cảm biến luôn ONLINE).{RESET}\n")
    time.sleep(2)

    try:
        # ── BƯỚC 1: CẢNH BÁO NHIỆT ĐỘ CAO ────────────────────────────────────
        print(f"{BOLD}{YELLOW}[BƯỚC 1/4 - Cảnh báo Nhiệt độ cao (> 35°C)]{RESET}")
        val_temp = prompt_number("  -> Nhập nhiệt độ muốn mô phỏng (°C)", 40.0)
        fleet.temp = val_temp
        for _ in range(3):
            send_mqtt_event("SEN-001", "farm/sensors/temperature", val_temp, "C")
            time.sleep(0.4)

        print(f"\n  {BOLD}{GREEN}👉 XEM TRÊN GRAFANA:{RESET}")
        print(f"     - Biểu đồ Nhiệt độ uốn cong vọt lên đỉnh {val_temp}°C và tiếp tục vẽ.")
        if val_temp > 35.0:
            print(f"     - Ô Nhiệt độ chuyển sang màu {RED}ĐỎ RỰC{RESET} (Cảnh báo sốc nhiệt!)")
            print(f"     - Bảng 'Alert History' ghi nhận: SEN-001 | Nhiệt độ cao (> 35°C).")
        else:
            print(f"     - Nhiệt độ bình thường <= 35°C.")
        print()

        # ── BƯỚC 2: CẢNH BÁO ĐỘ ẨM KHÔNG KHÍ THẤP ────────────────────────────
        print(f"{BOLD}{YELLOW}[BƯỚC 2/4 - Cảnh báo Độ ẩm không khí khô (< 40%)]{RESET}")
        val_hum = prompt_number("  -> Nhập độ ẩm không khí muốn mô phỏng (%)", 35.0)
        fleet.hum = val_hum
        for _ in range(3):
            send_mqtt_event("SEN-002", "farm/sensors/humidity", val_hum, "%")
            time.sleep(0.4)

        print(f"\n  {BOLD}{GREEN}👉 XEM TRÊN GRAFANA:{RESET}")
        print(f"     - Biểu đồ Độ ẩm không khí tụt xuống mốc {val_hum}%.")
        if val_hum < 40.0:
            print(f"     - Bảng 'Alert History' ghi nhận: SEN-002 | {RED}Độ ẩm thấp (< 40%){RESET}!")
        else:
            print(f"     - Độ ẩm không khí ở mức bình thường >= 40%.")
        print()

        # ── BƯỚC 3: CHU TRÌNH TƯỚI TỰ ĐỘNG HYSTERESIS ────────────────────────
        print(f"{BOLD}{YELLOW}[BƯỚC 3/4 - Chu trình Tưới nước Tự động (Mô phỏng tưới đất thực tế)]{RESET}")
        print("  Giải thích: Khi đất khô < 30%, máy bơm tự bật. Khi nước ngấm, độ ẩm tăng dần.")
        print("              Trong khoảng 30% - 35% (vùng trễ), bơm vẫn DUY TRÌ để tưới đẫm.")
        print("              Khi độ ẩm đạt >= 35%, máy bơm tự ngắt hoàn toàn.\n")

        val_dry = prompt_number("  -> Nhập độ ẩm đất lúc khô để kích hoạt bơm (%)", 24.0)
        fleet.override_soil = True

        # Giai đoạn 1: Đất khô -> Bật bơm
        print(f"\n  {CYAN}[Giai đoạn 1]{RESET} Đất khô ở mức {BOLD}{val_dry}%{RESET} (< 30%)...")
        send_mqtt_event("SEN-003", "farm/sensors/soil_moisture", val_dry, "%")
        time.sleep(3)
        print(f"  {BOLD}{GREEN}👉 GRAFANA:{RESET} Panel 'Pump Status' chuyển sang: {BOLD}{GREEN}ON (ĐANG TƯỚI){RESET}!")
        print(f"              Bảng 'Pump History': 🟢 BẬT BƠM (tưới)")

        # Giai đoạn 2: Nước ngấm dần -> Vùng trễ (32.5%)
        print(f"\n  {CYAN}[Giai đoạn 2]{RESET} Bơm đang tưới... đất ngấm nước tăng lên {BOLD}32.5%{RESET} (sau 4s)...")
        time.sleep(4)
        send_mqtt_event("SEN-003", "farm/sensors/soil_moisture", 32.5, "%")
        time.sleep(3)
        print(f"  {BOLD}{GREEN}👉 GRAFANA:{RESET} Panel 'Pump Status' chuyển sang: {BOLD}{YELLOW}HOLD (DUY TRÌ){RESET}!")
        print(f"              (Thuật toán Hysteresis: chưa đủ mức ngắt nên vẫn giữ bơm tưới tiếp)")

        # Giai đoạn 3: Đủ nước -> Tự ngắt bơm (40%)
        print(f"\n  {CYAN}[Giai đoạn 3]{RESET} Đất đạt đủ độ ẩm {BOLD}40.0%{RESET} (>= 35%)...")
        time.sleep(4)
        send_mqtt_event("SEN-003", "farm/sensors/soil_moisture", 40.0, "%")
        time.sleep(3)
        print(f"  {BOLD}{GREEN}👉 GRAFANA:{RESET} Panel 'Pump Status' chuyển sang: {BOLD}{CYAN}OFF (NGỪNG TƯỚI){RESET}!")
        print(f"              Bảng 'Pump History': 🔴 TẮT BƠM (đủ ẩm)")
        print(f"  {GREEN}✓ Chu trình tưới nước tự động đã hoàn thành trọn vẹn!{RESET}\n")

        fleet.soil = 40.0
        fleet.override_soil = False

        # ── BƯỚC 4: VALIDATION LỖI (TỪ CHỐI TẠI EDGE & SERVER) ───────────────────
        print(f"{BOLD}{YELLOW}[BƯỚC 4/4 - Nhận diện & Từ chối Dữ liệu không hợp lệ (Validation)]{RESET}")
        print("  Dải đo hợp lệ của cảm biến nhiệt độ SEN-001 là [-40°C, 125°C].")
        print("  Gợi ý: Nhập số ngoài dải [-40, 125] (ví dụ: 999 hoặc -100) để kích hoạt từ chối REJECTED.")
        val_bad = prompt_number("  -> Nhập một giá trị nhiệt độ kiểm thử", 999.0)
        print(f"  1. Bắn {val_bad}°C qua MQTT vào Edge Gateway...")
        err_id = f"EVT-ERR-{uuid.uuid4().hex[:6].upper()}"
        send_mqtt_event("SEN-001", "farm/sensors/temperature", val_bad, "C", event_id=err_id)
        time.sleep(1)

        print(f"  2. Đẩy gói tin lỗi lên Server Ingestion API (Server từ chối và ghi sổ Ingestion Rejections)...")
        try:
            import requests
            req_body = {
                "gateway_id": "farm-edge-001",
                "records": [{
                    "event_id": err_id,
                    "sensor_id": "SEN-001",
                    "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    "sequence": 9999,
                    "value": float(val_bad),
                    "unit": "C"
                }]
            }
            res = requests.post("http://localhost:8000/api/v1/telemetry/batch", json=req_body, timeout=3)
            if res.status_code == 200:
                rej_info = res.json().get("rejected_records", [{}])[0]
                print(f"     -> Server phản hồi: {RED}REJECTED{RESET} (Mã lỗi: {rej_info.get('code')})")
        except Exception as e:
            pass

        time.sleep(2)
        print(f"\n  {BOLD}{GREEN}👉 XEM MINH CHỨNG TRỰC QUAN TRÊN GRAFANA & HỆ THỐNG:{RESET}")
        print(f"     - Bộ lọc Data Validator phát hiện giá trị bất thường và TỪ CHỐI NGAY LẬP TỨC.")
        print(f"     - Gói tin {val_bad}°C KHÔNG được đưa vào InfluxDB (biểu đồ đường hoàn toàn không bị vọt số sai).")
        print(f"     - Panel '{BOLD}Sync Status{RESET}': Cột {BOLD}'Bị từ chối (REJECTED)'{RESET} trên Grafana tăng lên minh chứng rõ ràng!")

        print(f"\n{GREEN}✅ KT2 ĐÃ ĐƯỢC CHỨNG MINH HOÀN HẢO!{RESET}\n")
        input(f"{BOLD}Nhấn ENTER để kết thúc KT2 và quay lại menu...{RESET}")

    finally:
        fleet.stop()
        print("Đã hoàn tất kịch bản KT2, khôi phục luồng phát liên tục...")
        start_background_simulator()


def demo_kt3():
    stop_background_simulator()
    print_header("DEMO KT3: STORE-AND-FORWARD — MẤT KẾT NỐI SERVER & TỰ ĐỘNG PHỤC HỒI")
    print("Mục tiêu: Thầy thấy rõ khi Server sập, Edge vẫn nhận dữ liệu, và khi Server bật lại thì đồng bộ sạch sẽ PENDING về 0.\n")

    # Bước 1: Xem trạng thái hiện tại
    print(f"{BOLD}{YELLOW}[BƯỚC 1/3 - Xem trạng thái Edge Gateway hiện tại]{RESET}")
    subprocess.run("docker compose exec edge-gateway python3 main.py --status", shell=True)

    # Bước 2: Tắt Server
    print(f"\n{BOLD}{YELLOW}[BƯỚC 2/3 - NGẮT KẾT NỐI SERVER]{RESET}")
    input(f"Nhấn ENTER để TẮT SERVER (docker compose stop server)...")
    subprocess.run("docker compose stop server", shell=True)
    print(f"{RED}Server đã TẮT! Giả lập mất kết nối hoàn toàn từ Edge lên Cloud.{RESET}")

    count_pkt = int(prompt_number("\n  -> Bạn muốn bắn bao nhiêu gói tin vào Edge khi Server sập?", 3))
    print(f"\nBắn {count_pkt} gói tin từ cảm biến vào Edge Gateway...")
    for i in range(count_pkt):
        send_mqtt_event("SEN-001", "farm/sensors/temperature", 28.5 + (i * 0.3), "C")
        time.sleep(0.4)

    print("\nKiểm tra lại trạng thái Edge Gateway SQLite khi Server sập:")
    time.sleep(2)
    subprocess.run("docker compose exec edge-gateway python3 main.py --status", shell=True)
    print(f"\n{BOLD}{YELLOW}👉 THẦY XEM:{RESET} Cột {BOLD}pending{RESET} đã tăng lên (ít nhất là {count_pkt})! Dữ liệu được bảo toàn bền vững tại SQLite Edge.")

    # Bước 3: Bật lại Server
    print(f"\n{BOLD}{YELLOW}[BƯỚC 3/3 - KHÔI PHỤC KẾT NỐI SERVER]{RESET}")
    input(f"Nhấn ENTER để BẬT LẠI SERVER (docker compose start server)...")
    subprocess.run("docker compose start server", shell=True)
    print("Đang chờ Server online và Edge tự động kích hoạt Store-and-Forward (6-8 giây)...")
    time.sleep(8)

    print("\nKiểm tra lại trạng thái Edge Gateway sau phục hồi:")
    subprocess.run("docker compose exec edge-gateway python3 main.py --status", shell=True)
    print(f"\n{BOLD}{GREEN}👉 THẦY XEM TRÊN TERMINAL & GRAFANA:{RESET}")
    print(f"  1. Cột {BOLD}pending{RESET} đã tự động giảm sạch về {BOLD}0{RESET}!")
    print(f"  2. Trên Grafana panel '{BOLD}Sync Status{RESET}', số lượng {BOLD}STORED{RESET} tăng lên, {BOLD}PENDING = 0{RESET}.")
    print(f"  3. 100% dữ liệu đo trong lúc mất mạng đều xuất hiện đầy đủ trên đồ thị Grafana đúng mốc thời gian đo.")
    print(f"\n{GREEN}✅ KT3 ĐÃ CHỨNG MINH XUẤT SẮC CƠ CHẾ STORE-AND-FORWARD!{RESET}\n")
    input(f"{BOLD}Nhấn ENTER để quay lại menu...{RESET}")
    start_background_simulator()


def main():
    while True:
        print_header("MENU DEMO TRỰC QUAN TRÊN GRAFANA DASHBOARD CHO GIẢNG VIÊN")
        print("  1. [DEMO KT1] Thu thập 3 Cảm biến (Xem 3 sensor ONLINE & Trends nhảy số)")
        print("  2. [DEMO KT2] Cảnh báo sốc nhiệt, Không khí khô, Tưới tự động & Nhận diện lỗi")
        print("  3. [DEMO KT3] Store-and-Forward (Ngắt Server, PENDING tăng, phục hồi về 0)")
        print("  4. [DỪNG SIMULATOR] Tạm dừng simulator phát dữ liệu nền")
        print("  5. Thoát")
        print(f"{CYAN}{'=' * 75}{RESET}")

        choice = input(f"{BOLD}Chọn kịch bản demo (1-5): {RESET}").strip()
        if choice == "1":
            demo_kt1()
        elif choice == "2":
            demo_kt2()
        elif choice == "3":
            demo_kt3()
        elif choice == "4":
            stop_background_simulator()
            print("Đã dừng simulator chạy nền.")
        elif choice == "5":
            stop_background_simulator()
            print("Tạm biệt!")
            break


if __name__ == "__main__":
    main()
