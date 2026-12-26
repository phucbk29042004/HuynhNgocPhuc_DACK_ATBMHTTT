"""Build PPTCK_ANTMHTTT_Final_v3.pptx: pure Vietnamese, glossary slide, bold headings, and explained visuals."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from pptx import Presentation
from pptx.util import Inches, Pt

FONT_NAME = "Times New Roman"


def style_title(shape, text: str) -> None:
    """Apply bold Times New Roman styling to native slide title."""
    shape.text = text
    for p in shape.text_frame.paragraphs:
        p.font.name = FONT_NAME
        p.font.size = Pt(28)
        p.font.bold = True


def add_bullets(tf, items: Iterable[tuple[str, int]], base_pt: int = 20, sub_pt: int = 17) -> None:
    """Populate a native text_frame with bold level-0 headings and clean Vietnamese bullets."""
    tf.clear()
    tf.word_wrap = True
    for idx, (text, level) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = text
        p.level = level
        p.space_after = Pt(8 if level == 0 else 4)
        p.font.name = FONT_NAME
        p.font.size = Pt(base_pt if level == 0 else sub_pt)
        p.font.bold = level == 0


def add_caption_box(slide, text: str, left: float, top: float, width: float, height: float, pt: int = 14) -> None:
    """Add a concise plain-Vietnamese explanation box beneath a figure or table."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = FONT_NAME
    p.font.size = Pt(pt)
    p.font.italic = True


def add_fitted_picture(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float) -> None:
    """Insert picture preserving aspect ratio and centering inside (max_w, max_h)."""
    pic = slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), width=Inches(max_w))
    if pic.height > Inches(max_h):
        scale = Inches(max_h) / pic.height
        pic.width = int(pic.width * scale)
        pic.height = int(Inches(max_h))
    pic.left = int(Inches(left) + (Inches(max_w) - pic.width) / 2)
    pic.top = int(Inches(top) + (Inches(max_h) - pic.height) / 2)


def add_native_table(
    slide,
    rows: list[list[str]],
    left: float,
    top: float,
    width: float,
    height: float,
    header_pt: int = 14,
    body_pt: int = 13,
) -> None:
    """Add a native PowerPoint table with Times New Roman font."""
    n_rows = len(rows)
    n_cols = len(rows[0])
    table_shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = table_shape.table
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = val
            for p in cell.text_frame.paragraphs:
                p.font.name = FONT_NAME
                p.font.size = Pt(header_pt if r_idx == 0 else body_pt)
                p.font.bold = r_idx == 0


def build_presentation() -> Path:
    root = Path(__file__).resolve().parent.parent
    src_pptx = root / "PPTCK ANTMHTTT.pptx"
    out_pptx = root / "PPTCK_ANTMHTTT_Final_v3.pptx"
    fig_dir = root / "results" / "figures"

    prs = Presentation(str(src_pptx))

    # Keep Slide 1 & Slide 2 intact; remove empty Slide 3 if present
    if len(prs.slides) >= 3:
        s3 = prs.slides[2]
        has_content = any(sh.has_text_frame and sh.text.strip() for sh in s3.shapes) or any(
            sh.has_table for sh in s3.shapes
        )
        if not has_content:
            rId = prs.slides._sldIdLst[2].rId
            prs.part.drop_rel(rId)
            del prs.slides._sldIdLst[2]

    layout_title_only = prs.slide_layouts[5]

    # Slide 3: 1. Giới thiệu — Nền tảng từ Giữa kỳ
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "1. Giới thiệu — Nền tảng từ Giữa kỳ")
    tb = s.shapes.add_textbox(Inches(0.6), Inches(1.45), Inches(5.3), Inches(5.3))
    add_bullets(
        tb.text_frame,
        [
            ("Bài báo gốc (McGregor và cộng sự, 2025):", 0),
            ("Khảo sát 263 người về Nhận thức, Kiến thức và Rủi ro mạng.", 1),
            ("Kết quả chạy lại ở Giữa kỳ:", 0),
            ("Khớp tốt: Kiến thức càng cao và tuổi càng lớn thì nhận thức rủi ro càng rõ.", 1),
            ("Lệch ở Giới tính vì số liệu gốc ghi mức liên quan chỉ có 0,02.", 1),
            ("Hạn chế: Không có file dữ liệu từng người và chưa đo hành vi bảo vệ thật.", 0),
        ],
        base_pt=19,
        sub_pt=16,
    )
    add_fitted_picture(s, fig_dir / "structural_paths_comparison.png", left=6.1, top=1.45, max_w=6.6, max_h=4.6)
    add_caption_box(
        s,
        "Giải thích hình: Vuông đỏ là số bài báo công bố; chấm xanh là số chạy lại. Chấm nằm sát nhau ở Kiến thức và Tuổi tác cho thấy tái lập chuẩn các kết luận chính.",
        left=6.1,
        top=6.1,
        width=6.6,
        height=0.95,
    )

    # Slide 4: Khoảng trống nghiên cứu — Về Mô hình
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "Khoảng trống nghiên cứu — Về Mô hình")
    tb = s.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(11.9), Inches(5.2))
    add_bullets(
        tb.text_frame,
        [
            ("1. Mô hình đường thẳng cổ điển chưa đủ linh hoạt:", 0),
            ("Khi áp dụng mô hình cũ lên dữ liệu cá nhân (178 người), độ phù hợp chỉ đạt 0,857 (dưới ngưỡng chuẩn 0,90).", 1),
            ("Cách tính đường thẳng bỏ sót các mối liên hệ phức tạp giữa từng câu hỏi.", 1),
            ("2. Mới dừng ở cảm nhận, chưa đo hành vi thực tế:", 0),
            ("Bài báo chỉ hỏi người dùng thấy rủi ro đến đâu, chưa đo xem họ có thật sự hành động bảo vệ mình không.", 1),
            ("3. Chưa tách bạch nhóm yếu tố nào đóng góp nhiều nhất vào dự đoán.", 0),
        ],
    )

    # Slide 5: Khoảng trống nghiên cứu — Về Cách đánh giá
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "Khoảng trống nghiên cứu — Về Cách đánh giá")
    tb = s.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(11.9), Inches(5.2))
    add_bullets(
        tb.text_frame,
        [
            ("1. Chưa kiểm tra khả năng đoán trên dữ liệu mới:", 0),
            ("Các nghiên cứu cũ thường tính trên toàn bộ dữ liệu một lần, dễ học vẹt và khó áp dụng thực tế.", 1),
            ("2. Thiếu kiểm chứng độ chắc chắn của cải tiến:", 0),
            ("Chưa có phép thử thống kê để khẳng định mô hình mới tốt hơn thật sự chứ không phải do ăn may.", 1),
            ("3. Nguyên tắc Cuối kỳ: Phải đánh giá công bằng và chống rò rỉ dữ liệu tuyệt đối.", 0),
        ],
    )

    # Slide 6: 2. Mục tiêu nghiên cứu Cuối kỳ
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "2. Mục tiêu nghiên cứu Cuối kỳ")
    tb = s.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(11.9), Inches(5.2))
    add_bullets(
        tb.text_frame,
        [
            ("1. Dùng dữ liệu thật từng cá nhân: Sử dụng bộ khảo sát chuẩn HIHC (178 người, 0 dữ liệu thiếu).", 0),
            ("2. Mở rộng đầu ra thực tế: Dự đoán cả Cảm nhận rủi ro (PCR) lẫn Hành vi bảo vệ (MBE).", 0),
            ("3. Nâng cấp & kết hợp mô hình:", 0),
            ("Lấy mô hình đường thẳng cũ làm mốc so sánh với Học máy hiện đại và Mô hình lai ghép.", 1),
            ("4. Kiểm chứng chặt chẽ & Ứng dụng: Lặp lại nhiều lần kiểm tra công bằng và dựng phần mềm Demo.", 0),
        ],
    )

    # Slide 7: Giải thích các Ký hiệu & Chỉ số chính (MỚI)
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "Giải thích các Ký hiệu & Chỉ số sử dụng trong bài")
    glossary_rows = [
        ["Ký hiệu", "Tên đầy đủ & Ý nghĩa dễ hiểu (Dùng để làm gì?)"],
        ["ECA", "Nhận thức an ninh mạng — Người dùng hiểu biết các nguy cơ trên mạng đến mức nào (đầu vào)."],
        ["PCS", "Năng lực tự bảo vệ — Sự tự tin và kỹ năng dùng công cụ bảo mật (đầu vào)."],
        ["PVI", "Mức độ dễ tổn thương — Người dùng thấy mình dễ bị hacker tấn công đến mức nào (đầu vào)."],
        ["PCR", "Cảm nhận rủi ro mạng — Mức độ lo ngại rủi ro cá nhân trên thang 1–5 (đầu ra 1, giống bài báo gốc)."],
        ["MBE", "Hành vi bảo vệ thực tế — Mức độ chủ động phòng tránh rủi ro hằng ngày trên thang 1–5 (đầu ra 2, mở rộng mới)."],
        ["R²", "Độ chính xác giải thích dữ liệu (từ 0 đến 1) — Càng cao nghĩa là mô hình đoán càng sát thực tế."],
        ["RMSE", "Sai số dự đoán trung bình (tính theo điểm 1–5) — Càng nhỏ nghĩa là dự đoán càng ít lệch."],
        ["p (kiểm định)", "Độ tin cậy thống kê — Nếu p < 0,05 nghĩa là mô hình mới cải thiện thật sự, không phải ngẫu nhiên."],
    ]
    add_native_table(s, glossary_rows, left=0.55, top=1.45, width=12.2, height=5.4, header_pt=14, body_pt=13)

    # Slide 8: 3. Dữ liệu và Phương pháp — Dữ liệu thực HIHC
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "3. Dữ liệu và Phương pháp — Dữ liệu thực HIHC")
    tb = s.shapes.add_textbox(Inches(0.6), Inches(1.45), Inches(5.3), Inches(5.3))
    add_bullets(
        tb.text_frame,
        [
            ("Làm sạch dữ liệu:", 0),
            ("180 người trả lời, đủ thông tin; lọc 2 dòng trùng nhau còn 178 bản ghi sạch.", 1),
            ("Các thông tin thu thập:", 0),
            ("4 thông tin cá nhân: Tuổi, Giới tính, Học vấn, Loại việc làm.", 1),
            ("25 câu hỏi chia đều thành 5 nhóm: ECA, PCS, PVI, PCR và MBE (thang 1–5 điểm).", 1),
            ("Độ tin cậy câu hỏi: Cả 5 nhóm đều đạt trên mức chuẩn 0,70.", 0),
        ],
        base_pt=19,
        sub_pt=16,
    )
    add_fitted_picture(s, fig_dir / "hihc_corr_heatmap.png", left=6.1, top=1.45, max_w=6.6, max_h=4.6)
    add_caption_box(
        s,
        "Giải thích hình: Màu đỏ càng đậm thì hai yếu tố càng đi cùng chiều mạnh. Ba nhóm đầu vào (đặc biệt PVI và ECA) gắn kết rõ rệt với Rủi ro (PCR: 0,58) và Hành vi (MBE: 0,47).",
        left=6.1,
        top=6.1,
        width=6.6,
        height=0.95,
    )

    # Slide 9: Phương pháp — Bài toán dự đoán & Cách chấm điểm
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "Phương pháp — Bài toán dự đoán & Cách chấm điểm")
    tb = s.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(11.9), Inches(5.2))
    add_bullets(
        tb.text_frame,
        [
            ("Hai mục tiêu dự đoán (điểm trung bình từ 1,0 đến 5,0):", 0),
            ("Mục tiêu 1 — Dự đoán Rủi ro (PCR): Dùng 15 câu hỏi (ECA, PCS, PVI) + 4 thông tin cá nhân.", 1),
            ("Mục tiêu 2 — Dự đoán Hành vi (MBE): Dùng 20 câu hỏi (ECA, PCS, PVI, PCR) + 4 thông tin cá nhân.", 1),
            ("Cách chấm điểm công bằng giữa các mô hình:", 0),
            ("Đo mức giải thích dữ liệu (R²): Mô hình nào cao hơn là đoán chuẩn hơn.", 1),
            ("Đo độ lệch trung bình (RMSE): Mô hình nào thấp hơn là đoán sát thực tế hơn.", 1),
        ],
    )

    # Slide 10: Xây dựng mô hình — Đường thẳng cũ vs Học máy & Lai ghép
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "Xây dựng mô hình — Đường thẳng cũ vs Học máy & Lai")
    tb = s.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(11.9), Inches(5.2))
    add_bullets(
        tb.text_frame,
        [
            ("1. Nhóm mô hình cơ sở (Đường thẳng cổ điển):", 0),
            ("Hồi quy tuyến tính (tương đương cách tính của bài báo cũ) và Hồi quy Ridge.", 1),
            ("2. Nhóm mô hình Học máy hiện đại (Cây quyết định):", 0),
            ("Random Forest, Extra Trees và Gradient Boosting — bắt được các quy luật phức tạp, phi tuyến.", 1),
            ("3. Mô hình lai ghép đề xuất (PLS-SEM + Random Forest):", 0),
            ("Bước 1: Rút gọn thông tin ẩn từ các nhóm câu hỏi; Bước 2: Ghép thêm vào Random Forest để tăng độ chính xác.", 1),
        ],
    )

    # Slide 11: Kiểm tra đóng góp của từng nhóm thông tin
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "Kiểm tra đóng góp của từng nhóm thông tin")
    ablation_rows = [
        ["Cần dự đoán", "Thông tin đưa vào máy", "Số biến", "Đường thẳng (R²)", "Random Forest (R²)", "Mô hình Lai (R²)"],
        ["Rủi ro (PCR)", "Chỉ 4 thông tin cá nhân (Tuổi, Giới tính...)", "4", "-0,0214", "-0,0422", "-0,0395"],
        ["Rủi ro (PCR)", "Điểm trung bình 3 nhóm + Cá nhân", "7", "0,3783", "0,3507", "0,3701"],
        ["Rủi ro (PCR)", "Toàn bộ từng câu hỏi chi tiết + Cá nhân", "19", "0,3314", "0,4458", "0,4166"],
        ["Hành vi (MBE)", "Chỉ 4 thông tin cá nhân", "4", "-0,0217", "-0,0360", "-0,0373"],
        ["Hành vi (MBE)", "Điểm trung bình 4 nhóm + Cá nhân", "8", "0,2946", "0,3058", "0,2911"],
        ["Hành vi (MBE)", "Toàn bộ từng câu hỏi chi tiết + Cá nhân", "24", "0,2464", "0,3154", "0,3034"],
    ]
    add_native_table(s, ablation_rows, left=0.55, top=1.45, width=12.2, height=4.4, header_pt=13, body_pt=12)
    add_caption_box(
        s,
        "Nhận xét bảng: (1) Chỉ nhìn Tuổi/Giới tính thì hoàn toàn không đoán được rủi ro hay hành vi (R² âm). (2) Khi đưa đủ từng câu hỏi chi tiết, mô hình đường thẳng bị rối (R² tụt từ 0,378 xuống 0,331), ngược lại Random Forest tận dụng rất tốt để vọt lên 0,4458.",
        left=0.55,
        top=6.0,
        width=12.2,
        height=1.0,
        pt=15,
    )

    # Slide 12: Quy trình kiểm thử công bằng & Chống gian lận dữ liệu
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "Huấn luyện mô hình — Quy trình kiểm thử công bằng")
    tb = s.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(11.9), Inches(5.2))
    add_bullets(
        tb.text_frame,
        [
            ("1. Chống rò rỉ dữ liệu (Không cho máy thấy trước đáp án):", 0),
            ("Chia 178 người thành 5 phần: học trên 4 phần, kiểm tra trên 1 phần còn lại rồi xoay vòng đủ 5 lần.", 1),
            ("2. Lặp lại 3 lần với các bộ chia ngẫu nhiên cố định:", 0),
            ("Tổng 15 lượt kiểm tra cho mỗi mô hình, báo cáo trung bình toàn bộ chứ không chọn lần cao nhất.", 1),
            ("3. Kiểm tra độ ổn định: Chạy đối chiếu trên cả 180 người gốc và 178 người sạch đều cho kết quả tương đồng.", 0),
        ],
    )

    # Slide 13: Yếu tố nào quyết định mạnh nhất đến Rủi ro & Hành vi?
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "Yếu tố nào tác động mạnh nhất đến Rủi ro & Hành vi?")
    tb = s.shapes.add_textbox(Inches(0.6), Inches(1.45), Inches(5.3), Inches(5.3))
    add_bullets(
        tb.text_frame,
        [
            ("Kiểm chứng độ chắc chắn (1.000 lần thử):", 0),
            ("Xác nhận mức cải thiện của mô hình mới có ý nghĩa thực sự (p = 0,002 cho PCR và p = 0,043 cho MBE).", 1),
            ("Những yếu tố quan trọng nhất:", 0),
            ("Với Rủi ro (PCR): Cảm thấy mình dễ bị tấn công (PVI5, PVI1, PVI4) và năng lực tự bảo vệ (PCS1).", 1),
            ("Với Hành vi (MBE): Cảm nhận rủi ro (PCR1, PCR2) và nhận thức (ECA1).", 1),
            ("Thời gian chạy rất nhanh: Dưới 4 giây/mô hình trên máy tính thường.", 0),
        ],
        base_pt=19,
        sub_pt=16,
    )
    add_fitted_picture(s, fig_dir / "hihc_feature_importance.png", left=6.1, top=1.45, max_w=6.6, max_h=4.6)
    add_caption_box(
        s,
        "Giải thích hình: Thanh càng dài sang phải thì câu hỏi đó càng đóng vai trò quyết định khi mô hình dự đoán. Hình trái là Rủi ro (PCR), hình phải là Hành vi bảo vệ (MBE).",
        left=6.1,
        top=6.1,
        width=6.6,
        height=0.95,
    )

    # Slide 14: 4. Kết quả — So sánh trực quan giữa các mô hình
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "4. Kết quả — Biểu đồ so sánh các mô hình")
    add_fitted_picture(s, fig_dir / "hihc_model_comparison.png", left=0.5, top=1.45, max_w=6.05, max_h=4.1)
    add_fitted_picture(s, fig_dir / "hihc_pred_vs_actual.png", left=6.78, top=1.45, max_w=6.05, max_h=4.1)
    add_caption_box(
        s,
        "Hình trái (So sánh 6 mô hình): Cột bên trái (R²) càng dài càng tốt; cột bên phải (sai số RMSE) càng ngắn càng tốt. Random Forest và Extra Trees vượt hẳn đường thẳng cũ.",
        left=0.5,
        top=5.65,
        width=6.05,
        height=1.2,
        pt=14,
    )
    add_caption_box(
        s,
        "Hình phải (Dự đoán vs Thực tế): Đường chéo đứt nét là đoán trúng 100%. Các chấm xanh (mô hình mới) gom sát đường chéo hơn các ô vuông đỏ (mô hình đường thẳng cũ).",
        left=6.78,
        top=5.65,
        width=6.05,
        height=1.2,
        pt=14,
    )

    # Slide 15: 4. Kết quả thực nghiệm — Bảng tổng hợp & Demo
    s = prs.slides.add_slide(layout_title_only)
    style_title(s.placeholders[0], "4. Kết quả thực nghiệm — Bảng tổng hợp (n = 178)")
    summary_rows = [
        ["Mô hình", "PCR: R²", "PCR: Sai số", "PCR: Tăng R² (Độ chắc)", "MBE: R²", "MBE: Sai số", "MBE: Tăng R² (Độ chắc)"],
        ["Random Forest (Đề xuất)", "0,4458", "0,4141", "+0,1144 (p=0,002)", "0,3154", "0,4627", "+0,0690 (p=0,131)"],
        ["Extra Trees (Đề xuất)", "0,4440", "0,4148", "+0,1126 (p=0,002)", "0,3385", "0,4548", "+0,0921 (p=0,043)"],
        ["Mô hình Lai (PLS + RF)", "0,4166", "0,4249", "+0,0851 (p=0,007)", "0,3034", "0,4667", "+0,0570 (p=0,144)"],
        ["Gradient Boosting", "0,4130", "0,4262", "+0,0816 (p=0,036)", "0,2838", "0,4732", "+0,0374 (p=0,297)"],
        ["Hồi quy Ridge (Cơ sở)", "0,3491", "0,4488", "+0,0176 (p=0,000)", "0,2755", "0,4760", "+0,0291 (p=0,000)"],
        ["Hồi quy Tuyến tính (Mốc)", "0,3314", "0,4548", "— (Mốc so sánh)", "0,2464", "0,4854", "— (Mốc so sánh)"],
    ]
    add_native_table(s, summary_rows, left=0.5, top=1.45, width=12.3, height=4.2, header_pt=13, body_pt=12)
    add_caption_box(
        s,
        "Kết luận chính: Mô hình hiện đại tăng khả năng giải thích từ 0,3314 lên 0,4458 (+34,5%) cho Rủi ro PCR và từ 0,2464 lên 0,3385 (+37,4%) cho Hành vi MBE. Đã đóng gói ứng dụng Demo (Tkinter) nhập thông số hồ sơ để so sánh trực tiếp.",
        left=0.5,
        top=5.8,
        width=12.3,
        height=1.1,
        pt=15,
    )

    prs.save(str(out_pptx))
    return out_pptx


if __name__ == "__main__":
    out = build_presentation()
    print("Saved:", out)
