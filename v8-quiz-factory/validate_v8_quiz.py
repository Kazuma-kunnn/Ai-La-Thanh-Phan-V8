import json
import re
import sys
from collections import Counter

VALID_LEVELS = {"medium", "hard"}
VALID_TOPICS = {
    "Bẫy phản xạ biến thể",
    "Chơi chữ & Nói lái",
    "Suy luận xoắn não",
    "Kiến thức ngược đời",
    "Tâm lý & Kinh tế cà khịa",
    "Ngữ dụng & Đời thực",
}
FORBIDDEN_OPT_PATTERNS = [
    r"tất cả đều đúng",
    r"không có đáp án",
    r"cả [a-d] và [a-d]",
    r"luôn luôn",
    r"không bao giờ",
    r"^\s*[a-dA-D][\.\)\:]\s+",
]


def count_words(text: str) -> int:
    return len(re.findall(r"\S+", text.strip()))


def est_live_read_seconds(text: str, words_per_sec: float = 3.7) -> float:
    w = count_words(text)
    pauses = len(re.findall(r"[,.;:?!—()]", text)) * 0.25
    return w / words_per_sec + pauses


def validate_item(item: dict) -> tuple[list[str], list[str], dict]:
    errors, warnings = [], []
    required_keys = ["id", "level", "topic", "q", "options", "answer", "explain"]
    for k in required_keys:
        if k not in item:
            errors.append(f"Thiếu khóa bắt buộc: '{k}'")
    if errors:
        return errors, warnings, {}

    if item["level"] not in VALID_LEVELS:
        errors.append(f"level='{item['level']}' không thuộc {VALID_LEVELS}")
    if item["topic"] not in VALID_TOPICS:
        warnings.append(f"topic='{item['topic']}' nằm ngoài 6 dòng chủ đề chuẩn")

    options = item["options"]
    ans = item["answer"]
    if (
        not isinstance(options, list)
        or len(options) != 4
        or not all(isinstance(o, str) and o.strip() for o in options)
    ):
        errors.append("options phải là mảng đúng 4 chuỗi không rỗng")
        return errors, warnings, {}
    if ans not in (0, 1, 2, 3):
        errors.append(f"answer={ans} phải là số nguyên 0..3")
        return errors, warnings, {}

    norm_opts = [o.strip().lower() for o in options]
    if len(set(norm_opts)) < 4:
        errors.append("Phát hiện 2 đáp án bị trùng nội dung")

    # 1. Kiểm tra độ dài câu hỏi & thời gian đọc ước tính trên live
    q = str(item["q"]).strip()
    qw = count_words(q)
    qc = len(q)
    read_sec = est_live_read_seconds(q)
    if not (10 <= qw <= 24):
        errors.append(f"Độ dài câu hỏi {qw} từ ngoài ngưỡng [10, 24]")
    elif qw > 22:
        warnings.append(f"Câu hỏi {qw} từ sát trần 24 từ (nên gọn trong 12-22 từ)")
    if qc > 120:
        errors.append(f"Câu hỏi {qc} ký tự vượt trần 120 ký tự")
    if read_sec > 7.2:
        errors.append(f"Thời gian đọc ước tính {read_sec:.1f}s > 7.2s")
    if re.match(r"^\s*\((Đố|Trend|Thơ|Mẹo)", q, flags=re.IGNORECASE):
        errors.append("Không được đặt nhãn tiền tố như '(Đố mẹo)' ở đầu câu hỏi q")

    # 2. Kiểm tra cân bằng 4 đáp án (chống Testwiseness)
    opt_w = [count_words(o) for o in options]
    opt_c = [len(o.strip()) for o in options]
    dist_c = [opt_c[i] for i in range(4) if i != ans]
    mean_dist_c = sum(dist_c) / 3.0
    char_ratio = opt_c[ans] / max(1.0, mean_dist_c)
    word_spread = max(opt_w) - min(opt_w)
    strictly_longest = opt_c[ans] > max(dist_c)

    if not (0.75 <= char_ratio <= 1.25):
        errors.append(f"Tỷ lệ ký tự đáp án đúng {char_ratio:.2f}x ngoài chuẩn [0.75, 1.25]")
    if word_spread > 3:
        errors.append(f"Độ lệch số từ giữa 4 đáp án là {word_spread} > 3 ({opt_w})")
    elif word_spread > 2:
        warnings.append(f"Độ lệch số từ là 3 ({opt_w}), nên ép về <= 2 từ")
    if max(opt_w) > 8:
        errors.append(f"Có đáp án dài {max(opt_w)} từ > 8 từ, quá dài để quét nhanh")

    for o in options:
        for pat in FORBIDDEN_OPT_PATTERNS:
            if re.search(pat, o, flags=re.IGNORECASE):
                errors.append(f"Đáp án vi phạm từ cấm/tiền tố: '{o}'")

    # 3. Kiểm tra giải thích nối Meme
    exp_w = count_words(str(item["explain"]))
    if not (10 <= exp_w <= 25):
        errors.append(f"explain dài {exp_w} từ ngoài ngưỡng [10, 25]")

    meta = {
        "qw": qw,
        "qc": qc,
        "read_sec": read_sec,
        "char_ratio": char_ratio,
        "strictly_longest": strictly_longest,
        "ans": ans,
        "level": item["level"],
    }
    return errors, warnings, meta


def validate_file(path: str) -> int:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list) or not data:
        print("FAIL: Tệp JSON phải là một mảng trực tiếp không rỗng.")
        return 1

    seen_ids, seen_qs = set(), set()
    fail_count = 0
    longest_count = 0
    ans_seq = []
    ans_counter = Counter()
    level_counter = Counter()

    for idx, item in enumerate(data):
        errs, warns, meta = validate_item(item)
        qid = item.get("id", f"index_{idx}")
        if qid in seen_ids:
            errs.append(f"Trùng ID '{qid}'")
        seen_ids.add(qid)
        q_norm = re.sub(r"\s+", " ", str(item.get("q", "")).strip().lower())
        if q_norm in seen_qs:
            errs.append("Trùng nội dung câu hỏi trong lô")
        seen_qs.add(q_norm)

        if meta:
            ans_seq.append(meta["ans"])
            ans_counter[meta["ans"]] += 1
            level_counter[meta["level"]] += 1
            if meta["strictly_longest"]:
                longest_count += 1

        if errs:
            fail_count += 1
            print(f"[FAIL] {qid}: {errs}")
        elif warns:
            print(f"[WARN] {qid}: {warns}")

    # Kiểm tra cấp độ toàn lô (Batch-level QA)
    batch_errors = []
    n = len(data)
    longest_rate = longest_count / n
    if longest_rate > 0.30:
        batch_errors.append(
            f"Tỷ lệ câu có đáp án đúng dài nhất tuyệt đối = {longest_rate:.1%} > 30%"
        )

    expected = n / 4.0
    for k in range(4):
        if abs(ans_counter[k] - expected) > max(1.5, n * 0.08):
            batch_errors.append(
                f"Phân bố đáp án lệch: index {k} xuất hiện {ans_counter[k]}/{n} lần"
            )

    for i in range(len(ans_seq) - 2):
        if ans_seq[i] == ans_seq[i + 1] == ans_seq[i + 2]:
            batch_errors.append(
                f"Lặp 3 câu liên tiếp cùng đáp án index {ans_seq[i]} tại vị trí {i}-{i+2}"
            )

    print("\n--- TỔNG KẾT KIỂM ĐỊNH LÔ ĐỀ V8 ---")
    print(f"Tổng số câu: {n} | Phân bổ level: {dict(level_counter)}")
    print(f"Phân bố answer (0,1,2,3): {[ans_counter[i] for i in range(4)]}")
    print(f"Tỷ lệ đáp án đúng dài nhất tuyệt đối: {longest_count}/{n} ({longest_rate:.1%})")
    if batch_errors:
        print(f"LỖI TOÀN LÔ: {batch_errors}")

    if fail_count == 0 and not batch_errors:
        print("BATCH STATUS: 100% PASS")
        return 0
    print(f"BATCH STATUS: FAIL ({fail_count} câu lỗi + {len(batch_errors)} lỗi toàn lô)")
    return 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Cách dùng: python validate_v8_quiz.py <duong_dan_tep_json>")
        sys.exit(2)
    sys.exit(validate_file(sys.argv[1]))
