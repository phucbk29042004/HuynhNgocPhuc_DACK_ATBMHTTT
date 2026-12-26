"""Step 5 (Final Term): Lightweight offline Tkinter GUI demo comparing Linear Baseline vs Modern ML."""

from __future__ import annotations

import argparse
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.hihc_ml import HybridPLSRFRegressor
from src.utils import load_config, resolve_path


class HIHCPredictorService:
    """In-memory predictor trained on HIHC deduplicated data (construct means + controls)."""

    def __init__(self, cfg: dict[str, Any] | None = None) -> None:
        self.cfg = cfg if cfg is not None else load_config()
        out_dir = resolve_path(self.cfg, "hihc_results_dir")
        scores_path = out_dir / "hihc_construct_scores_178.csv"
        if not scores_path.exists():
            raise FileNotFoundError(
                f"Missing {scores_path}. Run `python -m src.run_final` before launching demo."
            )
        self.df = pd.read_csv(scores_path)
        self.controls = list(self.cfg["hihc"]["controls"])
        self.ml_cfg = self.cfg["hihc"]["ml"]
        seed = int(self.ml_cfg["seeds"][0])

        # Stage 1: Predict Perceived Cyber Risk (PCR) from ECA, PCS, PVI + controls
        pcr_cols = self.controls + ["ECA", "PCS", "PVI"]
        X_pcr = self.df[pcr_cols].to_numpy(dtype=float)
        y_pcr = self.df["PCR"].to_numpy(dtype=float)

        self.pcr_linear = make_pipeline(StandardScaler(), LinearRegression()).fit(X_pcr, y_pcr)
        self.pcr_rf = RandomForestRegressor(
            n_estimators=int(self.ml_cfg["models"]["rf_n_estimators"]),
            max_depth=int(self.ml_cfg["models"]["rf_max_depth"]),
            random_state=seed,
        ).fit(X_pcr, y_pcr)
        self.pcr_hybrid = HybridPLSRFRegressor(
            n_components=int(self.ml_cfg["models"]["pls_n_components"]),
            n_estimators=int(self.ml_cfg["models"]["rf_n_estimators"]),
            max_depth=int(self.ml_cfg["models"]["rf_max_depth"]),
            random_state=seed,
        ).fit(X_pcr, y_pcr)

        # Stage 2: Predict Mitigation Behavior (MBE) from ECA, PCS, PVI, predicted/observed PCR + controls
        mbe_cols = self.controls + ["ECA", "PCS", "PVI", "PCR"]
        X_mbe = self.df[mbe_cols].to_numpy(dtype=float)
        y_mbe = self.df["MBE"].to_numpy(dtype=float)

        self.mbe_linear = make_pipeline(StandardScaler(), LinearRegression()).fit(X_mbe, y_mbe)
        self.mbe_et = ExtraTreesRegressor(
            n_estimators=int(self.ml_cfg["models"]["et_n_estimators"]),
            max_depth=int(self.ml_cfg["models"]["et_max_depth"]),
            random_state=seed,
        ).fit(X_mbe, y_mbe)
        self.mbe_hybrid = HybridPLSRFRegressor(
            n_components=int(self.ml_cfg["models"]["pls_n_components"]),
            n_estimators=int(self.ml_cfg["models"]["rf_n_estimators"]),
            max_depth=int(self.ml_cfg["models"]["rf_max_depth"]),
            random_state=seed,
        ).fit(X_mbe, y_mbe)

    def predict_profile(
        self,
        age: float,
        gender: float,
        education: float,
        employment_type: float,
        eca: float,
        pcs: float,
        pvi: float,
    ) -> dict[str, Any]:
        """Predict PCR and MBE using both Linear Baseline and Modern/Hybrid models."""
        x_pcr = np.array([[age, gender, education, employment_type, eca, pcs, pvi]], dtype=float)
        pcr_lin = float(np.clip(self.pcr_linear.predict(x_pcr)[0], 1.0, 5.0))
        pcr_rf = float(np.clip(self.pcr_rf.predict(x_pcr)[0], 1.0, 5.0))
        pcr_hyb = float(np.clip(self.pcr_hybrid.predict(x_pcr)[0], 1.0, 5.0))

        x_mbe_lin = np.array([[age, gender, education, employment_type, eca, pcs, pvi, pcr_lin]], dtype=float)
        x_mbe_rf = np.array([[age, gender, education, employment_type, eca, pcs, pvi, pcr_rf]], dtype=float)
        x_mbe_hyb = np.array([[age, gender, education, employment_type, eca, pcs, pvi, pcr_hyb]], dtype=float)

        mbe_lin = float(np.clip(self.mbe_linear.predict(x_mbe_lin)[0], 1.0, 5.0))
        mbe_et = float(np.clip(self.mbe_et.predict(x_mbe_rf)[0], 1.0, 5.0))
        mbe_hyb = float(np.clip(self.mbe_hybrid.predict(x_mbe_hyb)[0], 1.0, 5.0))

        advice = []
        if eca < 3.5:
            advice.append("Nhận thức (ECA) thấp: nên bổ sung cảnh báo về lừa đảo & rủi ro thiết bị số.")
        if pcs < 3.5:
            advice.append("Năng lực tự bảo vệ (PCS) yếu: cần hướng dẫn sử dụng 2FA, quản lý mật khẩu.")
        if pvi < 3.5:
            advice.append("Chưa nhận diện rõ mức dễ tổn thương (PVI): dễ chủ quan trước tấn công mạng.")
        if not advice:
            advice.append("Hồ sơ nhận thức & năng lực tốt: duy trì thói quen kiểm tra định kỳ và 2FA.")

        return {
            "PCR_linear": round(pcr_lin, 3),
            "PCR_random_forest": round(pcr_rf, 3),
            "PCR_hybrid": round(pcr_hyb, 3),
            "MBE_linear": round(mbe_lin, 3),
            "MBE_extra_trees": round(mbe_et, 3),
            "MBE_hybrid": round(mbe_hyb, 3),
            "advice": advice,
        }


def launch_gui() -> None:
    """Launch interactive Tkinter desktop demo window."""
    import tkinter as tk
    from tkinter import ttk

    service = HIHCPredictorService()

    root = tk.Tk()
    root.title("Final Demo — Cyber Risk (PCR) & Mitigation Behavior (MBE)")
    root.geometry("680x520")

    main = ttk.Frame(root, padding=14)
    main.pack(fill=tk.BOTH, expand=True)

    ttk.Label(
        main,
        text="Demo: So sánh Mô hình Tuyến tính (Baseline) vs Hiện đại (RF/ET & Hybrid PLS+RF)",
        font=("Segoe UI", 11, "bold"),
    ).pack(anchor=tk.W, pady=(0, 10))

    form = ttk.LabelFrame(main, text="Thông số hồ sơ người dùng (Dữ liệu HIHC)", padding=10)
    form.pack(fill=tk.X, pady=(0, 10))

    age_var = tk.DoubleVar(value=3.0)
    gender_var = tk.DoubleVar(value=1.0)
    edu_var = tk.DoubleVar(value=3.0)
    emp_var = tk.DoubleVar(value=1.0)
    eca_var = tk.DoubleVar(value=4.2)
    pcs_var = tk.DoubleVar(value=4.0)
    pvi_var = tk.DoubleVar(value=4.2)

    controls_spec = [
        ("Age Group (2..5):", age_var, [2.0, 3.0, 4.0, 5.0]),
        ("Gender (1..2):", gender_var, [1.0, 2.0]),
        ("Education (2..3):", edu_var, [2.0, 3.0]),
        ("Employment Type (1..2):", emp_var, [1.0, 2.0]),
    ]
    for r, (label, var, vals) in enumerate(controls_spec):
        ttk.Label(form, text=label).grid(row=r, column=0, sticky=tk.W, padx=4, pady=3)
        cb = ttk.Combobox(form, textvariable=var, values=vals, state="readonly", width=10)
        cb.grid(row=r, column=1, sticky=tk.W, padx=6, pady=3)

    sliders_spec = [
        ("Nhận thức ECA (1.0–5.0):", eca_var),
        ("Năng lực PCS (1.0–5.0):", pcs_var),
        ("Tính dễ tổn thương PVI (1.0–5.0):", pvi_var),
    ]
    for r, (label, var) in enumerate(sliders_spec):
        ttk.Label(form, text=label).grid(row=r, column=2, sticky=tk.W, padx=(18, 4), pady=3)
        sc = ttk.Scale(form, from_=1.0, to=5.0, variable=var, orient=tk.HORIZONTAL, length=180)
        sc.grid(row=r, column=3, sticky=tk.W, padx=4, pady=3)
        val_lbl = ttk.Label(form, text=f"{var.get():.2f}", width=5)
        val_lbl.grid(row=r, column=4, padx=4)
        var.trace_add("write", lambda *_a, v=var, lbl=val_lbl: lbl.config(text=f"{v.get():.2f}"))

    out_frame = ttk.LabelFrame(main, text="Kết quả dự đoán (Thang 1.0 – 5.0)", padding=10)
    out_frame.pack(fill=tk.BOTH, expand=True)

    result_text = tk.Text(out_frame, height=13, font=("Consolas", 10), wrap=tk.WORD)
    result_text.pack(fill=tk.BOTH, expand=True)

    def update_prediction() -> None:
        res = service.predict_profile(
            age=age_var.get(),
            gender=gender_var.get(),
            education=edu_var.get(),
            employment_type=emp_var.get(),
            eca=eca_var.get(),
            pcs=pcs_var.get(),
            pvi=pvi_var.get(),
        )
        msg = (
            f"1) Cảm nhận Rủi ro Mạng (PCR):\n"
            f"   - Linear Baseline : {res['PCR_linear']:.3f} / 5.00\n"
            f"   - Random Forest   : {res['PCR_random_forest']:.3f} / 5.00  (Best OOF R²=0.446)\n"
            f"   - Hybrid (PLS+RF) : {res['PCR_hybrid']:.3f} / 5.00\n\n"
            f"2) Hành vi Giảm thiểu Rủi ro Thực tế (MBE):\n"
            f"   - Linear Baseline : {res['MBE_linear']:.3f} / 5.00\n"
            f"   - Extra Trees     : {res['MBE_extra_trees']:.3f} / 5.00  (Best OOF R²=0.339)\n"
            f"   - Hybrid (PLS+RF) : {res['MBE_hybrid']:.3f} / 5.00\n\n"
            f"3) Nhận xét & Gợi ý bảo mật:\n   - " + "\n   - ".join(res["advice"])
        )
        result_text.delete("1.0", tk.END)
        result_text.insert(tk.END, msg)

    btn_row = ttk.Frame(main)
    btn_row.pack(fill=tk.X, pady=(8, 0))
    ttk.Button(btn_row, text="Dự đoán & So sánh mô hình", command=update_prediction).pack(side=tk.LEFT)
    ttk.Button(btn_row, text="Đóng", command=root.destroy).pack(side=tk.RIGHT)

    update_prediction()
    root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="HIHC DT009 Interactive Demo")
    parser.add_argument("--smoke", action="store_true", help="Run non-interactive smoke prediction and exit.")
    args = parser.parse_args()
    if args.smoke:
        svc = HIHCPredictorService()
        print(svc.predict_profile(3.0, 1.0, 3.0, 1.0, 4.2, 4.0, 4.2))
    else:
        launch_gui()


if __name__ == "__main__":
    main()

