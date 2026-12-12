# Kiến trúc Trợ lý Python PowerShell

## 1. Luồng xử lý

Trợ lý hỗ trợ người mới tạo, kiểm tra và sử dụng môi trường Python trên Windows PowerShell.
Phạm vi gồm `venv`, cài gói bằng `pip`, kiểm tra phụ thuộc và chuyển dự án sang máy khác.

```mermaid
flowchart LR
    Mic["Micro trình duyệt"] --> RTC["SmallWebRTC"]
    RTC --> STT["Whisper cục bộ"]
    RTC --> VAD["Silero VAD"]
    VAD --> STT
    STT --> Turn["Gom lượt người nói"]
    Turn --> LLM["Qwen qua xKiro"]
    LLM <-->|search_knowledge| KB["FAQ Python và pip"]
    LLM --> TTS["xKiro Voice"]
    TTS --> PCM["MP3 thành PCM mono"]
    PCM --> Speaker["WebRTC đến loa trình duyệt"]
    Turn --> Log["Transcript JSONL"]
    LLM --> Log
```

Silero phát hiện đoạn người dùng đang nói. Whisper nhận dạng đoạn âm thanh, còn bộ gom lượt
Pipecat quyết định khi nào chuyển văn bản sang LLM. Sau khi LLM truy xuất FAQ và sinh phản hồi,
xKiro Voice trả MP3. Adapter giải mã thành PCM 24 kHz mono để transport phát ra trình duyệt.

## 2. Thành phần và cấu hình chốt

| Thành phần | Cấu hình | Lý do chọn |
| --- | --- | --- |
| STT | Faster Whisper `base` đa ngôn ngữ trên CPU, INT8, `AGENT_LANGUAGE=vi` | Đạt nhiều câu đúng nhất trong CP4. `STT_PROMPT` gợi ý thuật ngữ kỹ thuật. |
| LLM | xKiro `qwen/qwen3.7-flash:free`, temperature 0.3, tối đa 300 token | Model được chọn cho lab, nhận gọi hàm qua Chat Completions. |
| TTS | `xkiro-voice`, `standard-female-vietnamese`, tốc độ 1.0 | Dùng key xKiro hiện có, phát giọng tiếng Việt qua WebRTC. |
| Turn-taking | Silero, confidence 0.7, khoảng im lặng 0.55 s, cho phép ngắt lời | Tăng khoảng im lặng cho CP5 sau khi phát hiện câu dài bị tách lượt ở CP4. |
| Knowledge base | 18 mục, `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Mỗi mục mô tả một thao tác. Nguồn Python và pip được ghi trong FAQ. |

## 3. Grounding và dữ liệu phiên

System prompt yêu cầu gọi `search_knowledge` trước khi trả lời câu hỏi kiến thức và chỉ dùng
nội dung tool trả về. Tool bỏ dấu tiếng Việt, so khớp unigram và bigram có trọng số IDF,
ưu tiên tiêu đề rồi áp ngưỡng điểm. Khi không có mục vượt ngưỡng, tool trả `found=false` và
prompt yêu cầu từ chối. Việc tuân thủ prompt được kiểm tra trên kết quả từng lượt.

Trong lượt đo CP4, một số lời gọi tool của xKiro có tiền tố định dạng `<value#…>` trước câu hỏi.
Adapter tool loại tiền tố này trước truy xuất để ký tự định dạng không làm lệch điểm.

Luồng gửi cho xKiro văn bản đã nhận dạng và trích đoạn FAQ cần thiết để trả lời. Tệp
`logs/transcript-*.jsonl` ghi văn bản các lượt, thời điểm và cờ ngắt lời. Khoá nằm trong
`.env`. WAV đầu vào và log thử nghiệm nằm dưới `logs/` và được Git bỏ qua.

## 4. Thí nghiệm tuning

CP1 dùng FAQ gốc với Whisper small, Qwen và xKiro Voice. Phát năm câu qua micro ảo của Edge.
Bốn lượt có phản hồi âm thanh, trung bình 23,982 s trên bốn lượt đó. Một lượt hết thời gian
chờ. Ba ví dụ nghe sai gồm “Voxy Egan”
thay cho “voice agent”, “si từ dít” thay cho “STT” và “Vất” thay cho “VAD”.

CP4 dùng các câu 4, 7, 15, 18 và 20 trong `eval/questions.json`. Mọi cấu hình nhận cùng
WAV tiếng Việt, giữ nguyên LLM, TTS, VAD 0,2 s, retrieval và gợi ý từ vựng. Độ trễ được đo tại
trình duyệt từ mẫu cuối của lời hỏi đến lúc audio bot vượt ngưỡng RMS trên track WebRTC.

| Whisper | Lượt có audio | Đúng theo yêu cầu | Latency trung bình | Câu bị tách lượt | Bot bị ngắt |
| --- | ---: | ---: | ---: | ---: | ---: |
| small | 5/5 | 3/5 | 30,787 s | 1 | 0 |
| base | 5/5 | 4/5 | 18,982 s | 2 | 0 |
| tiny | 5/5 | 1/5 | 10,152 s | 1 | 0 |

Điểm đúng tính theo ý nghĩa thao tác cần thực hiện và câu từ chối ngoài phạm vi. Một câu bị
tách lượt khi WAV tạo nhiều hơn một thông điệp người dùng trong transcript. Cột bot bị ngắt
đếm các câu có cờ `interrupted`; phép đo CP4 phát từng câu theo thứ tự, sau khi audio trước đã dừng.

`base` trả lời đúng câu 4, 7, 15 và 20. Câu 18 bị nhận dạng sai cụm “No module named pip” và
bot hướng dẫn thoát venv. `small` cũng sai câu 18 và đọc nhầm phần đầu lệnh kích hoạt ở câu 4.
`tiny` trả lời đúng câu 15, còn các câu khác bị từ chối hoặc hỏi lại. Chọn `base` vì có tỷ lệ
đúng cao nhất trong bộ năm câu này, đồng thời thấp hơn `small` 11,805 s trung bình.

Transcript ba phiên theo thứ tự `small`, `base`, `tiny` là `30571466`, `2a775989`, `180ef5ca`.
Trước CP5, tăng VAD lên 0,55 s để giữ các câu có khoảng ngừng, chỉnh persona để đọc rõ ký tự
của lệnh PowerShell và xử lý tiền tố định dạng trong tham số tool. CP5 chạy tuần tự sau khi
hai phiên song song ban đầu khiến CPU chậm và hết thời gian chờ audio.

## 5. Tình huống lỗi

| Tình huống | Hành vi thiết kế | Bằng chứng |
| --- | --- | --- |
| Không tìm thấy mục phù hợp | Từ chối và gợi ý hỏi chủ đề khác | Kiểm tra retrieval và đối chiếu transcript. |
| Câu mơ hồ hoặc nghe sai | Hỏi lại bằng một câu ngắn | Hai lượt CP1 hỏi lại khi thuật ngữ bị nhận dạng sai. |
| Người dùng ngắt lời | VAD kích hoạt lượt mới và yêu cầu pipeline ngắt audio đang phát | Chưa có phép đo ngắt lời có chủ đích. |
| Provider từ chối | `check --online` báo lỗi xác thực, TTS phát error frame theo mã HTTP | Xác thực xKiro thành công. Kiểm thử HTTP 401 mô phỏng. CP5 ghi nhận LLM trả HTTP 429 ở câu 16. |
| Im lặng | Chờ lượt thoại tiếp theo | Quan sát trong quá trình phát lại từng câu. |

## 6. Tái lập

Môi trường đo dùng Windows, AMD Ryzen 5 5500U, Python 3.11.9, Pipecat 1.18.0 và Edge SmallWebRTC. WAV câu hỏi
được tổng hợp bằng giọng `confident-male-vietnamese` và phát vào audio track như đầu vào
micro. Mốc đo ghi trên đồng hồ `performance.now()` của một trang trình duyệt. Thời gian tải
model và lời chào khởi động phiên nằm ngoài phép đo từng câu.

```powershell
voice-agent check --online
voice-agent eval
voice-agent run
```

Để chạy lại phép so sánh CP4, dùng `VAD_STOP_SECS=0.2` và đặt `STT_MODEL` lần lượt thành
`small`, `base`, `tiny`. Khởi động lại agent giữa các cấu hình và so khớp năm câu đã nêu
ở mục 4 với transcript theo phiên.
