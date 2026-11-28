# Software-Defined Smart Agriculture Monitoring System

Hệ thống giám sát nông nghiệp thông minh mô phỏng bằng phần mềm theo mô hình IoT nhiều tầng (**Multi-tier IoT Architecture**):
- **Tầng Cảm biến (Sensor Simulation Layer)**: Mô phỏng 3 cảm biến (`SEN-001` Nhiệt độ °C, `SEN-002` Độ ẩm không khí %, `SEN-003` Độ ẩm đất %) với các chế độ `NORMAL`, `ANOMALY`, `OFFLINE`.
- **Tầng Truyền thông (Communication Layer)**: Truyền tin chuẩn JSON 6 trường qua Eclipse Mosquitto MQTT Broker (QoS 1, Topic phân cấp).
- **Tầng Biên (Edge Computing Layer)**: Edge Gateway xác thực dữ liệu, phân loại (`VALID`, `INVALID`, `REJECT`), lưu trữ bền vững SQLite (WAL mode), xử lý cảnh báo ngưỡng, điều khiển máy bơm ảo có trễ (Hysteresis), theo dõi sức khỏe cảm biến (`ONLINE` / `STALE` / `OFFLINE`), và cơ chế Store-and-Forward khi mất mạng.
- **Tầng Máy chủ & Lưu trữ (Server Layer)**: FastAPI REST API, PostgreSQL (Event ledger, Idempotency theo `event_id`, Quản lý lỗi), InfluxDB v2 (Lưu trữ Time-series theo mốc thời gian đo của cảm biến).
- **Tầng Trực quan hóa (Visualization Layer)**: Grafana Dashboard 9 panels hiển thị chỉ số tức thời, biểu đồ xu hướng, trạng thái thiết bị và tình trạng đồng bộ dữ liệu.

---

## 1. Cài Đặt Môi Trường (Setup)

### Yêu cầu tiên quyết:
- **Python 3.10+** (khuyến nghị 3.12)
- **Docker** & **Docker Compose v2**

### Thiết lập Virtual Environment (để chạy test và scripts):
```bash
# Di chuyển vào thư mục dự án
cd "$HOME/project/IoT Project"

# 1. Tạo môi trường ảo Python:
python3 -m venv .venv

# 2. Kích hoạt môi trường ảo:
# Trên Linux / macOS:
source .venv/bin/activate
# Trên Windows PowerShell:
# .\.venv\Scripts\Activate.ps1

# 3. Cài đặt toàn bộ thư viện cần thiết:
pip install -r requirements.txt
```

---

## 2. Khởi Động Nhanh Hệ Thống (Quick Start)

Toàn bộ hệ thống (gồm 7 container) được quản lý qua Docker Compose. Bạn chỉ cần chạy **1 lệnh duy nhất** từ thư mục gốc của dự án:

```bash
# 1. Tạo file cấu hình môi trường nếu chưa có:
cp -n .env.example .env

# 2. Khởi động toàn bộ 7 service (Hạ tầng + Edge Gateway + Cảm biến chạy nền):
docker compose --profile normal up -d --build

# 3. Kiểm tra trạng thái các container (tất cả 7 container phải ở trạng thái healthy):
docker compose ps
```

### Các Cổng Dịch Vụ Mặc Định:
| Dịch vụ | Địa chỉ URL / Cổng | Tài khoản mặc định | Chức năng |
|---|---|---|---|
| **Grafana Dashboard** | <http://localhost:3000> | `admin` / `admin` (Viewer ẩn danh sẵn sàng) | Dashboard giám sát trực quan 9 panels |
| **Server REST API** | <http://localhost:8000/docs> | *Không yêu cầu* | Swagger UI tài liệu API & tiếp nhận batch dữ liệu |
| **InfluxDB UI** | <http://localhost:8086> | `agri_admin` / `agri_dev_only` | Quản lý database chuỗi thời gian (Bucket: `smart_agriculture`) |
| **Mosquitto MQTT** | `127.0.0.1:1883` | *Anonymous local* | MQTT Broker tiếp nhận dữ liệu cảm biến |
| **PostgreSQL** | `127.0.0.1:5433` | `agri` / `agri_dev_only` | Event ledger, Idempotency & Rejections audit |

---

## 3. Các Chế Độ Vận Hành & Kịch Bản Demo

Hệ thống hỗ trợ chuyển đổi linh hoạt giữa các kịch bản vận hành phục vụ trình diễn và kiểm thử:

### 🚀 Cách A: Chạy Ngầm Bằng Docker Profiles (Khuyên dùng khi vận hành dài hạn)
Hệ thống chạy hoàn toàn dưới nền trong container, không chiếm cửa sổ terminal:

```bash
# 1. Chạy định kỳ thông thường (10 giây/lần gửi):
docker compose --profile normal up -d

# 2. Đổi sang chế độ Demo chuyển đổi trạng thái (NORMAL -> ANOMALY -> OFFLINE -> RECOVERY):
docker compose --profile normal stop
docker compose --profile demo up -d

# 3. Xem log luồng dữ liệu đang phát:
docker compose logs -f sensor-simulator
# hoặc xem log demo:
docker compose logs -f sensor-simulator-demo

# 4. Tạm dừng phát dữ liệu:
docker compose stop sensor-simulator sensor-simulator-demo
```

---

### 🎯 Cách B: Thực Hiện Demo Trực Quan Qua Docker Run (Khuyên dùng khi bảo vệ với Giảng viên)

Bạn mở song song 2 cửa sổ trên màn hình:
- **Cửa sổ 1**: Trình duyệt mở Grafana Dashboard tại <http://localhost:3000> (chọn góc trên là **Last 5 minutes** và **Auto-refresh: 5s**).
- **Cửa sổ 2**: Terminal chạy lần lượt các kịch bản tương ứng với 3 tiêu chí nghiệm thu kỹ thuật (KT1, KT2, KT3):

```bash
# -----------------------------------------------------------------------------------------
# [KT1] THU THẬP & HIỂN THỊ DỮ LIỆU ĐÚNG NGUỒN (3 CẢM BIẾN PHÁT LIÊN TỤC 2S/LẦN)
# -----------------------------------------------------------------------------------------
# Container khởi động, phát dữ liệu chuỗi thời gian liên tục từ cả 3 cảm biến:
docker compose run --rm sensor-simulator python3 main.py --interval 2

# 👉 MINH CHỨNG TRÊN GRAFANA:
# 1. Bảng 'Sensor Status': Cả 3 mã cảm biến SEN-001, SEN-002, SEN-003 chuyển sang ONLINE màu xanh.
# 2. 3 Ô Stat (Nhiệt độ, Độ ẩm KK, Độ ẩm đất): Nhảy số liên tục mỗi 2 giây.
# 3. 3 Đồ thị đường (Trends): Vẽ sóng thời gian thực uốn lượn ổn định.
# 4. Nhấn Ctrl + C trên terminal khi muốn dừng kịch bản KT1.

# -----------------------------------------------------------------------------------------
# [KT2] CẢNH BÁO VƯỢT NGƯỠNG, TƯỚI TỰ ĐỘNG HYSTERESIS & NHẬN DIỆN LỖI (KÈM LOG CHI TIẾT)
# -----------------------------------------------------------------------------------------
# Cách 1 (Khuyên dùng khi demo với Thầy - Tương tác trực tiếp & Mượt mà nhất):
python3 scripts/demo_for_teacher.py
# -> Chọn phím [2] trên menu để kích hoạt kịch bản KT2.

# Cách 2 (Chạy qua Docker Container độc lập):
docker compose run --rm sensor-simulator-edge-demo

# -----------------------------------------------------------------------------------------
# [KT3] STORE-AND-FORWARD: MẤT MẠNG CLOUD, EDGE LƯU ĐỆM & TỰ ĐỒNG BỘ 0 MẤT MÁT
# -----------------------------------------------------------------------------------------
# Bước 1: Ngắt kết nối Cloud Server (Mô phỏng đứt cáp / Server sập):
docker compose stop server

# Bước 2: Bắn dữ liệu từ cảm biến vào Edge trong lúc Server đang sập:
docker compose run --rm sensor-simulator python3 main.py --interval 1 --count 5

# 👉 MINH CHỨNG 1: Kiểm tra bộ đệm SQLite tại Edge bằng lệnh:
docker compose exec edge-gateway python3 main.py --status
# Thầy sẽ thấy: "pending": 5 -> Dữ liệu lưu an toàn trong SQLite edge.db, không bị rơi rụng!

# Bước 3: Bật lại Cloud Server (Khôi phục kết nối):
docker compose start server

# 👉 MINH CHỨNG 2: Chờ 5 giây rồi kiểm tra lại:
docker compose exec edge-gateway python3 main.py --status
# 1. Cột 'pending' tự động tụt sạch về 0.
# 2. Trên Grafana panel 'Sync Status': Cột 'STORED' tăng thêm 5 bản ghi.
# 3. 5 điểm đo trong lúc mất mạng xuất hiện đầy đủ trên đồ thị Grafana đúng mốc thời gian đã đo.
```

---

### 💻 Cách C: Menu Tự Động Hóa Dành Riêng Cho Buổi Thuyết Trình (`demo_for_teacher.py`)

Nếu không muốn nhớ từng câu lệnh Docker dài, bạn chỉ cần chạy file kịch bản tương tác menu:

```bash
python3 scripts/demo_for_teacher.py
```
Menu sẽ hiển thị 3 lựa chọn tương ứng:
- `1. [DEMO KT1] Thu thập 3 Cảm biến (Xem 3 sensor ONLINE & Trends nhảy số)`
- `2. [DEMO KT2] Cảnh báo sốc nhiệt, Không khí khô, Tưới tự động & Nhận diện lỗi`
- `3. [DEMO KT3] Store-and-Forward (Ngắt Server, PENDING tăng, phục hồi về 0)`
*(Script tự động kích hoạt luồng phát nền liên tục, giữ cảm biến luôn ONLINE và biểu đồ chạy mượt mà).*

---

### Các Lệnh Tiện Ích Vận Hành:
- **Theo dõi log của Edge Gateway**:
  ```bash
  docker compose logs -f edge-gateway
  ```
- **Kiểm tra trạng thái bộ đệm SQLite, số bản ghi PENDING/SYNCED và máy bơm**:
  ```bash
  docker compose exec edge-gateway python3 main.py --status
  ```
- **Nạp nhanh 30 phút dữ liệu mẫu biến thiên vào InfluxDB & PostgreSQL**:
  ```bash
  source .venv/bin/activate
  python3 scripts/generate_dashboard_demo_data.py --minutes 30 --step 15
  ```

---

## 4. Dashboard Giám Sát Grafana (Task 5)

Truy cập: **<http://localhost:3000>** (Dashboard: `Smart Agriculture Monitoring Dashboard`)

Dashboard được chia thành 4 khu vực chức năng với **9 panels**:

1. **Thông số Môi trường Tức thời (Realtime Metrics)**:
   - `Temperature`: Nhiệt độ hiện tại (°C), ngưỡng Xanh (<30°C), Vàng (30–35°C), Đỏ (>35°C).
   - `Air Humidity`: Độ ẩm không khí hiện tại (%), ngưỡng Đỏ (<40%), Xanh (≥40%).
   - `Soil Moisture`: Độ ẩm đất hiện tại (%), ngưỡng Đỏ (<30%), Xanh (30–35%), Lam (>35%).
2. **Biến động theo Thời gian (Trends & History)**:
   - `Temperature Trend`: Biểu đồ nhiệt độ time-series kèm đường ngưỡng đỏ **35°C**.
   - `Soil Moisture Trend`: Biểu đồ độ ẩm đất kèm 2 đường ngưỡng hysteresis **30%** (bật bơm) và **35%** (tắt bơm).
3. **Trạng thái Vận hành (System Operations)**:
   - `Sensor Status`: Bảng theo dõi 3 cảm biến (`ONLINE` <30s, `STALE` 30–60s, `OFFLINE` ≥60s).
   - `Pump Status`: Trạng thái máy bơm ảo (`ON (ĐANG TƯỚI)` / `OFF (NGỪNG TƯỚI)`).
   - `Sync Status`: Thống kê số bản ghi đã đồng bộ (`STORED`), chờ đồng bộ (`PENDING`) và bị từ chối (`REJECTED`).
4. **Lịch sử Cảnh báo (Alert History)**:
   - `Alert History`: Danh sách chi tiết các sự kiện cảnh báo vượt ngưỡng đã phát sinh.

> **Lưu ý quan trọng về Mốc thời gian**: Hệ thống lưu **Thời gian đo của Cảm biến (Measurement Timestamp)** làm mốc thời gian chính của chuỗi dữ liệu trong InfluxDB thay vì thời gian máy chủ nhận. Do đó, khi mạng bị gián đoạn và đồng bộ lại, biểu đồ Grafana vẫn thể hiện đúng lịch sử môi trường trong quá khứ mà không bị dồn cục tại thời điểm phục hồi.

---

## 5. Hướng Dẫn Chạy Toàn Bộ Test Suite (Testing)

Hệ thống đi kèm bộ kiểm thử tự động toàn diện đạt 100% tiêu chí nghiệm thu:

### 5.1. Chạy Unit Tests Cơ Bản:
```bash
source .venv/bin/activate
python -m pytest tests -v
```

### 5.2. Chạy Full Integration Tests (Bao gồm Mosquitto thật & Khôi phục Broker):
Bộ kiểm thử này xác minh toàn diện 121 test case từ tầng Sensor, MQTT QoS 1, Edge SQLite, Store-and-Forward đến Server API:

- **Trên Linux / macOS**:
  ```bash
  source .venv/bin/activate
  RUN_MQTT_INTEGRATION=1 RUN_MQTT_RESTART=1 python -m pytest -p no:cacheprovider -q -rs tests
  ```
- **Trên Windows PowerShell**:
  ```powershell
  .\.venv\Scripts\Activate.ps1
  $env:RUN_MQTT_INTEGRATION = "1"
  $env:RUN_MQTT_RESTART = "1"
  python -m pytest -p no:cacheprovider -q -rs tests
  Remove-Item Env:RUN_MQTT_INTEGRATION, Env:RUN_MQTT_RESTART
  ```

### 5.3. Chạy Từng Nhóm Tiêu Chí Nghiệm Thu Kỹ Thuật:
- **KT1 — Thu thập & Lưu trữ 3 Cảm biến**:
  ```bash
  python -m pytest tests/test_kt1.py -v
  ```
- **KT2 — Cảnh báo Ngưỡng, Dị thường & Máy bơm trễ (Hysteresis)**:
  ```bash
  python -m pytest tests/test_kt2.py -v
  ```
- **KT3 — Store-and-Forward, Mất mạng & Phục hồi đồng bộ 0 mất mát**:
  ```bash
  python -m pytest tests/test_kt3.py -v
  ```
  *Hoặc chạy kịch bản mô phỏng mạng độc lập*:
  ```bash
  python network-simulator/scenarios.py --scenario all
  ```

### 5.4. Kiểm Thử Tự Động 9/9 Panels Dashboard Grafana:
Xác minh trực tiếp qua HTTP API của Grafana xem toàn bộ 9 panel có trả về khung dữ liệu chuẩn hay không:
```bash
python scripts/verify_all_panels.py --require-data
```

### 5.5. Đo Lường Dung Lượng SQLite & Độ Trễ Thực Tế (Task 8):
Tự động phân tích file database SQLite, overhead và dự phóng dung lượng cho chu kỳ 30 ngày canh tác:
```bash
python scripts/task8_capacity_report.py
```

---

## 6. Kịch Bản Trình Diễn Báo Cáo 10 Bước (Final Demo)

Dành cho buổi nghiệm thu dự án hoặc bảo vệ đồ án:

| Bước | Thao tác thực hiện | Hiện tượng quan sát & Bằng chứng |
|:---:|:---|:---|
| **1** | `docker compose --profile normal up -d` | Cả 7 container chuyển sang trạng thái `healthy`; `/api/v1/health` trả về 200 OK |
| **2** | Chờ simulator chạy 20–30 giây | Log Edge ghi nhận nhận đủ 3 sensor, số bản ghi SQLite tăng |
| **3** | Mở Grafana <http://localhost:3000> (Last 15m) | 3 stat hiển thị nhiệt độ/độ ẩm tức thời; 3 sensor status màu xanh `ONLINE` |
| **4** | `docker compose run --rm sensor-simulator-edge-demo` | Edge phân loại `ANOMALY`, đưa dữ liệu sai vào `quarantine` |
| **5** | Quan sát Panel Alert History | Xuất hiện cảnh báo nhiệt độ cao (>35°C) hoặc độ ẩm thấp (<40%) |
| **6** | Quan sát Panel Pump Status | Độ ẩm đất < 30% $\rightarrow$ Bơm chuyển sang `ON`; độ ẩm > 35% $\rightarrow$ Bơm chuyển về `OFF` |
| **7** | `docker compose stop server` (giữ Edge chạy) | Giả lập đứt mạng lên Server; số bản ghi `PENDING` tại Edge tăng dần; không bị mất dữ liệu |
| **8** | `docker compose start server` | Khôi phục mạng; Edge tự động kích hoạt Store-and-Forward đẩy toàn bộ bản ghi chờ |
| **9** | `docker compose exec edge-gateway python3 main.py --status` | Số bản ghi `PENDING` giảm dần về **0**; 100% bản ghi chuyển sang `SYNCED` |
| **10** | Chụp màn hình Grafana & lưu log nghiệm thu | Hoàn thành kịch bản 10 bước chứng minh trọn vẹn nghiệp vụ KT1–KT3 |

*(Xem hướng dẫn chi tiết tại [docs/final-demo-script.md](docs/final-demo-script.md)).*

---

## 7. Dừng & Dọn Dẹp Hệ Thống

- **Dừng toàn bộ container**:
  ```bash
  docker compose --profile normal stop
  ```
- **Hạ toàn bộ hệ thống Docker**:
  ```bash
  docker compose --profile normal down
  ```
- **Xóa trắng toàn bộ dữ liệu database để demo lại từ đầu**:
  ```bash
  docker compose --profile normal down -v
  ```

---

## 8. Sơ Đồ Tài Liệu Bàn Giao Kỹ Thuật

Tất cả tài liệu đặc tả kiến trúc, luồng xử lý và báo cáo nghiệm thu chi tiết được lưu trữ trong thư mục `docs/`:

- **Kiến trúc & Luồng dữ liệu**:
  - [Kiến trúc hệ thống chi tiết](docs/architecture.md)
  - [Thiết kế luồng dữ liệu (Data Flow)](docs/data-flow.md)
  - [Bảng công nghệ sử dụng (Technology Stack)](docs/technology-stack.md)
- **Thiết kế Cơ sở Dữ liệu & API**:
  - [Thiết kế Database (SQLite, PostgreSQL, InfluxDB)](docs/database-design.md)
  - [Tài liệu đặc tả REST API](docs/api-documentation.md)
  - [Hướng dẫn Dashboard Grafana](docs/grafana-dashboard.md)
- **Triển khai, Báo cáo & Bằng chứng Nghiệm thu**:
  - [Hướng dẫn triển khai Docker (Task 7)](docs/deployment-guide.md)
  - [Tính toán dung lượng lưu trữ (Capacity Calculation)](docs/capacity-calculation.md)
  - [Kết quả kiểm thử & Nghiệm thu KT1–KT3](docs/test-results.md)
  - [Bằng chứng nghiệm thu kỹ thuật dạng JSON](docs/task8-verification.json)
  - [Báo cáo tổng kết dự án](docs/project-report.md)
  - [Kịch bản trình diễn 10 bước (Final Demo Script)](docs/final-demo-script.md)
