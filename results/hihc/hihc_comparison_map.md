# So sánh tổng hợp: Giữa kỳ (`tyaf029.pdf`) vs Cuối kỳ (`HIHC.sav`)

## 1. Khắc phục hạn chế từ bài báo Giữa kỳ (`tyaf029.pdf`)
- **Thiếu dữ liệu thô (`n=263` chỉ có Bảng 3):** Chuyển sang bộ khảo sát người thật `paper 3 data HIHC.sav` (`n_raw=180`, `n_dedup=178`, `0` giá trị thiếu).
- **Chỉ dừng ở cảm nhận rủi ro (`PCR`):** Mở rộng thêm biến mục tiêu hành vi giảm thiểu rủi ro thực tế (`MBE`).
- **Giới hạn SEM tuyến tính cổ điển:** Khi chạy `semopy` (`MLW`) trên dữ liệu cá nhân `HIHC` (`n=178`), mô hình tuyến tính chỉ đạt `CFI=0.857`, `TLI=0.8402`, `RMSEA=0.0644` (`chi2=636.4373`, `df=367`).

## 2. Kết quả Benchmark 5-Fold CV x 3 Seeds (`n=178`, Zero Leakage)

| Mục tiêu | Mô hình | Fold R² (Mean ± SD) | OOF R² | OOF RMSE | OOF MAE | Thời gian/seed (s) |
|---|---|---:|---:|---:|---:|---:|
| PCR | LinearRegression_Baseline | 0.2815 ± 0.2133 | 0.3314 | 0.4548 | 0.3469 | 0.0188 |
| PCR | Ridge_Baseline | 0.3041 ± 0.2081 | 0.3491 | 0.4488 | 0.3425 | 0.0160 |
| PCR | RandomForest | 0.4025 ± 0.2287 | 0.4458 | 0.4141 | 0.3144 | 3.9307 |
| PCR | GradientBoosting | 0.3519 ± 0.2538 | 0.4130 | 0.4262 | 0.3162 | 0.2602 |
| PCR | ExtraTrees | 0.3920 ± 0.2092 | 0.4440 | 0.4148 | 0.3142 | 0.7907 |
| PCR | Hybrid_PLS_RF | 0.3686 ± 0.2039 | 0.4166 | 0.4249 | 0.3204 | 4.2715 |
| MBE | LinearRegression_Baseline | 0.1638 ± 0.2022 | 0.2464 | 0.4854 | 0.3822 | 0.0168 |
| MBE | Ridge_Baseline | 0.2078 ± 0.1755 | 0.2755 | 0.4760 | 0.3755 | 0.0156 |
| MBE | RandomForest | 0.2628 ± 0.2201 | 0.3154 | 0.4627 | 0.3598 | 4.4487 |
| MBE | GradientBoosting | 0.2052 ± 0.2479 | 0.2838 | 0.4732 | 0.3669 | 0.2752 |
| MBE | ExtraTrees | 0.2695 ± 0.2357 | 0.3385 | 0.4548 | 0.3510 | 0.8353 |
| MBE | Hybrid_PLS_RF | 0.2478 ± 0.1664 | 0.3034 | 0.4667 | 0.3707 | 5.1888 |

## 3. Kiểm định Paired Bootstrap 95% CI (so với `LinearRegression_Baseline`)

| Mục tiêu | Mô hình cải tiến | ΔR² | 95% CI (ΔR²) | ΔRMSE | 95% CI (ΔRMSE) | p-value (1-sided) |
|---|---|---:|---|---:|---|---:|
| PCR | Ridge_Baseline | +0.0176 | [+0.0073, +0.0312] | -0.0060 | [-0.0093, -0.0027] | 0.0000 |
| PCR | RandomForest | +0.1144 | [+0.0359, +0.2093] | -0.0407 | [-0.0729, -0.0124] | 0.0020 |
| PCR | GradientBoosting | +0.0816 | [-0.0087, +0.1900] | -0.0286 | [-0.0645, +0.0033] | 0.0360 |
| PCR | ExtraTrees | +0.1126 | [+0.0298, +0.2156] | -0.0400 | [-0.0730, -0.0112] | 0.0020 |
| PCR | Hybrid_PLS_RF | +0.0851 | [+0.0189, +0.1617] | -0.0299 | [-0.0546, -0.0065] | 0.0070 |
| MBE | Ridge_Baseline | +0.0291 | [+0.0102, +0.0537] | -0.0095 | [-0.0148, -0.0039] | 0.0000 |
| MBE | RandomForest | +0.0690 | [-0.0449, +0.2083] | -0.0228 | [-0.0602, +0.0165] | 0.1310 |
| MBE | GradientBoosting | +0.0374 | [-0.0726, +0.1683] | -0.0122 | [-0.0498, +0.0279] | 0.2970 |
| MBE | ExtraTrees | +0.0921 | [-0.0119, +0.2270] | -0.0306 | [-0.0671, +0.0043] | 0.0430 |
| MBE | Hybrid_PLS_RF | +0.0570 | [-0.0465, +0.1816] | -0.0187 | [-0.0516, +0.0182] | 0.1440 |

## 4. Kết quả Ablation Study (So sánh nhóm đặc trưng)

| Mục tiêu | Nhóm đặc trưng | Số biến | Mô hình | OOF R² | OOF RMSE |
|---|---|---:|---|---:|---:|
| PCR | 1_Controls_Only | 4 | LinearRegression_Baseline | -0.0214 | 0.5621 |
| PCR | 1_Controls_Only | 4 | RandomForest | -0.0422 | 0.5678 |
| PCR | 1_Controls_Only | 4 | Hybrid_PLS_RF | -0.0395 | 0.5671 |
| PCR | 2_Construct_Means_Controls | 7 | LinearRegression_Baseline | 0.3783 | 0.4386 |
| PCR | 2_Construct_Means_Controls | 7 | RandomForest | 0.3507 | 0.4482 |
| PCR | 2_Construct_Means_Controls | 7 | Hybrid_PLS_RF | 0.3701 | 0.4414 |
| PCR | 3_All_Items_Controls | 19 | LinearRegression_Baseline | 0.3314 | 0.4548 |
| PCR | 3_All_Items_Controls | 19 | RandomForest | 0.4458 | 0.4141 |
| PCR | 3_All_Items_Controls | 19 | Hybrid_PLS_RF | 0.4166 | 0.4249 |
| MBE | 1_Controls_Only | 4 | LinearRegression_Baseline | -0.0217 | 0.5652 |
| MBE | 1_Controls_Only | 4 | RandomForest | -0.0360 | 0.5692 |
| MBE | 1_Controls_Only | 4 | Hybrid_PLS_RF | -0.0373 | 0.5695 |
| MBE | 2_Construct_Means_Controls | 8 | LinearRegression_Baseline | 0.2946 | 0.4696 |
| MBE | 2_Construct_Means_Controls | 8 | RandomForest | 0.3058 | 0.4659 |
| MBE | 2_Construct_Means_Controls | 8 | Hybrid_PLS_RF | 0.2911 | 0.4708 |
| MBE | 3_All_Items_Controls | 24 | LinearRegression_Baseline | 0.2464 | 0.4854 |
| MBE | 3_All_Items_Controls | 24 | RandomForest | 0.3154 | 0.4627 |
| MBE | 3_All_Items_Controls | 24 | Hybrid_PLS_RF | 0.3034 | 0.4667 |