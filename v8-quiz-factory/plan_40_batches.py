#!/usr/bin/env python3
"""
Phase 1 Master Blueprint Generator for 40 batches x 20 questions = 800 questions (v8_mh_0001..v8_mh_0800).
Guarantees:
  - Exact 10 medium + 10 hard per batch (400 medium + 400 hard total)
  - Exact 6-topic matrix per batch (5/4/3/3/3/2)
  - Exact balanced answer indices (5x0, 5x1, 5x2, 5x3 per batch, NO 3 consecutive identical answers even across batch boundaries!)
  - 40 unique non-overlapping creative domain briefs so parallel batches NEVER duplicate ideas!
"""

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLANS_DIR = ROOT / "plans"
PLANS_DIR.mkdir(parents=True, exist_ok=True)

# 20-slot template per batch: exact 5/4/3/3/3/2 topic matrix & 10 medium + 10 hard
SLOT_TEMPLATE = [
    # Bẫy phản xạ biến thể (5: 3M + 2H)
    ("medium", "Bẫy phản xạ biến thể"),
    ("medium", "Bẫy phản xạ biến thể"),
    ("medium", "Bẫy phản xạ biến thể"),
    ("hard",   "Bẫy phản xạ biến thể"),
    ("hard",   "Bẫy phản xạ biến thể"),
    # Chơi chữ & Nói lái (4: 2M + 2H)
    ("medium", "Chơi chữ & Nói lái"),
    ("medium", "Chơi chữ & Nói lái"),
    ("hard",   "Chơi chữ & Nói lái"),
    ("hard",   "Chơi chữ & Nói lái"),
    # Suy luận xoắn não (3: 1M + 2H)
    ("medium", "Suy luận xoắn não"),
    ("hard",   "Suy luận xoắn não"),
    ("hard",   "Suy luận xoắn não"),
    # Kiến thức ngược đời (3: 2M + 1H)
    ("medium", "Kiến thức ngược đời"),
    ("medium", "Kiến thức ngược đời"),
    ("hard",   "Kiến thức ngược đời"),
    # Tâm lý & Kinh tế cà khịa (3: 1M + 2H)
    ("medium", "Tâm lý & Kinh tế cà khịa"),
    ("hard",   "Tâm lý & Kinh tế cà khịa"),
    ("hard",   "Tâm lý & Kinh tế cà khịa"),
    # Ngữ dụng & Đời thực (2: 1M + 1H)
    ("medium", "Ngữ dụng & Đời thực"),
    ("hard",   "Ngữ dụng & Đời thực"),
]

# 40 distinct creative theme seeds to prevent cross-batch repetition across all 800 questions!
BATCH_THEMES = [
    # 1-10
    {"reflex": "quán phở/bún, chia tiền nhậu, nạp thẻ game, shipper giao hàng, đặt vé xe Tết",
     "wordplay": "đổi dấu sắc/huyền món ăn Việt, bỏ chữ đầu đồ vật, nói lái chuẩn vần đời sống",
     "logic": "quan hệ chú/bác/cháu ruột (rõ giới tính), xếp hàng mua vé, đếm bậc cầu thang",
     "paradox": "vật lý nhiệt/áp suất, sinh học đại dương, xác suất tung đồng xu",
     "psych": "tâm lý chọn quán ăn đông, ảo giác kiểm soát khi quay gacha, hiệu ứng mỏ neo giá sale",
     "prag": "chính tả s/x hay sai, thành ngữ chỉ người khôn vặt"},
    {"reflex": "quán cà phê muối, mua sắm livestream, sạc pin điện thoại, chạy grab, đi chợ sáng",
     "wordplay": "thêm dấu hỏi/ngã bộ phận cơ thể, đổi dấu nặng hành động, nói lái giao thông/phố phường",
     "logic": "thứ hạng giải chạy bộ, lịch ngày trong tuần 2 chiều, đếm số cái bắt tay",
     "paradox": "thiên văn hệ Mặt Trời, vật lý âm thanh, sinh học côn trùng",
     "psych": "hiệu ứng Dunning-Kruger chốn công sở, nghịch lý quá nhiều lựa chọn menu, định kiến xác nhận khi cãi nhau",
     "prag": "chính tả ch/tr hay nhầm, câu khen đểu kiểu văn phòng"},
    {"reflex": "săn sale 0 đồng, chia phòng trọ, ăn buffet hải sản, đổ xăng xe máy, gym giảm cân",
     "wordplay": "bỏ dấu thanh danh từ thiên nhiên, thay 1 phụ âm đầu động vật, nói lái ẩm thực",
     "logic": "quan hệ chị em họ/ruột (ghi rõ giới tính), đồng hồ chạy ngược/lệch múi giờ, bài toán cắt bánh",
     "paradox": "địa lý kinh độ/vĩ độ bất ngờ, hóa học nhà bếp, xác suất chọn cửa thưởng",
     "psych": "hiệu ứng IKEA tự lắp đồ, hiệu ứng hào quang khi chấm điểm crush, hàng hóa Veblen càng đắt càng mua",
     "prag": "chính tả l/n dễ lộn, sắc thái tục ngữ tình bạn"},
    {"reflex": "tiệm bánh mì, xem bóng đá phủi, câu cá cuối tuần, nấu mì gói, gửi xe chung cư",
     "wordplay": "thêm dấu sắc đồ dùng học tập, đổi dấu huyền sang hỏi thời tiết, nói lái học đường",
     "logic": "so sánh chiều cao 4 người bạn, đếm đèn/công tắc, chia kẹo/lì xì không đều",
     "paradox": "vật lý ánh sáng/gương, sinh học cơ thể người, toán học hình học trực giác sai",
     "psych": "hiệu ứng người ngoài cuộc (bystander) trong nhóm chat, thiên kiến sống sót khi nghe lời khuyên làm giàu, hiệu ứng sở hữu đồ cũ không nỡ bán",
     "prag": "chính tả gi/d/r, hàm ý tin nhắn 'ừ không sao đâu'"},
    {"reflex": "đi karaoke, cắt tóc nam nữ, mua hoa tặng crush, đặt bàn lẩu, thuê áo dài",
     "wordplay": "bỏ 1 chữ cái cuối từ 1 âm tiết, đổi dấu ngã sang nặng cảm xúc, nói lái công việc",
     "logic": "quan hệ ông bà - con cháu (rõ giới tính), lịch tháng nhuận/ngày cuối tháng, vòng tròn bàn ăn",
     "paradox": "sinh học thực vật/trái cây, vật lý lực quán tính/trọng lực, địa lý cực Bắc/cực Nam",
     "psych": "hiệu ứng Zeigarnik nhớ mãi người yêu cũ chưa dứt, hiệu ứng mồi nhử (decoy) chọn size ly nước, hiệu ứng tiêu điểm tưởng ai cũng nhìn mình",
     "prag": "chính tả hỏi/ngã khó nhất, thành ngữ nói về sự vội vàng"},
    {"reflex": "đặt đồ ăn đêm, tập yoga, mua vé máy bay giá rẻ, nuôi mèo cưng, đi siêu thị cuối tuần",
     "wordplay": "thêm dấu nặng từ nghề nghiệp, đổi thanh ngang sang sắc nhạc cụ/đồ chơi, nói lái tình yêu",
     "logic": "đếm số lần gặp nhau đi ngược chiều, xếp lịch trực nhật, bài toán 2 hộp nhãn dán sai",
     "paradox": "hóa học kim loại/nước, sinh học giấc ngủ/động vật có vú, xác suất kiểm tra y tế",
     "psych": "nghịch lý nước và kim cương, hiệu ứng giả dược (placebo) mua thực phẩm chức năng, hiệu ứng đám đông FOMO cổ phiếu/coin",
     "prag": "chính tả c/k/q & g/gh, thành ngữ chỉ người hay hứa suông"},
    {"reflex": "tiệm giặt là, rửa xe ngày mưa, mua trà chanh vỉa hè, đi xem phim rạp, góp quỹ lớp",
     "wordplay": "bỏ dấu sắc từ chỉ màu sắc/hương vị, đổi dấu hỏi sang sắc địa điểm, nói lái thể thao",
     "logic": "quan hệ bố mẹ - anh chị em ruột (rõ giới tính), tính tuổi quá khứ-tương lai, thang máy nhảy tầng",
     "paradox": "vật lý điện/từ trường, thiên văn Mặt Trăng/sao Kim, sinh học chim/cá",
     "paradox_note": "no repeat",
     "psych": "hiệu ứng Barnum tin bói toán cung hoàng đạo, hiệu ứng ngược (Streisand) càng cấm càng viral, thiên kiến nhận thức muộn 'tôi biết ngay mà'",
     "prag": "chính tả i/y hay tranh cãi chuẩn từ điển, lời nói ngược trong gia đình Việt"},
    {"reflex": "quán ốc đêm, mua sách online, chạy deadline sếp giao, pha nước cam, cân hành lý sân bay",
     "wordplay": "thêm dấu huyền từ chỉ con vật, đổi dấu nặng sang ngã động từ sinh hoạt, nói lái văn phòng",
     "logic": "bài toán giải đấu loại trực tiếp, đếm chữ số trên trang sách, xếp ghế hàng ngang",
     "paradox": "lịch sử thời gian song song bất ngờ, vật lý chất lỏng/nổi chìm, toán học tăng phần trăm rồi giảm phần trăm",
     "psych": "định luật Parkinson việc nhỏ kéo dài tới sát hạn, hiệu ứng khung đóng gói (framing) 90% không mỡ vs 10% mỡ, hiệu ứng phơi nhiễm quen mặt dễ thích",
     "prag": "chính tả t/c & n/ng vần cuối, sắc thái thành ngữ khen chê ẩn ý"},
    {"reflex": "mua giày sneaker, đóng tiền điện mùa nóng, ăn bánh tráng trộn, đi bơi hồ, thuê xe đạp đôi",
     "wordplay": "đổi thanh ngang sang hỏi thực phẩm, bỏ phụ âm đầu từ chỉ hiện tượng, nói lái mùa màng/thời tiết",
     "logic": "quan hệ vợ chồng - anh em ruột (rõ giới tính), đồng hồ bấm giờ/chuông reo, chia nước bằng 2 bình",
     "paradox": "sinh học vị giác/khứu giác, vật lý tốc độ/âm thanh trong nước, địa lý sông/biển bất ngờ",
     "psych": "hiệu ứng Pygmalion sếp kỳ vọng cao làm tốt hơn, ác cảm mất mát (loss aversion) đau vì rơi 100k hơn vui khi nhặt 100k, hiệu ứng tâm lý giá lẻ 99k",
     "prag": "chính tả s/x từ Hán Việt, câu cà khịa/mỉa mai chốn họp lớp"},
    {"reflex": "đi chợ Tết mua hoa, đặt phòng khách sạn, chơi bida, uống sinh tố bơ, trả góp điện thoại",
     "wordplay": "thêm dấu ngã danh từ nhà cửa, đổi dấu sắc sang nặng động từ, nói lái âm nhạc/giải trí",
     "logic": "bài toán người nói thật/nói dối gọn nhẹ, đếm ngày giữa 2 mốc lịch, xếp thứ tự về đích",
     "paradox": "toán học tốc độ trung bình đi-về, hóa học khí quyển/băng khô, sinh học loài bò sát/ếch",
     "psych": "hiệu ứng chân trong cửa (foot-in-the-door) mượn tiền từ ít tới nhiều, hiệu ứng cánh cửa đập vào mặt (door-in-the-face) trả giá ngoài chợ, ngụy biện con bạc (gambler's fallacy) chơi tài xỉu/xổ số",
     "prag": "chính tả ch/tr từ ghép, tục ngữ về tiền bạc/làm ăn"},

    # 11-20
    {"reflex": "tiệm cắt móng/spa, ăn xôi sáng, gửi bưu kiện, chơi cầu lông, đặt trà đào cam sả",
     "wordplay": "đổi dấu huyền sang sắc từ chỉ trang phục, bỏ dấu nặng từ chỉ nghề, nói lái du lịch",
     "logic": "quan hệ anh rể/em dâu ruột (rõ giới tính), đếm vòng quay kim đồng hồ, bài toán bốc tất trong tối",
     "paradox": "vật lý rơi tự do/chân không, sinh học DNA/cây cối, địa lý múi giờ/đường đổi ngày",
     "psych": "hiệu ứng Ben Franklin nhờ ai giúp lại khiến họ thích mình hơn, hiệu ứng Pratfall người giỏi lỡ vấp nhẹ lại dễ thương hơn, thiên kiến gần nhất (recency) chấm KPI cuối năm",
     "prag": "chính tả gi/d/r từ láy, hàm ý câu 'để tôi xem lại đã'"},
    {"reflex": "ăn bún đậu mắm tôm, mua bàn phím cơ, đổ nhớt xe, đi lễ chùa đầu năm, đặt bánh sinh nhật",
     "wordplay": "thêm dấu hỏi đồ uống/trái cây, đổi dấu sắc sang hỏi hành động, nói lái mua sắm",
     "logic": "so sánh cân nặng 4 túi hàng, đếm số đoạn cắt dây/cưa gỗ, bài toán qua cầu có đèn pin",
     "paradox": "thiên văn sao Thủy/nhiệt độ hành tinh, vật lý màu sắc bầu trời/biển, sinh học loài ong/kiến",
     "psych": "hiệu ứng mở cửa tâm lý (mere exposure), ngụy biện chi phí cơ hội khi xếp hàng 2 tiếng lấy đồ miễn phí, hiệu ứng ấn tượng đầu tiên (primacy)",
     "prag": "chính tả l/n từ láy, thành ngữ chỉ sự ăn may/hên xui"},
    {"reflex": "quán chè thập cẩm, chơi pickleball, mua cây cảnh mini, gọi xe ôm công nghệ, ăn dimsum",
     "wordplay": "bỏ 1 nguyên âm biến từ, đổi dấu ngã sang hỏi danh từ, nói lái công nghệ/mạng xã hội",
     "logic": "quan hệ cô/dì/cháu ruột (rõ giới tính), đếm gương phản chiếu/bóng, bài toán đặt ghế bàn tròn",
     "paradox": "hóa học muối/đường/độ sôi, sinh học mắt người/động vật, toán học gấp đôi diện tích/thể tích",
     "psych": "hiệu ứng rắn hổ mang (Cobra effect) thưởng diệt chuột lại nuôi chuột, hiệu ứng Hawthorne có camera là làm chăm hẳn, nghịch lý tiết kiệm (paradox of thrift)",
     "prag": "chính tả hỏi/ngã từ Hán Việt, câu nói giảm nói tránh đời thực"},
    {"reflex": "mua vé concert, ăn bánh cuốn nóng, nạp tiền điện thoại, chạy bộ công viên, đóng học phí",
     "wordplay": "thêm dấu sắc từ chỉ bộ phận xe, đổi thanh ngang sang nặng từ chỉ vật liệu, nói lái gia đình",
     "logic": "tính giờ máy bay hạ cánh lệch múi giờ, đếm số lần gặp kim giờ-phút, suy luận thứ tự màu áo",
     "paradox": "địa lý sa mạc/Nam Cực, vật lý áp suất khí quyển/ống hút, sinh học cá mập/bạch tuộc",
     "psych": "hiệu ứng Hiệu suất giảm dần ăn miếng pizza thứ 5 hết ngon, thiên kiến lạc quan lên kế hoạch năm mới, hiệu ứng hiệu chuẩn nhóm (groupthink) họp công ty",
     "prag": "chính tả s/x trong thành ngữ, hàm ý lời khen xã giao"},
    {"reflex": "uống bia hơi vỉa hè, mua máy lọc không khí, đi câu mực đêm, ăn cơm tấm sườn, sửa màn hình điện thoại",
     "wordplay": "bỏ dấu huyền từ chỉ thời gian, đổi dấu hỏi sang nặng tính từ, nói lái quê hương/vùng miền",
     "logic": "quan hệ anh em sinh đôi (rõ giới tính), bài toán xếp hộp nặng nhẹ bằng cân đĩa, đếm ngày công",
     "paradox": "toán học bài toán dây thừng quanh Trái Đất, vật lý nhiệt độ cảm nhận/kim loại vs gỗ, sinh học nấm/san hô",
     "psych": "hiệu ứng mỏ neo lương khi phỏng vấn, hiệu ứng tương phản (contrast) xem đồ siêu đắt trước rồi thấy đồ đắt thành rẻ, thiên kiến trạng thái hiện tại ngại đổi gói cước",
     "prag": "chính tả ch/tr trong tục ngữ, sắc thái từ 'tự tin' vs 'tự phụ'"},
    {"reflex": "mua mũ bảo hiểm, ăn bún riêu cua, thuê sân bóng, đặt hoa quả sấy, đổi tiền lẻ đi lễ",
     "wordplay": "thêm dấu ngã động từ nấu nướng, đổi dấu sắc sang huyền đồ gia dụng, nói lái ăn nhậu",
     "logic": "xếp lịch 3 người trực xoay vòng, suy luận vị trí đứng chụp ảnh, đếm lượt đi về thang cuốn",
     "paradox": "thiên văn ngày dài hơn năm trên hành tinh, hóa học kim cương/than chì, sinh học loài chim không bay/cánh cụt",
     "psych": "hiệu ứng hiệu ứng cánh bướm đời thường vs hiệu ứng quả cầu tuyết, hiệu ứng khán giả (audience effect) biểu diễn tốt/tệ hơn khi có người xem, hội chứng kẻ mạo danh (impostor) dù làm giỏi",
     "prag": "chính tả v/d/gi, hàm ý tin nhắn 'tùy bạn thôi'"},
    {"reflex": "ăn hủ tiếu gõ, mua tai nghe bluetooth, bơm lốp xe đạp, đi chợ đêm, góp tiền mua quà sếp",
     "wordplay": "đổi thanh ngang sang ngã từ chỉ cây cỏ, bỏ dấu sắc động từ di chuyển, nói lái trường lớp",
     "logic": "quan hệ bác/chú/anh họ ruột (rõ giới tính), bài toán 3 hộp nhãn dán sai toàn bộ, đếm mặt xúc xắc",
     "paradox": "vật lý ma sát/phanh xe, sinh học cá voi/dơi, toán học nghịch lý Simpson đời sống",
     "psych": "hiệu ứng khan hiếm (scarcity) ghi 'chỉ còn 1 suất cuối', hiệu ứng tự kỷ ám thị/lời tiên tri tự ứng nghiệm, thiên kiến tự phục vụ (thành công do mình, thất bại do hoàn cảnh)",
     "prag": "chính tả o/ô/ơ & u/ư dễ nhầm, thành ngữ nói về người biết điều"},
    {"reflex": "mua bánh trung thu, uống cà phê vợt, đi bảo dưỡng xe, chơi cờ tỷ phú, đặt grab giao bánh",
     "wordplay": "thêm dấu huyền đồ dùng bếp, đổi dấu nặng sang sắc danh từ, nói lái cảm xúc/tính cách",
     "logic": "bài toán đếm người trước-sau trong hàng, tính số ngày đọc hết cuốn sách, suy luận mật mã 3 chữ số",
     "paradox": "địa lý chiều cao núi tính từ đáy biển/tâm Trái Đất, vật lý tiếng vang/sóng siêu âm, hóa học gỉ sắt/oxy hóa",
     "psych": "hiệu ứng hào quang ngược (horn effect) ghét 1 điểm thành ghét tất cả, hiệu ứng hiệu ứng người thứ ba 'quảng cáo chỉ lừa người khác chứ không lừa tôi', thiên kiến chi phí bằng 0 (Zero-Price Effect) mê hàng freeship",
     "prag": "chính tả n/ng cuối từ, hàm ý câu 'rảnh hôm nào cà phê nha'"},
    {"reflex": "ăn phở cuốn, mua áo khoác chống nắng, đi xem triển lãm, nạp xăng ô tô, chơi bóng bàn",
     "wordplay": "bỏ chữ cái đầu biến nghĩa hoàn toàn, đổi dấu hỏi sang ngã từ láy, nói lái chợ búa",
     "logic": "quan hệ anh cả - em út (rõ giới tính), bài toán đốt 2 dây cháy không đều 60 phút, đếm bước chân",
     "paradox": "sinh học trí nhớ cá vàng/bộ não, vật lý cầu vồng hình tròn/khúc xạ, lịch sử phát minh nhầm thứ tự thời gian",
     "psych": "hiệu ứng Baader-Meinhof vừa nhắc xe màu vàng là ra đường thấy đầy, hiệu ứng quy kết cơ bản (người khác trễ là lười, mình trễ là kẹt xe), hiệu ứng hiệu ứng mỏ neo tiền boa",
     "prag": "chính tả t/c cuối âm tiết, sắc thái thành ngữ chỉ sự kiên trì"},
    {"reflex": "mua đồng hồ thông minh, ăn lẩu thái, đặt vé tàu hỏa, chăm cây sen đá, đóng tiền mạng wifi",
     "wordplay": "thêm dấu nặng từ chỉ phương tiện, đổi dấu huyền sang ngã từ chỉ âm thanh, nói lái thời trang",
     "logic": "bài toán chia 17 con trâu/tài sản tỷ lệ, xếp thứ tự về đích có điều kiện phủ định, tính tuổi 2 anh em",
     "paradox": "toán học xác suất tung 2 xúc xắc/tổng 7, hóa học vàng/thủy ngân, sinh học cây chuối/dâu tây phân loại thực vật",
     "psych": "hiệu ứng hiệu ứng hiệu ứng phản ứng ngược (reactance) càng cấm càng làm, hiệu ứng ảo tưởng tần suất, hiệu ứng tâm lý tài khoản tinh thần (mental accounting) tiền thưởng tiêu thoáng hơn tiền lương",
     "prag": "chính tả r/d/gi, câu nói khéo từ chối lịch sự của người Việt"},

    # 21-30
    {"reflex": "ăn bánh xèo, mua vali du lịch, đi trượt patin, gọi trà sữa full topping, chia tiền điện phòng trọ",
     "wordplay": "đổi dấu sắc sang ngã từ chỉ đồ ăn, bỏ dấu hỏi từ chỉ hành động, nói lái nghề nghiệp",
     "logic": "quan hệ cậu/mợ/cháu ruột (rõ giới tính), bài toán đồng hồ cát 4 phút & 7 phút, đếm số trận đấu vòng tròn",
     "paradox": "vật lý máy bay bay ngược gió/hiệu ứng Bernoulli, sinh học máu bạch tuộc/cua móng ngựa, địa lý đường biên giới dài nhất/nhiều múi giờ nhất",
     "psych": "hiệu ứng hiệu ứng đỉnh-cuối (peak-end rule) nhớ kỷ niệm qua lúc đỉnh và lúc kết, hiệu ứng mất cảm giác theo số lượng, ngụy biện người rơm khi tranh luận trên mạng",
     "prag": "chính tả s/x từ thuần Việt, thành ngữ chỉ người làm việc nửa vời"},
    {"reflex": "mua bình giữ nhiệt, ăn bún chả, tập nhảy dây, đặt mua ốp lưng, đi sửa khóa",
     "wordplay": "thêm dấu sắc vào từ chỉ thời tiết, đổi dấu nặng sang hỏi từ chỉ bộ phận cơ thể, nói lái âm thanh/tiếng động",
     "logic": "xếp 4 cuốn sách theo điều kiện kề nhau, đếm số góc/hình vuông trên lưới, tính ngày sinh nhật trùng thứ",
     "paradox": "thiên văn ánh sáng Mặt Trời mất bao lâu/tuổi ánh sáng trong lõi, vật lý bọt xà phòng/sức căng bề mặt, sinh học loài động vật ngủ nửa não",
     "psych": "hiệu ứng hiệu ứng đồng thuận giả (false consensus) tưởng ai cũng nghĩ giống mình, hiệu ứng thiên kiến hành động thà làm sai còn hơn ngồi yên, hiệu ứng mù thay đổi",
     "prag": "chính tả ch/tr từ Hán Việt, hàm ý câu 'nhìn bạn dạo này có da có thịt hơn đó'"},
    {"reflex": "uống trà tắc khổng lồ, mua sạc dự phòng, đi khám răng, ăn bánh giò, gửi xe qua đêm",
     "wordplay": "bỏ phụ âm cuối biến nghĩa, đổi thanh ngang sang sắc từ chỉ loài hoa, nói lái thể thao điện tử/game",
     "logic": "quan hệ chị gái - em trai ruột (rõ giới tính), bài toán 2 cánh cửa/2 người canh, đếm số lượng viên gạch",
     "paradox": "hóa học thủy tinh/chất rắn vô định hình, sinh học cà chua/đậu phộng phân loại, toán học xác suất chọn ngẫu nhiên số lẻ/chẵn",
     "psych": "hiệu ứng hiệu ứng lập trình mặc định (default effect) ít ai chịu đổi cài đặt sẵn, hiệu ứng thiên kiến xác suất nhỏ sợ máy bay hơn sợ xe máy, hiệu ứng hiệu ứng hòa hợp nhận thức (cognitive dissonance) tự bào chữa sau khi mua hớ",
     "prag": "chính tả l/n trong câu thành ngữ, sắc thái phân biệt 2 từ đồng nghĩa gần"},
    {"reflex": "mua nến thơm, ăn cơm chiên dương châu, đi cắt kính cận, đặt xe đi sân bay, chia bánh pizza 8 miếng",
     "wordplay": "thêm dấu hỏi từ chỉ đồ chơi, đổi dấu huyền sang nặng từ chỉ động vật, nói lái nhà cửa/nội thất",
     "logic": "bài toán qua sông thuyền chỉ chở 2 người, tính giờ đồng hồ chạy chậm 5 phút/giờ, xếp hạng điểm thi",
     "paradox": "vật lý âm thanh không truyền trong chân không/tốc độ trong thép, địa lý châu Phi lớn hơn bản đồ Mercator, sinh học loài hươu cao cổ/xương cổ",
     "psych": "hiệu ứng hiệu ứng đèn đường (streetlight effect) chỉ tìm chìa khóa chỗ có đèn sáng, hiệu ứng thiên kiến người trong nhóm, hiệu ứng hiệu ứng mỏ neo thời gian chờ",
     "prag": "chính tả hỏi/ngã trong văn viết công sở, hàm ý câu 'để anh tính sau'"},
    {"reflex": "ăn bún mắm, mua quạt tích điện, chơi cờ tướng, đặt bánh flan, nạp thẻ xe buýt",
     "wordplay": "đổi dấu ngã sang sắc từ chỉ tính chất, bỏ dấu nặng từ chỉ nơi chốn, nói lái chuyện ăn uống",
     "logic": "quan hệ ông nội - cháu trai/gái (rõ giới tính), đếm số chữ số 9 từ 1 đến 100, suy luận vị trí ghế xem phim",
     "paradox": "sinh học loài sứa bất tử/rùa, vật lý trọng lượng trên Mặt Trăng vs khối lượng, hóa học nhiệt độ sôi nước trên đỉnh Everest",
     "psych": "hiệu ứng hiệu ứng hồi tưởng hồng hào (rosy retrospection) nhớ thời học sinh toàn chuyện vui, hiệu ứng thiên kiến quyền uy tin ngay người mặc áo blouse, hiệu ứng hiệu ứng số đông ảo trên review 5 sao",
     "prag": "chính tả c/k/q & ng/ngh, thành ngữ chỉ người hay lo xa quá mức"},
    {"reflex": "mua gối công thái học, ăn mì quảng, đi đạp vịt hồ, gọi nước ép dứa, đóng tiền rác hàng tháng",
     "wordplay": "thêm dấu huyền vào từ chỉ màu/ánh sáng, đổi dấu sắc sang nặng từ chỉ phương hướng, nói lái học hành/thi cử",
     "logic": "bài toán 9 đồng xu 1 đồng giả cân 2 lần, tính thời gian 2 vòi nước cùng chảy có 1 vòi tháo, xếp thứ tự màu đèn",
     "paradox": "toán học 0,999... bằng 1/nghịch lý diện tích bánh pizza 2 cái nhỏ vs 1 cái lớn, vật lý sét đánh từ dưới lên, sinh học loài chim ruồi bay lùi",
     "psych": "hiệu ứng hiệu ứng gán nhãn, hiệu ứng thiên kiến chi phí thời gian (hyperbolic discounting) thích 500k hôm nay hơn 700k tháng sau, hiệu ứng hiệu ứng hào quang thương hiệu",
     "prag": "chính tả d/gi/r trong đời sống, hàm ý khen chê trong ẩm thực"},
    {"reflex": "ăn bánh bèo chén, mua giày chạy bộ, đi bảo hành laptop, uống matcha latte, góp tiền cắm trại",
     "wordplay": "bỏ chữ cái cuối từ 2 phụ âm cuối, đổi dấu hỏi sang huyền từ chỉ thức ăn, nói lái đường phố",
     "logic": "quan hệ anh trai - em gái (rõ giới tính, đếm ngược), đếm số lần gấp giấy, suy luận lịch hẹn 4 người",
     "paradox": "địa lý nước có nhiều kim tự tháp nhất (Sudan)/sa mạc lạnh, vật lý nhiệt độ sôi vs áp suất nồi áp suất, sinh học vịt/tiếng vang",
     "psych": "hiệu ứng hiệu ứng người tiên phong vs người đi sau, hiệu ứng thiên kiến độ khả dụng (availability heuristic) mới xem tin cháy nhà liền mua bình chữa cháy, hiệu ứng mệt mỏi quyết định (decision fatigue) tối dễ chốt đơn bừa",
     "prag": "chính tả s/x trong từ ghép 2 âm tiết, thành ngữ nói về sự đoàn kết"},
    {"reflex": "mua máy pha cà phê, ăn gỏi cuốn tôm thịt, đi tập bơi, đặt vé xem hài kịch, trả tiền gửi xe theo giờ",
     "wordplay": "thêm dấu ngã vào từ chỉ hiện tượng tự nhiên, đổi thanh ngang sang hỏi từ chỉ nhạc/phim, nói lái chuyện yêu đương",
     "logic": "bài toán đèn tắt bật theo bội số, tính tuổi tổng hiệu 2 chị em, đếm số cái bắt tay trừ 1 cặp",
     "paradox": "hóa học băng nổi trên nước/mật độ ở 4 độ C, thiên văn màu thật Mặt Trời là trắng, sinh học loài cá ngựa đực mang thai",
     "psych": "hiệu ứng hiệu ứng tương hỗ (reciprocity) ăn thử miễn phí ở siêu thị xong ngại quá mua luôn, hiệu ứng thiên kiến xác nhận chọn lọc, hiệu ứng ảo tưởng minh bạch tưởng người khác đọc được suy nghĩ mình",
     "prag": "chính tả ch/tr dễ sai nhất, hàm ý câu 'bạn giỏi quá ha'"},
    {"reflex": "ăn cháo lòng, mua dây nhảy, đi cân ký kiểm tra, gọi trà chanh giã tay, chia tiền taxi nhóm bạn",
     "wordplay": "đổi dấu nặng sang huyền từ chỉ hành động, bỏ dấu sắc từ chỉ đồ dùng, nói lái chuyện tiền nong",
     "logic": "quan hệ chú ruột - anh em họ (rõ giới tính), bài toán đếm số hình tam giác/đoạn thẳng, xếp hàng theo chiều cao",
     "paradox": "vật lý điện giật do dòng điện hay điện áp, sinh học chuột túi/gấu túi, địa lý điểm gần không gian nhất (Chimborazo vs Everest)",
     "psych": "hiệu ứng hiệu ứng mỏ neo con số vô nghĩa, hiệu ứng thiên kiến tự tin quá mức 80% tài xế tự nhận lái giỏi hơn trung bình, hiệu ứng tâm lý đám đông trên sàn thương mại điện tử",
     "prag": "chính tả l/n hay nhầm ở miền Bắc, thành ngữ về sự thật thà"},
    {"reflex": "mua bàn học gấp, ăn cơm gà xối mỡ, đi chụp ảnh thẻ, nạp tiền thẻ giữ xe, mua bó hoa hướng dương",
     "wordplay": "thêm dấu sắc vào từ chỉ loài cây, đổi dấu hỏi sang sắc từ chỉ đồ uống, nói lái chuyện công sở",
     "logic": "tính giờ gặp nhau của 2 xe xuất phát lệch giờ, đếm số ngày nghỉ lễ liên tiếp, suy luận người ăn miếng bánh cuối",
     "paradox": "toán học xác suất rút bài không hoàn lại, hóa học ozone/mùi sau mưa (petrichor), sinh học loài thú mỏ vịt/cá heo",
     "psych": "hiệu ứng hiệu ứng hiệu ứng mù thiên kiến (bias blind spot) thấy người khác thiên vị còn mình luôn khách quan, hiệu ứng hiệu ứng thích ứng khoái lạc (hedonic treadmill) mua xe mới vui đúng 2 tuần, hiệu ứng ngụy biện chi phí nhỏ lẻ (latte factor)",
     "prag": "chính tả hỏi/ngã khó nhằn, hàm ý câu 'cũng được đấy'"},

    # 31-40
    {"reflex": "ăn bánh đa cua, mua đèn bàn chống cận, đi hớt tóc cuối năm, gọi nước mía sầu riêng, chia hóa đơn nướng BBQ",
     "wordplay": "bỏ dấu ngã biến nghĩa hoàn toàn, đổi thanh ngang sang huyền từ chỉ con vật, nói lái mùa lễ hội",
     "logic": "quan hệ anh/chị/em trong gia đình 5 con (rõ giới tính), bài toán đổ nước 3 bình, đếm số tầng đi qua",
     "paradox": "vật lý tốc độ rơi của lông vũ trong chân không, sinh học cơ quan lớn nhất cơ thể là da, địa lý biển Chết/độ mặn",
     "psych": "hiệu ứng hiệu ứng khan hiếm thời gian (countdown flash sale), hiệu ứng hiệu ứng bối cảnh nhớ bài tốt hơn ở phòng quen, hiệu ứng thiên kiến kết quả đánh giá quyết định chỉ qua hên xui",
     "prag": "chính tả d/gi/r trong từ Hán Việt, sắc thái thành ngữ chỉ sự nhanh nhẹn"},
    {"reflex": "mua chuột không dây, ăn bánh mì chảo, đi học lái xe, đặt trà sữa ít đường, thuê lều dã ngoại",
     "wordplay": "thêm dấu nặng từ chỉ thức ăn, đổi dấu sắc sang hỏi từ chỉ vật dụng, nói lái thể thao vận động",
     "logic": "bài toán so sánh tốc độ 4 vận động viên, tính ngày thứ trong tháng sau 100 ngày, suy luận hộp chứa bóng",
     "paradox": "thiên văn Trái Đất gần Mặt Trời nhất vào mùa đông Bắc bán cầu, hóa học helium làm giọng cao do tốc độ âm, sinh học loài mực khổng lồ/tim bạch tuộc",
     "psych": "hiệu ứng hiệu ứng neo giá gốc gạch ngang, hiệu ứng tâm lý mất tự do khi bị ép chọn, hiệu ứng thiên kiến bảo thủ ngại đổi điện thoại sang hệ điều hành khác",
     "prag": "chính tả t/c & n/ng hay sai, hàm ý câu 'không có gì đâu' trong giao tiếp Việt"},
    {"reflex": "ăn bún thịt nướng, mua loa mini, đi gửi tiết kiệm, đặt hộp cơm trưa văn phòng, chạy bộ tiếp sức",
     "wordplay": "đổi dấu huyền sang hỏi từ chỉ địa hình, bỏ chữ cái đầu từ chỉ món ăn, nói lái chuyện thời sự/đời sống",
     "logic": "quan hệ bố - con trai - cháu ngoại (rõ giới tính), bài toán đếm số đường cắt bánh pizza tối đa, xếp thứ tự đi làm",
     "paradox": "vật lý nam châm mất từ tính khi nung nóng, sinh học cây tre là cỏ khổng lồ, toán học xác suất chọn 2 quả bóng cùng màu",
     "psych": "hiệu ứng hiệu ứng hào quang ngoại hình, hiệu ứng thiên kiến hiện diện (salience) nhớ mãi 1 bình luận chê giữa 99 lời khen, hiệu ứng hiệu ứng kéo dây (Ringelmann) làm nhóm càng đông mỗi người càng lười",
     "prag": "chính tả s/x trong đời sống, tục ngữ về cách đối nhân xử thế"},
    {"reflex": "mua bình lọc nước, ăn cao lầu, đi xem bóng rổ, gọi sinh tố xoài, chia tiền thuê homestay",
     "wordplay": "thêm dấu hỏi từ chỉ cảm xúc, đổi dấu ngã sang nặng từ chỉ công cụ, nói lái ẩm thực đường phố",
     "logic": "tính số lần đồng hồ điểm chuông trong 12 giờ, suy luận ai ngồi đối diện ai trên bàn 6 người, đếm số bậc thang bị ngập nước",
     "paradox": "hóa học đồng bị xanh khi oxy hóa/Tượng Nữ thần Tự do, địa lý Châu Nam Cực là sa mạc lớn nhất, sinh học loài chim cánh cụt có đầu gối ẩn",
     "psych": "hiệu ứng hiệu ứng tự hoàn thành khi lo trượt phỏng vấn, hiệu ứng thiên kiến mất cân đối quyền sở hữu, hiệu ứng hiệu ứng chia sẻ trách nhiệm khi làm dự án nhóm",
     "prag": "chính tả ch/tr trong tên gọi đồ vật, hàm ý câu 'lần sau rút kinh nghiệm nhé'"},
    {"reflex": "ăn bánh căn, mua ổ cắm điện thông minh, đi đạp xe ven hồ, đặt ly cacao đá, góp tiền ăn tất niên",
     "wordplay": "bỏ dấu sắc từ chỉ bộ phận cơ thể, đổi thanh ngang sang nặng từ chỉ hoạt động, nói lái du lịch/phượt",
     "logic": "quan hệ anh trai - em dâu - cháu ruột (rõ giới tính), bài toán chọn 1 viên bi đúng màu tối thiểu, tính tuổi khi gấp đôi",
     "paradox": "vật lý nước nóng có độ nhớt thấp hơn nước lạnh nên âm rót khác nhau, thiên văn Sao Thổ nổi được trên nước khổng lồ, sinh học kiến không ngủ kiểu người",
     "psych": "hiệu ứng hiệu ứng mỏ neo đánh giá ban đầu, hiệu ứng thiên kiến thông tin thừa biết nhiều mà không giúp chọn đúng hơn, hiệu ứng nghịch lý lựa chọn trên app hẹn hò",
     "prag": "chính tả hỏi/ngã trong thành ngữ, câu nói lái/bóng gió lịch sự"},
    {"reflex": "mua hộp cơm giữ nhiệt, ăn phở khô Gia Lai, đi tập gym buổi sáng, gọi trà olong sữa, trả tiền vé cầu đường",
     "wordplay": "thêm dấu huyền từ chỉ nghề/chức danh, đổi dấu hỏi sang ngã từ chỉ vật tự nhiên, nói lái chuyện gia đình",
     "logic": "bài toán 4 người chạy tiếp sức lệch xuất phát, đếm số cái bắt tay khi 1 người về sớm, tính ngày cách đây 50 ngày",
     "paradox": "toán học bài toán chọn phòng khách sạn vô hạn/phép cộng tỷ lệ, vật lý gương đảo trước-sau chứ không đảo trái-phải, sinh học loài sao biển/giun tái sinh",
     "psych": "hiệu ứng hiệu ứng tâm lý đám đông xếp hàng quán mới mở, hiệu ứng hiệu ứng IKEA trong nấu ăn gói sẵn, hiệu ứng thiên kiến lạc quan tài chính cuối tháng hết tiền vẫn tự tin tháng sau dư",
     "prag": "chính tả l/n từ ghép, sắc thái thành ngữ chỉ người khéo ăn nói"},
    {"reflex": "ăn bánh ướt lòng gà, mua giá đỡ điện thoại, đi sửa xe đạp, gọi cà phê trứng, chia tiền vé khu vui chơi",
     "wordplay": "đổi dấu sắc sang huyền từ chỉ động vật, bỏ dấu nặng từ chỉ tính chất, nói lái trường học/thi cử",
     "logic": "quan hệ chị em ruột và mẹ (rõ giới tính), bài toán cân 8 viên bi trong 2 lần cân, xếp thứ tự 5 tòa nhà",
     "paradox": "hóa học muối rắc đường làm tan băng vì hạ điểm đóng băng, địa lý thành phố nằm trên 2 châu lục/đảo trong hồ trong đảo, sinh học loài voi không nhảy được",
     "psych": "hiệu ứng hiệu ứng tâm lý phần thưởng biến thiên (variable reward) lướt mạng xã hội không dứt, hiệu ứng thiên kiến xác suất nền (base rate fallacy), hiệu ứng hiệu ứng đối chiếu xã hội (social comparison) lướt mạng thấy ai cũng giàu",
     "prag": "chính tả d/gi/r trong tục ngữ, hàm ý câu 'hơi lạ nhưng cũng cá tính'"},
    {"reflex": "mua mũ lưỡi trai, ăn bún bò giò heo, đi bắn cung, đặt nước ép ổi, chia tiền mua thùng trái cây",
     "wordplay": "thêm dấu ngã từ chỉ đồ dùng, đổi thanh ngang sang sắc từ chỉ hành động nấu ăn, nói lái chuyện mua bán",
     "logic": "bài toán chạy quanh sân tròn gặp nhau lần đầu, suy luận ai nói dối trong 3 người bạn, đếm số cặp đấu vòng bảng",
     "paradox": "vật lý âm thanh sấm và chớp/khoảng cách, thiên văn Mặt Trăng đang rời xa Trái Đất mỗi năm, sinh học mật ong gần như không hỏng",
     "psych": "hiệu ứng hiệu ứng mỏ neo thiện cảm, hiệu ứng thiên kiến bỏ qua quy mô mẫu (tin 1 người quen hơn thống kê 1000 người), hiệu ứng hiệu ứng tự cấp phép đạo đức (moral licensing) tập gym xong ăn gấp đôi",
     "prag": "chính tả s/x & ch/tr phân biệt cặp từ hay nhầm, thành ngữ nói về sự tiết kiệm"},
    {"reflex": "ăn xôi xéo, mua túi tote vải, đi xem phim suất khuya, gọi trà vải, góp tiền mua quạt mới",
     "wordplay": "bỏ phụ âm đầu từ chỉ hiện tượng, đổi dấu nặng sang sắc từ chỉ vật liệu/đồ vật, nói lái đời sống mạng",
     "logic": "quan hệ em trai - chị gái - bố ruột (rõ giới tính), đếm số chữ số trên biển số nhà, bài toán xếp 4 cốc úp/ngửa",
     "paradox": "toán học xác suất tung đồng xu liên tiếp không có trí nhớ, vật lý cầu treo dao động cộng hưởng, sinh học cây ăn thịt vẫn quang hợp",
     "psych": "hiệu ứng hiệu ứng hiệu ứng đóng khung mất mát khi bán bảo hiểm, hiệu ứng hiệu ứng bàng quan trước tin xấu kéo dài, hiệu ứng thiên kiến kế hoạch (planning fallacy) luôn ước lượng xong việc sớm hơn thực tế",
     "prag": "chính tả hỏi/ngã cuối cụm từ, hàm ý câu 'mình cứ làm theo ý bạn đi'"},
    {"reflex": "mua dép tổ ong, ăn bánh khọt, đi câu tôm hồ, gọi sữa tươi trân châu đường đen, chia hóa đơn đi biển",
     "wordplay": "thêm dấu sắc từ chỉ đồ uống/món ăn, đổi dấu huyền sang sắc từ chỉ cảm xúc, nói lái kết show vui nhộn",
     "logic": "bài toán tìm người đứng giữa trong hàng lẻ, tính thời gian 2 nến cháy hết gặp nhau, suy luận mật mã 4 màu",
     "paradox": "địa lý nước có đường bờ biển dài nhất thế giới, hóa học chất lỏng phi Newton (bột bắp + nước), sinh học loài cá voi xanh không nuốt nổi vật lớn hơn quả bưởi",
     "psych": "hiệu ứng hiệu ứng phần thưởng quá mức (overjustification) biến sở thích thành KPI là hết vui, hiệu ứng thiên kiến hiệu ứng hào quang chuyên gia, hiệu ứng hiệu ứng tiếc nuối bỏ lỡ khi chọn sai hàng chờ siêu thị",
     "prag": "chính tả v/d/gi & n/ng tổng hợp, thành ngữ Việt tổng kết trí khôn/cảnh giác"},
]

assert len(BATCH_THEMES) == 40

rng = random.Random(20270101)

def make_valid_answer_seq(prev_tail):
    """Generate 20 answers: exact 5x0, 5x1, 5x2, 5x3, no 3 consecutive identical (including across prev_tail)."""
    for _ in range(5000):
        seq = [0]*5 + [1]*5 + [2]*5 + [3]*5
        rng.shuffle(seq)
        full = list(prev_tail) + seq
        ok = True
        for i in range(len(full) - 2):
            if full[i] == full[i+1] == full[i+2]:
                ok = False
                break
        if ok:
            return seq
    raise RuntimeError("Could not generate answer sequence")

all_ans = []
prev_tail = []
manifest = []

for b_idx in range(40):
    batch_num = b_idx + 1
    start_id_num = b_idx * 20 + 1
    ans_seq = make_valid_answer_seq(prev_tail)
    prev_tail = ans_seq[-2:]
    all_ans.extend(ans_seq)

    # Interleave slots so medium/hard and topics are nicely mixed
    slots = list(SLOT_TEMPLATE)
    rng.shuffle(slots)

    plan_items = []
    for i, ((lvl, topic), ans) in enumerate(zip(slots, ans_seq)):
        qid = f"v8_mh_{start_id_num + i:04d}"
        plan_items.append({
            "id": qid,
            "level": lvl,
            "topic": topic,
            "answer": ans,
        })

    plan_obj = {
        "batch_num": batch_num,
        "batch_file": f"batch_{batch_num:02d}.json",
        "id_range": f"v8_mh_{start_id_num:04d}..v8_mh_{start_id_num+19:04d}",
        "theme_brief": BATCH_THEMES[b_idx],
        "slots": plan_items,
    }
    (PLANS_DIR / f"plan_{batch_num:02d}.json").write_text(
        json.dumps(plan_obj, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    manifest.append(plan_obj["batch_file"])

# Global answer check across all 800 items
for i in range(len(all_ans) - 2):
    assert not (all_ans[i] == all_ans[i+1] == all_ans[i+2]), f"3 in a row at {i}"
assert all(all_ans.count(k) == 200 for k in range(4))

print(f"Generated 40 Phase-1 batch plans in {PLANS_DIR}")
print(f"Global 800-item answer balance: {[all_ans.count(k) for k in range(4)]} (0 triples across all 800!)")
