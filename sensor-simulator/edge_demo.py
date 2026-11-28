"""Deterministic MQTT inputs with detailed execution logs and interactive input."""

import argparse
from datetime import datetime, timezone
import json
import logging
import random
import sys
import threading
import time
import uuid
import urllib.request
import urllib.error

from mqtt_common import add_mqtt_arguments, sensor_routes
from mqtt_publisher import MqttPublisher
from sensor_base import generate_event_id

LOG = logging.getLogger("EDGE_DEMO")


def prompt_number(prompt_text, default_val):
    print(f"\n👉 {prompt_text} (nhấn ENTER để lấy: {default_val}, hoặc gõ số): ", end="", flush=True)
    if not sys.stdin.isatty():
        print(default_val)
        return float(default_val)
    try:
        raw = sys.stdin.readline().strip()
        if not raw:
            return float(default_val)
        return float(raw)
    except Exception:
        return float(default_val)


class BackgroundStream:
    """Duy trì phát sóng ngầm êm ái (không in log ra terminal) để cảm biến luôn ONLINE."""
    def __init__(self, publisher, interval=3.0):
        self.publisher = publisher
        self.interval = interval
        self.running = False
        self.thread = None
        self.temp = 29.0
        self.hum = 72.0
        self.soil = 52.0
        self.override_soil = False

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=1.0)

    def _publish(self, sensor_id, topic, val, unit):
        event = {
            "event_id": generate_event_id(),
            "sensor_id": sensor_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "sequence": int(time.time() % 10000),
            "value": round(float(val), 2),
            "unit": unit
        }
        self.publisher.publish(event)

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_mqtt_arguments(parser)
    parser.add_argument("--interval", type=float, default=2.0)
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s]: %(message)s",
        datefmt="%H:%M:%S"
    )

    print("\n" + "=" * 75)
    print("  KỊCH BẢN KIỂM THỬ EDGE GATEWAY (KT2) KÈM LOG THEO TỪNG BƯỚC")
    print("=" * 75)

    publisher = MqttPublisher(args.host, args.port, args.qos)
    try:
        publisher.start()
        LOG.info("Đã kết nối MQTT Broker %s:%s (QoS %s)", args.host, args.port, args.qos)
    except Exception as exc:
        LOG.error("Không thể kết nối MQTT: %s", exc)
        return

    routes = sensor_routes()
    seq_counter = {}

    def send_step_event(topic, val, custom_event_id=None):
        sensor_id, unit = routes[topic]
        seq_counter[sensor_id] = seq_counter.get(sensor_id, 0) + 1
        eid = custom_event_id or generate_event_id()
        event = {
            "event_id": eid,
            "sensor_id": sensor_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "sequence": seq_counter[sensor_id],
            "value": round(float(val), 2),
            "unit": unit
        }
        publisher.publish(event)
        LOG.info("ĐÃ GỬI -> Topic=%s | Sensor=%s | Giá trị=%s%s | ID=%s", topic, sensor_id, val, unit, eid)
        return eid

    # Luồng phát ngầm giữ ONLINE
    stream = BackgroundStream(publisher, interval=3.0)
    stream.start()

    try:
        # BƯỚC 1: Nhiệt độ cao
        print("\n" + "-" * 70)
        print(" [BƯỚC 1/4] CẢNH BÁO NHIỆT ĐỘ VƯỢT NGƯỠNG (> 35°C)")
        print("-" * 70)
        t_val = prompt_number("Nhập nhiệt độ (°C)", 40.0)
        stream.temp = t_val
        for _ in range(3):
            send_step_event("farm/sensors/temperature", t_val)
            time.sleep(0.3)
        LOG.info("-> Kết quả trên Grafana: Ô Nhiệt độ chuyển ĐỎ RỰC, Alert History ghi nhận cảnh báo.")
        time.sleep(1.0)

        # BƯỚC 2: Độ ẩm không khí thấp
        print("\n" + "-" * 70)
        print(" [BƯỚC 2/4] CẢNH BÁO ĐỘ ẨM KHÔNG KHÍ THẤP (< 40%)")
        print("-" * 70)
        h_val = prompt_number("Nhập độ ẩm không khí (%)", 35.0)
        stream.hum = h_val
        for _ in range(3):
            send_step_event("farm/sensors/humidity", h_val)
            time.sleep(0.3)
        LOG.info("-> Kết quả trên Grafana: Alert History ghi nhận cảnh báo độ ẩm thấp.")
        time.sleep(1.0)

        # BƯỚC 3: Chu trình tưới tự động
        print("\n" + "-" * 70)
        print(" [BƯỚC 3/4] CHU TRÌNH TƯỚI TỰ ĐỘNG HYSTERESIS")
        print("-" * 70)
        s_val = prompt_number("Nhập độ ẩm đất lúc khô (< 30%)", 24.0)
        stream.override_soil = True

        LOG.info("[Giai đoạn 1] Bắn độ ẩm đất khô %s%% (< 30%%)", s_val)
        send_step_event("farm/sensors/soil_moisture", s_val)
        time.sleep(3.0)
        LOG.info("-> Grafana: Bật bơm -> Panel Pump Status chuyển sang ON (màu xanh)")

        LOG.info("[Giai đoạn 2] Đất ngấm nước tăng lên 32.5%% (Vùng trễ 30%% - 35%%)")
        send_step_event("farm/sensors/soil_moisture", 32.5)
        time.sleep(3.0)
        LOG.info("-> Grafana: Giữ bơm -> Panel Pump Status chuyển sang HOLD (màu cam)")

        LOG.info("[Giai đoạn 3] Đất đủ nước đạt 40.0%% (>= 35%%)")
        send_step_event("farm/sensors/soil_moisture", 40.0)
        time.sleep(3.0)
        LOG.info("-> Grafana: Ngắt bơm -> Panel Pump Status chuyển sang OFF (màu xanh dương)")

        stream.soil = 40.0
        stream.override_soil = False

        # BƯỚC 4: Kiểm thử dữ liệu lỗi & Từ chối REJECTED
        print("\n" + "-" * 70)
        print(" [BƯỚC 4/4] KIỂM THỬ TỪ CHỐI DỮ LIỆU LỖI (REJECTED)")
        print("-" * 70)
        print(" (Dải vật lý hợp lệ [-40, 125]. Nhập ngoài dải như 999 để kích hoạt REJECTED)")
        bad_val = prompt_number("Nhập nhiệt độ lỗi kiểm thử", 999.0)
        err_id = f"EVT-ERR-{uuid.uuid4().hex[:6].upper()}"

        LOG.info("1. Bắn %s°C vào Edge Gateway qua MQTT (cách ly vào quarantine)...", bad_val)
        send_step_event("farm/sensors/temperature", bad_val, custom_event_id=err_id)
        time.sleep(0.5)

        LOG.info("2. Gửi bản tin vi phạm lên Server Ingestion API...")
        try:
            req_body = {
                "gateway_id": "farm-edge-001",
                "records": [{
                    "event_id": err_id,
                    "sensor_id": "SEN-001",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "sequence": 9999,
                    "value": float(bad_val),
                    "unit": "C"
                }]
            }
            req_data = json.dumps(req_body).encode("utf-8")
            req = urllib.request.Request(
                "http://server:8000/api/v1/telemetry/batch",
                data=req_data,
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=3) as res:
                if res.status == 200:
                    resp_json = json.loads(res.read().decode("utf-8"))
                    rej_info = resp_json.get("rejected_records", [{}])[0]
                    LOG.warning("SERVER REJECTED: Mã lỗi=%s", rej_info.get("code"))
        except Exception as e:
            LOG.error("Lỗi gửi server: %s", e)

        time.sleep(1.0)
        LOG.info("-> Grafana: Gói tin %s°C bị chặn, cột 'Bị từ chối (REJECTED)' tăng lên!", bad_val)

        print("\n" + "=" * 75)
        print("  HOÀN THÀNH KỊCH BẢN KT2 THÀNH CÔNG!")
        print("=" * 75 + "\n")

    finally:
        stream.stop()
        publisher.close()


if __name__ == "__main__":
    main()
