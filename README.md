1. GIỚI THIỆU DỰ ÁN
Dự án thực hiện hai giai đoạn nối tiếp nhau:

- Giai đoạn 1 (Giữa kỳ) - Tái lập xấp xỉ từ thống kê tóm tắt:
  Bài báo gốc là McGregor, R., Reaiche, C., Boyle, S., & Corral de Zubielqui, G. (2025), Consumer perceptions of personal cyber awareness, knowledge, and risk, Journal of Cybersecurity, tyaf029 (DOI: 10.1093/cybsec/tyaf029). Do tác giả không công bố dữ liệu thô từng cá nhân (n = 263), dự án chỉ dựng lại ma trận hiệp phương sai từ Bảng 3, chạy mô hình SEM bằng semopy (MLW, df = 36), tính lại Cronbach's alpha, thực hiện 10 phép kiểm tra số học nội tại (phát hiện 6 điểm bất nhất giữa phần chữ và Bảng 3-7) và mô phỏng Monte Carlo 30 seeds cố định.

- Giai đoạn 2 (Cuối kỳ) - Mở rộng trên dữ liệu khảo sát cá nhân:
  Sử dụng bộ dữ liệu thứ cấp paper 3 data HIHC.sav của Namwandi, Ujakpa & Makanyeza (2026) công bố trên Mendeley Data (Version 1, CC BY 4.0, DOI: 10.17632/rnsxdp5wwj.1, n = 180 quan sát gốc, 178 bản ghi duy nhất sau lọc trùng, 29 cột, 0 giá trị thiếu). Dự án kiểm định lại mô hình SEM tuyến tính cổ điển (semopy), sau đó so sánh 6 mô hình theo cùng quy trình 5-Fold Cross-Validation lặp qua 3 seeds (42, 43, 44) chống rò rỉ dữ liệu:
  - LinearRegression_Baseline
  - Ridge_Baseline (alpha = 10.0)
  - RandomForest (200 cây, max_depth = 5)
  - ExtraTrees (200 cây, max_depth = 6)
  - GradientBoosting (100 cây, max_depth = 3, learning_rate = 0.05)
  - Hybrid_PLS_RF (3 thành phần PLS kết hợp RandomForest)

  Ngoài chỉ số OOF R2, RMSE và MAE, quy trình chạy thêm kiểm định Paired Bootstrap 95% CI (1.000 lần lấy mẫu lặp), phân tích cắt giảm đặc trưng (Ablation Study), mức độ quan trọng đặc trưng (Permutation Importance), phân tích sai số (Error Analysis) và giao diện Demo Tkinter chạy ngoại tuyến.

2. CẤU TRÚC THƯ MỤC CHÍNH
- tyaf029.pdf: Tệp PDF bài báo nền gốc (Giữa kỳ)
- README.md: Tài liệu giới thiệu, hướng dẫn cài đặt và chạy chương trình
- requirements.txt: Danh sách phiên bản thư viện Python đã khóa cứng
- Makefile: Tệp tiện ích chạy nhanh các lệnh chính
- config/config.yaml: Cấu hình đường dẫn, tham số mô hình và seed cố định
- data/MANIFEST.md: Nguồn dữ liệu, giấy phép và mã băm SHA-256
- data/table3_summary.csv: Giá trị Mean, SE và SD suy ra từ Bảng 3 của bài báo gốc
- data/table3_corr.csv: Ma trận tương quan 11x11 từ Bảng 3 của bài báo gốc
- data/paper 3 data HIHC.sav: Bộ dữ liệu khảo sát thực tế cho giai đoạn Cuối kỳ
- src/build_cov.py: Dựng ma trận hiệp phương sai và kiểm tra đối xứng, xác định dương
- src/fit_sem.py: Khớp mô hình SEM (semopy MLW, n = 263, df = 36, 30 tham số tự do)
- src/alpha_check.py: Tính Cronbach's alpha chuẩn hóa và thô
- src/consistency_checks.py: 10 phép kiểm tra số học nội tại trên bài báo gốc
- src/simulate.py: Mô phỏng độ ổn định Monte Carlo (30 seeds cố định)
- src/build_replication_map.py: Xuất bảng ánh xạ đối chiếu và biểu đồ Giữa kỳ
- src/run_all.py: Chạy trọn bộ quy trình Giữa kỳ
- src/hihc_prepare.py: Đọc tệp .sav, kiểm tra SHA-256, lọc trùng lặp, EDA và Cronbach's alpha
- src/hihc_sem.py: Khớp mô hình SEM tuyến tính trên dữ liệu cá nhân HIHC (n = 178 và n = 180)
- src/hihc_ml.py: Huấn luyện và đánh giá 6 mô hình, Bootstrap CI, Ablation, Permutation Importance, Error Analysis
- src/hihc_report.py: Xuất 4 biểu đồ PNG và bảng tổng hợp kết quả Cuối kỳ
- src/hihc_demo.py: Giao diện Demo trực quan bằng Tkinter
- src/run_final.py: Chạy trọn bộ quy trình Cuối kỳ
- tests/test_replication.py: 4 bài kiểm thử tự động cho giai đoạn Giữa kỳ
- tests/test_hihc.py: 5 bài kiểm thử tự động cho giai đoạn Cuối kỳ
- results/: Đầu ra số liệu CSV/JSON, log chạy và các hình ảnh trong results/figures/

3. YÊU CẦU MÔI TRƯỜNG VÀ CÀI ĐẶT
- Yêu cầu Python 3.10 trở lên (môi trường thực nghiệm gốc: Python 3.14.5 trên Windows 11, không cần GPU).
- Bước 1 - Tải mã nguồn về máy và di chuyển vào thư mục dự án:

  git clone https://github.com/phucbk29042004/HuynhNgocPhuc_DACK_ATBMHTTT.git
  cd HuynhNgocPhuc_DACK_ATBMHTTT

- Bước 2 - Tạo và kích hoạt môi trường ảo:

  python -m venv .venv

  Trên Windows PowerShell:
  .\.venv\Scripts\Activate.ps1

  Trên Linux hoặc macOS:
  source .venv/bin/activate

- Bước 3 - Cài đặt đúng phiên bản thư viện trong requirements.txt:

  pip install -r requirements.txt

4. HƯỚNG DẪN CHẠY CHƯƠNG TRÌNH
Tất cả các lệnh bên dưới chạy tại thư mục gốc của dự án sau khi đã kích hoạt môi trường ảo:

- Chạy quy trình Giữa kỳ (tái lập xấp xỉ bài báo tyaf029.pdf, thời gian tham khảo khoảng 15 giây):

  python -m src.run_all

- Chạy quy trình Cuối kỳ (HIHC.sav, SEM tuyến tính, 6 mô hình học máy, Bootstrap CI, Ablation, biểu đồ, thời gian tham khảo khoảng 130 giây):

  python -m src.run_final

- Chạy toàn bộ 9 bài kiểm thử tự động (4 Giữa kỳ + 5 Cuối kỳ):

  python -m pytest -v

- Mở ứng dụng Demo trực quan Tkinter (chạy ngoại tuyến):

  python -m src.hihc_demo

- Kiểm tra nhanh giao diện Demo ở chế độ smoke test (không mở cửa sổ):

  python -m src.hihc_demo --smoke
