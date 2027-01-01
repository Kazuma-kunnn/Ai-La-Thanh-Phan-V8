import asyncio
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

UTF8_ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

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

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "level": {"type": "string", "enum": ["medium", "hard"]},
                    "topic": {"type": "string"},
                    "q": {"type": "string"},
                    "options": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 4,
                        "maxItems": 4,
                    },
                    "answer": {"type": "integer", "minimum": 0, "maximum": 3},
                    "explain": {"type": "string"},
                },
                "required": ["id", "level", "topic", "q", "options", "answer", "explain"],
            },
        }
    },
    "required": ["items"],
}

SYSTEM_PROMPT = """Bạn là Tổng Biên Tập Gameshow Livestream & Kiến Trúc Sư Đề Thi Đối Kháng AI của dự án Ai-La-Thanh-Phan-V8.
TUYỆT ĐỐI KHÔNG gọi bất kỳ công cụ nào khác ngoài `finish`. Trả JSON trực tiếp qua `finish`.

BẠN PHẢI THỰC HIỆN NGHIÊM NGẶT CẢ PHA 2 (SOẠN NHÁP) VÀ PHA 3 (TỰ PHẢN BIỆN 2 VAI RED-TEAM) TRƯỚC KHI TRẢ KẾT QUẢ:

1. CHỐNG GIAN LẬN GEMINI LIVE & ĐỌC GỌN TRÊN LIVE (5–7 GIÂY):
   - `q`: 12–21 từ (trần cứng 10–24 từ), <= 115 ký tự (trần cứng <= 120 ký tự), hạn chế dấu câu để thời gian đọc <= 7.0 giây.
   - Giấu chốt ở 40% cuối câu (Back-Loaded Twist); CẤM lộ tên thuật ngữ/thực thể bách khoa ở 55% đầu câu.
   - KHÔNG đặt nhãn tiền tố như "(Đố mẹo)", "(Trend hài)", "(Mẹo)" ở đầu `q`.
   - TUYỆT ĐỐI KHÔNG lặp 8 câu mẫu (trà sữa 55k, Mơ->Mỡ, Mpemba, chi phí chìm vé phim, Anh Nam 3 anh trai 2 em gái, vượt người cuối cùng, Bí mật->Bật mí, Nghịch lý Sinh nhật 23 người).

2. CHUẨN XÁC 100% CÓ LOGIC (RED-TEAM KHÁN GIẢ KHÓ TÍNH):
   - Mọi phép toán, tỷ lệ, thời gian, xác suất PHẢI tự tính lại chính xác tuyệt đối.
   - Mọi câu `Suy luận xoắn não` về quan hệ họ hàng/anh em PHẢI ghi rõ giới tính nhân vật chính và quan hệ ruột thịt để không ai bắt bẻ được.
   - Mọi câu `Chơi chữ & Nói lái` PHẢI tự tách đúng âm đầu + vần + thanh điệu trước khi chốt; CẤM 100% nói lái bịa sai vần (chỉ dùng đổi/thêm/bỏ 1 dấu thanh, bỏ 1 chữ cái, hoặc nói lái 100% đúng vần chuẩn tiếng Việt như "bánh đa <-> bá đánh" hoặc tương đương xác thực; ưu tiên câu đổi/thêm/bỏ dấu thanh và nói lái cực chuẩn, rõ nghĩa).
   - Mọi câu `Kiến thức ngược đời` PHẢI là sự thật khoa học 100%, GIẤU TÊN THUẬT NGỮ khỏi `q` và chỉ nêu tên thuật ngữ trong `explain`.
   - Mọi câu `Tâm lý & Kinh tế cà khịa` đóng gói hiệu ứng tâm lý/kinh tế thật vào tình huống công sở/yêu đương/mua sắm gần gũi.
   - Mọi câu `Ngữ dụng & Đời thực` phải có DUY NHẤT 1 đáp án xác thực (chính tả chuẩn từ điển, thành ngữ chuẩn, hàm ý rõ ràng).

3. CÂN BẰNG 4 ĐÁP ÁN CHUẨN TRẮC NGHIỆM HỌC (KHÓA CỨNG):
   - Mỗi lựa chọn dài 2–6 từ (trần cứng <= 8 từ), KHÔNG tiền tố A./B./C./D., KHÔNG dùng "tất cả đều đúng", "không có đáp án", "cả A và B", "luôn luôn", "không bao giờ".
   - Độ lệch số từ giữa lựa chọn dài nhất và ngắn nhất <= 2 từ (trần cứng <= 3 từ).
   - Tỷ lệ ký tự `len(options[answer]) / trung_bình_len(3_nhiễu)` BẮT BUỘC nằm trong `[0.75, 1.25]` (nên giữ trong `[0.82, 1.18]`).
   - QUAN TRỌNG: Trong 20 câu của lô, TỐI ĐA 4–5 câu có `len(options[answer])` dài nhất tuyệt đối (cố tình làm ít nhất 1 đáp án nhiễu dài bằng hoặc dài hơn 1–3 ký tự so với đáp án đúng ở >= 15/20 câu!).
   - 3 đáp án nhiễu: Nhiễu 1 = bẫy phản xạ nhanh; Nhiễu 2 = logic cận kề; Nhiễu 3 = đồng trường nghĩa & đồng độ hài, cùng cấu trúc ngữ pháp.

4. GIẢI THÍCH 2 NHỊP (`explain`):
   - BẮT BUỘC đúng 12–23 từ (trần cứng 10–25 từ): Nhịp 1 chốt logic sắc gọn + Nhịp 2 cà khịa/cay cú nối hiệu ứng Meme V8.

5. BẢO TOÀN KHUNG KẾ HOẠCH PHA 1:
   - Giữ ĐÚNG 100% `id`, `level`, `topic`, `answer` của từng câu trong bảng phân bổ được giao!"""


def count_words(text: str) -> int:
    return len(re.findall(r"\S+", str(text).strip()))


def est_live_read_seconds(text: str, words_per_sec: float = 3.7) -> float:
    w = count_words(text)
    pauses = len(re.findall(r"[,.;:?!—()]", str(text))) * 0.25
    return w / words_per_sec + pauses


def norm_q(q: str) -> str:
    return re.sub(r"\s+", " ", str(q).strip().lower())


def validate_item_strict(item: dict, slot: dict, banned_qs: set):
    errors = []
    required_keys = ["id", "level", "topic", "q", "options", "answer", "explain"]
    for k in required_keys:
        if k not in item:
            errors.append(f"Thiếu khóa '{k}'")
    if errors:
        return errors, {}

    if item["id"] != slot["id"]:
        errors.append(f"id='{item['id']}' != planned '{slot['id']}'")
    if item["level"] != slot["level"]:
        errors.append(f"level='{item['level']}' != planned '{slot['level']}'")
    if item["topic"] != slot["topic"]:
        errors.append(f"topic='{item['topic']}' != planned '{slot['topic']}'")
    if item["answer"] != slot["answer"]:
        errors.append(f"answer={item['answer']} != planned {slot['answer']}")

    options = item["options"]
    ans = item["answer"]
    if not isinstance(options, list) or len(options) != 4 or not all(isinstance(o, str) and o.strip() for o in options):
        errors.append("options phải là mảng đúng 4 chuỗi không rỗng")
        return errors, {}

    norm_opts = [o.strip().lower() for o in options]
    if len(set(norm_opts)) < 4:
        errors.append("Trùng nội dung giữa 2 đáp án")

    q = str(item["q"]).strip()
    qw = count_words(q)
    qc = len(q)
    read_sec = est_live_read_seconds(q)
    if not (10 <= qw <= 24):
        errors.append(f"q dài {qw} từ ngoài [10, 24]")
    if qc > 120:
        errors.append(f"q dài {qc} ký tự > 120")
    if read_sec > 7.2:
        errors.append(f"read_sec={read_sec:.2f}s > 7.2s (hãy rút gọn q hoặc bỏ bớt dấu câu)")
    if re.match(r"^\s*\((Đố|Trend|Thơ|Mẹo)", q, flags=re.IGNORECASE):
        errors.append("Không được đặt nhãn tiền tố '(Đố mẹo)' ở đầu q")
    if norm_q(q) in banned_qs:
        errors.append("Trùng câu hỏi đã có trong kho cũ hoặc câu mẫu")

    opt_w = [count_words(o) for o in options]
    opt_c = [len(o.strip()) for o in options]
    dist_c = [opt_c[i] for i in range(4) if i != ans]
    mean_dist_c = sum(dist_c) / 3.0
    char_ratio = opt_c[ans] / max(1.0, mean_dist_c)
    word_spread = max(opt_w) - min(opt_w)
    strictly_longest = opt_c[ans] > max(dist_c)

    if not (0.75 <= char_ratio <= 1.25):
        errors.append(f"char_ratio={char_ratio:.2f} ngoài [0.75, 1.25] (len={opt_c}, ans={ans})")
    if word_spread > 3:
        errors.append(f"word_spread={word_spread} > 3 (opt_w={opt_w})")
    if max(opt_w) > 8:
        errors.append(f"max(opt_w)={max(opt_w)} > 8 ({opt_w})")

    for o in options:
        for pat in FORBIDDEN_OPT_PATTERNS:
            if re.search(pat, o, flags=re.IGNORECASE):
                errors.append(f"Đáp án vi phạm từ cấm/tiền tố: '{o}'")

    exp_w = count_words(item["explain"])
    if not (10 <= exp_w <= 25):
        errors.append(f"explain dài {exp_w} từ ngoài [10, 25]")

    meta = {
        "qw": qw,
        "qc": qc,
        "read_sec": round(read_sec, 2),
        "opt_w": opt_w,
        "opt_c": opt_c,
        "char_ratio": round(char_ratio, 2),
        "strictly_longest": strictly_longest,
        "exp_w": exp_w,
    }
    return errors, meta


base_dir = Path(args["base_dir"])
batch_nums = [int(x) for x in args["batch_nums"]]
concurrency = int(args.get("concurrency", 8))
model_name = args.get("model", "inherit")
existing_bank_path = Path(args["existing_bank"])

plans_dir = base_dir / "plans"
batches_dir = base_dir / "batches"
batches_dir.mkdir(parents=True, exist_ok=True)
validator_script = base_dir / "validate_v8_quiz.py"

# Load existing 4,938 questions + 8 few-shot examples to prevent exact reuse
banned_qs = set()
if existing_bank_path.exists():
    for x in json.loads(existing_bank_path.read_text(encoding="utf-8")):
        if x.get("q"):
            banned_qs.add(norm_q(x["q"]))

FEWSHOT_QS = [
    "Ly trà sữa kèm topping giá 55 nghìn, trà đắt hơn topping 50 nghìn. Topping giá bao nhiêu?",
    "Để nguyên là chuyện hay làm lúc ngủ, thêm dấu ngã thành thứ dân tập gym ghét cay ghét đắng?",
    "Đặt hai cốc nước nóng và lạnh y hệt vào tủ đá, nghịch lý khoa học nổi tiếng chỉ ra điều gì?",
    "Đã mua vé phim dở tệ nhưng vẫn cố ngồi xem hết vì 'lỡ trả tiền rồi' là bẫy tâm lý gì?",
    "Anh Nam có 3 anh trai và 2 em gái ruột. Hỏi mỗi em gái của Nam có mấy anh trai?",
    "Đua đường trường 42 cây số, bạn gắng hết sức vượt qua người chạy CUỐI CÙNG. Bạn đang đứng hạng mấy?",
    "Từ nào càng giữ kỹ càng kín đáo, nhưng chỉ cần nói lái một phát là lộ sạch sành sanh?",
    "Chỉ cần gom tối thiểu bao nhiêu người lạ vào một phòng để xác suất có 2 người trùng sinh nhật vượt 50%?",
]
for fq in FEWSHOT_QS:
    banned_qs.add(norm_q(fq))

sem = asyncio.Semaphore(concurrency)


async def generate_one_batch(bnum: int):
    plan_path = plans_dir / f"plan_{bnum:02d}.json"
    out_path = batches_dir / f"batch_{bnum:02d}.json"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    slots = plan["slots"]
    slot_by_id = {s["id"]: s for s in slots}

    # Skip if already generated & passes validate_v8_quiz.py
    if out_path.exists():
        chk = subprocess.run([sys.executable, str(validator_script), str(out_path)], capture_output=True, text=True, encoding="utf-8", errors="replace", env=UTF8_ENV)
        if chk.returncode == 0 and "BATCH STATUS: 100% PASS" in chk.stdout:
            log(f"[SKIP] batch_{bnum:02d}.json already 100% PASS")
            return {"batch": bnum, "status": "skipped"}

    async with sem:
        writer = agent(SYSTEM_PROMPT, role=f"Quiz Batch {bnum:02d}", model=model_name)
        try:
            prompt1 = (
                f"Hãy sản xuất LÔ {bnum:02d}/40 ({plan['id_range']}) gồm chính xác 20 câu hỏi mới 100%.\n"
                f"KHUNG ĐỀ TÀI RIÊNG CỦA LÔ {bnum:02d} (dùng các tình huống này để KHÔNG trùng lặp với 39 lô khác):\n"
                + json.dumps(plan["theme_brief"], ensure_ascii=False, indent=2)
                + "\n\nBẢNG PHÂN BỔ PHA 1 BẮT BUỘC (giữ nguyên chính xác id, level, topic, answer của cả 20 câu):\n"
                + json.dumps(slots, ensure_ascii=False)
                + "\n\nNHẮC LẠI TRƯỚC KHI GỌI `finish`:\n"
                "- Đếm kỹ: q từ 12–21 từ (<=115 ký tự, read_sec <= 7.0s); mỗi option 2–6 từ (word_spread <= 2); char_ratio trong [0.80, 1.20]; TỐI ĐA 4 câu có đáp án đúng dài ký tự nhất tuyệt đối; explain 12–23 từ (2 nhịp: chốt logic + cà khịa).\n"
                "- Đã tự Red-Team 2 vai (chống Gemini Live Fast-Path + khán giả khó tính, kiểm tra âm đầu/vần/thanh cho câu Chơi chữ & Nói lái).\n"
                "- KHÔNG gọi bất kỳ tool nào ngoài `finish`."
            )

            res = await writer(prompt1, OUTPUT_SCHEMA)
            items_by_id = {}
            for it in res.get("items", []):
                qid = it.get("id")
                if qid in slot_by_id:
                    items_by_id[qid] = {
                        "id": slot_by_id[qid]["id"],
                        "level": slot_by_id[qid]["level"],
                        "topic": slot_by_id[qid]["topic"],
                        "q": str(it.get("q", "")).strip(),
                        "options": [str(o).strip() for o in it.get("options", [])],
                        "answer": slot_by_id[qid]["answer"],
                        "explain": str(it.get("explain", "")).strip(),
                    }

            # Pha 4: Up to 3 targeted repair rounds
            for rnd in range(1, 4):
                failing = []
                seen_batch_qs = set()
                longest_ids = []

                for s in slots:
                    qid = s["id"]
                    if qid not in items_by_id:
                        failing.append({"slot": s, "item": None, "errors": ["Thiếu câu hỏi này trong JSON trả về"]})
                        continue
                    it = items_by_id[qid]
                    errs, meta = validate_item_strict(it, s, banned_qs)
                    nq = norm_q(it["q"])
                    if nq in seen_batch_qs:
                        errs.append("Trùng nội dung câu hỏi ngay trong lô")
                    seen_batch_qs.add(nq)
                    if meta.get("strictly_longest"):
                        longest_ids.append((qid, it, meta))
                    if errs:
                        failing.append({"slot": s, "item": it, "errors": errs, "meta": meta})

                # If strictly_longest > 6 (30%), ask to trim/rebalance excess items
                if len(longest_ids) > 6:
                    need_fix = len(longest_ids) - 5
                    already_ids = {f["slot"]["id"] for f in failing}
                    for qid, it, meta in longest_ids:
                        if need_fix <= 0:
                            break
                        if qid not in already_ids:
                            failing.append({
                                "slot": slot_by_id[qid],
                                "item": it,
                                "errors": [
                                    f"Cả lô đang có {len(longest_ids)}/20 câu đáp án đúng dài nhất (>30%). "
                                    f"Hãy rút gọn nhẹ options[{it['answer']}] hoặc làm 1 đáp án nhiễu dài hơn 1–3 ký tự (opt_c={meta['opt_c']})."
                                ],
                                "meta": meta,
                            })
                            need_fix -= 1

                if not failing:
                    break

                repair_prompt = (
                    f"Vòng hậu kiểm Pha 4 (lần {rnd}/3) cho Lô {bnum:02d}: còn {len(failing)} câu cần chỉnh để đạt 100% PASS.\n"
                    f"CHỈ sửa và trả về đúng {len(failing)} câu dưới đây qua `finish` (giữ đúng id, level, topic, answer, KHÔNG gọi tool nào khác):\n\n"
                    + json.dumps(failing, ensure_ascii=False)
                )
                res_fix = await writer(repair_prompt, OUTPUT_SCHEMA)
                for it in res_fix.get("items", []):
                    qid = it.get("id")
                    if qid in slot_by_id:
                        items_by_id[qid] = {
                            "id": slot_by_id[qid]["id"],
                            "level": slot_by_id[qid]["level"],
                            "topic": slot_by_id[qid]["topic"],
                            "q": str(it.get("q", "")).strip(),
                            "options": [str(o).strip() for o in it.get("options", [])],
                            "answer": slot_by_id[qid]["answer"],
                            "explain": str(it.get("explain", "")).strip(),
                        }

            ordered = [items_by_id[s["id"]] for s in slots if s["id"] in items_by_id]
            out_path.write_text(json.dumps(ordered, ensure_ascii=False, indent=2), encoding="utf-8")

            # Run official validate_v8_quiz.py subprocess
            chk = subprocess.run([sys.executable, str(validator_script), str(out_path)], capture_output=True, text=True, encoding="utf-8", errors="replace", env=UTF8_ENV)
            passed = (chk.returncode == 0 and "BATCH STATUS: 100% PASS" in chk.stdout)
            log(f"[{'PASS' if passed else 'FAIL'}] batch_{bnum:02d}.json ({len(ordered)}/20)")
            return {
                "batch": bnum,
                "status": "pass" if passed else "fail",
                "count": len(ordered),
                "validator_out": chk.stdout.strip().splitlines()[-4:] if chk.stdout else [chk.stderr.strip()],
            }
        except BudgetExceeded:
            raise
        except Exception as e:
            log(f"[ERR] batch_{bnum:02d}: {e}")
            return {"batch": bnum, "status": "error", "error": str(e)}
        finally:
            del writer


phase(f"Generating {len(batch_nums)} batches (concurrency={concurrency}, model={model_name})")
results = await parallel(batch_nums, generate_one_batch)
passed_cnt = sum(1 for r in results if r.get("status") in ("pass", "skipped"))
log(f"SUMMARY: {passed_cnt}/{len(batch_nums)} batches 100% PASS")
print(json.dumps(results, ensure_ascii=False, indent=2))
