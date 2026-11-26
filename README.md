# 🗺️ Smart Route Planning System: GBFS & A* on a Weighted Road Network

Hệ thống mô phỏng và trực quan hóa thuật toán tìm đường thông minh trên mạng lưới giao thông có trọng số, so sánh trực quan giữa **Greedy Best-First Search (GBFS)** và **A\***.

Dự án được xây dựng hoàn toàn bằng **HTML, CSS (Tailwind CSS) và JavaScript thuần**, sẵn sàng chạy trực tiếp trên trình duyệt hoặc deploy lên **GitHub Pages**.

---

## 🌟 Tính năng chính

1. **Bản đồ mạng lưới đồ thị tương tác (SVG Interactive Map):**
   - 10 nút (A đến J) đại diện cho các địa điểm trọng yếu trong thành phố với tọa độ 2D thực tế.
   - 17 cạnh vô hướng có trọng số chi phí di chuyển thực tế.
   - Trực quan hóa các cung đường "bẫy" (D–E: w=7, E–H: w=9, G–J: w=8) bằng nét đứt cảnh báo tắc nghẽn/xuống cấp.
   - Chọn điểm xuất phát (Start) và đích (Goal) linh hoạt qua dropdown hoặc click trực tiếp lên node trên bản đồ.

2. **Mô phỏng thuật toán động (Real-time Step-by-step Animation):**
   - Hiển thị từng bước mở rộng nút (Expanded Nodes) với hiệu ứng viền phát sáng màu vàng.
   - Hiển thị tập biên (Frontier/Open Nodes) màu tím/xanh.
   - Highlight đường đi tìm được (Cam cho GBFS, Xanh dương cho A\*) kèm nhãn trọng số từng chặng.
   - Thanh trượt điều chỉnh tốc độ mô phỏng (Animation Speed Slider).

3. **So sánh đa chiều (Comparison Dashboard):**
   - Chế độ **"So sánh cả hai"** chạy và đối chiếu trực tiếp GBFS và A\* trên cùng bài toán.
   - Bảng kết quả tổng hợp: Chi phí đường đi (Path Cost), Số nút đã duyệt (Nodes Expanded), Đánh giá tính tối ưu.
   - Nhật ký từng bước chi tiết (Step Execution Log) hiển thị giá trị $g(n)$, $h(n)$, $f(n)$ của từng nút.

4. **Lý thuyết & Phân tích thuật toán tích hợp:**
   - Tabs lý thuyết giải thích chi tiết cơ chế $f(n) = h(n)$ của GBFS và $f(n) = g(n) + h(n)$ của A\*.
   - Chứng minh tính *Admissible* và *Consistency* của hàm heuristic khoảng cách Euclidean.

---

## 📊 Bộ dữ liệu đồ thị giao thông (10 nút, 17 cạnh)

### Danh sách nút (Nodes)
| Mã | Tên địa điểm | Tọa độ (x, y) |
|:--:|:-------------|:-------------:|
| **A** | City Hall (Tòa thị chính) | (1, 5) |
| **B** | Central Market (Chợ trung tâm) | (3, 2) |
| **C** | University (Trường đại học) | (2, 8) |
| **D** | Hospital (Bệnh viện) | (5, 1) |
| **E** | Town Square (Quảng trường) | (5, 5) |
| **F** | Museum (Bảo tàng) | (4, 9) |
| **G** | Train Station (Ga tàu) | (8, 2) |
| **H** | Library (Thư viện) | (8, 7) |
| **I** | Airport (Sân bay) | (11, 1) |
| **J** | Stadium (Sân vận động) | (11, 6) |

### Hàm Heuristic
Khoảng cách Euclidean từ nút hiện tại $n(x_n, y_n)$ đến nút đích $Goal(x_g, y_g)$:
$$h(n) = \sqrt{(x_n - x_g)^2 + (y_n - y_g)^2}$$

Do mọi trọng số cạnh $w(u, v) \ge d(u, v)$ (khoảng cách Euclidean giữa 2 nút), hàm heuristic đảm bảo:
- **Tính chấp nhận được (Admissible):** $h(n) \le h^*(n)$ không bao giờ đánh giá quá cao chi phí thực tế.
- **Tính nhất quán (Consistent / Monotone):** $h(n) \le w(n, n') + h(n')$.

---

## 🧪 Kết quả kiểm thử thực nghiệm đối chứng

| Kịch bản | Thuật toán | Đường đi tìm được | Chi phí (Cost) | Số nút duyệt | Đánh giá tối ưu |
|:--------:|:----------:|:------------------|:--------------:|:------------:|:---------------:|
| **A → J** | **GBFS** | A → E → H → J | **18** | 4 | ❌ *Bị bẫy tại E-H (w=9)* |
|          | **A\***  | A → C → F → H → J | **16** | 9 | ✅ **Tối ưu tuyệt đối** |
| **A → D** | **GBFS** | A → B → D | **7** | 3 | ✅ Tối ưu |
|          | **A\***  | A → B → D | **7** | 3 | ✅ Tối ưu |
| **C → I** | **GBFS** | C → E → G → I | **14** | 4 | ✅ Tối ưu |
|          | **A\***  | C → E → G → I | **14** | 5 | ✅ Tối ưu |
| **D → F** | **GBFS** | D → E → C → F | **15** | 4 | ❌ *Bị bẫy tại D-E (w=7)* |
|          | **A\***  | D → B → A → C → F | **14** | 7 | ✅ **Tối ưu tuyệt đối** |
| **B → J** | **GBFS** | B → E → H → J | **17** | 4 | ❌ *Bị bẫy tại E-H (w=9)* |
|          | **A\***  | B → D → G → J | **15** | 6 | ✅ **Tối ưu tuyệt đối** |

---

## 🚀 Hướng dẫn chạy và Deploy

### 1. Chạy trên máy cá nhân (Local)
Chỉ cần mở trực tiếp file `index.html` bằng bất kỳ trình duyệt nào (Chrome, Safari, Edge, Firefox), hoặc sử dụng Live Server trong VS Code:
```bash
# Hoặc chạy nhanh bằng Python HTTP server
python3 -m http.server 8000
```
Truy cập: `http://localhost:8000`

### 2. Deploy lên GitHub Pages
1. Tạo một repository mới trên GitHub (ví dụ: `smart-route-planning`).
2. Đẩy toàn bộ mã nguồn lên repository:
   ```bash
   git remote add origin https://github.com/<tai-khoan-github>/<ten-repo>.git
   git branch -M main
   git push -u origin main
   ```
3. Trên GitHub, vào **Settings** > **Pages**:
   - Tại mục **Source**, chọn **Deploy from a branch**.
   - Branch: chọn **main**, thư mục **/ (root)**, sau đó bấm **Save**.
4. Chờ 1–2 phút, website của bạn sẽ hoạt động trực tuyến tại địa chỉ:
   `https://<tai-khoan-github>.github.io/<ten-repo>/`
