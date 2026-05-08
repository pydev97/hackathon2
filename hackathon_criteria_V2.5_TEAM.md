# HACKATHON 2026 — VÒNG 2

**TIÊU CHÍ CHẤM ĐIỂM**
**RUBRIC YES/NO (TEAM VERSION)**

| | |
|---|---|
| **Phiên bản** | V2.0 |
| **Ngày phát hành** | 2026-05-07 |
| **Áp dụng** | Hackathon 2026 — Vòng 2 (5h live tập trung) |
| **Tổng điểm** | 85đ (75đ chính + 10đ AI Usage thưởng) |
| **Cấu trúc** | 24 câu Yes/No (Section II) + 2 câu thưởng AI Usage (Section III) |
| **Đối tượng** | 12 Teams (Team Version) |

> Source: `hackathon_criteria_V2.5_TEAM.docx` (BGK official, cùng folder).
> Bản markdown này extract text 1-1 từ docx để dev grep / AI parse dễ. Giữ nguyên ngôn từ — KHÔNG chỉnh sửa nội dung. Nếu xung đột → docx là bản chính.

---

## SECTION I — ĐIỀU KIỆN HỢP LỆ + OUTPUT CHO CHẤM BÀI

**Tinh thần**: Live demo cuối buổi present đã verify app chạy + tính năng. Section này chỉ liệt kê output bắt buộc để BGK chấm bài SAU buổi present (cuối tuần). Team không nộp đúng → tự động mất tất cả điểm Section liên quan (vd: thiếu coverage report → 2.4#3 = 0; thiếu repo Git → 0 điểm tổng).

### 1.1 Điều kiện hành chính

| # | Điều kiện | Phương pháp Verify |
|---|---|---|
| 1 | Số thành viên đúng quy định (3 người/team) | Danh sách team đã đăng ký |
| 2 | Tham gia buổi present đúng giờ (online) | Có mặt trong meeting |
| 3 | Repo Git trên GitLab nội bộ (BẮT BUỘC — không chấp nhận GitHub/GitLab.com) — push trước hạn chấm bài | Clone repo thành công trước giờ chấm |

### 1.2 Output bắt buộc cho chấm bài

Output team phải push lên repo trước hạn chấm bài. Thiếu output nào → không chấm được phần điểm liên quan.

| # | Output | Mục đích | Phương pháp Verify |
|---|---|---|---|
| 1 | README.md có Setup section (env vars, ports, dependencies, lệnh chạy) | BGK clone + chạy app | Đọc README, follow setup |
| 2 | docker-compose.yml + Dockerfile | Chạy app bằng 1 lệnh | `docker-compose up` |
| 3 | Coverage report ≥ 50% (HTML/lcov/screenshot trong `docs/coverage/`) | Chấm Section 2.4 Testing | File report hoặc chạy test |
| 4 | Project Report (file đơn giản — 2 phần: AI Usage Process + Lessons Learned) | Chấm Section III AI Usage | Đọc Report |
| 5 | Diagram kiến trúc (PNG/SVG/draw.io trong `docs/architecture.md`) | Chấm Section 2.3 Kiến trúc | Xem diagram + đối chiếu code |

---

## SECTION II — RUBRIC CHẤM ĐIỂM (Yes/No)

Trả lời Yes/No cho từng câu hỏi. Điểm tự tính theo tổng Yes. Cột "Verifier" chỉ rõ AI/Hybrid (xem Phương pháp chấm trong Section IV).

### Tổng quan thang điểm

| Tiêu chí | Tổng điểm | Số câu Yes/No |
|---|---|---|
| 2.1 Tính năng hoàn thiện | 25đ | 6 câu |
| 2.2 Code Quality | 15đ | 4 câu |
| 2.3 Kiến trúc hệ thống | 15đ | 3 câu |
| 2.4 Testing | 8đ | 4 câu |
| 2.5 DevOps / Triển khai | 9đ | 4 câu |
| 2.6 Documentation | 3đ | 3 câu |
| **TỔNG CHÍNH** | **75đ** | **24 câu** |

### 2.1 Tính năng hoàn thiện — 25 điểm

| # | Câu hỏi Yes/No | Yes |
|---|---|---|
| 1 | TẤT CẢ tính năng core trong checklist đề bài (thường 4-5 mục, BTC quy định) đều demo pass — tick đủ N/N? | +8đ |
| 2 | UI page chính (trang chủ + 3 trang core feature, không tính trang admin/data table dài) trên 2 resolution `1366×768` và `1920×1080`: (a) 0 element overlap rõ ràng (button/input/text bị element khác đè lên ≥ 5px), (b) 0 text bị cắt do bị đè (text bị element khác phủ lên gây mất ký tự — KHÔNG tính ellipsis '...' cố ý cắt cuối dòng), (c) không scroll ngang trên page chính (vẫn cho phép scroll ngang trong table widget)? | +4đ |
| 3 | Khi nhập input rỗng/sai format trên 3 form chính (AI tự pick: form đầu tiên trong mỗi entity CRUD chính), app trả response 4xx (400/422), KHÔNG phải 500 Internal Server Error, app không crash sau request? | +4đ |
| 4 | Có ≥ 1 tính năng phụ ngoài checklist core — nằm trong "Yêu cầu chức năng" của đề nhưng không thuộc checklist core (vd: feature nice-to-have, advanced filter, export...)? | +4đ |
| 5 | Response time 3 API thao tác core nặng nhất (search/list-with-filter/dashboard analytics) ≤ 500ms (P95 đo trên localhost với dataset team đã seed ≥ 100 records mỗi entity chính)? | +3đ |
| 6 | Khi gây lỗi, UI hiển thị thông báo lỗi user-friendly (vd: 'Có lỗi xảy ra', 'Email không hợp lệ', 'Vui lòng thử lại'), KHÔNG dump raw error/stack trace của framework? | +2đ |
| | **Tổng** | **25đ** |

### 2.2 Code Quality — 15 điểm

| # | Câu hỏi Yes/No | Yes |
|---|---|---|
| 1 | Folder tách layer rõ ràng (API/Service/Repository/DB hoặc tương đương)? | +4đ |
| 2 | Tên biến/hàm tự mô tả — AI random pick 3 file từ folder business logic (loại trừ generated/migration/config/test fixtures): ≥ 80% identifier (variable + function name) có ≥ 2 từ ý nghĩa (vd: `processOrder` ✅, `calculateSLA` ✅, `proc1` ❌, `x` ❌, `tmp` ❌)? | +5đ |
| 3 | Không duplicate code — chạy `jscpd`/`dupl`/`pylint --duplicate-code` threshold 25 dòng → ≤ 2 violations (loại trừ generated/migration/test fixtures)? | +4đ |
| 4 | Commit history > 10 commits VÀ tỉ lệ commit có message generic ("update", "fix", "wip", "commit", ".", "-", "test", "todo") ≤ 30% tổng commits? | +2đ |
| | **Tổng** | **15đ** |

### 2.3 Kiến trúc hệ thống — 15 điểm

| # | Câu hỏi Yes/No | Yes |
|---|---|---|
| 1 | Có diagram kiến trúc (sơ đồ component / data flow) trong slide hoặc README? | +5đ |
| 2 | Diagram khớp với folder/service thực tế — ≥ 80% component/service tên trên diagram (boxes có label) match với folder hoặc class trong code (case-insensitive, fuzzy match cho synonyms như "User Service" ≡ "users-service/")? | +5đ |
| 3 | Business logic không gọi trực tiếp DB/HTTP — phân tách qua Service/Repository/UseCase hoặc tương đương? | +5đ |
| | **Tổng** | **15đ** |

> **Lưu ý**: Microservice không tự động được cộng điểm — đánh giá dựa trên reasoning + bằng chứng phân tách thực tế.

### 2.4 Testing — 8 điểm

| # | Câu hỏi Yes/No | Yes |
|---|---|---|
| 1 | Có unit test cho ≥ 2 logic được liệt kê trong "Yêu cầu phi chức năng → Unit test" của đề (vd: Đề 5 có "encryption, TOTP, audit log, permission check" → cần test ≥ 2 trong 4). Assertion phải verify business logic thực tế (KHÔNG chấp nhận: `expect(1).toBe(1)`, `expect(true).toBe(true)`, `expect(typeof X).toBe('function')`, `expect(obj).toBeDefined()`)? | +3đ |
| 2 | Toàn bộ test pass (không skip/fail) khi clone repo + chạy lệnh test theo README? | +2đ |
| 3 | Coverage report ≥ 50% | +2đ |
| 4 | Có ≥ 1 integration test (gọi qua API hoặc test 2+ module liên kết) hoặc automation test? | +1đ |
| | **Tổng** | **8đ** |

### 2.5 DevOps / Triển khai — 9 điểm

| # | Câu hỏi Yes/No | Yes |
|---|---|---|
| 1 | `docker-compose up` chạy được app + dependencies (DB/Redis/...) bằng 1 lệnh — không cần config thủ công ngoài `.env`? | +3đ |
| 2 | README có section "Setup" / "Installation" / "Getting Started" liệt kê đủ TẤT CẢ 4 items: (a) env vars cần set (≥ 1 dòng `.env example`), (b) ports app sẽ dùng, (c) dependencies (`npm install` / `pip install` / ...), (d) lệnh chạy app? | +2đ |
| 3 | Có endpoint `/health` (hoặc `/healthz`, `/api/health`, `/api/v1/health`...) — response HTTP 200? | +2đ |
| 4 | Log dùng logger framework (winston/pino/zap/log4j/logback/Python logging) HOẶC log JSON có level — KHÔNG tính `console.log`/`print` thuần? | +2đ |
| | **Tổng** | **9đ** |

### 2.6 Documentation — 3 điểm

| # | Câu hỏi Yes/No | Yes |
|---|---|---|
| 1 | README có hướng dẫn setup và chạy project (BGK follow được, không cần hỏi thêm)? | +1đ |
| 2 | Project Report điền đầy đủ 2 phần (AI Usage Process + Lessons Learned)? | +1đ |
| 3 | Có API doc (Swagger/OpenAPI) hoặc comment giải thích logic phức tạp? | +1đ |
| | **Tổng** | **3đ** |

---

## SECTION III — AI USAGE (ĐIỂM THƯỞNG) — 10 điểm

### Triết lý quan trọng

- AI Usage 10đ là **BONUS THUẦN** — không có quy tắc trừ điểm. Team nào làm tốt được + đã lợi thế hơn rất nhiều rồi.
- Trong 5h hackathon, team không kịp build skill từ đầu (cycle viết → dùng → refactor cần nhiều ngày). Rubric chỉ đo: (a) cách team SỬ DỤNG AI theo quy trình, và (b) bằng chứng team CẢI THIỆN năng suất qua AI.
- Build skill tốt = OUTPUT AI sinh ra có chất lượng cao → đã đo gián tiếp qua 75đ chính (Tính năng/Code Quality/Kiến trúc/Test/DevOps/Doc).
- 100% objective: 2 câu Yes/No đều có cách verify cụ thể, không phụ thuộc cảm nhận.

### Project Report đơn giản hóa

Project Report rút gọn xuống còn 2 phần (team trình bày từ file này luôn trong buổi present):

| Phần Report | Nội dung |
|---|---|
| **A. AI Usage Process** | Mô tả cách team dùng AI: tool/model nào, workflow tổ chức ra sao (vd: ai làm prompt, ai review code AI sinh, ai integrate). Liên kết với câu 1 Rubric AI Usage. |
| **B. Lessons Learned / Productivity Improvement** | Bài học rút ra: AI giúp được gì, AI sai chỗ nào, productivity cải thiện như thế nào. Đính kèm prompt history (file/screenshot/git log) — liên kết với câu 2 Rubric AI Usage. |

### Rubric chấm điểm — 2 câu Yes/No (mỗi câu 5đ)

| # | Câu hỏi Yes/No | Đo | Yes |
|---|---|---|---|
| 1 | Có ≥ 1 artifact mô tả AI Usage Process của team trong dự án (cách team dùng AI) — bất kể ngôn ngữ (EN/VN/JP). Chấp nhận: Project Report Phần A, HOẶC file config AI tool (`CLAUDE.md`, `.cursorrules`, `AGENTS.md`, `.github/copilot-instructions.md`, `.aider.conf.yml`, `.clinerules`, `.windsurfrules`), HOẶC `docs/ai-workflow.md`, HOẶC screenshot/export conversation thực tế lưu trong repo. | Có quy trình | +5đ |
| 2 | Có CẢ 2 bằng chứng AI usage: (a) Git log có ≥ 30% commits AI-related — prefix `[AI]`/`[Generated]`/`[AI-pair]` HOẶC co-author Claude/Cursor/Aider/Copilot/GPT (chứng minh team thực sự dùng AI khi commit code, không chỉ vài commit lẻ); VÀ (b) Project Report Phần B có ≥ 1 lesson learned cụ thể với 3 yếu tố: (1) AI giúp gì cụ thể, (2) AI sai chỗ nào cụ thể, (3) productivity metric (vd: 'CRUD endpoint từ 2h xuống 30 phút'). KHÔNG chấp nhận generic, ví dụ: 'AI giúp ích nhiều, tiết kiệm thời gian'. | Có lưu vết + bài học | +5đ |
| | **Tổng** | | **10đ** |

### Lưu ý cho BGK

- Chấm 2 câu Yes/No theo đúng tiêu chí số lượng. KHÔNG đánh giá "chất lượng/specific cho đề" — đã có cơ chế phạt tự nhiên: artifact generic → AI sinh code generic → mất điểm Section II.
- Không bias công cụ AI: chấp nhận tất cả tool (Claude Code, Cursor, Aider, Cline, Windsurf, Copilot, OpenHands, Devin, ChatGPT web, Codeium, Tabnine, v0, bolt.new, Replit Agent...).
- Không bias ngôn ngữ: artifact viết EN/VN/JP đều được chấp nhận.
- Khi phân vân Yes/No, mặc định trả lời No (nguyên tắc bằng chứng — quyết định của BGK).

---

## SECTION IV — TỔNG HỢP

| Hạng mục | Điểm tối đa | Ghi chú |
|---|---|---|
| 2.1 Tính năng hoàn thiện | 25đ | 6 câu Yes/No (3 AI, 3 Hybrid) |
| 2.2 Code Quality | 15đ | 4 câu Yes/No (4 AI) |
| 2.3 Kiến trúc hệ thống | 15đ | 3 câu Yes/No (2 AI, 1 Hybrid) |
| 2.4 Testing | 8đ | 4 câu Yes/No (4 AI) |
| 2.5 DevOps / Triển khai | 9đ | 4 câu Yes/No (4 AI) |
| 2.6 Documentation | 3đ | 3 câu Yes/No (3 AI) |
| **TỔNG CHÍNH (Section II)** | **75đ** | **24 câu Yes/No** |
| Thưởng AI Usage (Section III) | +0/5/10đ | 2 câu Yes/No × 5đ (1 Hybrid + 1 AI) — BONUS THUẦN, không trừ điểm |
| **ĐIỂM TỐI ĐA** | **85đ** | Thưởng AI Usage cộng độc lập với điểm chính |

---

## SECTION V — CHUẨN BỊ TRƯỚC HẠN CHẤM BÀI

### Output bắt buộc team phải push lên repo

| # | Artifact | Tiêu chí áp dụng |
|---|---|---|
| 1 | `README.md` đầy đủ Setup section | 2.5#2, 2.6#1, Section I |
| 2 | `docker-compose.yml` + `Dockerfile` | 2.5#1, Section I |
| 3 | `/health` endpoint | 2.5#3 |
| 4 | Coverage report (HTML/lcov/screenshot) trong `docs/coverage/` ≥ 50% | 2.4#3, Section I |
| 5 | Diagram kiến trúc (PNG/SVG/draw.io) trong `docs/architecture.md` | 2.3#1, Section I |
| 6 | Project Report đơn giản (2 phần: AI Usage Process + Lessons Learned) | 2.6#2, Section I, III |
| 7 | Artifact AI Usage (chọn ≥ 1 nếu muốn đạt thưởng): `CLAUDE.md` / `.cursorrules` / `docs/ai-workflow.md` / screenshot conversation | Section III #1 |
| 8 | Prompt history ≥ 5 lần (chọn ≥ 1 nếu muốn đạt thưởng): file `prompts/`, screenshot, hoặc git log AI commits | Section III #2 |

> **Output khuyến nghị** (để đạt AI Usage thưởng): xem Section III — chuẩn bị artifact cho 2 câu Yes/No.

---

## Lưu ý cuối

- Bộ tiêu chí dành riêng cho Vòng 2 (5h live tập trung) — tập trung vào Tính năng + Code Quality; DevOps và Testing đặt ngưỡng phù hợp với giới hạn thời gian.
- AI Usage 10đ là BONUS THUẦN — không có quy tắc trừ điểm. Trong 5h hackathon, team không kịp build skill từ đầu, rubric chỉ đo cách dùng AI + lưu vết.
- Build skill tốt = AI sinh được output chất lượng → đã đo gián tiếp qua 75đ chính.
- GitLab nội bộ là platform BẮT BUỘC — không chấp nhận GitHub/GitLab.com.
- Live demo cuối buổi present đã verify app chạy + tính năng. Section I chỉ liệt kê output bắt buộc cho chấm bài cuối tuần.
- Mô hình chấm hybrid: AI Verifier 80,8% câu, Hybrid 19,2%, Human BGK confirm + chốt điểm cuối.
- **QUYẾT ĐỊNH CUỐI là của BGK — KHÔNG PHÚC KHẢO dưới mọi hình thức**. Trách nhiệm fairness thuộc Human BGK qua Bước 3 (review TOÀN BỘ output AI + re-verify câu yếu).
- Điểm 0 = không có output. Điểm -1 = output sai lệch nghiêm trọng gây hiểu nhầm BGK.
- Khi BGK phân vân Yes/No, mặc định trả lời No (nguyên tắc bằng chứng — team phải show được).
- Không bias công cụ AI: chấp nhận mọi AI tool (có/không có file config) miễn là team chứng minh được workflow qua artifact đa dạng.
- Không bias ngôn ngữ: artifact viết EN/VN/JP đều được chấp nhận.
