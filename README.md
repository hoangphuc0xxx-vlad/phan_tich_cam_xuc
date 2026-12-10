# Sắc Thái

Ứng dụng web phân tích cảm xúc văn bản tiếng Việt bằng Gemini API. Ngoài câu văn thông thường, ứng dụng yêu cầu Gemini diễn giải ẩn dụ, thành ngữ, ca dao và tục ngữ trong ngữ cảnh trước khi gán nhãn.

## Chạy cục bộ

Yêu cầu Python 3.11 trở lên và API key từ [Google AI Studio](https://aistudio.google.com/app/apikey).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Mở `.env`, thay `your_api_key_here` bằng API key của bạn. Có thể đổi `GEMINI_MODEL` sang một model Gemini hỗ trợ structured output mà tài khoản của bạn được phép dùng.

```powershell
uvicorn app.main:app --reload
```

Mở [http://127.0.0.1:8000](http://127.0.0.1:8000). Tài liệu API ở [http://127.0.0.1:8000/api/docs](http://127.0.0.1:8000/api/docs).

Để kiểm tra nhanh API key và model bằng một câu mẫu:

```powershell
python -m scripts.smoke
```

## API

`POST /api/analyze` nhận JSON:

```json
{
  "text": "Đúng là gần mực thì đen; từ khi vào nhóm này, anh ấy cũng làm việc cẩu thả.",
  "context": "Nhận xét về một đồng nghiệp"
}
```

`text` tối đa 5.000 ký tự; `context` tùy chọn, tối đa 500 ký tự. Kết quả có nhãn cảm xúc, điểm từ -1 đến 1, nghĩa bóng (nếu có), lời giải thích, tối đa hai cụm trích từ văn bản và cờ `needs_context`. Nhãn `không xác định` có `score: null` khi thiếu ngữ cảnh.

## Kiểm thử

```powershell
pytest -q
```

Bài kiểm thử không gọi Gemini thật. Để đánh giá chất lượng với API key thật, chạy:

```powershell
python -m scripts.evaluate
```

Lệnh này gọi API bên ngoài và có thể tính phí theo tài khoản Google. Nó in độ khớp nhãn trên bộ mẫu trong `data/evaluation.jsonl`; đây là bộ mẫu khởi đầu, chưa đủ để chứng nhận chất lượng. Trước khi dùng trong môi trường thực tế, mở rộng thành ít nhất 100 mẫu, gồm ít nhất 40 mẫu có nghĩa bóng như trong [kế hoạch](PLAN.md).

## Lưu ý vận hành

- API key chỉ nằm trong `.env` ở máy chủ; `.env` đã được đưa vào `.gitignore`.
- Dữ liệu văn bản được gửi đến Gemini để phân tích. Không nhập thông tin nhạy cảm khi chưa có quy trình xử lý dữ liệu phù hợp.
- Giới hạn 12 yêu cầu/phút/IP trong bộ nhớ phù hợp chạy một tiến trình cục bộ. Nếu triển khai nhiều tiến trình hoặc công khai, thay bằng giới hạn dùng kho chia sẻ và thêm xác thực phù hợp.
- Điểm sắc thái do mô hình ước lượng, không phải xác suất hay kết luận chắc chắn về người viết.

Tài liệu kỹ thuật: [Gemini API quickstart](https://ai.google.dev/gemini-api/docs/get-started), [structured output](https://ai.google.dev/gemini-api/docs/structured-output).
