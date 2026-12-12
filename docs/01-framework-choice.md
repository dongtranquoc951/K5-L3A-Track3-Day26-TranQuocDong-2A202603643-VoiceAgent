# Vì sao chọn Pipecat

Tiêu chí của lớp: học viên chạy được trong buổi học (≈ 15 phút), dùng ít API key, chỉnh tham số
bằng `.env` và học được kiến trúc voice agent.

| Lựa chọn | Chạy local nhanh | Số key tối thiểu | Tiếng Việt | Đổi provider | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| **Pipecat** (chọn) | Có: `python bot.py` mở UI WebRTC sẵn tại `localhost:7860` | 1 (OpenAI cho cả STT/LLM/TTS) | Có (STT/TTS OpenAI, Deepgram…) | Hàng chục provider, đổi một dòng | Mã nguồn mở, release đều (1.18, 12/2026) |
| LiveKit Agents | Cần LiveKit server/Cloud + token | 1 + tài khoản LiveKit | Có | Nhiều plugin | Mạnh cho production, setup lâu hơn |
| FastRTC (Gradio) | Rất nhanh, STT/TTS local | 1 (chỉ LLM) | STT/TTS local mặc định chủ yếu tiếng Anh | Tự viết | Phiên bản 0.0.x, ít cập nhật |
| OpenAI Realtime (speech-to-speech) | Nhanh | 1 | Có | Khoá vào một nhà cung cấp | Không thấy rõ từng bước STT/LLM/TTS — khó học và khó debug |

## Kiến thức Pipecat cần nắm

- **Frame**: đơn vị dữ liệu chạy trong pipeline (audio, text, lệnh ngắt…).
- **Processor / Service**: STT, LLM, TTS đều là processor nhận frame và phát frame.
- **Pipeline**: danh sách processor theo thứ tự, xem `src/voice_agent/bot.py`.
- **Transport**: đưa âm thanh vào/ra. Starter dùng SmallWebRTC (P2P, không cần server
  trung gian). Muốn gọi điện thoại hoặc phòng họp thì đổi transport, giữ nguyên phần còn lại.
- **Context aggregator**: gom câu người dùng/bot vào lịch sử hội thoại cho LLM.
- **Function calling**: `llm.register_function(...)` + `ToolsSchema` trong `LLMContext`.

Tài liệu: <https://docs.pipecat.ai> · Mã nguồn: <https://github.com/pipecat-ai/pipecat>

Cấu hình mẫu của repo dùng xKiro cho LLM và TTS, cùng Whisper cục bộ cho STT. Có thể chọn
OpenAI cho cả ba bước bằng cách đặt `LLM_PROVIDER`, `STT_PROVIDER`, `TTS_PROVIDER` thành
`openai`, để trống các trường model và đặt `TTS_VOICE=marin`.

## Vì sao không dùng thẳng `pipecat init`

`pipecat init` sinh một `bot.py` chạy được nhưng cấu hình nằm rải trong code. Starter này giữ
nguyên cấu trúc pipeline của template chính thức, và tách thêm:

- `config.py`: mọi tham số qua `.env`, có validate → lỗi cấu hình báo ngay khi khởi động;
- `knowledge.py` + `tools.py`: grounding bằng tool, test được offline;
- test + CI: bảo đảm repo của học viên luôn ở trạng thái chạy được.
