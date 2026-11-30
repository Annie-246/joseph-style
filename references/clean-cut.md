# Clean first cut (bản dựng thô sạch) — required before any graphics

## Brief (user's words, locked 2026-11-10)
> Nhiệm vụ của bạn là tạo ra một bản dựng thô (first cut) gọn gàng và tự nhiên từ video gốc (raw footage).
>
> Hãy phân tích kỹ toàn bộ video và loại bỏ những đoạn quay hỏng, lỗi khi nói, các khoảng dừng không cần thiết, những đoạn im lặng quá dài, câu từ bị lặp, các từ đệm vô nghĩa, những lần nói vấp hoặc bắt đầu câu rồi nói lại, cũng như những phần không đóng góp vào nội dung chính của video.
>
> Giữ lại những đoạn thể hiện tốt nhất, đồng thời đảm bảo mạch nói tự nhiên, cá tính, ngữ cảnh và ý nghĩa mà người nói muốn truyền tải không bị thay đổi.
>
> Không cố gắng làm cho video ngắn hơn bằng cách loại bỏ những khoảng dừng tự nhiên hoặc những khoảnh khắc ngắt nghỉ có chủ đích để nhấn mạnh nội dung.
>
> Mục tiêu của bạn là cắt bỏ những phần thừa nhưng vẫn giữ nguyên toàn bộ nội dung quan trọng, tạo ra một bản dựng thô súc tích, liền mạch, dễ theo dõi và sẵn sàng cho các bước biên tập tiếp theo.

## Procedure (what went wrong on the first Topview cut, and the fix)

### 1. Transcribe twice
- **Pass A (clean):** faster-whisper medium with a vocabulary prompt. Use it for caption text.
- **Pass B (verbatim):** `condition_on_previous_text=False` and a prompt seeded with disfluencies ("Ừm, à, ờ, ok rồi, nói lại.").
  - Pass A swallows false starts. On the first Topview cut it merged "nhưng mà mới đây á, ok rồi, nhưng mà mới đây thì…" into a single sentence.
  - Diff A against B. Any words present only in B are candidates for cutting.

### 2. Find unworded speech
- Compute 20 ms RMS. Find voiced runs (≥ 80 ms above the noise floor + 8 dB) that no word covers. These are mumbles, fillers or swallowed retakes.
- Re-transcribe each such region on its own, padded by 0.5 s.

### 3. Compare against the script
- Align the transcript to the script sentence by sentence.
- When a sentence appears twice, or a sentence starts and then stops, keep the **last complete, clean take**.
- Cut from the end of the previous good word to the start of the retake.

### 4. Remove (each cut logged with a reason)
- Flubs and false starts ("…á, ok rồi", a half sentence then silence)
- Repeated phrases
- Pure fillers when isolated by pauses (ờ, à, ừm, "ok rồi" spoken to oneself)
- Dead air longer than 0.7 s
- Off-topic asides
- Long mid-word hesitations (e.g. "2 … .0" stretched over 2 s). Cut the dead part only.

### 5. Keep
- Natural pauses. Sentence boundaries keep ≈ 0.25–0.40 s.
- Emphatic pauses before a punch word keep up to 0.6 s.
- Colloquial particles that carry personality (nhá, ạ, luôn, đúng không) and emphatic repeats ("rất rất là").
- Do NOT shorten every pause to 0.16 s. That was the first cut's mistake, and it made the speech sound rushed.

### 6. Cut-point hygiene
- Snap each in/out point to an energy minimum within ±60 ms.
- Never clip a word onset: start ≥ 40 ms before the onset.
- Never clip a word tail: end ≥ 60 ms after the word end.
- Apply 10 ms audio fades on every edit.

### 7. Verify before graphics
- Re-transcribe the cut audio (verbatim pass). It must read as the script with no stutters, doubled words or orphan syllables.
- Listen-proxy check: print each cut boundary with ±0.3 s of words on each side.
- Write `work/cut_log.md` with one line per cut: source in/out, removed words, reason.
