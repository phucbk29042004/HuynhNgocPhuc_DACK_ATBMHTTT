# Bảng ánh xạ đối chiếu kết quả (Replication Map)

> **Phạm vi:** Tái lập xấp xỉ từ thống kê tóm tắt ở Bảng 3 (`n = 263`) bằng Python `semopy` (`MLW`), đối chiếu với Bảng 5, Bảng 6 và Cronbach's alpha của McGregor et al. (2025). Không chỉnh sửa mô hình hay dữ liệu sau khi chạy.

| Nhóm | Chỉ số / Đường dẫn | Paper | Của ta (`semopy`) | Độ lệch tuyệt đối | Monte Carlo (30 seeds: mean, SD, CI95_mean, q2.5-97.5%) | Nhận xét |
|---|---|---:|---:|---:|---|---|
| Table 5 (Fit) | Chi-square (MS) | 42.91 | 46.9543 | 4.0443 | 67.475 (SD=15.615; CI95_mean=[61.644, 73.305]; q=[38.725, 97.316]) | semopy uses N*F_ML; (N-1)*F_ML=46.776 (p=0.108). |
| Table 5 (Fit) | df | 36.0 | 36.0 | 0.0 | - | Verified: 66 moments - 30 active free parameters = 36. |
| Table 5 (Fit) | p > Chi-square | 0.199 | 0.1045 | 0.0945 | 0.039 (SD=0.113; CI95_mean=[-0.003, 0.081]; q=[0.000, 0.356]) | Note: paper's own Chi2=42.910, df=36 has exact p=0.199. |
| Table 5 (Fit) | RMSEA | 0.027 | 0.0341 | 0.0071 | 0.055 (SD=0.017; CI95_mean=[0.049, 0.062]; q=[0.016, 0.081]) | Both well below 0.05 threshold. |
| Table 5 (Fit) | PCLOSE | 0.912 | 0.837 | 0.075 | 0.337 (SD=0.295; CI95_mean=[0.227, 0.448]; q=[0.007, 0.956]) | Computed via non-central chi2 with ncp=(N-1)*df*0.05^2. |
| Table 5 (Fit) | CFI | 0.989 | 0.9829 | 0.0061 | 0.941 (SD=0.029; CI95_mean=[0.930, 0.952]; q=[0.890, 0.994]) | Both > 0.95 acceptable cutoff. |
| Table 5 (Fit) | TLI (Table 5) | 0.983 | 0.9739 | 0.0091 | 0.910 (SD=0.045; CI95_mean=[0.893, 0.926]; q=[0.833, 0.991]) | Paper Table 5 reports 0.983; page 8 prose prints 0.989 (internal contradiction). |
| Table 5 (Fit) | TLI (p. 8 prose) | 0.989 | 0.9739 | 0.0151 | 0.910 (SD=0.045; CI95_mean=[0.893, 0.926]; q=[0.833, 0.991]) | Page 8 prose likely copied CFI value (0.989) into TLI. |
| Table 6 (Path beta) | H1: Awareness -> Risk (beta) | -0.085 | 0.1147 | 0.1997 | 0.135 (SD=0.096; CI95_mean=[0.099, 0.171]; q=[-0.030, 0.314]) | Same conclusion (Rejected, p >= 0.05), but sign flips from -0.085 to +0.1147. |
| Table 6 (p-value) | H1: Awareness -> Risk (p-value) | 0.284 | 0.1265 | 0.1575 | 0.247 (SD=0.314; CI95_mean=[0.130, 0.364]; q=[0.000, 0.906]) | Delta std p=0.1265; unstd p=0.1316. |
| Table 6 (Path beta) | H2: Awareness -> Knowledge (beta) | 0.181 | 0.1188 | 0.0622 | 0.134 (SD=0.082; CI95_mean=[0.103, 0.165]; q=[-0.001, 0.275]) | Same positive sign, but smaller beta (0.1188 vs 0.181) and NOT significant at alpha=0.05 (p=0.1311 vs 0.016). |
| Table 6 (p-value) | H2: Awareness -> Knowledge (p-value) | 0.016 | 0.1311 | 0.1151 | 0.221 (SD=0.269; CI95_mean=[0.121, 0.322]; q=[0.001, 0.834]) | Delta std p=0.1311; unstd p=0.1446. |
| Table 6 (Path beta) | H3: Knowledge -> Risk (beta) | 0.336 | 0.2971 | 0.0389 | 0.310 (SD=0.084; CI95_mean=[0.278, 0.341]; q=[0.147, 0.452]) | Matches paper: positive medium beta (0.2971 vs 0.336) and strongly significant (p < 0.001). |
| Table 6 (p-value) | H3: Knowledge -> Risk (p-value) | 0.0 | 0.0004 | 0.0004 | 0.013 (SD=0.032; CI95_mean=[0.001, 0.025]; q=[0.000, 0.111]) | Delta std p=0.0004; unstd p=0.0012. |
| Table 6 (Path beta) | H4: Indirect A -> K -> R (beta) | 0.067 | 0.0353 | 0.0317 | 0.041 (SD=0.026; CI95_mean=[0.031, 0.050]; q=[-0.001, 0.083]) | Smaller positive indirect beta (0.0353 vs 0.067) and NOT significant (p=0.1657 vs 0.048); note paper 0.181*0.336=0.0608 != 0.067. |
| Table 6 (p-value) | H4: Indirect A -> K -> R (p-value) | 0.048 | 0.1657 | 0.1177 | 0.257 (SD=0.251; CI95_mean=[0.163, 0.350]; q=[0.027, 0.834]) | Delta std p=0.1657; unstd p=0.1713. |
| Table 6 (Path beta) | Control: Age -> Risk (beta) | 0.178 | 0.2101 | 0.0321 | 0.216 (SD=0.070; CI95_mean=[0.190, 0.242]; q=[0.097, 0.348]) | Matches paper: positive and significant (0.2101, p=0.0027 vs 0.178, p=0.016). |
| Table 6 (p-value) | Control: Age -> Risk (p-value) | 0.016 | 0.0027 | 0.0133 | - | Delta std p=0.0027; unstd p=0.0038. |
| Table 6 (Path beta) | Control: Gender -> Risk (beta) | 0.034 | -0.1265 | 0.1605 | -0.117 (SD=0.105; CI95_mean=[-0.156, -0.078]; q=[-0.325, 0.075]) | Sign flips (+0.034 vs -0.1265), matching negative r(Gender, R1/R2) in Table 3; both p > 0.05. |
| Table 6 (p-value) | Control: Gender -> Risk (p-value) | 0.627 | 0.0619 | 0.5651 | - | Delta std p=0.0619; unstd p=0.0656. |
| Table 6 (Path beta) | Control: Age -> Knowledge (beta) | 0.283 | 0.2491 | 0.0339 | 0.258 (SD=0.054; CI95_mean=[0.237, 0.278]; q=[0.154, 0.364]) | Matches paper: positive and strongly significant (0.2491, p=0.0004 vs 0.283, p=0.000). |
| Table 6 (p-value) | Control: Age -> Knowledge (p-value) | 0.0 | 0.0004 | 0.0004 | - | Delta std p=0.0004; unstd p=0.0023. |
| Table 6 (Path beta) | Control: Gender -> Knowledge (beta) | -0.139 | -0.0032 | 0.1358 | -0.017 (SD=0.064; CI95_mean=[-0.041, 0.007]; q=[-0.139, 0.114]) | MAJOR DEVIATION: Table 3 corr(Gender, K1/K2) are +0.019/+0.021, yielding near-zero beta (-0.0032, p=0.9643) vs paper's -0.139 (p=0.042). |
| Table 6 (p-value) | Control: Gender -> Knowledge (p-value) | 0.042 | 0.9643 | 0.9223 | - | Delta std p=0.9643; unstd p=0.9643. |
| Reliability (p. 8) | Cronbach alpha: Awareness (4 items) | 0.78 | 0.7926 | 0.0126 | - | Paper text mislabels all three (0.78, 0.74, 0.69) as 'knowledge construct'. Unstd raw alpha=0.7907. |
| Reliability (p. 8) | Cronbach alpha: Risk (3 items) | 0.74 | 0.7404 | 0.0004 | - | Paper text mislabels all three (0.78, 0.74, 0.69) as 'knowledge construct'. Unstd raw alpha=0.7395. |
| Reliability (p. 8) | Cronbach alpha: Knowledge (2 items) | 0.69 | 0.6809 | 0.0091 | - | Paper text mislabels all three (0.78, 0.74, 0.69) as 'knowledge construct'. Unstd raw alpha=0.6786. |

## Hình ảnh chẩn đoán
- `results/figures/table3_corr_heatmap.png`
- `results/figures/structural_paths_comparison.png`
- `results/figures/mc_h1_h4_distributions.png`
