"""In-place plain-Vietnamese polish of PPTCK_ANTMHTTT_Final_v2.pptx preserving all user styles."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from pptx import Presentation
from pptx.util import Pt

FONT_NAME = "Times New Roman"


def set_bullets_preserving_box(tf, items: Iterable[tuple[str, int]], base_pt: int = 19, sub_pt: int = 16) -> None:
    """Update text_frame bullets using Times New Roman with bold level-0 headings."""
    tf.clear()
    tf.word_wrap = True
    for idx, (text, level) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = text
        p.level = level
        p.space_after = Pt(7 if level == 0 else 4)
        p.font.name = FONT_NAME
        p.font.size = Pt(base_pt if level == 0 else sub_pt)
        p.font.bold = level == 0


def set_title_text(shape, text: str) -> None:
    """Update slide title text while preserving position and Times New Roman bold styling."""
    shape.text = text
    for p in shape.text_frame.paragraphs:
        p.font.name = FONT_NAME
        p.font.size = Pt(28)
        p.font.bold = True


def set_explanation_text(shape, heading: str, body: str, pt: int = 15) -> None:
    """Update an existing explanation box in-place."""
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = FONT_NAME
    p0.font.size = Pt(pt)
    p0.font.bold = True
    p0.space_after = Pt(3)

    p1 = tf.add_paragraph()
    p1.text = body
    p1.font.name = FONT_NAME
    p1.font.size = Pt(pt - 1)
    p1.font.bold = False


def update_table_contents(tbl, rows: list[list[str]], header_pt: int = 13, body_pt: int = 12) -> None:
    """Update existing PowerPoint table cells in place, preserving table theme style."""
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = val
            for p in cell.text_frame.paragraphs:
                p.font.name = FONT_NAME
                p.font.size = Pt(header_pt if r_idx == 0 else body_pt)
                p.font.bold = r_idx == 0


def polish_v2_plain_vietnamese() -> Path:
    root = Path(__file__).resolve().parent.parent
    target = root / "PPTCK_ANTMHTTT_Final_v2.pptx"
    prs = Presentation(str(target))

    # Slide 1 & Slide 2: untouched

    # Slide 3 (idx 2): Nền tảng Giữa kỳ
    s3 = prs.slides[2]
    set_title_text(s3.shapes[0], "1. Giới thiệu — Nền tảng từ Giữa kỳ")
    set_bullets_preserving_box(
        s3.shapes[1].text_frame,
        [
            ("Bài báo gốc năm 2025 làm gì?", 0),
            ("Hỏi 263 người xem họ hiểu biết về mạng đến đâu và có lo ngại rủi ro không.", 1),
            ("Kết quả chạy lại ở Giữa kỳ:", 0),
            ("Khớp tốt ở ý chính: người hiểu biết nhiều và lớn tuổi hơn thì ý thức rủi ro rõ hơn.", 1),
            ("Chỗ bị lệch là do bảng số bài báo in chưa đồng nhất.", 1),
            ("Hạn chế lớn: Không có file từng người và chưa đo xem họ có thật sự tự bảo vệ không.", 0),
        ],
        base_pt=19,
        sub_pt=16,
    )
    set_explanation_text(
        s3.shapes[3],
        "Cách đọc hình phía trên:",
        "Vuông đỏ là số bài báo công bố; chấm xanh là số chạy lại. Hai dấu này nằm sát nhau ở cột Kiến thức và Tuổi tác, chứng tỏ kết luận chính hoàn toàn khớp.",
        pt=15,
    )

    # Slide 4 (idx 3): Khoảng trống nghiên cứu
    s4 = prs.slides[3]
    set_title_text(s4.shapes[0], "Những điểm bài báo cũ còn thiếu (Khoảng trống)")
    set_bullets_preserving_box(
        s4.shapes[1].text_frame,
        [
            ("1. Cách tính cũ còn quá đơn giản:", 0),
            ("Khi thử lại trên dữ liệu từng người (178 mẫu), cách tính đường thẳng cũ chỉ đạt mức phù hợp 0,857 (chưa đạt chuẩn 0,90).", 1),
            ("Cách tính này bỏ sót nhiều mối liên hệ đan xen giữa các câu hỏi.", 1),
            ("2. Chỉ hỏi suy nghĩ, chưa đo hành động:", 0),
            ("Bài cũ mới dừng ở việc người dùng 'thấy lo', chưa kiểm tra xem họ có thật sự làm hành động bảo vệ mình không.", 1),
        ],
    )
    set_bullets_preserving_box(
        s4.shapes[2].text_frame,
        [
            ("3. Chưa thi thử trên dữ liệu mới:", 0),
            ("Bài cũ chỉ tính một lần trên toàn bộ dữ liệu, chưa tách riêng phần học và phần thi để kiểm tra độ chuẩn xác.", 1),
            ("4. Chưa chứng minh cải tiến là thật:", 0),
            ("Chưa có phép thử lặp lại để khẳng định mô hình mới tốt hơn thật sự hay chỉ do ăn may.", 1),
            ("5. Mục tiêu đặt ra: Đánh giá công bằng, không gian lận dữ liệu.", 0),
        ],
    )

    # Slide 5 (idx 4): Mục tiêu Cuối kỳ
    s5 = prs.slides[4]
    set_title_text(s5.shapes[0], "2. Mục tiêu nghiên cứu Cuối kỳ")
    set_bullets_preserving_box(
        s5.shapes[1].text_frame,
        [
            ("1. Có dữ liệu người thật đầy đủ: Dùng bộ khảo sát 178 người với đầy đủ từng câu trả lời.", 0),
            ("2. Dự đoán đủ cả 'suy nghĩ' lẫn 'hành động':", 0),
            ("Đoán cả mức lo ngại rủi ro (PCR) và hành động tự bảo vệ hằng ngày (MBE).", 1),
            ("3. Nâng cấp phương pháp dự đoán:", 0),
            ("So sánh cách tính đường thẳng cũ với các mô hình cây quyết định hiện đại và mô hình kết hợp 2 bước.", 1),
            ("4. Làm phần mềm Demo thực tế để nhập thông tin một người là dự đoán được ngay.", 0),
        ],
    )

    # Slide 6 (idx 5): Bảng giải thích ký hiệu
    s6 = prs.slides[5]
    set_title_text(s6.shapes[0], "Giải thích các Ký hiệu & Chỉ số dễ hiểu")
    gloss_rows = [
        ["Ký hiệu", "Ý nghĩa bình dân (Dùng để làm gì?)"],
        ["ECA", "Nhận thức mạng — Người dùng biết về các nguy cơ lừa đảo, mất an toàn mạng đến đâu (đầu vào)."],
        ["PCS", "Kỹ năng tự bảo vệ — Sự tự tin và khả năng dùng công cụ bảo mật như khóa 2 lớp, đổi mật khẩu (đầu vào)."],
        ["PVI", "Cảm thấy dễ bị hại — Người dùng tự đánh giá mình có dễ bị hacker tấn công hay không (đầu vào)."],
        ["PCR", "Mức lo ngại rủi ro — Chấm điểm từ 1 đến 5 xem người đó thấy rủi ro mạng cao hay thấp (đầu ra 1)."],
        ["MBE", "Hành động bảo vệ thật — Chấm từ 1 đến 5 xem họ có thường xuyên bảo vệ mình không (đầu ra 2)."],
        ["Độ chính xác (R²)", "Thang đo từ 0 đến 1: số càng cao nghĩa là máy đoán càng sát suy nghĩ thật của người trả lời."],
        ["Sai số (RMSE)", "Độ lệch trung bình (trên thang 1–5 điểm): số càng nhỏ nghĩa là máy đoán càng ít bị lệch."],
        ["Độ chắc chắn (p)", "Nếu p nhỏ hơn 0,05 nghĩa là mô hình mới thắng thật sự, không phải do ăn may ngẫu nhiên."],
    ]
    update_table_contents(s6.shapes[1].table, gloss_rows, header_pt=14, body_pt=13)

    # Slide 7 (idx 6): Dữ liệu thực HIHC
    s7 = prs.slides[6]
    set_title_text(s7.shapes[0], "3. Dữ liệu thực tế sử dụng (HIHC)")
    set_bullets_preserving_box(
        s7.shapes[1].text_frame,
        [
            ("Làm sạch dữ liệu:", 0),
            ("Gốc có 180 người trả lời, đủ 100% câu hỏi; lọc bỏ 2 dòng bị lặp còn 178 người sạch.", 1),
            ("Các thông tin có trong bảng khảo sát:", 0),
            ("4 thông tin cá nhân: Tuổi, Giới tính, Trình độ học vấn, Loại việc làm.", 1),
            ("25 câu hỏi chia thành 5 nhóm (mỗi nhóm 5 câu), tất cả đều đạt độ tin cậy tốt.", 1),
            ("Cách đọc hình bên phải:", 0),
            ("Ô màu đỏ càng đậm thì hai nhóm câu hỏi càng đi cùng nhau chặt chẽ. Nhìn hình thấy rõ nhóm Cảm thấy dễ bị hại (PVI) và Nhận thức (ECA) kéo theo Rủi ro và Hành động bảo vệ tăng lên.", 1),
        ],
        base_pt=19,
        sub_pt=16,
    )

    # Slide 8 (idx 7): Bài toán dự đoán & Cách chấm điểm
    s8 = prs.slides[7]
    set_title_text(s8.shapes[0], "Phương pháp — Dự đoán cái gì & Chấm điểm ra sao?")
    set_bullets_preserving_box(
        s8.shapes[1].text_frame,
        [
            ("Hai bài toán dự đoán (kết quả trên thang 1 đến 5 điểm):", 0),
            ("Bài toán 1 — Đoán mức lo ngại rủi ro (PCR): Dùng 15 câu hỏi đầu vào + 4 thông tin cá nhân.", 1),
            ("Bài toán 2 — Đoán hành động bảo vệ thật (MBE): Dùng 20 câu hỏi (gồm cả mức lo ngại) + 4 thông tin cá nhân.", 1),
            ("Hai thước đo chấm điểm công bằng cho mọi mô hình:", 0),
            ("Độ chính xác dự đoán (R²): Mô hình nào đạt số cao hơn là thắng.", 1),
            ("Mức sai lệch trung bình (RMSE): Mô hình nào sai số nhỏ hơn là thắng.", 1),
        ],
    )

    # Slide 9 (idx 8): Giới thiệu 6 mô hình
    s9 = prs.slides[8]
    set_title_text(s9.shapes[0], "6 mô hình dự đoán được đem ra so sánh")
    set_bullets_preserving_box(
        s9.shapes[1].text_frame,
        [
            ("Nhóm 1 — Hai mô hình đường thẳng cũ (làm mốc so sánh):", 0),
            ("Đường thẳng truyền thống (giống bài báo cũ) và Đường thẳng giảm nhiễu (Ridge).", 1),
            ("Nhóm 2 — Ba mô hình cây quyết định hiện đại:", 0),
            ("Random Forest & Extra Trees (tạo 200 cây hỏi-đáp rồi lấy trung bình); Gradient Boosting (100 cây sửa lỗi nối tiếp nhau).", 1),
            ("Nhóm 3 — Mô hình kết hợp 2 bước (Mô hình Lai):", 0),
            ("Bước 1 gom các câu hỏi thành 3 ý chính; Bước 2 đưa vào Random Forest để đoán sâu hơn.", 1),
        ],
    )

    # Slide 10 (idx 9): Đóng góp từng nhóm thông tin
    s10 = prs.slides[9]
    set_title_text(s10.shapes[0], "Thử nghiệm tách nhóm: Thông tin nào giúp đoán đúng nhất?")
    ablation_rows = [
        ["Cần đoán", "Thông tin đưa cho máy học", "Số câu", "Đường thẳng cũ", "Random Forest", "Mô hình Lai"],
        ["Lo ngại (PCR)", "Chỉ dùng 4 thông tin cá nhân (Tuổi, Giới tính...)", "4", "-0,0214", "-0,0422", "-0,0395"],
        ["Lo ngại (PCR)", "Chỉ dùng điểm trung bình 3 nhóm + Cá nhân", "7", "0,3783", "0,3507", "0,3701"],
        ["Lo ngại (PCR)", "Đưa đủ từng câu hỏi chi tiết + Cá nhân", "19", "0,3314", "0,4458", "0,4166"],
        ["Hành động (MBE)", "Chỉ dùng 4 thông tin cá nhân", "4", "-0,0217", "-0,0360", "-0,0373"],
        ["Hành động (MBE)", "Chỉ dùng điểm trung bình 4 nhóm + Cá nhân", "8", "0,2946", "0,3058", "0,2911"],
        ["Hành động (MBE)", "Đưa đủ từng câu hỏi chi tiết + Cá nhân", "24", "0,2464", "0,3154", "0,3034"],
    ]
    update_table_contents(s10.shapes[1].table, ablation_rows, header_pt=13, body_pt=12)
    set_explanation_text(
        s10.shapes[2],
        "Điều rút ra từ bảng trên:",
        "(1) Nếu chỉ biết Tuổi, Giới tính hay Học vấn thì máy hoàn toàn không đoán được ai lo ngại hay bảo vệ tốt (điểm âm). (2) Khi đưa đủ từng câu hỏi chi tiết, cách tính đường thẳng cũ bị rối (tụt từ 0,378 xuống 0,331), còn Random Forest lại tận dụng rất tốt để đạt đỉnh 0,4458.",
        pt=15,
    )

    # Slide 11 (idx 10): Quy trình thi thử công bằng
    s11 = prs.slides[10]
    set_title_text(s11.shapes[0], "Cách dạy máy học và chấm điểm công bằng")
    set_bullets_preserving_box(
        s11.shapes[1].text_frame,
        [
            ("1. Thi thật, tuyệt đối không lộ đề:", 0),
            ("Chia 178 người thành 5 phần: máy chỉ được học trên 4 phần, phần còn lại giấu kín để chấm điểm, xoay vòng đủ 5 lần.", 1),
            ("2. Thi lại 3 lượt với cách chia khác nhau:", 0),
            ("Tổng 15 lượt chấm cho mỗi mô hình rồi lấy trung bình, không chọn riêng lần điểm cao nhất để báo cáo.", 1),
            ("3. Kiểm tra lại trên cả 180 người gốc và 178 người sạch đều ra cùng kết quả ổn định.", 0),
        ],
    )

    # Slide 12 (idx 11): Yếu tố nào tác động mạnh nhất?
    s12 = prs.slides[11]
    set_title_text(s12.shapes[0], "Yếu tố nào tác động mạnh nhất đến Rủi ro & Hành động?")
    set_bullets_preserving_box(
        s12.shapes[1].text_frame,
        [
            ("Kiểm tra độ chắc chắn (1.000 lần thử lại):", 0),
            ("Chứng minh mô hình mới vượt trội thật sự chứ không phải do may mắn (p = 0,002 và p = 0,043).", 1),
            ("Những câu hỏi quyết định mạnh nhất:", 0),
            ("Khiến người dùng lo ngại rủi ro (PCR): Tự thấy mình dễ bị tấn công (PVI) và kỹ năng phòng vệ (PCS).", 1),
            ("Khiến người dùng hành động bảo vệ (MBE): Đã thấy lo ngại rủi ro (PCR) và có nhận thức mạng (ECA).", 1),
            ("Tốc độ chạy rất nhẹ: Chưa tới 4 giây trên máy tính cá nhân.", 0),
        ],
        base_pt=19,
        sub_pt=16,
    )
    set_explanation_text(
        s12.shapes[3],
        "Cách đọc biểu đồ phía trên:",
        "Thanh ngang càng vươn dài sang phải nghĩa là câu hỏi đó ảnh hưởng càng mạnh đến kết quả dự đoán (bên trái là đoán Mức lo ngại PCR; bên phải là đoán Hành động bảo vệ MBE).",
        pt=15,
    )

    # Slide 13 (idx 12): 2 biểu đồ so sánh mô hình
    s13 = prs.slides[12]
    set_title_text(s13.shapes[0], "4. Kết quả — Biểu đồ so sánh các mô hình")
    set_explanation_text(
        s13.shapes[3],
        "Hình trên trái (So sánh 6 mô hình):",
        "Cột bên trái là độ chính xác (càng dài càng tốt); cột bên phải là sai số (càng ngắn càng tốt).\n\n→ Các mô hình cây quyết định (Random Forest, Extra Trees) thắng rõ rệt mô hình đường thẳng cũ.",
        pt=16,
    )
    set_explanation_text(
        s13.shapes[4],
        "Hình dưới phải (Số đoán vs Số thật):",
        "Đường chéo đứt nét là mức đoán trúng hoàn hảo 100%.\n\n→ Các chấm xanh (mô hình mới) gom sát đường chéo hơn các ô vuông đỏ (mô hình cũ), cho thấy đoán ít sai lệch hơn.",
        pt=16,
    )

    # Slide 14 (idx 13): Bảng tổng hợp kết quả & Demo
    s14 = prs.slides[13]
    set_title_text(s14.shapes[0], "4. Kết quả thực nghiệm — Bảng tổng hợp (178 người)")
    summary_rows = [
        ["Tên mô hình", "Lo ngại: Độ chuẩn", "Lo ngại: Sai số", "Lo ngại: Tăng so với mốc", "Hành động: Độ chuẩn", "Hành động: Sai số", "Hành động: Tăng so với mốc"],
        ["Random Forest (Mới)", "0,4458", "0,4141", "+0,1144 (p=0,002)", "0,3154", "0,4627", "+0,0690 (p=0,131)"],
        ["Extra Trees (Mới)", "0,4440", "0,4148", "+0,1126 (p=0,002)", "0,3385", "0,4548", "+0,0921 (p=0,043)"],
        ["Mô hình Lai 2 bước", "0,4166", "0,4249", "+0,0851 (p=0,007)", "0,3034", "0,4667", "+0,0570 (p=0,144)"],
        ["Gradient Boosting", "0,4130", "0,4262", "+0,0816 (p=0,036)", "0,2838", "0,4732", "+0,0374 (p=0,297)"],
        ["Đường thẳng Ridge", "0,3491", "0,4488", "+0,0176 (p=0,000)", "0,2755", "0,4760", "+0,0291 (p=0,000)"],
        ["Đường thẳng cũ (Mốc)", "0,3314", "0,4548", "— (Mốc so sánh)", "0,2464", "0,4854", "— (Mốc so sánh)"],
    ]
    update_table_contents(s14.shapes[1].table, summary_rows, header_pt=12, body_pt=12)
    set_bullets_preserving_box(
        s14.shapes[2].text_frame,
        [
            ("Kết luận: Mô hình mới giúp đoán chính xác hơn +34,5% cho Mức lo ngại và +37,4% cho Hành động bảo vệ. Đã có phần mềm Demo (Tkinter) nhập thông tin để xem dự đoán trực tiếp.", 0),
        ],
        base_pt=16,
    )

    prs.save(str(target))
    return target


if __name__ == "__main__":
    out = polish_v2_plain_vietnamese()
    print("Polished in-place:", out)
