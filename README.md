# Tin cần biết hằng ngày

Mỗi sáng 6h (giờ Việt Nam), GitHub tự lấy tin từ RSS của VnExpress và Tuổi Trẻ,
tạo một trang gọn gàng: tiêu đề, đoạn tóm tắt, link sang bài gốc, ô ghi chú.
Không tốn token AI, không tốn tiền.

## Cài đặt (làm một lần, khoảng 10 phút)

1. Vào https://github.com, tạo tài khoản miễn phí (nếu chưa có).
2. Bấm dấu **+** góc trên phải > **New repository**. Đặt tên `tin-hang-ngay`,
   chọn **Public**, bấm **Create repository**.
3. Bấm **uploading an existing file**, kéo thả TOÀN BỘ nội dung thư mục này
   (gồm `fetch_news.py`, `template.html`, `config.json`, thư mục `docs`
   và thư mục `.github`), rồi bấm **Commit changes**.
   Lưu ý: thư mục `.github` là thư mục ẩn. Nếu kéo thả không lên được,
   bấm **Add file > Create new file**, gõ tên `.github/workflows/cap-nhat.yml`
   rồi dán nội dung file cùng tên vào.
4. Vào **Settings > Pages**. Ở mục **Branch** chọn `main`, thư mục `/docs`,
   bấm **Save**.
5. Vào tab **Actions**. Nếu có nút bật workflow thì bấm cho phép.
   Chọn **Cập nhật tin hằng ngày** > **Run workflow** để chạy lần đầu.
6. Chờ khoảng 1-2 phút. Trang của bạn nằm ở:
   `https://TÊN-GITHUB-CỦA-BẠN.github.io/tin-hang-ngay/`
   Lưu trang này vào màn hình chính điện thoại cho dễ mở.

## Tuỳ chỉnh

Mở `config.json` (bấm biểu tượng bút chì trên GitHub để sửa):
- `items_per_topic`: số bài mỗi chủ đề. Nên để 2-3 để không bị quá tải.
- Xoá hoặc thêm khối trong `topics` để đổi chủ đề.
  Muốn thêm báo khác, thêm một dòng `{"source": "Tên báo", "url": "link RSS"}`.

## Nếu có lỗi

- Trang trống: vào tab **Actions**, mở lần chạy mới nhất để xem báo lỗi gì.
- Một báo bị lỗi thì script tự bỏ qua báo đó, các báo khác vẫn hiển thị.
