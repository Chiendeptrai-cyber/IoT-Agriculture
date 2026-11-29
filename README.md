# Software-Defined Smart Agriculture Monitoring System

[Thông tin đề tài](#1-thông-tin-đề-tài) · [Thành viên và phân công](#2-danh-sách-thành-viên-và-phân-công) · [Phiên bản phần mềm](#3-phiên-bản-phần-mềm) · [Dựng và chạy hệ thống](#4-cách-dựng-và-chạy-hệ-thống) · [Kiểm thử](#5-cách-chạy-kiểm-thử) · [Minh chứng và tài liệu](#6-vị-trí-minh-chứng-và-tài-liệu-bàn-giao)

## 1. Thông tin đề tài

- **Nhóm:** 23 — Nhóm lớp 03, học phần Nhập môn Công nghệ nền tảng (RIPT1304).
- **Giảng viên:** Nguyễn Xuân Dũng.
- **Đề tài 23:** Thiết kế hạ tầng CNTT cho hệ thống giám sát nông nghiệp thông minh.
- **Tên dự án:** Software-Defined Smart Agriculture Monitoring System.
- **Phạm vi:** mô phỏng ba cảm biến, truyền MQTT, xử lý và lưu đệm tại Edge, đồng bộ lên Server, lưu PostgreSQL/InfluxDB và giám sát trên Grafana. Cảm biến và máy bơm được mô phỏng bằng phần mềm.

Hệ thống giám sát nông nghiệp thông minh mô phỏng bằng phần mềm theo mô hình IoT nhiều tầng (**Multi-tier IoT Architecture**):
- **Tầng Cảm biến (Sensor Simulation Layer)**: Mô phỏng 3 cảm biến (`SEN-001` Nhiệt độ °C, `SEN-002` Độ ẩm không khí %, `SEN-003` Độ ẩm đất %) với các chế độ `NORMAL`, `ANOMALY`, `OFFLINE`.
- **Tầng Truyền thông (Communication Layer)**: Truyền tin chuẩn JSON 6 trường qua Eclipse Mosquitto MQTT Broker (QoS 1, Topic phân cấp).
- **Tầng Biên (Edge Computing Layer)**: Edge Gateway xác thực dữ liệu, phân loại (`NORMAL`, `ANOMALY`; dữ liệu lỗi được cách ly với nhãn `INVALID`), lưu trữ bền vững SQLite (WAL mode), xử lý cảnh báo ngưỡng, điều khiển máy bơm ảo có trễ (Hysteresis), theo dõi sức khỏe cảm biến (`ONLINE` / `STALE` / `OFFLINE`), và cơ chế Store-and-Forward khi mất mạng.
- **Tầng Máy chủ & Lưu trữ (Server Layer)**: FastAPI REST API, PostgreSQL (Event ledger, Idempotency theo `event_id`, Quản lý lỗi), InfluxDB v2 (Lưu trữ Time-series theo mốc thời gian đo của cảm biến).
- **Tầng Trực quan hóa (Visualization Layer)**: Grafana Dashboard 12 panel dữ liệu hiển thị chỉ số tức thời, biểu đồ xu hướng, trạng thái thiết bị và tình trạng đồng bộ dữ liệu.

## 2. Danh sách thành viên và phân công

Phân công dưới đây theo bản phân công nhiệm vụ phiên bản 1.0 ngày 29/11/2026 do nhóm trưởng cung cấp:

| Họ và tên | Mã sinh viên | Task phụ trách | Công việc chính |
|---|---|---|---|
| Nguyễn Danh Thắng | B24DCCC243 | Task 1, Task 6 | Sensor Simulator; cơ chế lưu đệm, đồng bộ và mô phỏng mất mạng |
| Lâm Đức Bảo | B24DCCC033 | Task 2, Task 3 | MQTT Broker; Edge Gateway (Validator, Threshold, Pump, Health Monitor) |
| Dương Văn Nguyên | B24DCCC219 | Task 4, Task 8 | Server, REST API, PostgreSQL, InfluxDB; kiểm thử nghiệm thu và tài liệu |
| Nguyễn Minh Chiến | B24DCCC039 | Task 5, Task 7 | Dashboard Grafana; tích hợp và triển khai Docker Compose |

| Task | Nhiệm vụ | Người phụ trách | Đầu ra trong dự án |
|---|---|---|---|
| 1 | Mô phỏng ba cảm biến, JSON schema | Nguyễn Danh Thắng | [sensor-simulator/](sensor-simulator/) |
| 2 | Broker, Publisher/Subscriber MQTT và kiểm thử truyền thông | Lâm Đức Bảo | [Cấu hình Mosquitto](infrastructure/mosquitto/mosquitto.conf), [tài liệu MQTT](docs/mqtt.md) |
| 3 | Edge Gateway: kiểm định, SQLite, cảnh báo, bơm, sức khỏe cảm biến | Lâm Đức Bảo | [edge-gateway/](edge-gateway/), [tài liệu Edge](docs/edge.md) |
| 4 | FastAPI, REST API, PostgreSQL và InfluxDB | Dương Văn Nguyên | [server/](server/), [đặc tả API](docs/api-documentation.md) |
| 5 | Dashboard Grafana và hai nguồn dữ liệu InfluxDB/PostgreSQL | Nguyễn Minh Chiến | [Dashboard JSON](infrastructure/grafana/dashboards/smart_agriculture_dashboard.json), [provisioning](infrastructure/grafana/provisioning/) |
| 6 | Lưu đệm, đồng bộ, ACK, retry và mô phỏng mất mạng | Nguyễn Danh Thắng | [Sync Manager](edge-gateway/sync_manager.py), [network-simulator/](network-simulator/) |
| 7 | Docker Compose, Dockerfile, mạng, volume, health check | Nguyễn Minh Chiến | [docker-compose.yml](docker-compose.yml), [infrastructure/](infrastructure/) |
| 8 | Kiểm thử KT1–KT3, dung lượng, tài liệu và demo | Dương Văn Nguyên | [tests/](tests/), [docs/](docs/), README và báo cáo nhóm |

Các thành viên phối hợp tại các giao diện JSON schema → MQTT → SQLite → REST API/ACK → Grafana. Chi tiết phân công và bảng quyền/cổng dịch vụ nằm trong báo cáo chung của nhóm; bảng trên ghi trách nhiệm chính, không loại trừ phần hỗ trợ tích hợp.

## 3. Phiên bản phần mềm

| Thành phần | Phiên bản / khai báo của dự án | Nguồn đối chiếu |
|---|---|---|
| Python trong ba container ứng dụng | `3.12-slim` | Dockerfile tại `sensor-simulator/`, `edge-gateway/`, `server/` |
| Eclipse Mosquitto | `2.0.22` | `infrastructure/docker-compose.yml` |
| PostgreSQL | `16-alpine` | `infrastructure/docker-compose.yml` |
| InfluxDB | `2.7-alpine` | `infrastructure/docker-compose.yml` |
| Grafana | `11.3.0` | `infrastructure/docker-compose.yml` |
| Docker Compose | v2, có hỗ trợ `include` và `profiles` | `docker-compose.yml` ở thư mục gốc |
| Paho MQTT | `>=2.1.0,<3.0.0` | `requirements.txt` |
| FastAPI / Uvicorn | `>=0.115,<1` / `>=0.30,<1` | `requirements.txt` |
| SQLAlchemy / psycopg | `>=2.0,<3` / `>=3.2,<4` | `requirements.txt` |
| InfluxDB Python Client | `>=1.45,<2` | `requirements.txt` |
| Pytest | `>=8.0.0` | `requirements.txt` |
| SQLite | Thư viện `sqlite3` tích hợp trong Python; bật WAL và `synchronous=FULL` | `edge-gateway/buffer_manager.py` |

Các khoảng phiên bản Python package là giới hạn phụ thuộc, không phải danh sách khóa chính xác phiên bản đã cài. Xem toàn bộ tại [requirements.txt](requirements.txt) và các tệp requirements của từng dịch vụ. Các tag container cũng có thể nhận bản vá mới khi build/pull lại.

## 4. Cách dựng và chạy hệ thống

### 4.1. Cài đặt môi trường

#### Yêu cầu tiên quyết:
- **Python 3.10+** (khuyến nghị 3.12)
- **Docker** & **Docker Compose v2**

#### Thiết lập Virtual Environment (để chạy test và scripts):
```bash
# Di chuyển vào thư mục dự án đã tải về (thay đường dẫn theo máy của bạn)
cd /duong/dan/IoT-Agriculture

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

### 4.2. Khởi động nhanh hệ thống

Toàn bộ hệ thống (gồm 7 container) được quản lý qua Docker Compose. Bạn chỉ cần chạy **1 lệnh duy nhất** từ thư mục gốc của dự án:

```bash
# 1. Tạo file cấu hình môi trường nếu chưa có:
cp -n .env.example .env

# 2. Khởi động toàn bộ 7 service (Hạ tầng + Edge Gateway + Cảm biến chạy nền):
docker compose --profile normal up -d --build

# 3. Kiểm tra trạng thái các container (tất cả 7 container phải ở trạng thái healthy):
docker compose ps
```

#### Các Cổng Dịch Vụ Mặc Định:
| Dịch vụ | Địa chỉ URL / Cổng | Tài khoản mặc định | Chức năng |
|---|---|---|---|
| **Grafana Dashboard** | <http://localhost:3000> | `admin` / `admin` (Viewer ẩn danh sẵn sàng) | Dashboard giám sát trực quan 12 panel dữ liệu |
| **Server REST API** | <http://localhost:8000/docs> | *Không yêu cầu* | Swagger UI tài liệu API & tiếp nhận batch dữ liệu |
| **InfluxDB UI** | <http://localhost:8086> | `agri_admin` / `agri_dev_only` | Quản lý database chuỗi thời gian (Bucket: `smart_agriculture`) |
| **Mosquitto MQTT** | `127.0.0.1:1883` | *Anonymous local* | MQTT Broker tiếp nhận dữ liệu cảm biến |
| **PostgreSQL** | `127.0.0.1:5433` | `agri` / `agri_dev_only` | Event ledger, Idempotency & Rejections audit |

### 4.3. Các chế độ vận hành và kịch bản demo

Hệ thống hỗ trợ chuyển đổi linh hoạt giữa các kịch bản vận hành phục vụ trình diễn và kiểm thử:

#### 🚀 Cách A: Chạy Ngầm Bằng Docker Profiles (Khuyên dùng khi vận hành dài hạn)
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

#### 🎯 Cách B: Thực Hiện Demo Trực Quan Qua Docker Run (Khuyên dùng khi bảo vệ với Giảng viên)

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
# Dừng các nguồn phát nền để số bản ghi không bị cộng thêm:
docker compose stop sensor-simulator sensor-simulator-demo
# Dừng cả publisher chạy ở terminal khác bằng Ctrl+C nếu có.

# Bước 1: Ngắt kết nối Cloud Server (Mô phỏng đứt cáp / Server sập):
docker compose stop server

# Bước 2: Bắn dữ liệu từ cảm biến vào Edge trong lúc Server đang sập:
docker compose run --rm sensor-simulator python3 main.py --interval 1 --count 5

# 👉 MINH CHỨNG 1: Kiểm tra bộ đệm SQLite tại Edge bằng lệnh:
docker compose exec edge-gateway python3 main.py --status
# Với bộ đệm ban đầu rỗng và đã dừng các publisher khác: tăng 15 PENDING
# (--count 5 là 5 bản đo cho MỖI cảm biến, tổng cộng 3 x 5 = 15 bản đo).

# Bước 3: Bật lại Cloud Server (Khôi phục kết nối):
docker compose start server

# 👉 MINH CHỨNG 2: Chờ đồng bộ hoàn tất rồi kiểm tra lại (có thể lâu hơn 5 giây do retry):
docker compose exec edge-gateway python3 main.py --status
# 1. Cột 'pending' tự động tụt sạch về 0.
# 2. Trên Grafana: 'STORED' tăng thêm 15 bản ghi nếu không có nguồn phát khác.
# 3. Các điểm đo lúc mất mạng xuất hiện trên đồ thị theo đúng timestamp cảm biến.
```

---

#### 💻 Cách C: Menu Tự Động Hóa Dành Riêng Cho Buổi Thuyết Trình (`demo_for_teacher.py`)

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

#### Các Lệnh Tiện Ích Vận Hành:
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

### 4.4. Dashboard giám sát Grafana

Truy cập: **<http://localhost:3000>** (Dashboard: `Smart Agriculture Monitoring Dashboard`)

Dashboard được chia thành 5 khu vực chức năng với **12 panel dữ liệu**:

1. **Thông số Môi trường Tức thời (Realtime Metrics)**:
   - `Temperature`: Nhiệt độ hiện tại (°C), ngưỡng Xanh (<30°C), Vàng (30–35°C), Đỏ (>35°C).
   - `Air Humidity`: Độ ẩm không khí hiện tại (%), ngưỡng Đỏ (<40%), Xanh (≥40%).
   - `Soil Moisture`: Độ ẩm đất hiện tại (%), ngưỡng Đỏ (<30%), Xanh (30–35%), Lam (>35%).
2. **Biến động theo Thời gian (Trends & History)**:
   - `Air Humidity Trend`: Biểu đồ độ ẩm không khí, có đường ngưỡng cảnh báo **40%**.
   - `Temperature Trend`: Biểu đồ nhiệt độ time-series kèm đường ngưỡng đỏ **35°C**.
   - `Soil Moisture Trend`: Biểu đồ độ ẩm đất kèm 2 đường ngưỡng hysteresis **30%** (bật bơm) và **35%** (tắt bơm).
3. **Lịch sử Sự kiện và Máy bơm (Event Log & Pump History)**:
   - `Event Log`: Sự kiện của cả ba cảm biến, gồm event ID, thời điểm đo, giá trị, đơn vị và trạng thái lưu trữ.
   - `Pump History`: Lịch sử hành động được dashboard suy ra từ độ ẩm đất; đối chiếu trạng thái điều khiển thực tế bằng log và SQLite tại Edge.
4. **Trạng thái Vận hành (System Operations)**:
   - `Sensor Status`: Bảng theo dõi 3 cảm biến (`ONLINE` <30s, `STALE` 30–60s, `OFFLINE` ≥60s).
   - `Pump Status`: Trạng thái máy bơm ảo (`ON (ĐANG TƯỚI)` / `OFF (NGỪNG TƯỚI)`).
   - `Sync Status`: Thống kê số sự kiện đã sync vào InfluxDB (`STORED`), tổng sự kiện nhận và số sự kiện bị từ chối (`REJECTED`) tại Server. Số bản ghi `PENDING` tại Edge được kiểm tra bằng `main.py --status`.
5. **Lịch sử Cảnh báo (Alert History)**:
   - `Alert History`: Danh sách chi tiết các sự kiện cảnh báo vượt ngưỡng đã phát sinh.

> **Lưu ý quan trọng về Mốc thời gian**: Hệ thống lưu **Thời gian đo của Cảm biến (Measurement Timestamp)** làm mốc thời gian chính của chuỗi dữ liệu trong InfluxDB thay vì thời gian máy chủ nhận. Do đó, khi mạng bị gián đoạn và đồng bộ lại, biểu đồ Grafana vẫn thể hiện đúng lịch sử môi trường trong quá khứ mà không bị dồn cục tại thời điểm phục hồi.

### 4.5. Kịch bản trình diễn 10 bước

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

### 4.6. Dừng và dọn dẹp hệ thống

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

### 4.7. Chạy trên Windows PowerShell

Mở terminal tại thư mục gốc dự án, nơi có `README.md` và `docker-compose.yml`. Docker Desktop cần đang chạy Linux containers.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# Chỉ tạo .env nếu chưa có, giữ cấu hình đang sử dụng.
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
docker compose --profile normal up -d --build
docker compose ps
```

Trên Linux/macOS, dùng các bước tại mục 4.1–4.2. Tệp Compose ở gốc nạp cấu hình trong `infrastructure/docker-compose.yml`. Nếu Compose chưa hỗ trợ `include`, có thể dùng cấu hình trực tiếp từ thư mục gốc:

```bash
docker compose --env-file .env -f infrastructure/docker-compose.yml --profile normal up -d --build
```

Khi dùng cách này, giữ `--env-file .env -f infrastructure/docker-compose.yml` cho các lệnh Compose tiếp theo. Các cổng mặc định và tài khoản nằm ở mục 4.2; các biến cấu hình nằm trong [.env.example](.env.example).

Sau khi khởi động, kiểm tra `http://localhost:8000/api/v1/health` và mở dashboard `http://localhost:3000/d/smart-agriculture-overview`. Chờ cảm biến gửi dữ liệu, chọn **Last 15 minutes**, **Refresh 5s**. Dashboard hiện có **12 panel dữ liệu**, không tính các hàng tiêu đề nhóm.

## 5. Cách chạy kiểm thử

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

### 5.4. Kiểm Thử Tự Động 12/12 Panel Dashboard Grafana:
Xác minh trực tiếp qua HTTP API của Grafana xem toàn bộ 12 panel dữ liệu có trả về khung dữ liệu chuẩn hay không:
```bash
python scripts/verify_all_panels.py --require-data
```

### 5.5. Đo Lường Dung Lượng SQLite & Độ Trễ Thực Tế (Task 8):
Tự động phân tích file database SQLite, overhead và dự phóng dung lượng cho chu kỳ 30 ngày canh tác:
```bash
python scripts/task8_capacity_report.py
```

### 5.6. Điều kiện và cách đọc kết quả kiểm thử

- Các lệnh pytest, kiểm tra Grafana và đo dung lượng nằm ở mục 5; chạy sau khi cài `requirements.txt` vào môi trường ảo.
- Kiểm thử MQTT thật cần Mosquitto chạy tại `127.0.0.1:1883`. Hai biến `RUN_MQTT_INTEGRATION` và `RUN_MQTT_RESTART` tại mục 5.2 bật các bài kiểm thử tùy chọn. Nhóm restart sẽ dừng rồi khởi động broker trong quá trình chạy.
- `verify_all_panels.py --require-data` cần Grafana, PostgreSQL và InfluxDB đang hoạt động, đồng thời có dữ liệu trong khoảng truy vấn. Nếu chỉ chạy dữ liệu NORMAL, bảng cảnh báo có thể chưa có dòng; chạy kịch bản bất thường trước khi yêu cầu tất cả panel có dữ liệu.
- Lệnh đo SQLite cần một file database thực tế đọc được trên máy chạy script; dùng `--db <đường-dẫn-file.db>` nếu khác vị trí mặc định. Khi Edge chạy trong Docker, database nằm trong volume `edge_data` tại `/data/edge.db`, không tự xuất hiện trong thư mục dự án trên máy chủ. Xem tùy chọn bằng `python scripts/task8_capacity_report.py --help`.
- **121 passed** là kết quả lịch sử ghi trong [docs/test-results.md](docs/test-results.md). Khi chạy lại, lưu kết quả thực tế, gồm số passed/failed/skipped và ngày chạy; không suy ra kết quả mới từ số liệu lịch sử.
- Menu `scripts/demo_for_teacher.py` hiện có đường dẫn Linux cụ thể và lệnh shell Linux. Trên Windows nên dùng các lệnh Docker ở mục 4.3 và 4.5; nếu dùng menu trên máy khác cần điều chỉnh đường dẫn trong script theo môi trường.

## 6. Vị trí minh chứng và tài liệu bàn giao

### 6.1. Danh mục minh chứng

| Nhóm nội dung | Vị trí | Cách đối chiếu |
|---|---|---|
| Task 2: cấu hình broker, truyền MQTT, mất kết nối và phục hồi | [MinhChung/Task2/](MinhChung/Task2/) | Ảnh cấu hình và terminal của giai đoạn MQTT |
| Task 3: Edge, quarantine, chống trùng, bơm, lưu bền vững, ONLINE/OFFLINE | [MinhChung/Task3/](MinhChung/Task3/) | Ảnh terminal và [log 77 phép thử Edge](MinhChung/Task3/MC10-test-output.txt) |
| Dashboard tổng quan 12 panel ngày 29/11/2026 | [MC10a-TongQuanDashboardMoi.png](MinhChung/TichHop/MC10a-TongQuanDashboardMoi.png) | Giao diện hiện hành và các nguồn dữ liệu |
| Event Log, Alert History và bơm trong phiên tích hợp | [MinhChung/TichHop/](MinhChung/TichHop/) | Các ảnh MC10b, MC10c, MC05b; đối chiếu cùng `event_id` và thời gian |
| Nhật ký tích hợp và snapshot bơm ON → ON → OFF | [MC10-NhatKyTichHop.txt](MinhChung/TichHop/MC10-NhatKyTichHop.txt) | Log Edge và trạng thái SQLite của phiên chạy ngày 29/11/2026 |
| Kết quả nghiệm thu toàn hệ thống và bằng chứng dạng JSON | [docs/test-results.md](docs/test-results.md), [docs/task8-verification.json](docs/task8-verification.json) | Kết quả lịch sử, KT1–KT3, MQTT, REST API và persistence |
| Dung lượng và độ trễ | [docs/capacity-calculation.md](docs/capacity-calculation.md) | Snapshot và phương pháp ngoại suy dung lượng |
| Sơ đồ, bảng tài nguyên/IP/quyền và phân công | Báo cáo chung của nhóm; [docs/architecture.md](docs/architecture.md), [docs/deployment-guide.md](docs/deployment-guide.md) | Báo cáo nộp kèm và tài liệu hạ tầng trong kho mã nguồn |

Ảnh trong [docs/screenshots/](docs/screenshots/) và số liệu 9 panel trong hồ sơ nghiệm thu cũ phản ánh phiên bản trước. Khi đối chiếu giao diện hiện tại, dùng dashboard JSON trong `infrastructure/grafana/dashboards/` và bộ ảnh ngày 29/11/2026 trong `MinhChung/TichHop/`. Log terminal dùng để kiểm tra xử lý bên trong Edge; ảnh Grafana dùng để kiểm tra dữ liệu đã hiển thị trên giao diện.

### 6.2. Danh mục tài liệu kỹ thuật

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
