# Data Manifest

## Nguồn bài báo gốc
- **Authors**: Richard McGregor, Carmen Reaiche, Stephen Boyle, Graciela Corral de Zubielqui (2025)
- **Title**: Consumer perceptions of personal cyber awareness, knowledge, and risk
- **Journal**: *Journal of Cybersecurity*, 2025, `tyaf029`
- **DOI**: https://doi.org/10.1093/cybsec/tyaf029
- **Licence**: Creative Commons Attribution-NonCommercial-NoDerivs 4.0 International (CC BY-NC-ND 4.0, https://creativecommons.org/licenses/by-nc-nd/4.0/)
- **Download Date**: 2026-11-10 (ghi trên lề PDF: `Downloaded from academic.oup.com/cybersecurity/article/11/1/tyaf029/8361918 by guest on 10 November 2026`)
- **Sample Size**: `n = 263` Australian consumers (raw survey dataset is **not** publicly released).

## Ghi chú chuẩn hóa dữ liệu từ PDF
1. **Bảng 3 (trang 9)**: Bảng gốc in nhầm nhãn cả 4 biến quan sát của nhân tố *Awareness* là `A1`. Theo Bảng 2 (trang 7), 4 chỉ báo này được chuẩn hóa tên thành `A1`, `A2`, `A3`, `A4`:
   - `A1`: Wireless home solutions
   - `A2`: Internet-connected car
   - `A3`: Dark web
   - `A4`: IoT devices
2. **Độ lệch chuẩn suy ra (`sd_implied`)**: Tính theo công thức $SD = SE \times \sqrt{263}$ từ cột `Std. Error` của Bảng 3.
3. **Đối chiếu chép số**: Tất cả 11 giá trị `Mean`, 11 giá trị `Std. Error` và 55 hệ số tương quan tam giác dưới của Bảng 3 cùng toàn bộ các hàng của Bảng 4 (trang 9) đã được đối chiếu trực tiếp với bản PDF gốc và khớp hoàn toàn.

## Checksum SHA-256

| File | Vai trò | SHA-256 |
|---|---|---|
| `tyaf029.pdf` | Bản PDF gốc của bài báo | `895C1929140F2EFAD3F180B26C31DD24832476900C82B623937B37B7573C6433` |
| `data/table3_summary.csv` | Mean, SE và SD suy ra từ Bảng 3 (`n=263`) | `CA2D5F99D8CB6D460B3B896D250C348ED288DBDDF517E4C15F56003759B3BD27` |
| `data/table3_corr.csv` | Ma trận tương quan đầy đủ 11×11 từ Bảng 3 | `21869E159886D24E4B03D46676F73654FFD649D5976A86FC2D887227AFA129EF` |
| `data/table4_demographics.csv` | Thống kê nhân khẩu học từ Bảng 4 | `36152B0EF83246B133C55D8D92D6C655033D6A4B532AB3D72F3E33F094B7FC71` |
| `data/paper 3 data HIHC.sav` | Dữ liệu khảo sát thực tế Cuối kỳ (SPSS `.sav`, `180 × 29`, 0 null, 2 dòng trùng lặp) | `4A149426F8B2F8992F4403566C7C8C4A140166A30512B60AEE4A8B67DEEBB3A9` |

## Ghi chú bộ dữ liệu Cuối kỳ (`paper 3 data HIHC.sav`)
- **Quy mô:** `180` bản ghi × `29` biến (sau khi lọc 2 cặp trùng lặp chính xác ở dòng `(94, 109)` và `(97, 100)` còn `178` bản ghi duy nhất; không có giá trị thiếu).
- **Nhóm biến:** 4 biến nhân khẩu học (`Age`, `Gender`, `Education`, `Employment_type`) và 25 chỉ báo Likert thuộc 5 nhân tố (`ECA1–5`, `PCS1–5`, `PVI1–5`, `PCR1–5`, `MBE1–5`).
- **Mục đích sử dụng:** Khắc phục hạn chế thiếu dữ liệu thô của bài báo `tyaf029.pdf`, làm đầu vào so sánh **SEM Baseline** vs **các mô hình Machine Learning & Hybrid (PLS-SEM + RF)** cho cả `PCR` (Rủi ro mạng) và `MBE` (Hành vi giảm thiểu rủi ro).

