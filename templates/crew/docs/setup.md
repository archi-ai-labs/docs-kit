# setup — dựng, chỉnh ngưỡng, nâng cấp

## Những gì `/docs-kit:crew-init` đã đặt vào repo

| Chỗ | Thứ |
|---|---|
| `.docs-kit.json` → `crew` | config: lệnh test/typecheck, nhánh, resources, ngưỡng |
| `scripts/crew` | CLI: `new` · `done` · `executor` · `lock` · `status` · `report` · `name` · `role` |
| `.claude/crew/*.md` | bảy tệp luật vận hành (thư mục này) |
| `.claude/commands/*.md` | bảy tệp: sáu vai + thủ tục `release` |
| `docs/92_audit/reports/` | báo cáo tuần và kế hoạch tháng của navigator — sinh khi dùng, có commit |
| `CLAUDE.md` | một đoạn tóm tắt giữa marker `docs-kit:crew` (nếu bạn đồng ý chèn) |
| `../<repo>-crew/` | trạng thái runtime — tự sinh khi dùng, không commit |

Vắng key `crew` trong `.docs-kit.json` là tầng này TẮT: hook im lặng, CLI từ
chối lịch sự, không gì đổi hình dạng. Đó cũng là cách tắt nhanh nhất.

## Config mẫu

```json
"crew": {
  "test_cmd": "npm test",
  "typecheck_cmd": "npx tsc --noEmit",
  "dev_branch": "main",
  "prod_branch": "production",
  "copy": ["node_modules", ".env", "harness"],
  "link": ["vendor-cache"],
  "setup_cmd": "",
  "roles_absent": [],
  "resources": { "e2e-harness": { "patterns": ["playwright", "docker compose"] } },
  "enforce": false
}
```

Khối trên là câu trả lời mẫu cho các câu crew-init hỏi, không phải giá trị mặc
định. Các núm chỉnh (knob) `reader_cap`, `wait_budget_min`, `draw_tools` và
`resetup_when` cố ý vắng mặt, vì khoá nào có mặt thì luôn thắng giá trị mặc định
của kit. Một núm ghi đúng bằng mặc định sẽ chặn mọi lần kit chỉnh lại nó về sau.
Chỉ thêm núm khi mục "Chỉnh ngưỡng theo số đo" bên dưới cho ra một con số khác.
Bảng giá trị khi vắng mặt nằm ở EXECUTION §9, và `/docs-kit:crew-update` đề nghị
xoá những núm đang ghi đúng bằng mặc định.

## Tên ngắn cho title phiên

Mọi title phiên mở đầu bằng tên thư mục repo. Repo có tên thư mục dài hơn 10 ký
tự thì crew-init hỏi một tên ngắn, ví dụ `"LWF"` cho `long-wave-finder`, và ghi
vào `crew.title_name`; repo dựng trước 0.46.0 được crew-update hỏi một lần. Khoá
chỉ đổi title phiên, còn đường dẫn cây `<repo>-e<k>`, thư mục `<repo>-crew` và
tên nhóm sidebar vẫn theo tên thư mục, nên nhóm đã có không phải đổi tên.

Giá trị hợp lệ dài 1–10 ký tự, nằm trên một dòng, không chứa dấu `·` và không có
khoảng trắng ở hai đầu. Tên thư mục cũng hợp lệ, và đó là cách ghi lựa chọn "giữ
tên dài" để crew-update không hỏi lại. Giá trị khác thì `crew` dùng lại tên thư
mục và in `[name:title_name]`. Đổi khoá bằng tay xong thì đổi title các phiên
đang mở theo `scripts/crew name … --want`; phiên nào bị bỏ sót thì hook
title-nag nhắc ở lượt kế tiếp của phiên đó.

## Hai luật cho phần cấp phát executor

- `link` chỉ dành cho thứ **chỉ-đọc**; thứ gì phiếu có sửa thì `copy`, còn
  repo lồng có sửa thì mở phiếu ở crew của chính repo đó (`worktrees.md`).
- Sản phẩm phụ của `setup_cmd` phải rơi vào vùng gitignored hoặc vào thư mục
  đã `copy`, vì `crew done` chỉ nhận ra những gì nó tự đắp vào — một tệp lạ
  chưa commit sẽ giữ executor lại trên nhánh và được nêu đích danh.

## `origin/HEAD` chỉ tồn tại trên máy này

`dev_branch` là nơi mọi phiếu đổ về, nhưng các công cụ ngoài crew lấy nhánh gốc
từ ref `refs/remotes/origin/HEAD`. Khi clone, git đặt ref này theo nhánh mặc
định (default branch) trên GitHub, và nhánh đó thường là `prod_branch`. Hậu quả
là màn diff của Claude Code hiện toàn bộ việc chưa release, còn dòng "Main
branch" nạp vào đầu mỗi phiên lại gợi ý mở PR vào nhánh không nhận commit trực
tiếp.

Lệnh sửa chỉ có một dòng và chạy ở cây chính:

```
git remote set-head origin <dev_branch>
```

| Điều cần biết | Hệ quả |
|---|---|
| Ref nằm trong thư mục git mà mọi worktree dùng chung | chạy một lần là đủ cho cả pool |
| Ref chỉ tồn tại trên máy này | clone mới hoặc `git remote set-head origin -a` đưa nó về nhánh mặc định trên GitHub |
| Git từ bản 2.48 có khoá `remote.origin.followRemoteHEAD` | khoá này đặt là `always` thì mỗi lần `git fetch` sẽ đặt lại ref |
| Nhánh mặc định trên GitHub không đổi | `gh pr create` không kèm `--base` vẫn nhắm vào nhánh đó |
| `set-head` từ chối nhánh chưa có trên remote | nhánh dev phải được push trước |

`crew status` in hàng `default` trong khối `main tree:` khi ref này lệch khỏi
`dev_branch` hoặc chưa được đặt, và hàng đó ghi sẵn lệnh sửa. Board không tự chạy
lệnh, vì đổi một ref mà mọi công cụ cùng đọc là quyết định của người dùng, nên
`crew-init` và `crew-update` hỏi trước khi chạy.

Muốn sửa tận gốc cho mọi bản clone thì đổi nhánh mặc định trên GitHub sang
`dev_branch`. Đây là cài đặt dùng chung của repo và CI cũng đọc nó, nên kit không
đụng tới mà để chủ repo tự quyết.

## Khi nào bật `enforce`

`enforce: true` biến lời nhắc của explain-gate thành deny thật, chỉ cho repo
này. Bật khi đủ hai điều kiện, đúng thứ tự đó: bộ test của kit đã chứng minh
hook đỏ-đúng-lý-do trên ca hỏng đã biết, và log cho thấy lời nhắc đang bị lờ.
Quyền chặn mua bằng số liệu, không mua bằng niềm tin. Resource-guard không có
đường enforce — giới hạn của nó nằm trong `resources.md`.

## Nhịp báo cáo không phải một ngưỡng

Không có khoá config nào cho nhịp của navigator, và đó là chủ đích. Tuần là nhịp
của cột `## Now` theo định nghĩa, còn "đến hạn hay chưa" thì suy ra từ việc thật:
bảng chỉ đòi một báo cáo khi cửa sổ có ít nhất một phiếu hạ cánh, và tuần không
có gì thì in `report : none due`. Mỗi khoá config là một chỗ điền sai lặng lẽ,
nên chỉ thêm khi có số đo đòi.

## Chỉnh ngưỡng theo số đo của chính repo

- `wait_budget_min` (mặc định 30): sau ~5 phiếu nặng, đọc
  `../<repo>-crew/log.tsv` — cột cuối của các dòng `ACQUIRE` là số giây từng
  phiếu phải chờ. Ngưỡng đúng là mức bạn thấy xót thời gian.
- `reader_cap` (mặc định 4): đổi theo số người thật sự đọc kết quả.
- Luật chẻ phiếu không có ngưỡng số tệp. Các mốc độ khó 0–1 · 2 · ≥ 3 ở mục
  «Chẻ phiếu theo độ khó» của `tickets.md` chỉ dời khi chủ repo duyệt kèm số đo
  của ít nhất một tháng. Các dòng `SIZE` trong log (`declared=` với `actual=`)
  chỉ cho biết planner ước lượng số tệp đúng tới đâu.

## Nâng cấp

Bản mới của docs-kit có thể đổi `scripts/crew` và các template ở đây. Hai
bước, không hơn:

```
claude plugin update docs-kit@archi-ai-labs
/docs-kit:crew-update
```

Lệnh sau chép tệp và không hỏi lại phần cấu hình. Nó phân biệt được tệp nào
là của chính nó nhờ sổ sha256 ở `.claude/crew/.stamp`: tệp bạn chưa đụng tới
thì thay thẳng, tệp bạn đã sửa thì đặt bản mới cạnh dưới tên `.new` để bạn tự
trộn. Không bao giờ ghi đè chỉnh sửa cục bộ. Đoạn crew trong `CLAUDE.md` thì nó
hỏi trước, rồi mới thay phần nằm giữa hai marker.

Repo được stamp trước khi có sổ thì lần chạy đầu vẫn ra `.new` một lượt, và
chính lần đó sinh ra sổ.
