# Ai Là Thánh Phán • Dual Screen V8

Bản triển khai chính thức **V8** (trang chính `index.html` kèm ngân hàng **4.938** câu hỏi đã chuẩn hóa `questions.json`).

## Tính năng nổi bật V8
- **Hệ thống âm thanh 10 nhóm nguyên bản 100% offline** (Web Audio API): sảnh chờ, suy nghĩ 3 cấp độ, tăng căng thẳng 10s cuối, khóa đáp án, công bố đúng/sai, chiến thắng, thất bại, chuyển câu, trợ giúp; hỗ trợ fade in/out, chống chồng chéo, 3 kênh âm lượng & nút tắt/bật độc lập (Nhạc nền / SFX / Giọng đọc).
- **Meme & Animation khi trả lời sai**: 24 câu cà khịa tiếng Việt, 12 SFX hài nguyên bản, 10 animation/SVG không che câu hỏi hay bảng xếp hạng, bật/tắt trực tiếp trên bảng MC.
- **Quản lý Người chơi Viewer & Bảng xếp hạng Top 3**: Khóa tên trong lượt chơi, đồng bộ tức thì sang màn hình LIVE, xếp hạng chuẩn 3 tiêu chí (câu cao nhất → số câu đúng → thời gian hoàn thành), lưu bền vững `localStorage`, nút xóa BXH có xác nhận.
- **Bảng MC tối ưu 1 tay & Đồng bộ Dual Screen bền vững**: Giữ nguyên cơ chế MQTT + PeerJS fallback, bổ sung chống kích hoạt lặp (`stateSeq` + `eventId` dedupe + debounce).

## Cách sử dụng nhanh
- Máy chính (LIVE): mở `index.html?mode=live`
- Máy phụ (MC): mở `index.html?mode=mc`
