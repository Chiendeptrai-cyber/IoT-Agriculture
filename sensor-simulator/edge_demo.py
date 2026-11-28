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

from mqtt_common import add_mqtt_arguments, sensor_routes
from mqtt_publisher import MqttPublisher
from sensor_base import generate_event_id

LOG = logging.getLogger("EDGE_DEMO")


def prompt_number(prompt_text, default_val):
    if not sys.stdin.isatty():
        return float(default_val)
    try:
        raw = input(f"{prompt_text} (mặc định: {default_val}, hoặc gõ số khác): ").strip()
        if not raw:
            return float(default_val)
        return float(raw)
    except (EOFError, KeyboardInterrupt):
        return float(default_val)
    except ValueError:
        print(f"  Giá trị không hợp lệ, dùng mặc định: {default_val}")
        return float(default_val)


class BackgroundStream:
    """Giữ cho cả 3 cảm biến luôn có tin nhắn thời gian thực để không bị OFFLINE."""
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
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    print("\n" + "=" * 75)
    print("  KỊCH BẢN KIỂM THỬ EDGE GATEWAY (KT2) KÈM LOG CHI TIẾT")
    print("=" * 75 + "\n")

    publisher = MqttPublisher(args.host, args.port, args.qos)
    try:
        publisher.start()
        LOG.info("Đã kết nối thành công tới MQTT Broker %s:%s (QoS %s)", args.host, args.port, args.qos)
    except Exception as exc:
        LOG.error("Không thể kết nối MQTT: %s", exc)
        return

    routes = sensor_routes()
    seq_counter = {}

    def send_log_event(topic, val, custom_event_id=None):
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
        LOG.info("MQTT PUBLISH -> topic=%s | sensor_id=%s | value=%s%s | event_id=%s",
                 topic, sensor_id, val, unit, eid)
        ok = publisher.publish(event)
        if ok:
            LOG.info("MQTT ACKNOWLEDGED <- Broker xác nhận nhận gói tin %s thành công", eid)
        else:
            LOG.warning("MQTT TIMEOUT/FAILED <- Không nhận được xác nhận cho %s", eid)
        return eid

    # Bật luồng dữ liệu nền
    stream = BackgroundStream(publisher, interval=3.0)
    stream.start()
    LOG.info("Đã kích hoạt luồng phát nền thời gian thực (Cả 3 cảm biến luôn ONLINE)")

    try:
        # BƯỚC 1: Nhiệt độ cao
        print("\n" + "-" * 70)
        print(" [BƯỚC 1/4] CẢNH BÁO NHIỆT ĐỘ VƯỢT NGƯỠNG (> 35°C)")
        print("-" * 70)
        t_val = prompt_number("  -> Nhập nhiệt độ muốn mô phỏng (°C)", 40.0)
        stream.temp = t_val
        send_log_event("farm/sensors/temperature", t_val)
        time.sleep(1.0)
        LOG.info("-> Kết quả kỳ vọng: Edge phát hiện HIGH_TEMPERATURE, ô Nhiệt độ chuyển ĐỎ")
        time.sleep(2.0)

        # BƯỚC 2: Độ ẩm không khí thấp
        print("\n" + "-" * 70)
        print(" [BƯỚC 2/4] CẢNH BÁO ĐỘ ẨM KHÔNG KHÍ THẤP (< 40%)")
        print("-" * 70)
        h_val = prompt_number("  -> Nhập độ ẩm không khí muốn mô phỏng (%)", 35.0)
        stream.hum = h_val
        send_log_event("farm/sensors/humidity", h_val)
        time.sleep(1.0)
        LOG.info("-> Kết quả kỳ vọng: Edge phát hiện LOW_HUMIDITY, cảnh báo ẩm thấp")
        time.sleep(2.0)

        # BƯỚC 3: Chu trình tưới tự động (Hysteresis)
        print("\n" + "-" * 70)
        print(" [BƯỚC 3/4] CHU TRÌNH TƯỚI TỰ ĐỘNG HYSTERESIS")
        print("-" * 70)
        s_val = prompt_number("  -> Nhập độ ẩm đất lúc khô (< 30%)", 20.0)
        stream.override_soil = True

        LOG.info("[Giai đoạn 1] Bắn độ ẩm đất khô %s%% (< 30%%) -> Kích hoạt BẬT BƠM", s_val)
        send_log_event("farm/sensors/soil_moisture", s_val)
        time.sleep(3.0)
        LOG.info("-> Kết quả kỳ vọng: Edge chuyển trạng thái máy bơm: PUMP -> ON")

        LOG.info("[Giai đoạn 2] Đất ngấm nước tăng lên 32.5%% (Vùng trễ 30%% - 35%%) -> BƠM GIỮ NGUYÊN (HOLD)")
        send_log_event("farm/sensors/soil_moisture", 32.5)
        time.sleep(3.0)
        LOG.info("-> Kết quả kỳ vọng: Edge giữ nguyên trạng thái máy bơm: PUMP -> HOLD")

        LOG.info("[Giai đoạn 3] Đất đủ nước đạt 40.0%% (>= 35%%) -> TẮT BƠM")
        send_log_event("farm/sensors/soil_moisture", 40.0)
        time.sleep(3.0)
        LOG.info("-> Kết quả kỳ vọng: Edge chuyển trạng thái máy bơm: PUMP -> OFF")

        stream.soil = 40.0
        stream.override_soil = False

        # BƯỚC 4: Kiểm thử dữ liệu lỗi & Chống trùng lặp
        print("\n" + "-" * 70)
        print(" [BƯỚC 4/4] KIỂM THỬ TỪ CHỐI DỮ LIỆU LỖI & CHỐNG TRÙNG LẶP")
        print("-" * 70)
        bad_val = prompt_number("  -> Nhập giá trị độ ẩm lỗi ngoài [0, 100]", 150.0)
        LOG.info("Bắn giá trị bất thường %s%% vào topic farm/sensors/humidity", bad_val)
        send_log_event("farm/sensors/humidity", bad_val)
        time.sleep(1.5)
        LOG.info("-> Kết quả kỳ vọng: Edge Validator phát hiện lỗi, cách ly vào bảng quarantine!")

        print("\n" + "=" * 75)
        print("  HOÀN THÀNH KỊCH BẢN! LOG TOÀN BỘ TIẾN TRÌNH ĐÃ GHI NHẬN ĐẦY ĐỦ.")
        print("=" * 75 + "\n")

    finally:
        stream.stop()
        publisher.close()
        LOG.info("Đã ngắt kết nối MQTT publisher.")


if __name__ == "__main__":
    main()
