"""Generate BAO_CAO_TIEU_LUAN_DT009.docx following the mandatory 4-chapter + 14 peer-reviewed DOI rubric."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
HIHC_DIR = RESULTS_DIR / "hihc"
FIG_DIR = RESULTS_DIR / "figures"
OUT_DOCX = ROOT / "BAO_CAO_TIEU_LUAN_DT009_v2.docx"

FONT_NAME = "Times New Roman"
NAVY = RGBColor(0x1B, 0x36, 0x5D)
DARK_TEXT = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)
HEADER_BG = "1B365D"
ALT_ROW_BG = "F2F5F9"


def set_run_font(run, size_pt: float = 13, bold: bool = False, italic: bool = False, color=DARK_TEXT) -> None:
    run.font.name = FONT_NAME
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_table_borders(table, color: str = "B0B8C1") -> None:
    table._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
            f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'</w:tblBorders>'
        )
    )


def add_page_number_field(paragraph) -> None:
    run = paragraph.add_run()
    set_run_font(run, size_pt=10, color=MUTED)
    for tag in [
        f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>',
        f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>',
        f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>',
        f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>',
    ]:
        run._r.append(parse_xml(tag))


def configure_document(doc: Document) -> None:
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.0)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
    normal.font.size = Pt(13)
    normal.font.color.rgb = DARK_TEXT
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.space_after = Pt(6)

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run_font(hdr.add_run("Báo cáo Đồ án Cuối kỳ — Đề tài DT009"), size_pt=9.5, italic=True, color=MUTED)

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(ftr.add_run("Trang "), size_pt=10, color=MUTED)
    add_page_number_field(ftr)


def add_chapter_title(doc: Document, chapter_label: str, title: str) -> None:
    doc.add_page_break()
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(6)
    p1.paragraph_format.space_after = Pt(2)
    set_run_font(p1.add_run(chapter_label.upper()), size_pt=15, bold=True, color=NAVY)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(12)
    set_run_font(p2.add_run(title.upper()), size_pt=15, bold=True, color=NAVY)


def add_h2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(text), size_pt=13.5, bold=True, color=NAVY)


def add_h3(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(text), size_pt=13, bold=True, italic=True, color=DARK_TEXT)


def add_body(doc: Document, text: str, indent: bool = True, space_after: float = 6) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.0)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(space_after)
    set_run_font(p.add_run(text), size_pt=13)


def add_bullet(doc: Document, lead: str, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(3)
    set_run_font(p.add_run("• "), size_pt=13, bold=True, color=NAVY)
    if lead:
        set_run_font(p.add_run(lead + " "), size_pt=13, bold=True)
    set_run_font(p.add_run(text), size_pt=13)


def add_code_block(doc: Document, code_text: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, "F5F7FA")
    set_table_borders(tbl, color="CBD5E1")
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(code_text)
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(
    doc: Document,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    font_pt: float = 9.5,
    col_widths_cm: list[float] | None = None,
    left_align_cols: set[int] | None = None,
) -> None:
    pcap = doc.add_paragraph()
    pcap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pcap.paragraph_format.space_before = Pt(8)
    pcap.paragraph_format.space_after = Pt(4)
    pcap.paragraph_format.keep_with_next = True
    set_run_font(pcap.add_run(caption), size_pt=11.5, bold=True, color=NAVY)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    hdr_row = tbl.rows[0]
    hdr_row._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, HEADER_BG)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.1
        set_run_font(p.add_run(h), size_pt=font_pt, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    l_cols = left_align_cols if left_align_cols is not None else {0}
    for i, row in enumerate(rows):
        tr = tbl.rows[i + 1]
        bg = ALT_ROW_BG if i % 2 == 1 else None
        for j, val in enumerate(row):
            cell = tr.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if bg:
                set_cell_shading(cell, bg)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j in l_cols else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2.5)
            p.paragraph_format.space_after = Pt(2.5)
            p.paragraph_format.line_spacing = 1.12
            set_run_font(p.add_run(str(val)), size_pt=font_pt)

    if col_widths_cm:
        for row in tbl.rows:
            for j, w in enumerate(col_widths_cm):
                row.cells[j].width = Cm(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(6)


def add_figure(doc: Document, img_path: Path, caption: str, width_cm: float = 14.8) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    set_run_font(p_cap.add_run(caption), size_pt=11, italic=True, color=MUTED)


def add_cover_page(doc: Document) -> None:
    sectPr = doc.sections[0]._sectPr
    sectPr.append(
        parse_xml(
            f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page" w:display="firstPage">'
            f'<w:top w:val="double" w:sz="12" w:space="24" w:color="1B365D"/>'
            f'<w:left w:val="double" w:sz="12" w:space="24" w:color="1B365D"/>'
            f'<w:bottom w:val="double" w:sz="12" w:space="24" w:color="1B365D"/>'
            f'<w:right w:val="double" w:sz="12" w:space="24" w:color="1B365D"/>'
            f'</w:pgBorders>'
        )
    )

    def center_line(text: str, size: float, bold: bool = False, space_after: float = 4, color=DARK_TEXT) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(space_after)
        set_run_font(p.add_run(text), size_pt=size, bold=bold, color=color)

    center_line("BỘ TÀI NGUYÊN VÀ MÔI TRƯỜNG", 13, bold=True, space_after=2)
    center_line("TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP. HỒ CHÍ MINH", 14, bold=True, space_after=2, color=NAVY)
    center_line("KHOA HỆ THỐNG THÔNG TIN VÀ VIỄN THÁM", 12, bold=True, space_after=24)
    center_line("───────────────────────", 12, color=NAVY, space_after=36)
    center_line("BÁO CÁO ĐỒ ÁN / TIỂU LUẬN CUỐI KỲ", 18, bold=True, color=NAVY, space_after=10)
    center_line("MÃ ĐỀ TÀI: DT009", 13, bold=True, space_after=20)
    center_line(
        "TÁI LẬP NGHIÊN CỨU NHẬN THỨC, KIẾN THỨC, RỦI RO AN TOÀN MẠNG\n"
        "VÀ MỞ RỘNG DỰ ĐOÁN HÀNH VI BẢO MẬT BẰNG MÔ HÌNH SEM\n"
        "KẾT HỢP HỌC MÁY HIỆN ĐẠI",
        15.5,
        bold=True,
        color=NAVY,
        space_after=14,
    )
    center_line(
        "(Nền tảng từ bài báo McGregor et al., 2025 — DOI: 10.1093/cybsec/tyaf029\n"
        "và thực nghiệm mở rộng trên dữ liệu khảo sát thực tế HIHC.sav)",
        12,
        bold=False,
        color=MUTED,
        space_after=56,
    )

    info_tbl = doc.add_table(rows=5, cols=2)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_data = [
        ("Giảng viên hướng dẫn:", "ThS. Phạm Trọng Huynh"),
        ("Sinh viên thực hiện:", "Huỳnh Ngọc Phúc"),
        ("Mã số sinh viên:", "1150070035"),
        ("Lớp:", "11TMDT"),
        ("Học phần:", "An ninh mạng trong Hệ thống thông tin"),
    ]
    for i, (k, v) in enumerate(info_data):
        c0, c1 = info_tbl.rows[i].cells[0], info_tbl.rows[i].cells[1]
        c0.width, c1.width = Cm(6.0), Cm(8.0)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(6)
        set_run_font(p0.add_run(k), size_pt=13, bold=True)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(6)
        set_run_font(p1.add_run(v), size_pt=13)

    for _ in range(7):
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(8)
    center_line("TP. Hồ Chí Minh, tháng 12 năm 2026", 12, bold=True, color=DARK_TEXT)


def build_report() -> Path:
    # Load verified empirical results from d:\dt009\results\
    cov_diag = json.loads((RESULTS_DIR / "cov_diagnostics.json").read_text(encoding="utf-8"))
    sem_stats = json.loads((RESULTS_DIR / "sem_fit_stats.json").read_text(encoding="utf-8"))
    run_meta = json.loads((RESULTS_DIR / "run_metadata.json").read_text(encoding="utf-8"))
    mc_diag = json.loads((RESULTS_DIR / "mc_diagnostics.json").read_text(encoding="utf-8"))
    alpha_mid = pd.read_csv(RESULTS_DIR / "alpha_results.csv")
    cons_df = pd.read_csv(RESULTS_DIR / "consistency_checks.csv")
    rep_map = pd.read_csv(RESULTS_DIR / "replication_map.csv")

    hihc_eda = json.loads((HIHC_DIR / "hihc_eda.json").read_text(encoding="utf-8"))
    hihc_sem_fit = json.loads((HIHC_DIR / "hihc_sem_fit.json").read_text(encoding="utf-8"))
    hihc_meta = json.loads((HIHC_DIR / "run_final_metadata.json").read_text(encoding="utf-8"))
    hihc_alpha = pd.read_csv(HIHC_DIR / "hihc_alpha.csv")
    hihc_sem_paths = pd.read_csv(HIHC_DIR / "hihc_sem_paths.csv")
    hihc_summary = pd.read_csv(HIHC_DIR / "hihc_model_summary.csv")
    hihc_paired = pd.read_csv(HIHC_DIR / "hihc_paired_tests.csv")
    hihc_ablation = pd.read_csv(HIHC_DIR / "hihc_ablation.csv")
    hihc_err = pd.read_csv(HIHC_DIR / "hihc_error_analysis.csv")
    hihc_imp = pd.read_csv(HIHC_DIR / "hihc_feature_importance.csv")
    hihc_dedup_df = pd.read_csv(HIHC_DIR / "hihc_dedup_178.csv")
    t3_sum_df = pd.read_csv(ROOT / "data" / "table3_summary.csv")
    mc_sum_df = pd.read_csv(RESULTS_DIR / "mc_summary.csv")
    sem_pinfo = json.loads((RESULTS_DIR / "sem_param_count.json").read_text(encoding="utf-8"))
    req_lines = [ln.strip() for ln in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")]

    doc = Document()
    configure_document(doc)

    # ── COVER PAGE ──────────────────────────────────────────────────────────
    add_cover_page(doc)

    # ── LỜI CẢM ƠN & LỜI CAM ĐOAN ───────────────────────────────────────────
    doc.add_page_break()
    for heading in ["LỜI CẢM ƠN", "LỜI CAM ĐOAN"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(10 if heading == "LỜI CẢM ƠN" else 20)
        p.paragraph_format.space_after = Pt(10)
        set_run_font(p.add_run(heading), size_pt=14, bold=True, color=NAVY)
        if heading == "LỜI CẢM ƠN":
            add_body(
                doc,
                "Em xin gửi lời cảm ơn chân thành đến ThS. Phạm Trọng Huynh đã tận tình định hướng, góp ý cấu trúc "
                "và phương pháp nghiên cứu trong suốt học phần An ninh mạng trong Hệ thống thông tin. Những góp ý của "
                "thầy từ giai đoạn Giữa kỳ đến Cuối kỳ đã giúp em hoàn thiện đề tài một cách bài bản, chặt chẽ và "
                "trung thực khoa học.",
            )
            add_body(
                doc,
                "Em cũng xin chân thành cảm ơn quý thầy cô Khoa Hệ thống thông tin và Viễn thám, Trường Đại học Tài "
                "nguyên và Môi trường TP. Hồ Chí Minh đã trang bị nền tảng kiến thức chuyên môn quý báu để em thực "
                "hiện tốt báo cáo này.",
            )
        else:
            add_body(
                doc,
                "Em xin cam đoan báo cáo này là kết quả nghiên cứu, lập trình và tổng hợp trung thực của bản thân. "
                "Toàn bộ số liệu, bảng biểu và hình ảnh đều được trích xuất trực tiếp từ quá trình chạy mã nguồn tại "
                "d:\\dt009, không bịa đặt hay hiệu chỉnh hậu nghiệm để ép khớp kết quả. Mọi tài liệu tham khảo đều là "
                "bài báo khoa học đã qua bình duyệt (tạp chí quốc tế uy tín, hoàn toàn không sử dụng nguồn tiền ấn phẩm "
                "chưa bình duyệt), có đầy đủ mã DOI chính chủ và được trích dẫn đồng bộ trong nội dung báo cáo.",
            )
            add_body(
                doc,
                "Đối với phần Giữa kỳ, báo cáo nêu rõ đây là tái lập xấp xỉ từ thống kê tóm tắt Bảng 3 của [1] (n = 263) "
                "do tác giả không công bố dữ liệu thô từng người. Đối với phần Cuối kỳ, đề tài sử dụng bộ dữ liệu khảo "
                "sát ẩn danh hợp pháp HIHC.sav (n = 180; 178 bản ghi duy nhất), tuyệt đối không dùng mật khẩu thật hay "
                "dữ liệu rò rỉ trái phép.",
            )
    p_sig = doc.add_paragraph()
    p_sig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sig.paragraph_format.space_before = Pt(18)
    set_run_font(
        p_sig.add_run("TP. Hồ Chí Minh, tháng 12 năm 2026\nSinh viên thực hiện\n\n\nHuỳnh Ngọc Phúc"),
        size_pt=12.5,
        italic=True,
    )

    # ── TÓM TẮT ─────────────────────────────────────────────────────────────
    doc.add_page_break()
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abs.paragraph_format.space_after = Pt(12)
    set_run_font(p_abs.add_run("TÓM TẮT BÁO CÁO"), size_pt=15, bold=True, color=NAVY)
    add_body(
        doc,
        "Yếu tố con người đóng vai trò trọng tâm trong an toàn thông tin cá nhân và tổ chức. Dựa trên khảo sát 14 công "
        "trình khoa học đã bình duyệt [1]–[14], báo cáo này thực hiện hai nhiệm vụ liền mạch: (1) tái lập xấp xỉ có chọn "
        "lọc bài báo nền Q1 của McGregor và cộng sự (2025) [1] trên ma trận thống kê tóm tắt Bảng 3 (n = 263) nhằm nhận "
        "diện chính xác các khoảng trống về dữ liệu, mô hình tuyến tính và phương pháp đánh giá; và (2) đề xuất khung thực "
        "nghiệm mở rộng trên dữ liệu khảo sát thực tế paper 3 data HIHC.sav (n gốc = 180, n sạch = 178, 29 biến, 0 giá trị "
        "thiếu, Cronbach’s alpha chuẩn hóa ≥ 0,7052).",
    )
    add_body(
        doc,
        "Trên dữ liệu cá nhân HIHC, mô hình SEM tuyến tính cổ điển (semopy, MLW) chỉ đạt CFI = 0,8570, TLI = 0,8402 và "
        "RMSEA = 0,0644 — cho thấy hạn chế rõ khi mô hình hóa các tương tác phức tạp trên thang đo Likert lệch phải. Báo "
        "cáo triển khai kịch bản đối chứng công bằng chống rò rỉ dữ liệu (5-fold Cross-Validation × 3 seeds cố định: 42, "
        "43, 44) cho 6 mô hình: Linear Regression, Ridge, Random Forest [11], Extra Trees [12], Gradient Boosting [13] và "
        "mô hình lai 2 bước Hybrid_PLS_RF [14] trên hai mục tiêu Cảm nhận rủi ro (PCR) và Hành vi bảo mật thực tế (MBE). "
        "Kết quả ngoài mẫu (Out-of-Fold) khẳng định Random Forest đạt hiệu năng cao nhất với PCR (R² = 0,4458, RMSE = "
        "0,4141; tăng +34,5%, Paired Bootstrap p = 0,002), còn Extra Trees đạt cao nhất với MBE (R² = 0,3385, RMSE = "
        "0,4548; tăng +37,4%, p = 0,043). Toàn bộ quy trình vượt qua 9/9 kiểm thử tự động pytest và được đóng gói kèm ứng "
        "dụng Demo trực quan bằng Tkinter.",
    )

    # ── MỤC LỤC ─────────────────────────────────────────────────────────────
    doc.add_page_break()
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc.paragraph_format.space_after = Pt(12)
    set_run_font(p_toc.add_run("MỤC LỤC"), size_pt=15, bold=True, color=NAVY)
    toc_entries = [
        ("LỜI CẢM ƠN & LỜI CAM ĐOAN", 0),
        ("TÓM TẮT BÁO CÁO", 0),
        ("DANH MỤC HÌNH VẼ, BẢNG BIỂU & KÝ HIỆU", 0),
        ("CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI VÀ NGHIÊN CỨU LIÊN QUAN", 0),
        ("1.1. Bối cảnh và đặt vấn đề", 1),
        ("1.2. Khảo sát nghiên cứu liên quan (14 bài báo đã bình duyệt)", 1),
        ("1.3. Khoảng trống nghiên cứu (Research Gap)", 1),
        ("1.4. Mục tiêu và hướng giải quyết", 1),
        ("CHƯƠNG 2. DỮ LIỆU VÀ XÂY DỰNG MÔ HÌNH", 0),
        ("2.1. Thu thập dữ liệu", 1),
        ("2.2. Tiền xử lý và trực quan hóa dữ liệu (EDA)", 1),
        ("2.3. Kiến trúc mô hình đề xuất", 1),
        ("CHƯƠNG 3. HUẤN LUYỆN VÀ THỰC NGHIỆM", 0),
        ("3.1. Cấu hình thực nghiệm", 1),
        ("3.2. Chỉ số đánh giá (Metrics)", 1),
        ("3.3. Kịch bản so sánh và kiểm định thống kê", 1),
        ("CHƯƠNG 4. KẾT QUẢ, THẢO LUẬN VÀ KẾT LUẬN", 0),
        ("4.1. Kết quả thực nghiệm (Giữa kỳ & Cuối kỳ)", 1),
        ("4.2. Đánh giá và so sánh với các nghiên cứu trước", 1),
        ("4.3. Giới hạn nghiên cứu", 1),
        ("4.4. Kết luận và hướng phát triển tiếp theo", 1),
        ("TÀI LIỆU THAM KHẢO (14 BÀI BÁO CÓ DOI CHÍNH CHỦ)", 0),
        ("PHỤ LỤC A. HƯỚNG DẪN CÀI ĐẶT VÀ TÁI LẬP BẰNG MỘT LỆNH", 0),
        ("PHỤ LỤC B. DANH MỤC TỆP DỮ LIỆU VÀ MÃ CHECKSUM SHA-256", 0),
        ("PHỤ LỤC C. TOÀN BỘ 15 ĐƯỜNG DẪN SEM TRÊN HIHC (n = 178)", 0),
    ]
    for label, lvl in toc_entries:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.8 * lvl)
        p.paragraph_format.space_after = Pt(2.5 if lvl == 1 else 4.5)
        p.paragraph_format.line_spacing = 1.18
        set_run_font(
            p.add_run(label),
            size_pt=12 if lvl == 0 else 11.5,
            bold=(lvl == 0),
            color=NAVY if lvl == 0 else DARK_TEXT,
        )

    # ── DANH MỤC HÌNH, BẢNG, KÝ HIỆU ────────────────────────────────────────
    doc.add_page_break()
    p_lm = doc.add_paragraph()
    p_lm.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lm.paragraph_format.space_after = Pt(6)
    set_run_font(p_lm.add_run("DANH MỤC HÌNH VẼ VÀ BẢNG BIỂU"), size_pt=14, bold=True, color=NAVY)
    for line in [
        "Hình 1. Ma trận tương quan 11 biến ở Bảng 3 của bài báo McGregor et al. (2025, n = 263)",
        "Hình 2. So sánh đường dẫn cấu trúc Bảng 6: Bài báo vs Tái lập vs Monte Carlo 30 seeds",
        "Hình 3. Ma trận tương quan giữa 5 nhân tố và 4 biến nhân khẩu trên dữ liệu HIHC (n = 178)",
        "Hình 4. So sánh hiệu năng OOF R² và RMSE của 6 mô hình dự đoán trên HIHC",
        "Hình 5. Biểu đồ phân tán Giá trị dự đoán vs Giá trị thực tế (PCR và MBE)",
        "Hình 6. Mức độ quan trọng của từng câu hỏi (Permutation Importance, 5 CV folds)",
        "Bảng 1. Tổng hợp 14 bài báo khoa học đã bình duyệt (Tác giả/Năm — Phương pháp — Dữ liệu — Kết quả — Hạn chế — DOI)",
        "Bảng 2. So sánh hai bộ dữ liệu sử dụng trong Giữa kỳ và Cuối kỳ",
        "Bảng 3. Thống kê mô tả và độ tin cậy Cronbach’s alpha ở Giữa kỳ và Cuối kỳ (HIHC, n = 178)",
        "Bảng 4. Phân bố 4 biến nhân khẩu học của tập dữ liệu HIHC (n = 178)",
        "Bảng 5. Kiến trúc và cấu hình 6 mô hình dự đoán so sánh trên HIHC",
        "Bảng 6. So sánh chỉ số độ khớp mô hình SEM (Giữa kỳ tyaf029.pdf vs Cuối kỳ HIHC)",
        "Bảng 7. Đối chiếu hệ số đường dẫn cấu trúc Bảng 6 bài báo [1] vs Tái lập semopy",
        "Bảng 8. Kết quả 10 kiểm tra số học nội tại trên bài báo tyaf029.pdf",
        "Bảng 9. Tổng hợp hiệu năng 6 mô hình dự đoán trên HIHC (n = 178 & độ nhạy n = 180)",
        "Bảng 10. Kiểm định Paired Bootstrap 95% CI (1.000 lần) so với LinearRegression_Baseline",
        "Bảng 11. Kết quả nghiên cứu cắt giảm nhóm đặc trưng (Ablation Study, n = 178)",
        "Bảng 12. Top 5 bản ghi sai số lớn nhất mỗi mục tiêu (Error Analysis)",
        "Bảng 13. Kết quả thực tế của 3 kịch bản kiểm thử trên ứng dụng Demo Tkinter",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(1.8)
        p.paragraph_format.line_spacing = 1.12
        set_run_font(p.add_run(line), size_pt=11)

    add_styled_table(
        doc,
        "Bảng giải thích các ký hiệu và từ viết tắt chính",
        ["Ký hiệu", "Ý nghĩa tiếng Việt và vai trò"],
        [
            ["ECA / PCS / PVI", "Nhận thức an ninh mạng / Năng lực tự bảo vệ / Cảm nhận dễ tổn thương (3 nhân tố đầu vào HIHC)."],
            ["PCR / MBE", "Cảm nhận rủi ro mạng (đích 1, khớp [1]) / Hành vi bảo vệ thực tế (đích 2, mở rộng mới)."],
            ["SEM / MLW", "Mô hình phương trình cấu trúc / Ước lượng hợp lý cực đại (thư viện semopy)."],
            ["PLS / RF / ET / GBR", "Bình phương tối thiểu từng phần / Random Forest / Extra Trees / Gradient Boosting."],
            ["R² / RMSE / MAE", "Hệ số xác định ngoài mẫu (càng cao càng tốt) / Sai số trung bình (càng nhỏ càng tốt)."],
            ["CFI / TLI / RMSEA", "Chỉ số đánh giá độ khớp mô hình SEM (CFI, TLI ≥ 0,90; RMSEA < 0,05 là tốt)."],
            ["CV / OOF / p-value", "Kiểm thử chéo 5 phần / Dự đoán ngoài mẫu / Giá trị ý nghĩa thống kê (< 0,05 là có ý nghĩa)."],
            ["SHA-256", "Mã băm mật mã dùng để kiểm chứng tính toàn vẹn của tệp dữ liệu gốc."],
        ],
        font_pt=9.2,
        col_widths_cm=[3.8, 12.2],
    )

    # ════════════════════════════════════════════════════════════════════════
    # CHƯƠNG 1: TỔNG QUAN ĐỀ TÀI VÀ NGHIÊN CỨU LIÊN QUAN
    # ════════════════════════════════════════════════════════════════════════
    add_chapter_title(doc, "Chương 1", "Tổng quan đề tài và nghiên cứu liên quan")

    add_h2(doc, "1.1. Bối cảnh và đặt vấn đề")
    add_body(
        doc,
        "Sự phát triển mạnh mẽ của chuyển đổi số, thiết bị kết nối Internet (IoT) và các dịch vụ trực tuyến đã mở rộng "
        "đáng kể bề mặt tấn công đối với từng cá nhân lẫn tổ chức. Mặc dù các cơ chế bảo mật kỹ thuật như tường lửa, mã "
        "hóa và xác thực hai yếu tố (2FA) ngày càng tiên tiến, yếu tố con người vẫn được xem là mắt xích dễ bị khai thác "
        "nhất thông qua lừa đảo trực tuyến (phishing), kỹ thuật xã hội (social engineering) và thói quen sử dụng thiết bị "
        "thiếu an toàn [1], [8], [9].",
    )
    add_body(
        doc,
        "Vì vậy, bài toán khoa học cần giải quyết là: làm thế nào để đo lường và dự đoán chính xác mức độ cảm nhận rủi ro "
        "mạng (PCR) cũng như hành vi giảm thiểu rủi ro thực tế (MBE) của người dùng từ dữ liệu khảo sát nhân khẩu học và "
        "tâm lý – nhận thức? Các nghiên cứu trước chủ yếu dừng lại ở thống kê mô tả hoặc mô hình tuyến tính cổ điển (như "
        "hồi quy tuyến tính, SEM tuyến tính), vốn khó nắm bắt các tương tác phi tuyến phức tạp giữa từng câu hỏi và ít khi "
        "được kiểm chứng công bằng bằng kiểm thử chéo ngoài mẫu. Đề tài này kết hợp chặt chẽ giữa việc tái lập kiểm chứng "
        "bài báo nền Q1 của McGregor và cộng sự (2025) [1] với việc xây dựng thực nghiệm đối chứng mô hình học máy hiện "
        "đại và mô hình lai trên bộ dữ liệu khảo sát thực tế HIHC.sav.",
    )

    add_h2(doc, "1.2. Khảo sát nghiên cứu liên quan")
    add_body(
        doc,
        "Nghiên cứu khảo sát tổng cộng 14 bài báo khoa học đã qua bình duyệt (không sử dụng nguồn tiền ấn phẩm chưa bình "
        "duyệt), chia thành hai nhóm: (a) 10 nghiên cứu về nhận thức, kiến thức, cảm nhận rủi ro và hành vi an toàn mạng "
        "của con người [1]–[10], được đăng trên Oxford University Press, ScienceDirect/Elsevier, Springer, Taylor & Francis, "
        "MDPI, Wiley và Frontiers; và (b) 4 công trình nền tảng về thuật toán học máy tập hợp và rút gọn nhân tố tiềm ẩn "
        "được dùng trực tiếp để xây dựng và so sánh mô hình ở Chương 2–3 [11]–[14].",
    )
    add_body(
        doc,
        "Ở nhóm nghiên cứu hành vi an toàn mạng, McGregor et al. (2025) [1] đề xuất định nghĩa không gian mạng cá nhân và "
        "mô hình SEM trên 263 người tiêu dùng Úc, khẳng định kiến thức đóng vai trò trung gian giữa nhận thức và cảm nhận "
        "rủi ro. Alqahtani (2022) [2] khảo sát 390 sinh viên bằng hồi quy tuyến tính đa biến trên SPSS, cho thấy kiến thức "
        "về mật khẩu, trình duyệt và mạng xã hội tác động tích cực đến nhận thức an ninh mạng. Zwilling et al. (2020/2022) "
        "[3] tiến hành nghiên cứu so sánh liên quốc gia (Israel và Slovenia) và phát hiện khoảng cách rõ rệt giữa nhận thức "
        "cao và hành vi bảo vệ tối thiểu. Tsai et al. (2016) [4] mở rộng Lý thuyết Động cơ Bảo vệ (PMT) trên 988 người "
        "dùng máy tính cá nhân qua MTurk, làm tăng 15% khả năng giải thích ý định an toàn trực tuyến. Gratian et al. (2018) "
        "[5] chứng minh các đặc điểm cá nhân (tính cách, chấp nhận rủi ro, nhân khẩu học) giải thích từ 5% đến 23% phương "
        "sai ý định hành vi bảo mật.",
    )
    add_body(
        doc,
        "Tiếp nối hướng đo lường thực hành, Taha & Dahabiyeh (2021) [6] so sánh sinh viên trên điện thoại thông minh và "
        "máy tính, chỉ ra mức độ bảo vệ kém hơn đáng kể trên thiết bị di động. Ben-Asher & Gonzalez (2015) [7] thực nghiệm "
        "trên hệ thống phát hiện xâm nhập mô phỏng (IDS), chứng minh kiến thức chuyên sâu giúp phát hiện tấn công chính xác "
        "và giảm báo động giả. Ở khía cạnh đối tượng dễ tổn thương và chuyển đổi tư duy, Karagiannopoulos et al. (2021) [8] "
        "phỏng vấn sâu 15 người trên 60 tuổi tại Portsmouth, Blackwood-Brown et al. (2019) [9] khảo sát và đào tạo kỹ năng "
        "cho 254 người cao tuổi, còn da Veiga et al. (2022) [10] chuẩn hóa thang đo Cyber4Dev-Q trên 158 người dân tại Nam "
        "Phi. Về nền tảng phương pháp luận quản trị con người, các bài báo của Zimmermann & Renaud (2019) và Moustafa et al. "
        "(2021) đều ủng hộ dịch chuyển sang thiết kế bảo mật lấy con người làm trung tâm (nêu trong phần thảo luận nền tảng "
        "của [1]). Bảng 1 tổng hợp chi tiết cả 14 công trình kèm phương pháp, dữ liệu, kết quả, hạn chế và mã DOI chính chủ.",
    )

    lit_rows = [
        ["[1] McGregor et al. (2025)\nJ. Cybersecurity", "SEM (STATA 15, MLMV)", "Khảo sát Úc, n=263 (chỉ công bố Bảng 3)", "H2: +0,181 (p=0,016); H3: +0,336; H4: +0,067; H1 bác bỏ", "Thiếu dữ liệu thô; chưa đo hành vi MBE; lỗi nội tại Bảng 3–7", "10.1093/cybsec/tyaf029"],
        ["[2] Alqahtani (2022)\nApplied Sciences (MDPI)", "Hồi quy tuyến tính đa biến, ANOVA (SPSS)", "390 sinh viên ĐH tại Ả Rập Xê Út", "Kiến thức mật khẩu, trình duyệt, MXH ảnh hưởng dương đến nhận thức", "Chỉ dùng hồi quy tuyến tính; mẫu giới hạn 1 trường ĐH", "10.3390/app12052589"],
        ["[3] Zwilling et al. (2020/2022)\nJCIS (Taylor & Francis)", "Khảo sát so sánh, thống kê & mô hình trung gian", "Sinh viên tại Israel & Slovenia", "Kiến thức tăng nhận thức; khoảng cách lớn giữa nhận thức và hành vi", "Tự khai báo cắt ngang; chưa áp dụng học máy dự đoán", "10.1080/08874417.2020.1712269"],
        ["[4] Tsai et al. (2016)\nComputers & Security", "Mở rộng PMT, hồi quy / mô hình cấu trúc", "n=988 người dùng máy tính (MTurk)", "Thói quen, hiệu quả ứng phó, trách nhiệm tăng +15% giải thích", "Không đánh giá ngoài mẫu (CV); dữ liệu tự khai báo", "10.1016/j.cose.2016.02.009"],
        ["[5] Gratian et al. (2018)\nComputers & Security", "Tương quan & hồi quy đặc điểm cá nhân (SeBIS)", "Khảo sát trực tuyến người dùng máy tính", "Đặc điểm cá nhân giải thích 5%–23% phương sai hành vi bảo mật", "Sức giải thích tuyến tính thấp; thiếu kiểm thử phi tuyến", "10.1016/j.cose.2017.11.015"],
        ["[6] Taha & Dahabiyeh (2021)\nEduc. Inf. Technol. (Springer)", "Khảo sát so sánh Likert 5 mức (mobile vs PC)", "Sinh viên đại học", "Nhận thức lý thuyết cao nhưng bảo vệ điện thoại yếu hơn máy tính", "Thiết kế mô tả; thiếu mô hình dự đoán định lượng", "10.1007/s10639-020-10330-0"],
        ["[7] Ben-Asher & Gonzalez (2015)\nComput. Hum. Behav.", "Thực nghiệm phòng lab trên IDS mô phỏng", "Người có kiến thức chuyên môn vs người mới", "Kiến thức chuyên sâu tăng phát hiện sự kiện độc hại, giảm báo động giả", "Cỡ mẫu phòng lab nhỏ; bối cảnh mô phỏng IDS hẹp", "10.1016/j.chb.2015.01.039"],
        ["[8] Karagiannopoulos et al. (2021)\nComput. Law Secur. Rev.", "Định tính: nhóm tập trung & phỏng vấn sâu", "n=15 người > 60 tuổi (Portsmouth, UK)", "Giáo dục chung không hiệu quả; cần đồng thiết kế riêng cho người lớn tuổi", "Cỡ mẫu nhỏ (15); không suy rộng thống kê được", "10.1016/j.clsr.2021.105615"],
        ["[9] Blackwood-Brown et al. (2019)\nJCIS (Taylor & Francis)", "Khảo sát trước–sau + kịch bản MyCyberSkills", "n=254 người cao tuổi (tuổi TB ~70)", "Đào tạo giúp cải thiện kỹ năng phòng vệ có ý nghĩa thống kê", "Tập trung hẹp vào nhóm cao tuổi; chưa so sánh ML", "10.1080/08874417.2019.1579076"],
        ["[10] da Veiga et al. (2022)\nEJISDC (Wiley)", "Phân tích nhân tố khám phá & Cronbach’s α", "n=158 người dân Nam Phi (Cyber4Dev-Q)", "Chuẩn hóa thành công thang đo nhận thức cho nước đang phát triển", "Chỉ dừng ở kiểm định thang đo; chưa xây mô hình dự đoán", "10.1002/isd2.12198"],
        ["[11] Breiman (2001)\nMachine Learning (Springer)", "Random Forests (Bagging 200 cây quyết định)", "Đề xuất thuật toán & bộ chuẩn UCI", "Giảm phương sai, chống quá khớp và bắt tương tác phi tuyến hiệu quả", "Chi phí tính toán cao hơn hồi quy tuyến tính; kém giải thích trực tiếp", "10.1023/A:1010933404324"],
        ["[12] Geurts et al. (2006)\nMachine Learning (Springer)", "Extremely Randomized Trees (Extra Trees)", "Thuật toán & nhiều bộ hồi quy/phân loại", "Chia ngưỡng ngẫu nhiên giúp nhanh hơn và giảm phương sai tốt hơn RF", "Có thể tăng nhẹ độ chệch (bias) trên biên sắc nét", "10.1007/s10994-006-6226-1"],
        ["[13] Friedman (2001)\nAnnals of Statistics", "Gradient Boosting Machine (tuần tự)", "Xây dựng lý thuyết & thực nghiệm", "Tối ưu sai số dư theo từng bước đạt độ chính xác cao trên dữ liệu bảng", "Dễ quá khớp khi cỡ mẫu nhỏ (n < 200) nếu nhiều nhiễu", "10.1214/aos/1013203451"],
        ["[14] Wold et al. (2001)\nChemometr. Intell. Lab. Syst.", "PLS-Regression (trích xuất biến tiềm ẩn)", "Lý thuyết đa biến & ứng dụng thực tế", "Xử lý tốt đa cộng tuyến bằng cách chiếu sang thành phần ẩn trực giao", "Chỉ nắm bắt quan hệ tuyến tính giữa biến gốc và đích", "10.1016/S0169-7439(01)00155-1"],
    ]
    add_styled_table(
        doc,
        "Bảng 1. Tổng hợp 14 bài báo khoa học đã bình duyệt (khảo sát Chương 1)",
        ["Tác giả / Năm / Tạp chí", "Phương pháp", "Dữ liệu", "Kết quả chính", "Hạn chế", "DOI chính chủ"],
        lit_rows,
        font_pt=7.3,
        col_widths_cm=[3.0, 2.3, 2.3, 3.0, 2.7, 2.7],
        left_align_cols={0, 1, 2, 3, 4},
    )

    add_h3(doc, "1.2.1. Tóm tắt phân tích chuyên sâu từng nghiên cứu liên quan [1]–[14]")
    paper_reviews = [
        ("[1] McGregor et al. (2025) — Journal of Cybersecurity (DOI: 10.1093/cybsec/tyaf029)",
         "Đây là bài báo nền Q1 được chọn tái lập ở giai đoạn Giữa kỳ. Nhóm tác giả đề xuất định nghĩa không gian mạng cá nhân theo 3 chiều (WHO, WHAT, WHY), xây dựng khung Hồ sơ rủi ro mạng cá nhân (PCRP) và thu thập khảo sát trực tuyến tại Úc (n = 263, thang Likert 5 mức) qua SurveyMonkey và Askable. Sử dụng mô hình SEM trên STATA v15 (MLMV), bài báo kết luận Kiến thức làm trung gian giữa Nhận thức và Cảm nhận rủi ro (H2: β = +0,181, p = 0,016; H3: β = +0,336, p < 0,001; H4: β = +0,067, p = 0,048), trong khi đường dẫn trực tiếp H1 bị bác bỏ (β = −0,085, p = 0,284). Hạn chế cốt lõi là không công bố dữ liệu thô, chưa đo lường hành vi bảo vệ thực tế (MBE), và còn 7 điểm bất nhất nội tại giữa văn bản và các Bảng 3–7. Báo cáo này kế thừa khung khái niệm của [1] và khắc phục trực tiếp các hạn chế đó bằng dữ liệu HIHC.sav cùng các mô hình học máy phi tuyến."),
        ("[2] Alqahtani (2022) — Applied Sciences, MDPI (DOI: 10.3390/app12052589)",
         "Nghiên cứu định lượng cắt ngang trên 390 sinh viên tại Đại học Imam Abdulrahman Bin Faisal (Ả Rập Xê Út) nhằm đo lường các yếu tố ảnh hưởng đến nhận thức an ninh mạng theo 3 mảng: bảo mật mật khẩu, bảo mật trình duyệt và quyền riêng tư mạng xã hội. Tác giả phân tích bằng SPSS qua kiểm định độ tin cậy, tương quan, đa cộng tuyến, ANOVA và hồi quy tuyến tính đa biến. Kết quả xác nhận cả ba nhóm kiến thức đều tác động dương có ý nghĩa thống kê đến nhận thức an ninh mạng. Tuy nhiên, do chỉ dùng hồi quy tuyến tính cổ điển trên một trường đại học duy nhất và thiếu đánh giá ngoài mẫu (Cross-Validation), nghiên cứu chưa khai thác được các tương tác phi tuyến ở cấp câu hỏi — khoảng trống mà Chương 3 của báo cáo này xử lý."),
        ("[3] Zwilling et al. (2022) — Journal of Computer Information Systems (DOI: 10.1080/08874417.2020.1712269)",
         "Công trình so sánh liên quốc gia (chủ yếu Israel và Slovenia) nghiên cứu mối quan hệ giữa nhận thức, kiến thức và hành vi bảo mật thực tế của người dùng Internet và sinh viên. Kết quả nổi bật là hiện tượng khoảng cách rõ rệt giữa nhận thức và hành vi: đa số người tham gia tự đánh giá có nhận thức đủ tốt nhưng chỉ thực hiện các biện pháp phòng vệ tối thiểu (như mật khẩu mạnh cơ bản hoặc phần mềm diệt virus), rất ít người áp dụng biện pháp nâng cao. Nghiên cứu cũng nhấn mạnh vai trò trung gian của nhận thức nguy cơ giữa kiến thức CNTT và hành vi tự bảo vệ. Đây là cơ sở lý luận trực tiếp để báo cáo này mở rộng mục tiêu dự đoán sang biến hành vi thực tế MBE bên cạnh cảm nhận rủi ro PCR."),
        ("[4] Tsai et al. (2016) — Computers & Security (DOI: 10.1016/j.cose.2016.02.009)",
         "Nghiên cứu quy mô lớn (n = 988 người dùng máy tính tại nhà, tuyển qua Amazon Mechanical Turk) mở rộng Lý thuyết Động cơ Bảo vệ (PMT) truyền thống bằng cách tích hợp thêm thói quen, chuẩn mực chủ quan, kinh nghiệm trước đó, hỗ trợ bảo mật cảm nhận và trách nhiệm cá nhân. Phân tích hồi quy và mô hình hóa cấu trúc cho thấy các yếu tố năng lực ứng phó (coping appraisal) là nhóm dự báo mạnh nhất; việc bổ sung các biến mở rộng giúp tăng thêm 15% sức giải thích so với mô hình PMT cơ sở. Tuy nhiên, nghiên cứu chưa kiểm thử độ tổng quát hóa ngoài mẫu bằng Cross-Validation và chưa so sánh với các mô hình cây quyết định phi tuyến."),
        ("[5] Gratian et al. (2018) — Computers & Security (DOI: 10.1016/j.cose.2017.11.015)",
         "Nhóm tác giả khảo sát ảnh hưởng của 4 nhóm khác biệt cá nhân (nhân khẩu học, nét tính cách Big Five, xu hướng chấp nhận rủi ro và phong cách ra quyết định) đối với ý định hành vi an ninh mạng đo bằng thang SeBIS. Kết quả hồi quy cho thấy các đặc điểm cá nhân giải thích được từ 5% đến 23% phương sai ý định bảo mật, trong đó tính tận tâm (conscientiousness) và hướng ngoại liên hệ tích cực với thói quen cập nhật và bảo vệ thiết bị. Khoảng phương sai chưa được giải thích còn rất lớn (77%–95%) khi chỉ dùng biến nhân khẩu và mô hình tuyến tính — phát hiện này phù hợp hoàn toàn với kết quả Ablation ở Chương 4 của báo cáo (chỉ dùng 4 biến nhân khẩu học cho R² âm)."),
        ("[6] Taha & Dahabiyeh (2021) — Education and Information Technologies, Springer (DOI: 10.1007/s10639-020-10330-0)",
         "Công trình thực nghiệm so sánh nhận thức an toàn thông tin của sinh viên đại học giữa hai nền tảng: điện thoại thông minh và máy tính cá nhân, dùng bảng hỏi trực tuyến thang Likert 5 mức. Kết quả cho thấy dù sinh viên có nhận thức lý thuyết tương đối cao, hành vi bảo vệ thực tế trên điện thoại lại yếu hơn đáng kể so với trên máy tính (ít kiểm soát quyền ứng dụng và cơ chế khóa thiết bị). Do nghiên cứu chủ yếu mang tính mô tả và so sánh trung bình, nó chưa cung cấp mô hình định lượng có thể dự đoán hành vi bảo vệ cho từng hồ sơ cá nhân mới."),
        ("[7] Ben-Asher & Gonzalez (2015) — Computers in Human Behavior (DOI: 10.1016/j.chb.2015.01.039)",
         "Khác với các khảo sát tự khai báo, hai tác giả thực hiện thí nghiệm trong phòng lab trên một hệ thống phát hiện xâm nhập (IDS) mô phỏng đơn giản nhằm đo lường ảnh hưởng trực tiếp của kiến thức an ninh mạng đến khả năng phát hiện tấn công. Kết quả chứng minh kiến thức nền giúp người dùng phát hiện chính xác hơn các sự kiện độc hại riêng lẻ và giảm tỷ lệ báo động giả, đồng thời nhấn mạnh tầm quan trọng của kiến thức theo ngữ cảnh (situated knowledge) khi đánh giá chuỗi tấn công phối hợp. Bài báo này củng cố vai trò của biến năng lực tự bảo vệ (PCS) và nhận thức (ECA) trong mô hình dự đoán ở Chương 2–4."),
        ("[8] Karagiannopoulos et al. (2021) — Computer Law & Security Review (DOI: 10.1016/j.clsr.2021.105615)",
         "Nghiên cứu định tính sử dụng nhóm tập trung và phỏng vấn bán cấu trúc trên 15 người cao tuổi (trên 60 tuổi) tại Portsmouth (Anh). Kết quả chỉ ra rằng các chương trình giáo dục an ninh mạng chung chung không hiệu quả với nhóm người dùng lớn tuổi do rào cản thuật ngữ và thói quen sử dụng công nghệ khác biệt; tác giả khuyến nghị đồng thiết kế tài liệu nâng cao nhận thức từ cấp cộng đồng. Hạn chế chính là cỡ mẫu nhỏ mang tính tình huống, không thể khái quát hóa thống kê hoặc huấn luyện mô hình dự đoán."),
        ("[9] Blackwood-Brown et al. (2019) — Journal of Computer Information Systems (DOI: 10.1080/08874417.2019.1579076)",
         "Khảo sát trước–sau kết hợp ứng dụng thực hành theo kịch bản (MyCyberSkills™) trên 254 công dân cao tuổi (tuổi trung bình khoảng 70) theo góc độ động lực nội tại và ngoại tại. Kết quả xác nhận khóa đào tạo nâng cao nhận thức mang lại mức cải thiện kỹ năng phòng vệ nhỏ nhưng có ý nghĩa thống kê, giúp người dùng tự tin hơn trước nguy cơ đánh cắp danh tính. Nghiên cứu khẳng định giá trị của công cụ hỗ trợ cá nhân hóa — truyền cảm hứng cho giao diện Demo Tkinter đưa ra khuyến nghị bảo mật cụ thể theo từng điểm yếu của hồ sơ người dùng trong Chương 4."),
        ("[10] da Veiga et al. (2022) — EJISDC, Wiley (DOI: 10.1002/isd2.12198)",
         "Công trình phát triển và kiểm định bộ công cụ đo nhận thức an toàn mạng Cyber4Dev-Q dành riêng cho bối cảnh các quốc gia đang phát triển, thu thập 158 phiếu hoàn chỉnh tại Atteridgeville (Nam Phi). Tác giả sử dụng phân tích nhân tố khám phá (EFA) và hệ số Cronbach’s alpha để chứng minh độ giá trị và độ tin cậy của thang đo. Dù đóng góp lớn về công cụ đo lường, nghiên cứu mới dừng ở bước kiểm định thang đo mà chưa triển khai mô hình dự đoán rủi ro hoặc hành vi ngoài mẫu."),
        ("[11] Breiman (2001) — Machine Learning, Springer (DOI: 10.1023/A:1010933404324)",
         "Công trình kinh điển giới thiệu thuật toán Random Forests — tập hợp nhiều cây quyết định được huấn luyện song song trên các mẫu bootstrap và tập con đặc trưng ngẫu nhiên (Bagging). Bằng cách lấy trung bình dự đoán của hàng trăm cây ít tương quan với nhau, Random Forest giảm mạnh phương sai so với cây đơn lẻ, tự động học được các tương tác phi tuyến và chịu nhiễu đa cộng tuyến tốt. Trong báo cáo này, Random Forest (200 cây, độ sâu tối đa 5) là mô hình dẫn đầu tuyệt đối cho biến mục tiêu Cảm nhận rủi ro PCR."),
        ("[12] Geurts et al. (2006) — Machine Learning, Springer (DOI: 10.1007/s10994-006-6226-1)",
         "Đề xuất thuật toán Extremely Randomized Trees (Extra Trees), cải tiến trực tiếp từ Random Forest bằng cách chọn ngẫu nhiên cả thuộc tính lẫn ngưỡng chia tại mỗi nút thay vì tìm điểm cắt tối ưu hoàn toàn. Cơ chế này giúp giảm phương sai hơn nữa trên các tập dữ liệu có nhiễu hành vi tự nhiên và tăng tốc độ huấn luyện đáng kể (nhanh gấp 4–5 lần Random Forest trong thực nghiệm của báo cáo). Extra Trees (200 cây, độ sâu 6) là mô hình đạt OOF R² cao nhất cho mục tiêu Hành vi bảo vệ MBE."),
        ("[13] Friedman (2001) — The Annals of Statistics (DOI: 10.1214/aos/1013203451)",
         "Đặt nền móng toán học cho Gradient Boosting Machine (GBM) dưới dạng tối ưu hóa giảm dần gradient trong không gian hàm. Các cây quyết định nông được xây dựng nối tiếp nhau, mỗi cây sau học phần sai số dư của tổ hợp trước. Phương pháp rất mạnh trên dữ liệu bảng lớn, song dễ nhạy cảm với nhiễu trên tập mẫu nhỏ (n < 200) — điều đã được kiểm chứng thực nghiệm rõ ràng trong Chương 4 khi Gradient Boosting đạt hiệu năng trung bình trên HIHC."),
        ("[14] Wold et al. (2001) — Chemometrics and Intelligent Laboratory Systems (DOI: 10.1016/S0169-7439(01)00155-1)",
         "Tài liệu nền tảng về hồi quy bình phương tối thiểu từng phần (PLS-Regression) — kỹ thuật chiếu đồng thời tập biến đầu vào và biến đích sang không gian thành phần tiềm ẩn trực giao nhằm xử lý đa cộng tuyến cao giữa nhiều biến đo lường cùng nhân tố (tương tự nguyên lý của PLS-SEM). Báo cáo này ứng dụng PLSRegression (3 thành phần, fit hoàn toàn trong từng fold huấn luyện) làm bước trích xuất đặc trưng tiềm ẩn đầu tiên trong mô hình lai hai bước Hybrid_PLS_RF."),
    ]
    for ptitle, pbody in paper_reviews:
        add_bullet(doc, ptitle + ":", pbody)

    add_h2(doc, "1.3. Khoảng trống nghiên cứu (Research Gap)")
    add_body(
        doc,
        "Từ bảng tổng hợp 14 nghiên cứu trên (đặc biệt qua quá trình tái lập trực tiếp bài báo nền [1]), đề tài xác định "
        "4 khoảng trống nghiên cứu cốt lõi cần giải quyết ở Chương 2 và Chương 3:",
    )
    add_bullet(doc, "Khoảng trống 1 — Thiếu dữ liệu cá nhân mở và minh bạch:", "Bài báo nền [1] không công bố dữ liệu thô (n = 263), gây ra 7 điểm bất nhất nội tại không thể xác minh hoàn toàn (ví dụ: tương quan Gender–K1/K2 chỉ +0,019/+0,021 nhưng β = −0,139; độ lệch chuẩn suy ra của Gender = 0,5027 vượt cận toán học 0,5010; mâu thuẫn N = 130 vs 74 ở Bảng 7; đảo dấu H1 ở nhóm đã kết hôn).")
    add_bullet(doc, "Khoảng trống 2 — Thiếu đo lường hành vi bảo vệ thực tế:", "Nghiên cứu [1] và [2] chủ yếu dừng ở nhận thức hoặc cảm nhận rủi ro (PCR), chưa mở rộng dự đoán sang hành vi giảm thiểu rủi ro thực tế (MBE) — vốn là điểm mấu chốt phản ánh khoảng cách nhận thức–hành vi đã được chỉ ra ở [3], [6].")
    add_bullet(doc, "Khoảng trống 3 — Giới hạn của mô hình tuyến tính cổ điển:", "Đa số nghiên cứu khảo sát [1], [2], [4], [5], [10] chỉ dùng hồi quy tuyến tính hoặc SEM tuyến tính (MLW), do đó bỏ sót các tương tác phi tuyến ở cấp độ từng câu hỏi và dễ bị đa cộng tuyến (như đã lưu ý trong [14]).")
    add_bullet(doc, "Khoảng trống 4 — Thiếu kiểm thử ngoài mẫu (CV) và kiểm định ghép cặp:", "Các nghiên cứu hành vi thường báo cáo độ khớp trong mẫu mà thiếu Cross-Validation chống rò rỉ dữ liệu, thiếu khoảng tin cậy Bootstrap ghép cặp, và thiếu phân tích cắt giảm (Ablation Study) để chứng minh cải tiến mô hình là có ý nghĩa thống kê thật sự.")

    add_h2(doc, "1.4. Mục tiêu và hướng giải quyết")
    add_body(
        doc,
        "Để lấp đầy trực tiếp 4 khoảng trống trên, đề tài đặt ra 4 mục tiêu cụ thể và hướng giải quyết tương ứng:",
    )
    add_bullet(doc, "Mục tiêu 1 (Tái lập bài báo nền [1]):", "Thực hiện tái lập xấp xỉ mô hình SEM từ Bảng 3 của [1] (n = 263), kiểm định Cronbach’s alpha, 10 kiểm tra số học nội tại và mô phỏng Monte Carlo 30 seeds.")
    add_bullet(doc, "Mục tiêu 2 (Dữ liệu thực & mở rộng biến hành vi):", "Sử dụng bộ dữ liệu khảo sát người thật ẩn danh paper 3 data HIHC.sav (n = 180; 178 sạch sau lọc trùng) gồm đủ 5 nhân tố ECA, PCS, PVI, PCR và MBE (giải quyết Khoảng trống 1 & 2).")
    add_bullet(doc, "Mục tiêu 3 (Đề xuất & đối chứng mô hình hiện đại):", "Đánh giá SEM tuyến tính cổ điển trên dữ liệu cá nhân, sau đó đối chiếu công bằng 6 mô hình gồm 2 baseline tuyến tính (Linear, Ridge), 3 mô hình học máy phi tuyến (Random Forest [11], Extra Trees [12], Gradient Boosting [13]) và 1 mô hình lai hai bước (Hybrid PLS [14] + Random Forest [11]) (giải quyết Khoảng trống 3).")
    add_bullet(doc, "Mục tiêu 4 (Đánh giá công bằng & Demo):", "Áp dụng 5-Fold CV × 3 seeds chống rò rỉ dữ liệu, kiểm định Paired Bootstrap 95% CI (1.000 lần), Ablation Study, Permutation Importance, Error Analysis, kiểm thử tự động pytest (9/9) và đóng gói Demo Tkinter (giải quyết Khoảng trống 4).")

    # ════════════════════════════════════════════════════════════════════════
    # CHƯƠNG 2: DỮ LIỆU VÀ XÂY DỰNG MÔ HÌNH
    # ════════════════════════════════════════════════════════════════════════
    add_chapter_title(doc, "Chương 2", "Dữ liệu và xây dựng mô hình")

    add_h2(doc, "2.1. Thu thập dữ liệu")
    add_body(
        doc,
        "Nghiên cứu sử dụng hai nguồn dữ liệu hợp pháp, minh bạch và được kiểm tra tính toàn vẹn bằng mã băm SHA-256 "
        "(chi tiết tại Phụ lục B). Nguồn thứ nhất (Giai đoạn Giữa kỳ) trích xuất từ Bảng 3 và Bảng 4 của bài báo nền "
        "McGregor et al. (2025) [1], gồm điểm trung bình, sai số chuẩn và ma trận tương quan 11×11 của 263 người tiêu dùng "
        "tại Úc. Nguồn thứ hai (Giai đoạn Cuối kỳ) là bộ dữ liệu khảo sát thực tế định dạng SPSS (paper 3 data HIHC.sav), "
        "gồm 180 người trả lời và 29 thuộc tính: 4 biến nhân khẩu học (Age, Gender, Education, Employment_type) cùng 25 "
        "câu hỏi thang đo Likert 1–5 chia đều cho 5 nhân tố (ECA1–5, PCS1–5, PVI1–5, PCR1–5, MBE1–5).",
    )
    add_styled_table(
        doc,
        "Bảng 2. So sánh hai bộ dữ liệu sử dụng trong Giữa kỳ và Cuối kỳ",
        ["Tiêu chí", "Dữ liệu Giữa kỳ (Bảng 3, [1])", "Dữ liệu Cuối kỳ (HIHC.sav)"],
        [
            ["Định dạng & Nguồn", "Bảng tóm tắt PDF (DOI: 10.1093/cybsec/tyaf029)", "Dữ liệu cá nhân SPSS (.sav, ẩn danh)"],
            ["Quy mô mẫu", "n = 263 (không có dữ liệu từng người)", "n gốc = 180; n sạch sau lọc trùng = 178"],
            ["Số biến", "11 biến (A1–A4, K1–K2, R1–R3, Age, Gender)", "29 biến (25 câu Likert + 4 nhân khẩu học)"],
            ["Biến đích (Đầu ra)", "Chỉ có Cảm nhận rủi ro (R1–R3)", "Cả Rủi ro (PCR1–5) lẫn Hành vi thực tế (MBE1–5)"],
            ["Giá trị thiếu", "Không xác định rõ mẫu khuyết MLMV", "0 giá trị thiếu (100% đầy đủ)"],
        ],
        font_pt=9.5,
        col_widths_cm=[3.6, 6.2, 6.2],
    )

    add_h2(doc, "2.2. Tiền xử lý và trực quan hóa dữ liệu (EDA)")
    add_bullet(doc, "Đối với dữ liệu Giữa kỳ (src/build_cov.py):", "Chuẩn hóa lại tên 4 câu hỏi Awareness (A1–A4) vốn bị in nhầm toàn bộ thành 'A1' trong Bảng 3 gốc [1]; tính độ lệch chuẩn suy ra SD_i = SE_i × √263 và ma trận hiệp phương sai Cov(i, j) = r_ij · SD_i · SD_j. Ma trận đạt tính đối xứng tuyệt đối (max|diff| = 0,0) và xác định dương (λ_min tương quan = 0,342740; λ_min hiệp phương sai = 0,218892; Cholesky thành công).")
    add_bullet(doc, "Đối với dữ liệu Cuối kỳ (src/hihc_prepare.py):", "Đọc file .sav bằng pyreadstat, kiểm tra SHA-256, xác nhận 0 giá trị thiếu, phát hiện và loại 2 cặp dòng trùng lặp chính xác ở các chỉ số (94, 109) và (97, 100) để thu tập sạch chính n = 178 (giữ song song tập gốc n = 180 làm kiểm tra độ nhạy). Khi đưa vào mô hình tuyến tính và PLS, dữ liệu được chuẩn hóa StandardScaler riêng bên trong từng fold huấn luyện.")

    h_alpha_dedup = hihc_alpha[hihc_alpha["dataset"] == "dedup_178"]
    t3_rows = []
    for _, r in alpha_mid.iterrows():
        t3_rows.append(["Giữa kỳ [1]", str(r["construct"]), str(int(r["k_items"])), "—", "—", "—", f"{r['alpha_standardized']:.4f}", f"{r['alpha_raw_cov']:.4f}"])
    for _, r in h_alpha_dedup.iterrows():
        cn = str(r["construct"])
        cs = hihc_eda["construct_stats_dedup"][cn]
        t3_rows.append(["HIHC (n=178)", cn, str(int(r["n_items"])), f"{cs['mean']:.4f}", f"{cs['sd']:.4f}", f"{cs['skew']:.4f}", f"{r['cronbach_alpha_std']:.4f}", f"{r['cronbach_alpha_raw']:.4f}"])
    add_styled_table(
        doc,
        "Bảng 3. Độ tin cậy Cronbach’s alpha và thống kê mô tả các nhân tố (Giữa kỳ & HIHC)",
        ["Bộ dữ liệu", "Nhân tố", "Số câu", "Mean", "SD", "Độ lệch", "α chuẩn hóa", "α thô"],
        t3_rows,
        font_pt=8.8,
    )

    demo_rows = []
    for col, counts in hihc_eda["demographics_dedup"].items():
        demo_rows.append([col, ", ".join([f"Mã {k}: {v} ({v/178*100:.1f}%)" for k, v in counts.items()])])
    add_styled_table(
        doc,
        "Bảng 4. Phân bố 4 biến nhân khẩu học của tập dữ liệu HIHC (n = 178)",
        ["Biến nhân khẩu học", "Tần suất và tỷ lệ (%)"],
        demo_rows,
        font_pt=9.5,
        col_widths_cm=[4.5, 11.5],
    )

    add_figure(
        doc,
        FIG_DIR / "table3_corr_heatmap.png",
        "Hình 1. Ma trận tương quan 11 biến ở Bảng 3 của bài báo McGregor et al. (2025, n = 263)",
        width_cm=13.2,
    )
    add_body(
        doc,
        "Hình 1 minh họa rõ đặc điểm của dữ liệu Giữa kỳ: 3 khối đỏ đậm nằm dọc đường chéo cho thấy các câu hỏi trong cùng "
        "nhóm (A1–A4, K1–K2, R1–R3) gắn kết tốt, nhưng tương quan giữa các nhóm rất thấp (0 đến 0,2). Đặc biệt, Gender "
        "tương quan với K1/K2 chỉ đạt +0,0193/+0,0206 — gần như bằng 0.",
    )
    add_figure(
        doc,
        FIG_DIR / "hihc_corr_heatmap.png",
        "Hình 3. Ma trận tương quan giữa 5 nhân tố và 4 biến nhân khẩu trên dữ liệu HIHC (n = 178)",
        width_cm=13.2,
    )
    add_body(
        doc,
        "Trái ngược với Bảng 3 của [1], Hình 3 cho thấy dữ liệu HIHC có cấu trúc tương quan chặt chẽ và tự nhiên giữa các "
        "nhân tố: PVI gắn mạnh với PCR (r = 0,58) và MBE (r = 0,47); PCR gắn mạnh với MBE (r = 0,53); ECA và PCS đều có "
        "tương quan dương rõ rệt (0,34–0,42). Đồng thời, độ lệch âm (skew từ −0,91 đến −1,22) cảnh báo phân bố lệch phải "
        "của thang đo Likert — cơ sở trực tiếp để sử dụng thêm mô hình phi tuyến.",
    )

    t3_detail_rows = [
        [
            str(r["variable"]),
            str(r["construct"]),
            str(r["item_description"])[:52] + ("..." if len(str(r["item_description"])) > 52 else ""),
            f"{float(r['mean']):.3f}",
            f"{float(r['se']):.3f}",
            f"{float(r['sd_implied']):.4f}",
        ]
        for _, r in t3_sum_df.iterrows()
    ]
    add_styled_table(
        doc,
        "Bảng 4b. Chi tiết 11 biến đầu vào ở Bảng 3 của bài báo nền [1] (n = 263)",
        ["Biến", "Nhân tố", "Mô tả rút gọn từ Bảng 2 [1]", "Mean", "SE", "SD suy ra"],
        t3_detail_rows,
        font_pt=8.2,
        col_widths_cm=[1.5, 2.2, 7.5, 1.5, 1.4, 1.9],
        left_align_cols={0, 1, 2},
    )

    item_cols_25 = [c for c in hihc_dedup_df.columns if c not in ["Age", "Gender", "Education", "Employment_type"]]
    item_stat_rows = []
    for col in item_cols_25:
        s = hihc_dedup_df[col]
        item_stat_rows.append([
            col,
            f"{float(s.mean()):.3f}",
            f"{float(s.std(ddof=1)):.3f}",
            f"{int(s.min())} – {int(s.max())}",
            f"{float(s.skew()):.3f}",
        ])
    add_styled_table(
        doc,
        "Bảng 4c. Thống kê mô tả cấp từng câu hỏi của bộ dữ liệu HIHC (25 biến Likert, n = 178)",
        ["Câu hỏi", "Mean", "SD", "Min – Max", "Độ lệch (Skew)"],
        item_stat_rows,
        font_pt=8.3,
    )

    add_h2(doc, "2.3. Kiến trúc mô hình đề xuất")
    add_body(
        doc,
        "Kiến trúc mô hình giải quyết trực tiếp 4 khoảng trống nêu ở mục 1.3 theo lộ trình hai nhánh: (i) Nhánh kiểm chứng "
        "cổ điển dùng semopy (MLW) để tái lập mô hình gốc [1] (df = 36) và thử nghiệm SEM tuyến tính trên dữ liệu cá nhân "
        "HIHC (PCR ~ ECA + PCS + PVI + controls; MBE ~ PCR + ECA + PCS + PVI + controls); và (ii) Nhánh dự đoán mở rộng "
        "đặt 6 mô hình lên cùng một quy trình đánh giá công bằng cho cả PCR (19 đầu vào) lẫn MBE (24 đầu vào):",
    )
    add_body(
        doc,
        f"Về mặt toán học của mô hình SEM ở Giai đoạn 1 (kiểm đếm tự động trong results/sem_param_count.json): với "
        f"p = {sem_pinfo['n_observed_vars']} biến quan sát, số moment thông tin là p(p+1)/2 = {sem_pinfo['observed_moments']}. "
        f"Tổng số tham số tự do hoạt động là {sem_pinfo['n_active_params']} (gồm "
        f"{sem_pinfo['breakdown']['free_loadings_Lambda']} tải nhân tố tự do, "
        f"{sem_pinfo['breakdown']['error_variances_Theta']} phương sai sai số đo lường, "
        f"{sem_pinfo['breakdown']['disturbance_variances_Psi_endo']} phương sai nhiễu cấu trúc, "
        f"{sem_pinfo['breakdown']['exogenous_variances_Psi_exo']} phương sai ngoại sinh, "
        f"{sem_pinfo['breakdown']['exogenous_covariances_Psi_exo']} hiệp phương sai ngoại sinh và "
        f"{sem_pinfo['breakdown']['structural_paths_Beta']} đường dẫn cấu trúc). Do đó bậc tự do chính xác là "
        f"df = {sem_pinfo['observed_moments']} − {sem_pinfo['n_active_params']} = {sem_pinfo['df']}, khớp tuyệt đối với bài báo [1].",
    )
    add_bullet(doc, "Công thức Độ tin cậy Cronbach’s alpha:", "α_std = (k · r̄) / [1 + (k − 1) · r̄] (dựa trên ma trận tương quan) và α_raw = [k / (k − 1)] · [1 − ΣVar(X_i) / Var(ΣX_i)] (dựa trên ma trận hiệp phương sai).")
    add_bullet(doc, "Công thức Hồi quy Ridge (điều chuẩn L2):", "Tối thiểu hóa L(w, b) = Σ(y_i − wᵀx_i − b)² + α·||w||²₂ với α = 10,0 nhằm giảm phương sai khi nhiều câu hỏi tương quan mạnh.")
    add_bullet(doc, "Cơ chế Random Forest [11] và Extra Trees [12]:", "Dự đoán ŷ(x) = (1/T)·Σ_{t=1..T} h_t(x) với T = 200 cây quyết định. Random Forest chọn ngưỡng tối ưu trên tập con biến ngẫu nhiên; Extra Trees chọn ngưỡng ngẫu nhiên hơn để giảm mạnh phương sai trên mẫu nhỏ.")
    add_bullet(doc, "Cơ chế Gradient Boosting [13]:", "Cập nhật tuần tự F_m(x) = F_{m−1}(x) + η·h_m(x) qua M = 100 bước với tốc độ học η = 0,05, trong đó h_m khớp phần sai số dư (gradient âm của hàm mất mát bình phương).")
    add_bullet(doc, "Cơ chế Hybrid PLS [14] + Random Forest [11]:", "Trong mỗi fold huấn luyện, bộ biến đổi PLS tìm T = 3 tổ hợp tuyến tính trực giao Z = X_std·W tối đa hóa hiệp phương sai với nhãn đích y_train. Ma trận mở rộng X_aug = [X_raw, Z] sau đó được đưa vào Random Forest để tận dụng đồng thời cả cấu trúc tiềm ẩn lẫn tương tác phi tuyến từng câu hỏi.")
    add_code_block(
        doc,
        "Dữ liệu HIHC.sav (n=180) ──► Kiểm tra SHA-256 & Lọc trùng (n=178)\n"
        "                                 │\n"
        "         ┌───────────────────────┴────────────────────────┐\n"
        "         ▼                                                ▼\n"
        "  [Nhánh A: SEM Baseline]                      [Nhánh B: 5-Fold CV × 3 Seeds]\n"
        "  semopy (MLW, SLSQP)                          • Baseline: Linear, Ridge\n"
        "  Đo độ khớp (CFI/TLI/RMSEA)                   • Hiện đại: RF [11], ET [12], GBR [13]\n"
        "  Kiểm định đường dẫn β                        • Lai 2 bước: PLS [14] → RF [11]\n"
        "                                                          │\n"
        "                                                          ▼\n"
        "                        Out-of-Fold R², RMSE, MAE + Bootstrap 95% CI + Ablation\n"
        "                        + Permutation Importance + Error Analysis + Demo Tkinter",
    )
    add_styled_table(
        doc,
        "Bảng 5. Kiến trúc và cấu hình 6 mô hình dự đoán so sánh trên HIHC",
        ["Nhóm vai trò", "Mô hình", "Cấu hình kỹ thuật", "Khoảng trống giải quyết"],
        [
            ["Cơ sở tuyến tính", "LinearRegression_Baseline", "StandardScaler + OLS", "Mốc tuyến tính giống [1], [2], [4]"],
            ["Cơ sở tuyến tính", "Ridge_Baseline", "StandardScaler + Ridge (α = 10,0)", "Giảm đa cộng tuyến nhẹ [14]"],
            ["Học máy hiện đại", "RandomForest [11]", "200 cây, max_depth = 5", "Bắt tương tác phi tuyến ở cấp câu hỏi"],
            ["Học máy hiện đại", "ExtraTrees [12]", "200 cây, max_depth = 6", "Ngưỡng chia ngẫu nhiên, chống quá khớp"],
            ["Học máy hiện đại", "GradientBoosting [13]", "100 cây, depth = 3, lr = 0,05", "Tối ưu sai số dư tuần tự"],
            ["Lai 2 bước", "Hybrid_PLS_RF [14]+[11]", "Scaler + PLS(3) + RF(200, depth=5)", "Kết hợp biến tiềm ẩn SEM/PLS với RF"],
        ],
        font_pt=8.8,
        col_widths_cm=[3.0, 4.1, 4.4, 4.5],
    )

    # ════════════════════════════════════════════════════════════════════════
    # CHƯƠNG 3: HUẤN LUYỆN VÀ THỰC NGHIỆM
    # ════════════════════════════════════════════════════════════════════════
    add_chapter_title(doc, "Chương 3", "Huấn luyện và thực nghiệm")

    add_h2(doc, "3.1. Cấu hình thực nghiệm")
    add_body(
        doc,
        f"Toàn bộ thực nghiệm chạy cục bộ trên Python {run_meta['python_version']} ({run_meta['platform']}), không dùng "
        "GPU và khóa cứng phiên bản thư viện trong requirements.txt (numpy 2.5.4, pandas 3.0.6, scipy 1.18.1, "
        "scikit-learn 1.9.1, semopy 2.3.11, pyreadstat 1.3.8, matplotlib 3.11.2, pytest 9.1.1, PyYAML 6.0.3). "
        "Mọi tham số thí nghiệm đều được khai báo cố định trong config/config.yaml trước khi chạy:",
    )
    add_bullet(doc, "Giai đoạn Giữa kỳ (src/run_all.py):", "SEM MLW (SLSQP, kiểm tra chéo L-BFGS-B, df = 36) và mô phỏng Monte Carlo trên 30 seeds cố định (202501–202530). Thời gian chạy tổng cộng: 15,34 giây.")
    add_bullet(doc, "Giai đoạn Cuối kỳ (src/run_final.py):", "Chia tập 5-Fold Cross-Validation lặp qua 3 seeds cố định (42, 43, 44) — tổng cộng 15 lượt huấn luyện/đánh giá cho mỗi mô hình. Toàn bộ chuẩn hóa StandardScaler và trích xuất PLS(3) được fit strictly trong từng fold huấn luyện (Zero Leakage). Thời gian chạy tổng cộng: 129,82 giây (riêng benchmark ML + bootstrap + ablation mất 127,70 giây).")
    add_bullet(doc, "Kiểm thử tự động (pytest -v):", "9 bài kiểm thử (4 bài cho Giữa kỳ + 5 bài cho Cuối kỳ) kiểm tra SHA-256, ngưỡng Cronbach’s alpha, tính lặp lại bit-identical theo seed, chống rò rỉ dữ liệu, giới hạn đầu ra demo [1, 5] và kiểm thử âm tính khi thiếu cột.")

    pkg_rows = [[ln.split("==")[0], ln.split("==")[1]] for ln in req_lines if "==" in ln]
    add_styled_table(
        doc,
        "Bảng 5b. Danh sách thư viện Python khóa phiên bản (requirements.txt)",
        ["Tên gói thư viện", "Phiên bản khóa cứng"],
        pkg_rows,
        font_pt=9.0,
        col_widths_cm=[7.5, 4.5],
    )

    add_styled_table(
        doc,
        "Bảng 5c. Thiết kế 9 bài kiểm thử tự động (pytest)",
        ["Tệp kiểm thử", "Tên hàm kiểm thử", "Mục đích xác minh"],
        [
            ["test_replication.py", "test_covariance_symmetry_and_positive_definite", "Đối xứng & xác định dương ma trận hiệp phương sai"],
            ["test_replication.py", "test_sem_degrees_of_freedom_and_param_count", "Đủ 66 moment, 30 tham số tự do, df = 36"],
            ["test_replication.py", "test_cronbach_alpha_known_answers", "Khớp đáp án giải tích Cronbach’s alpha"],
            ["test_replication.py", "test_monte_carlo_seed_determinism", "Tính lặp lại y hệt theo seed & biên [1, 5]"],
            ["test_hihc.py", "test_hihc_schema_sha256_and_duplicates", "SHA-256, 180×29, 0 null, đúng 2 dòng trùng"],
            ["test_hihc.py", "test_hihc_construct_alphas_above_threshold", "Cả 5 nhân tố HIHC đạt α_std ≥ 0,70"],
            ["test_hihc.py", "test_hihc_cv_zero_leakage_and_seed_determinism", "Chống rò rỉ CV & lặp lại y hệt theo seed"],
            ["test_hihc.py", "test_hihc_demo_service_bounds", "Dự đoán Demo nằm trong [1, 5] và có gợi ý"],
            ["test_hihc.py", "test_hihc_negative_missing_columns_and_nan", "Kiểm thử âm tính báo lỗi sạch khi thiếu cột"],
        ],
        font_pt=8.2,
        col_widths_cm=[3.5, 6.2, 6.3],
        left_align_cols={0, 1, 2},
    )

    add_h2(doc, "3.2. Chỉ số đánh giá (Metrics)")
    add_bullet(doc, "Chỉ số độ tin cậy & độ khớp SEM:", "Cronbach’s alpha chuẩn hóa và thô (ngưỡng ≥ 0,70); Chi-square (χ²), bậc tự do (df), p-value, RMSEA (< 0,05 là tốt), PCLOSE, CFI và TLI (≥ 0,90 chấp nhận được, ≥ 0,95 rất tốt).")
    add_bullet(doc, "Chỉ số dự đoán ngoài mẫu (Out-of-Fold):", "OOF R² (hệ số xác định, càng gần 1 càng tốt), OOF RMSE (sai số căn bậc hai trung bình trên thang 1–5 điểm, càng nhỏ càng tốt) và OOF MAE (sai số tuyệt đối trung bình).")
    add_bullet(doc, "Chỉ số kiểm định & giải thích:", "Paired Bootstrap 95% CI (1.000 lần lấy mẫu lặp) cho ΔR² và ΔRMSE cùng giá trị p một phía (P(ΔR² ≤ 0)); Permutation Importance đo mức tăng RMSE khi xáo trộn từng câu hỏi trên tập kiểm tra.")

    add_h2(doc, "3.3. Kịch bản so sánh")
    add_body(
        doc,
        "Bốn kịch bản đối chứng có kiểm soát được thiết lập bám sát các mô hình khảo sát ở Chương 1:",
    )
    add_bullet(doc, "Kịch bản 1 — Tái lập & Kiểm chứng mô hình gốc [1]:", "So sánh trực tiếp semopy (MLW) với Bảng 5, Bảng 6 và 10 kiểm tra số học nội tại của tyaf029.pdf; đánh giá độ ổn định qua 30 seeds Monte Carlo.")
    add_bullet(doc, "Kịch bản 2 — Đối chứng 6 mô hình trên HIHC (n = 178 & độ nhạy n = 180):", "So sánh 2 baseline tuyến tính (đại diện hướng hồi quy của [1], [2], [4], [5]) với Random Forest [11], Extra Trees [12], Gradient Boosting [13] và Hybrid PLS+RF [14]+[11] trên cùng 3 seeds × 5 folds.")
    add_bullet(doc, "Kịch bản 3 — Nghiên cứu cắt giảm đặc trưng (Ablation Study):", "So sánh 3 nhóm đầu vào: (1) chỉ 4 biến nhân khẩu học, (2) điểm trung bình nhân tố + nhân khẩu, và (3) toàn bộ 19–24 câu hỏi chi tiết + nhân khẩu.")
    add_bullet(doc, "Kịch bản 4 — Kiểm thử ứng dụng Demo Tkinter (src/hihc_demo.py):", "Chạy 3 hồ sơ người dùng tương phản (An toàn tốt, Sợ bị hại nhưng thiếu kỹ năng, Chủ quan toàn diện) để quan sát trực tiếp hành vi dự đoán của các mô hình.")

    # ════════════════════════════════════════════════════════════════════════
    # CHƯƠNG 4: KẾT QUẢ, THẢO LUẬN VÀ KẾT LUẬN
    # ════════════════════════════════════════════════════════════════════════
    add_chapter_title(doc, "Chương 4", "Kết quả, thảo luận và kết luận")

    add_h2(doc, "4.1. Kết quả thực nghiệm")
    add_h3(doc, "4.1.1. Kết quả tái lập bài báo nền [1] và kiểm chứng SEM trên HIHC")
    fit_mid = sem_stats["fit_summary"]
    hs_d = hihc_sem_fit["dedup_178"]
    hs_r = hihc_sem_fit["raw_180"]
    add_styled_table(
        doc,
        "Bảng 6. So sánh chỉ số độ khớp mô hình SEM (Giữa kỳ [1] vs Cuối kỳ HIHC)",
        ["Mô hình / Tập dữ liệu", "n", "χ²", "df", "RMSEA", "PCLOSE", "CFI", "TLI"],
        [
            ["Paper Bảng 5 [1] (STATA 15)", "263", "42,910", "36", "0,0270", "0,9120", "0,9890", "0,9830*"],
            ["Tái lập [1] (semopy MLW)", "263", f"{fit_mid['chi2']:.3f}", str(fit_mid["df"]), f"{fit_mid['rmsea']:.4f}", f"{fit_mid['pclose']:.4f}", f"{fit_mid['cfi']:.4f}", f"{fit_mid['tli']:.4f}"],
            ["HIHC sạch (semopy MLW)", str(hs_d["n_obs"]), f"{hs_d['chi2']:.3f}", str(hs_d["df"]), f"{hs_d['rmsea']:.4f}", f"{hs_d['pclose']:.4f}", f"{hs_d['cfi']:.4f}", f"{hs_d['tli']:.4f}"],
            ["HIHC gốc (semopy MLW)", str(hs_r["n_obs"]), f"{hs_r['chi2']:.3f}", str(hs_r["df"]), f"{hs_r['rmsea']:.4f}", f"{hs_r['pclose']:.4f}", f"{hs_r['cfi']:.4f}", f"{hs_r['tli']:.4f}"],
        ],
        font_pt=8.9,
    )
    add_body(
        doc,
        f"*Ghi chú: Văn bản trang 8 bài báo [1] in nhầm TLI = 0,989 (trùng CFI), còn Bảng 5 in 0,983. Trên dữ liệu [1], "
        f"bộ tối ưu thứ hai (L-BFGS-B) khớp cực tiểu với SLSQP (sai khác {sem_stats['optimizer_crosscheck_lbfgsb_f_ml_diff']:.2e}). "
        f"Đáng chú ý, khi chạy đúng phương pháp SEM tuyến tính cổ điển lên dữ liệu cá nhân HIHC, CFI tụt xuống "
        f"{hs_d['cfi']:.4f} và TLI còn {hs_d['tli']:.4f} (< 0,90) — chứng minh hạn chế rõ của mô hình tuyến tính cổ điển.",
        indent=False,
    )

    t6_rows = []
    beta_map = rep_map[rep_map["category"].str.contains("Path beta")].copy()
    pval_map = rep_map[rep_map["category"].str.contains("p-value")].copy()
    for (_, rb), (_, rp) in zip(beta_map.iterrows(), pval_map.iterrows()):
        name = str(rb["quantity"]).replace(" (beta)", "").replace("Control: ", "")
        t6_rows.append([
            name,
            f"{rb['paper']:.3f} ({rp['paper']:.3f})",
            f"{rb['replication']:+.4f} ({rp['replication']:.4f})",
            f"{rb['abs_diff']:.4f}",
            str(rb["remark"])[:50] + ("..." if len(str(rb["remark"])) > 50 else ""),
        ])
    add_styled_table(
        doc,
        "Bảng 7. Đối chiếu hệ số đường dẫn cấu trúc Bảng 6 bài báo [1] vs Tái lập semopy",
        ["Đường dẫn", "Paper β (p)", "Tái lập β (p)", "|Δβ|", "Nhận xét"],
        t6_rows,
        font_pt=8.5,
        col_widths_cm=[3.8, 2.6, 3.0, 1.4, 5.2],
    )
    add_figure(
        doc,
        FIG_DIR / "structural_paths_comparison.png",
        "Hình 2. So sánh đường dẫn cấu trúc Bảng 6: Bài báo [1] vs Tái lập vs Monte Carlo 30 seeds",
        width_cm=14.8,
    )
    ceil = mc_diag["ceiling_effect_summary"]
    agr = mc_diag["agreement_rates"]
    add_body(
        doc,
        f"Kết quả Monte Carlo (30/30 seeds hội tụ) chỉ ra hiệu ứng trần nghiêm trọng tại R1 ({ceil['R1_mean_prop_clipped_at_5']*100:.1f}% "
        f"quan sát kẹt tại 5, làm SD giảm từ {ceil['R1_implied_sd_table3']:.3f} xuống {ceil['R1_sd_across_seeds']:.3f}). "
        f"Tỷ lệ đồng thuận với [1] là H3: {agr['H3_accepted_pos_rate_std_p']*100:.1f}%, H1: {agr['H1_rejected_rate_std_p']*100:.1f}%, "
        f"H2: {agr['H2_accepted_pos_rate_std_p']*100:.1f}%, H4: {agr['H4_accepted_pos_rate_std_p']*100:.1f}% (cả 4 cùng khớp chỉ "
        f"{agr['all_H1_H4_agree_rate_std_p']*100:.1f}%).",
    )

    cons_rows = []
    for _, r in cons_df.iterrows():
        cons_rows.append([
            str(r["check_id"]),
            str(r["paper_value"]),
            str(r["computed_value"]),
            "Khớp" if bool(r["consistent"]) else "Bất nhất",
            str(r["note"])[:70] + ("..." if len(str(r["note"])) > 70 else ""),
        ])
    add_styled_table(
        doc,
        "Bảng 8. Kết quả 10 kiểm tra số học nội tại trên bài báo tyaf029.pdf [1]",
        ["Mã kiểm tra", "Bài báo", "Tính lại", "Kết quả", "Ghi chú"],
        cons_rows,
        font_pt=8.2,
        col_widths_cm=[3.2, 1.8, 1.8, 1.8, 7.4],
    )

    mc_rows = [
        [
            str(r["metric"]),
            f"{float(r['mean']):.4f}",
            f"{float(r['sd']):.4f}",
            f"[{float(r['ci95_mean_low']):.4f}, {float(r['ci95_mean_high']):.4f}]",
            f"[{float(r['q025']):.4f}, {float(r['q975']):.4f}]",
            f"{float(r['min']):.4f} – {float(r['max']):.4f}",
        ]
        for _, r in mc_sum_df.iterrows()
    ]
    add_styled_table(
        doc,
        "Bảng 8b. Tóm tắt toàn bộ 18 chỉ số qua 30 lần mô phỏng Monte Carlo (Giữa kỳ)",
        ["Chỉ số", "Mean", "SD", "95% CI (Mean)", "Phân vị [2,5%; 97,5%]", "Min – Max"],
        mc_rows,
        font_pt=7.7,
    )

    add_h3(doc, "4.1.2. Kết quả so sánh 6 mô hình trên dữ liệu thực HIHC.sav")
    sum_rows = []
    for ds_label in ["dedup_178", "raw_180"]:
        sub = hihc_summary[hihc_summary["dataset"] == ds_label]
        for _, r in sub.iterrows():
            sum_rows.append([
                "Sạch (178)" if ds_label == "dedup_178" else "Gốc (180)",
                str(r["target"]),
                str(r["model"]),
                f"{r['fold_r2_mean']:.4f} ± {r['fold_r2_sd']:.4f}",
                f"{r['oof_r2']:.4f}",
                f"{r['oof_rmse']:.4f}",
                f"{r['oof_mae']:.4f}",
                f"{r['mean_seed_cv_sec']:.3f}s",
            ])
    add_styled_table(
        doc,
        "Bảng 9. Tổng hợp hiệu năng 6 mô hình trên HIHC (5-Fold CV × 3 Seeds)",
        ["Tập", "Đích", "Mô hình", "Fold R² (Mean±SD)", "OOF R²", "RMSE", "MAE", "T.gian/seed"],
        sum_rows,
        font_pt=8.1,
    )
    add_figure(
        doc,
        FIG_DIR / "hihc_model_comparison.png",
        "Hình 4. So sánh hiệu năng OOF R² (cao hơn tốt hơn) và RMSE (thấp hơn tốt hơn) của 6 mô hình",
        width_cm=15.4,
    )
    add_figure(
        doc,
        FIG_DIR / "hihc_pred_vs_actual.png",
        "Hình 5. Biểu đồ phân tán Giá trị dự đoán vs Giá trị thực tế: Linear Baseline vs Mô hình tốt nhất",
        width_cm=15.0,
    )

    pair_rows = [
        [
            str(r["target"]),
            str(r["candidate_model"]),
            f"{r['obs_delta_r2']:+.4f}",
            f"[{r['ci95_delta_r2_low']:+.4f}, {r['ci95_delta_r2_high']:+.4f}]",
            f"{r['obs_delta_rmse']:+.4f}",
            f"[{r['ci95_delta_rmse_low']:+.4f}, {r['ci95_delta_rmse_high']:+.4f}]",
            f"{r['p_boot_r2_not_better']:.4f}",
        ]
        for _, r in hihc_paired.iterrows()
    ]
    add_styled_table(
        doc,
        "Bảng 10. Kiểm định Paired Bootstrap 95% CI (1.000 lần) so với LinearRegression_Baseline",
        ["Đích", "Mô hình cải tiến", "ΔR²", "95% CI (ΔR²)", "ΔRMSE", "95% CI (ΔRMSE)", "p (1 phía)"],
        pair_rows,
        font_pt=8.4,
    )

    abl_rows = [
        [str(r["target"]), str(r["feature_set"]), str(int(r["n_features"])), str(r["model"]), f"{r['mean_fold_r2']:.4f}", f"{r['oof_r2']:.4f}", f"{r['oof_rmse']:.4f}"]
        for _, r in hihc_ablation.iterrows()
    ]
    add_styled_table(
        doc,
        "Bảng 11. Kết quả nghiên cứu cắt giảm nhóm đặc trưng (Ablation Study, n = 178)",
        ["Đích", "Nhóm đặc trưng", "Số biến", "Mô hình", "Mean Fold R²", "OOF R²", "OOF RMSE"],
        abl_rows,
        font_pt=8.3,
    )
    add_figure(
        doc,
        FIG_DIR / "hihc_feature_importance.png",
        "Hình 6. Mức độ quan trọng của từng câu hỏi (Permutation Importance, 5 CV folds)",
        width_cm=15.0,
    )

    imp_rows = []
    for tgt in ["PCR", "MBE"]:
        for mod in ["RandomForest", "Hybrid_PLS_RF"]:
            top5 = hihc_imp[(hihc_imp["target"] == tgt) & (hihc_imp["model"] == mod)].sort_values("importance_mean", ascending=False).head(5)
            for rank, (_, r) in enumerate(top5.iterrows(), 1):
                imp_rows.append([tgt, mod, f"#{rank}", str(r["feature"]), f"{float(r['importance_mean']):.5f}", f"{float(r['importance_sd']):.5f}"])
    add_styled_table(
        doc,
        "Bảng 11b. Top 5 đặc trưng quan trọng nhất theo Permutation Importance (RMSE tăng khi xáo trộn)",
        ["Đích", "Mô hình", "Hạng", "Biến / Câu hỏi", "Tăng RMSE TB", "SD"],
        imp_rows,
        font_pt=8.4,
    )

    err_rows = [
        [str(r["target"]), f"#{int(r['row_id'])}", f"{r['y_true']:.2f}", f"{r['y_pred_linear']:.3f}", f"{r['y_pred_best']:.3f}", f"{r['abs_err_linear']:.3f}", f"{r['abs_err_best']:.3f}"]
        for _, r in hihc_err.iterrows()
    ]
    add_styled_table(
        doc,
        "Bảng 12. Toàn bộ 30 bản ghi sai số lớn nhất (15 PCR + 15 MBE, Error Analysis)",
        ["Đích", "Dòng", "Giá trị thật", "Linear đoán", "Best ML đoán", "|Lỗi Linear|", "|Lỗi Best|"],
        err_rows,
        font_pt=8.0,
    )

    add_styled_table(
        doc,
        "Bảng 13. Kết quả thực tế của 3 kịch bản kiểm thử trên ứng dụng Demo Tkinter",
        ["Kịch bản (ECA / PCS / PVI)", "PCR: Linear / RF / Lai", "MBE: Linear / ET / Lai", "Cảnh báo gợi ý"],
        [
            ["1. An toàn tốt (4,5 / 4,5 / 4,5)", "4,727 / 4,749 / 4,760", "4,570 / 4,444 / 4,493", "0 cảnh báo"],
            ["2. Sợ bị hại, thiếu kỹ năng (2,2 / 2,2 / 4,5)", "4,374 / 4,313 / 4,090", "4,077 / 3,877 / 3,825", "2 cảnh báo (ECA, PCS)"],
            ["3. Chủ quan toàn diện (2,0 / 2,0 / 2,0)", "3,110 / 3,707 / 4,024", "3,117 / 2,981 / 3,069", "3 cảnh báo (ECA, PCS, PVI)"],
        ],
        font_pt=9.0,
        col_widths_cm=[4.9, 3.8, 3.8, 3.5],
    )

    add_h2(doc, "4.2. Đánh giá và so sánh")
    add_bullet(doc, "Đối chiếu tái lập bài báo [1]:", "Tái lập khớp tốt H3 (Kiến thức -> Rủi ro: +0,2971 vs +0,336), Age -> Risk (+0,2101 vs +0,178) và Age -> Knowledge (+0,2491 vs +0,283). Đường dẫn Gender -> Knowledge lệch lớn (−0,0032 vs −0,139) là hệ quả trực tiếp từ chính Bảng 3 của [1] (r = +0,019/+0,021), không phải lỗi mô hình.")
    add_h3(doc, "4.2.1. Phân tích chi tiết từng mô hình trong 6 mô hình thực nghiệm")
    add_bullet(doc, "1. LinearRegression_Baseline:", "Đóng vai trò mốc tuyến tính đơn giản giống [1], [2], [4], cho kết quả thấp nhất trên toàn bộ 19–24 biến chi tiết (PCR: R² = 0,3314, RMSE = 0,4548; MBE: R² = 0,2464, RMSE = 0,4854; ~0,017 giây/seed). Điểm yếu chính là dễ bị đa cộng tuyến giữa các câu hỏi cùng nhân tố.")
    add_bullet(doc, "2. Ridge_Baseline (α = 10,0):", "Cải thiện có ý nghĩa thống kê so với Linear (PCR: 0,3491, ΔR² = +0,0176, p = 0,000; MBE: 0,2755, ΔR² = +0,0291, p = 0,000) nhờ điều chuẩn L2 kìm hãm trọng số cực đoan. Tuy nhiên, giới hạn tuyến tính khiến Ridge vẫn kém xa nhóm mô hình cây quyết định.")
    add_bullet(doc, "3. RandomForest [11] (200 cây, max_depth = 5):", "Đạt hiệu năng cao nhất cho mục tiêu PCR (OOF R² = 0,4458, RMSE = 0,4141; tăng +34,5%, ΔR² = +0,1144, 95% CI [+0,0359; +0,2093], p = 0,002) và đứng thứ hai ở MBE (0,3154). Cơ chế lấy trung bình 200 cây khai thác rất tốt các tổ hợp phi tuyến giữa PVI, PCS và ECA.")
    add_bullet(doc, "4. ExtraTrees [12] (200 cây, max_depth = 6):", "Đạt hiệu năng cao nhất cho mục tiêu MBE (OOF R² = 0,3385, RMSE = 0,4548; tăng +37,4%, ΔR² = +0,0921, p = 0,043) và bám sát Random Forest ở PCR (0,4440, p = 0,002) với chi phí thời gian nhanh hơn 4–5 lần (~0,74 giây/seed). Ngưỡng chia ngẫu nhiên giúp mô hình mượt hơn trước nhiễu tự nhiên của dữ liệu hành vi.")
    add_bullet(doc, "5. GradientBoosting [13] (100 cây, depth = 3, lr = 0,05):", "Đạt kết quả khá ở PCR (0,4130, p = 0,036) nhưng giảm ổn định ở MBE (0,2838, p = 0,297). Do học tuần tự trên phần sai số dư, mô hình nhạy hơn với các bản ghi ngoại lai trên cỡ mẫu nhỏ n = 178.")
    add_bullet(doc, "6. Hybrid_PLS_RF [14] + [11] (3 thành phần PLS + 200 cây RF):", "Vượt trội có ý nghĩa so với cả hai baseline tuyến tính trên PCR (0,4166, ΔR² = +0,0851, p = 0,007) và cao hơn rõ ở MBE (0,3034), song thấp hơn nhẹ so với Random Forest thuần do việc bổ sung 3 đặc trưng tóm tắt tuyến tính làm phân tán nhẹ việc chia nhánh ở tập mẫu nhỏ. Báo cáo ghi nhận trung thực phát hiện này thay vì điều chỉnh hậu nghiệm.")
    add_h3(doc, "4.2.2. Đánh giá ý nghĩa từ Ablation, Permutation Importance và Demo")
    add_bullet(doc, "Đóng góp từ câu hỏi chi tiết:", "Bảng 11 cho thấy chỉ dùng 4 biến nhân khẩu học cho R² âm (≈ −0,02 đến −0,04), đồng nhất với phát hiện của Gratian et al. [5]. Giá trị dự đoán thực sự nằm ở tương tác phi tuyến cấp độ từng câu hỏi (PVI5, PVI1, PVI4, PCS1 cho PCR; PCR1, PCR2, ECA1 cho MBE).")
    add_bullet(doc, "Giá trị thực tiễn của Demo Tkinter:", "Kịch bản 3 (Bảng 13) minh họa sinh động sự vượt trội của mô hình phi tuyến ngay trên giao diện người dùng: khi kéo các chỉ báo về 2,0, đường thẳng cũ kéo tụt PCR xuống 3,110 quá sâu trong khi Random Forest giữ dự đoán thực tế hơn (3,707) và cảnh báo đủ 3 điểm yếu bảo mật.")

    add_h2(doc, "4.3. Giới hạn nghiên cứu")
    add_bullet(doc, "Hạn chế về cỡ mẫu và thiết kế cắt ngang:", "Tập HIHC chỉ có 178 bản ghi duy nhất thu thập tại một thời điểm, dẫn đến phương sai giữa các fold CV còn khá rộng (SD ≈ 0,17–0,25) và chưa thể khẳng định quan hệ nhân quả theo thời gian.")
    add_bullet(doc, "Hiệu ứng trần và tự khai báo:", "Điểm trung bình các nhân tố đều trên 4,1/5 (skew từ −0,91 đến −1,22), tiềm ẩn thiên lệch mong muốn xã hội.")
    add_bullet(doc, "Biến nhân khẩu học thiếu đa dạng:", "Có 177/178 mẫu thuộc cùng một mức học vấn (mã 3), khiến biến Education gần như không có giá trị phân biệt.")
    add_bullet(doc, "Phạm vi bài toán:", "HIHC đo lường hành vi bảo mật tổng quát, chưa bao gồm chuỗi mật khẩu thực tế để kết nối trực tiếp với đánh giá entropy kỹ thuật.")

    add_h2(doc, "4.4. Kết luận")
    add_body(
        doc,
        "Nghiên cứu đã hoàn thành trọn vẹn hai giai đoạn với độ trung thực khoa học cao: (1) tái lập xấp xỉ bài báo nền Q1 "
        "McGregor et al. (2025) [1], xác nhận các kết luận chính và chỉ ra 8 hạn chế cùng 7 điểm bất nhất nội tại; và "
        "(2) mở rộng sang dữ liệu khảo sát người thật HIHC.sav (n = 178), chứng minh định lượng sự vượt trội của các mô "
        "hình học máy phi tuyến hiện đại — Random Forest [11] đạt OOF R² = 0,4458 (+34,5%, p = 0,002) cho PCR và Extra "
        "Trees [12] đạt OOF R² = 0,3385 (+37,4%, p = 0,043) cho MBE — đi kèm bộ kiểm thử tự động 9/9 PASSED và giao diện "
        "Demo Tkinter chạy ngoại tuyến.",
    )
    add_body(
        doc,
        "Hướng phát triển tiếp theo gồm: (1) tổ chức khảo sát thực tế quy mô lớn tại Việt Nam (≥ 500 mẫu) kết hợp cả thang "
        "đo hành vi mật khẩu và xác thực đa yếu tố; (2) tích hợp kỹ thuật giải thích cá nhân hóa (SHAP/LIME) vào giao diện "
        "Demo; và (3) mở rộng kết hợp nhánh thực nghiệm kỹ thuật đánh giá độ mạnh mật khẩu trên dữ liệu tần suất hợp pháp "
        "nhằm kết nối toàn diện giữa góc độ nhận thức con người và đo lường an toàn kỹ thuật.",
    )

    # ════════════════════════════════════════════════════════════════════════
    # TÀI LIỆU THAM KHẢO (14 BÀI ĐÃ BÌNH DUYỆT, CÓ DOI CHÍNH CHỦ, 0 arXiv)
    # ════════════════════════════════════════════════════════════════════════
    doc.add_page_break()
    p_ref = doc.add_paragraph()
    p_ref.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ref.paragraph_format.space_after = Pt(12)
    set_run_font(p_ref.add_run("TÀI LIỆU THAM KHẢO"), size_pt=15, bold=True, color=NAVY)
    refs = [
        "[1] McGregor, R., Reaiche, C., Boyle, S., & Corral de Zubielqui, G. (2025). Consumer perceptions of personal cyber awareness, knowledge, and risk. Journal of Cybersecurity, tyaf029. https://doi.org/10.1093/cybsec/tyaf029",
        "[2] Alqahtani, M. A. (2022). Factors affecting cybersecurity awareness among university students. Applied Sciences, 12(5), 2589. https://doi.org/10.3390/app12052589",
        "[3] Zwilling, M., Klien, G., Lesjak, D., Wiechetek, Ł., Çetin, F., & Basım, H. N. (2022). Cyber security awareness, knowledge and behavior: A comparative study. Journal of Computer Information Systems, 62(1), 82–97. https://doi.org/10.1080/08874417.2020.1712269",
        "[4] Tsai, H. S., Jiang, M., Alhabash, S., LaRose, R., Rifon, N. J., & Cotten, S. R. (2016). Understanding online safety behaviors: A protection motivation theory perspective. Computers & Security, 59, 138–150. https://doi.org/10.1016/j.cose.2016.02.009",
        "[5] Gratian, M., Bandi, S., Cukier, M., Dykstra, J., & Ginther, A. (2018). Correlating human traits and cyber security behavior intentions. Computers & Security, 73, 345–358. https://doi.org/10.1016/j.cose.2017.11.015",
        "[6] Taha, N., & Dahabiyeh, L. (2021). College students information security awareness: A comparison between smartphones and computers. Education and Information Technologies, 26, 1721–1736. https://doi.org/10.1007/s10639-020-10330-0",
        "[7] Ben-Asher, N., & Gonzalez, C. (2015). Effects of cyber security knowledge on attack detection. Computers in Human Behavior, 48, 51–61. https://doi.org/10.1016/j.chb.2015.01.039",
        "[8] Karagiannopoulos, V., Kirby, A. L., Oftadeh-Moghadam, S., & Sugiura, L. (2021). Cybercrime awareness and victimisation in individuals over 60 years: A Portsmouth case study. Computer Law & Security Review, 43, 105615. https://doi.org/10.1016/j.clsr.2021.105615",
        "[9] Blackwood-Brown, C., Levy, Y., & D’Arcy, J. (2019). Cybersecurity awareness and skills of senior citizens: A motivation perspective. Journal of Computer Information Systems, 61(3), 195–206. https://doi.org/10.1080/08874417.2019.1579076",
        "[10] da Veiga, A., Loock, M., & Renaud, K. (2022). Cyber4Dev-Q: Calibrating cyber awareness in the developing country context. The Electronic Journal of Information Systems in Developing Countries, 88(2), e12198. https://doi.org/10.1002/isd2.12198",
        "[11] Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324",
        "[12] Geurts, P., Ernst, D., & Wehenkel, L. (2006). Extremely randomized trees. Machine Learning, 63(1), 3–42. https://doi.org/10.1007/s10994-006-6226-1",
        "[13] Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. The Annals of Statistics, 29(5), 1189–1232. https://doi.org/10.1214/aos/1013203451",
        "[14] Wold, S., Sjöström, M., & Eriksson, L. (2001). PLS-regression: A basic tool of chemometrics. Chemometrics and Intelligent Laboratory Systems, 58(2), 109–130. https://doi.org/10.1016/S0169-7439(01)00155-1",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(5)
        set_run_font(p.add_run(ref), size_pt=11.5)

    # ── PHỤ LỤC ─────────────────────────────────────────────────────────────
    add_chapter_title(doc, "Phụ lục", "Hướng dẫn tái lập, checksum và tham số chi tiết")

    add_h2(doc, "Phụ lục A. Hướng dẫn cài đặt và chạy lại toàn bộ dự án")
    add_code_block(
        doc,
        "# 1. Cài đặt thư viện đã khóa phiên bản\n"
        "pip install -r requirements.txt\n\n"
        "# 2. Chạy toàn bộ quy trình Giữa kỳ (tái lập bài báo tyaf029.pdf [1])\n"
        "D:\\ANMMT\\.venv\\Scripts\\python.exe -m src.run_all\n\n"
        "# 3. Chạy toàn bộ quy trình Cuối kỳ (HIHC.sav + 6 mô hình + 4 biểu đồ)\n"
        "D:\\ANMMT\\.venv\\Scripts\\python.exe -m src.run_final\n\n"
        "# 4. Chạy toàn bộ 9 bài kiểm thử tự động\n"
        "D:\\ANMMT\\.venv\\Scripts\\python.exe -m pytest -v\n\n"
        "# 5. Mở ứng dụng Demo trực quan Tkinter\n"
        "D:\\ANMMT\\.venv\\Scripts\\python.exe -m src.hihc_demo",
    )
    add_body(
        doc,
        f"Thời gian chạy thực tế đo được: Giai đoạn Giữa kỳ mất {run_meta['timings_sec']['total_sec']:.2f} giây; "
        f"Giai đoạn Cuối kỳ mất {hihc_meta['timings_sec']['total_sec']:.2f} giây.",
    )

    add_h2(doc, "Phụ lục B. Danh mục tệp dữ liệu và mã checksum SHA-256")
    add_styled_table(
        doc,
        "Bảng phụ lục B. Mã kiểm toàn vẹn SHA-256 của dữ liệu gốc",
        ["Đường dẫn tệp", "Vai trò", "Mã SHA-256"],
        [
            ["tyaf029.pdf", "PDF bài báo nền [1]", "895C1929140F2EFAD3F180B26C31DD24832476900C82B623937B37B7573C6433"],
            ["data/table3_summary.csv", "Mean/SE Bảng 3", "CA2D5F99D8CB6D460B3B896D250C348ED288DBDDF517E4C15F56003759B3BD27"],
            ["data/table3_corr.csv", "Tương quan 11×11", "21869E159886D24E4B03D46676F73654FFD649D5976A86FC2D887227AFA129EF"],
            ["data/paper 3 data HIHC.sav", "Dữ liệu Cuối kỳ", "4A149426F8B2F8992F4403566C7C8C4A140166A30512B60AEE4A8B67DEEBB3A9"],
        ],
        font_pt=8.0,
        col_widths_cm=[4.2, 2.8, 9.0],
    )

    add_h2(doc, "Phụ lục C. Toàn bộ 15 đường dẫn cấu trúc SEM trên HIHC (n = 178)")
    sp_dedup = hihc_sem_paths[
        (hihc_sem_paths["dataset"] == "dedup_178")
        & (hihc_sem_paths["lval"].isin(["PCR", "MBE"]))
    ]
    sp_rows = [
        [
            f"{r['rval']} → {r['lval']}",
            f"{float(r['Estimate']):+.4f}",
            f"{float(r['Est. Std']):+.4f}",
            f"{float(r['Std. Err']):.4f}",
            f"{float(r['z-value']):+.3f}",
            f"{float(r['p-value']):.4g}",
        ]
        for _, r in sp_dedup.iterrows()
    ]
    add_styled_table(
        doc,
        "Bảng phụ lục C. Toàn bộ 15 đường dẫn cấu trúc SEM tuyến tính trên HIHC (n = 178)",
        ["Đường dẫn", "Ước lượng thô", "β chuẩn hóa", "Std. Err", "z-value", "p-value"],
        sp_rows,
        font_pt=9.0,
    )

    add_h2(doc, "Phụ lục D. Toàn bộ 25 hệ số tải đo lường SEM trên HIHC (n = 178)")
    ld_dedup = hihc_sem_paths[
        (hihc_sem_paths["dataset"] == "dedup_178")
        & (~hihc_sem_paths["lval"].isin(["PCR", "MBE"]))
    ]
    ld_rows = [
        [
            f"{r['rval']} → {r['lval']}",
            f"{float(r['Estimate']):+.4f}",
            f"{float(r['Est. Std']):+.4f}",
            str(r["Std. Err"]) if str(r["Std. Err"]) == "-" else f"{float(r['Std. Err']):.4f}",
            str(r["z-value"]) if str(r["z-value"]) == "-" else f"{float(r['z-value']):+.3f}",
            str(r["p-value"]) if str(r["p-value"]) == "-" else f"{float(r['p-value']):.4g}",
        ]
        for _, r in ld_dedup.iterrows()
    ]
    add_styled_table(
        doc,
        "Bảng phụ lục D. 25 hệ số tải đo lường của 5 nhân tố HIHC (ECA, PCS, PVI, PCR, MBE)",
        ["Nhân tố → Câu hỏi", "Ước lượng thô", "β chuẩn hóa", "Std. Err", "z-value", "p-value"],
        ld_rows,
        font_pt=8.4,
    )

    doc.save(str(OUT_DOCX))
    return OUT_DOCX


if __name__ == "__main__":
    out = build_report()
    print("Saved report:", out)
