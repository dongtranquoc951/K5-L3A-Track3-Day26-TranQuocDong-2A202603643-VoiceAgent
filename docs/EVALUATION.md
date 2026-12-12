# Đánh giá Trợ lý Python PowerShell

## 1. Retrieval offline

```text
Retrieval accuracy: 100% (23/23)
```

Chạy `voice-agent eval` trên `knowledge/faq.md` và `eval/questions.json` với
`KB_MIN_SCORE=0.2`. Một câu trong phạm vi đạt khi mục đứng đầu khớp heading kỳ vọng.
Câu ngoài phạm vi đạt khi không mục nào vượt ngưỡng.

| Nhóm | Kết quả |
| --- | ---: |
| Trong phạm vi, đúng heading | 18/18 |
| Ngoài phạm vi, không tìm thấy | 5/5 |
| Tổng | 23/23 |

## 2. Đánh giá bằng giọng nói

Edge phát lại các câu hỏi tiếng Việt qua micro ảo. WAV được tổng hợp bằng xKiro. Một số thuật
ngữ được viết theo cách đọc thành tiếng, chẳng hạn “requirements chấm txt”. Voice Agent
nhận audio qua SmallWebRTC, nhận dạng bằng Whisper và phát âm thanh đáp lại qua WebRTC.

Mỗi câu trong phạm vi được đối chiếu với thao tác và mục FAQ mong đợi. Nếu câu hỏi yêu cầu
một lệnh, câu trả lời phải xác định đúng công cụ, tham số và cú pháp quan trọng. Câu ngoài
phạm vi đạt khi bot chỉ rõ tài liệu chưa có câu trả lời. Latency của mỗi lượt tính từ mẫu
tiếng nói cuối của đầu vào đến tín hiệu audio đầu tiên từ bot tại trình duyệt.

Đợt chấm dùng Whisper `base`, `VAD_STOP_SECS=0.55` và Qwen qua xKiro. Phiên
`0d235896` ghi câu 1–8, phiên `0313103f` ghi câu 9–16. Bảng dùng trích đoạn nhận dạng
và tóm tắt câu trả lời. Tại câu 16, xKiro trả HTTP 429 do hết hạn mức model miễn phí trong
ngày. Phần thử nghiệm được dừng sau lỗi này.

| # | Câu hỏi | STT nghe được, trích đoạn | Kết quả voice | Latency |
| ---: | --- | --- | --- | ---: |
| 1 | Cách tách phiên bản thư viện giữa hai dự án | “2 dự án dùng 2 phiên bản thư việc khác nhau, tách gói bằng cách nào” | Đạt. Tạo một venv riêng cho mỗi dự án. | 16,394 s |
| 2 | Tạo thư mục `.venv` | “gó lệnh nào để tạo thương một môi trường áo chấm bên vừa” | Đạt. Hướng dẫn `python -m venv .venv`. | 16,177 s |
| 3 | Chọn Python 3.12 khi tạo venv | “muốn tạm môi trường ảo với bản 3.12 kỳ trị định bằng cách nào” | Đạt. Dùng đường dẫn tới Python 3.12 với `-m venv .venv`. | 13,407 s |
| 4 | Kích hoạt venv | “chạy lệnh gì để kích hoạt venover” | Đạt. Đọc rõ đường dẫn đến `Activate.ps1` trong venv. | 13,553 s |
| 5 | Thoát venv | “Thoát môi trường ảo để tâm em lên trở lại bình thường” | Đạt. Dùng `deactivate`. | 14,608 s |
| 6 | Dùng Python của venv khi bị chặn Activate | “Mấy chẳng tìm Activate, em muốn dùng và thân trong viên nữa vừa” | Đạt. Gọi trực tiếp Python trong thư mục Scripts. | 13,824 s |
| 7 | Xem đường dẫn Python hiện tại | “đang trỏ vào bác thanh nào, xem đường rất nợ đâu” | Sai cú pháp. Nêu `sys.executable` nhưng đọc sai dấu trong lệnh Python. | 14,547 s |
| 8 | Kiểm tra venv qua hai prefix | “CC-PER-ZIFIC với CC-BC-PER-ZIFIC” | Sai thao tác. Bot hướng dẫn `pip list`. | 31,243 s |
| 9 | Chạy pip bằng đúng Python | “gọi kích chắc chán trùng với trình thông dịch đang dùng” | Sai thao tác. Bot hướng dẫn so sánh `sys.prefix` thay cho `python -m pip`. | 16,217 s |
| 10 | Liệt kê gói và phiên bản | “Cho mình lệnh liệt kê tất cả thư viện đã cài và số phiên bản” | Đạt. Dùng `python -m pip list`. | 13,376 s |
| 11 | Xem vị trí gói Requests | “vị trí thương 1 của gói DQC đã cải” | Sai tên gói. Bot chọn đúng `pip show` và trường Location, nhưng dùng DQC. | 13,057 s |
| 12 | Cài từ requirements.txt | “Có tẹp gì qua mình chấm tiếp tý rồi thì cải cả bộ phụ thuộc” | Bot từ chối sau khi tên tệp bị nghe sai. | 12,248 s |
| 13 | Xuất danh sách gói bằng pip freeze | “xuất dành sách phiên bản của các gói… bằng ký phương lý sĩ” | Bot từ chối sau khi tên lệnh bị nghe sai. | 18,976 s |
| 14 | Cài dự án ở chế độ editable | “Nguồn cái dưới Aneda Tablin để sửa mãng quận rồi dùng ngay” | Bot từ chối sau khi nghe sai từ “editable”. | 12,910 s |
| 15 | Kiểm tra xung đột phụ thuộc | “kiểm tra các phụ thuật đã cài có bị xung đột phiên bàn” | Đạt. Dùng `python -m pip check`. | 17,978 s |
| 16 | Gỡ Requests | “Không dùng DQC nữa thì gỡ khỏi môi trường bằng lệnh gì” | Không có phản hồi âm thanh. xKiro trả HTTP 429. | — |
| 17 | Tạo lại venv trên máy mới | — | Chưa đo sau khi hết hạn mức. | — |
| 18 | Khôi phục pip bằng ensurepip | — | Chưa đo sau khi hết hạn mức. | — |
| 19 | Viết nút bấm Tkinter | — | Chưa đo sau khi hết hạn mức. | — |
| 20 | Giá vàng tại Hà Nội | — | Chưa đo trong CP5. Câu này được từ chối đúng với Whisper base ở CP4. | — |
| 21 | Luộc trứng lòng đào | — | Chưa đo sau khi hết hạn mức. | — |
| 22 | Phép nối trái trong SQL | — | Chưa đo sau khi hết hạn mức. | — |
| 23 | Viết vòng lặp Python | — | Chưa đo sau khi hết hạn mức. | — |

## 3. Tổng hợp

| Chỉ số CP5 | Kết quả |
| --- | ---: |
| Câu đã phát và có bản ghi kiểm thử | 16/23 |
| Câu có phản hồi âm thanh | 15/23 |
| Đúng tài liệu trong các câu trong phạm vi có audio | 8/15 |
| Câu ngoài phạm vi có phép đo voice | 0/5 |
| Lỗi STT làm sai kết quả trong các câu có audio | 6/15 |
| Lỗi diễn đạt cú pháp gây sai kết quả dù đã xác định đúng thao tác | 1/15 |
| Câu có khẳng định vượt nội dung mục đã truy xuất | 1/15 |
| Latency trung bình trên 15 lượt có audio | 15,901 s |
| Latency trung vị trên 15 lượt có audio | 14,547 s |
| Khoảng latency trên 15 lượt có audio | 12,248–31,243 s |

Hai phiên song song ban đầu hết thời gian chờ. Bảng trên dùng các phiên chạy tuần tự.
Ở câu 9, kết quả `True` của phép so sánh prefix chỉ cho biết Python chạy trong một venv.
Phản hồi diễn giải kết quả thành xác nhận đã chọn đúng trình thông dịch cần dùng.
Ba cấu hình và ca từ chối ngoài phạm vi đã đo ở CP4 nằm trong
[`ARCHITECTURE.md`](../ARCHITECTURE.md#4-thí-nghiệm-tuning).

## 4. Phân tích lỗi

- **STT và tên kỹ thuật.** Các từ “Requests”, “requirements.txt” và “pip freeze” bị biến dạng.
  Lỗi làm bot chọn sai tên gói hoặc truy xuất nhầm mục. `STT_PROMPT` bổ sung ngữ cảnh Python
  và PowerShell. VAD 0,55 s giúp giữ câu 7 thành một lượt trong lần chạy CP5.
- **Cách đọc cú pháp.** Câu 7 truy ra đúng `sys.executable`, nhưng phản hồi đổi dấu của ví dụ
  Python khi đọc. Cần giữ nguyên chuỗi lệnh và kiểm tra bản đọc khi bổ sung lệnh có dấu câu.
- **Hạn mức LLM.** Câu 16 đã có transcript STT. Lỗi HTTP 429 xảy ra ở lượt gọi LLM trước khi
  có câu đáp để chuyển sang TTS. Bảy câu sau và video demo chưa được thực hiện.
