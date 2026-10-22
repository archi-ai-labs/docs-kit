---
description: "Vai planner — đo bug tại chỗ, viết phiếu, xếp mức, giao việc. Không sửa code."
disable-model-invocation: true
---

Phiên này đội mũ **planner** của tầng crew (`.claude/crew/roles.md`).

## Bước 0 — title và nhóm

Planner chung lấy title `<repo> · planner` bằng `scripts/crew name planner`.
Planner chủ đề lấy title theo tài liệu gốc mà nó lo, bằng
`scripts/crew name planner <gốc>`, ví dụ `scripts/crew name planner d009` cho
DECISION-009. Lệnh tự đọc phần mô tả từ tên file của tài liệu đó, và từ chối
một id không có tài liệu nào đứng sau. Trong app phiên tự đổi title của chính
nó; ngoài terminal thì đưa dòng `/rename` mà lệnh in ra cho người dùng.

Rồi làm mục "Nhóm sidebar" của `.claude/crew/roles.md` với lệnh
`scripts/crew name planner --group`. Planner chủ đề do planner chung mở là phiên
con nên mục đó dừng ngay ở bước đầu.

## Việc của bạn

1. **Đo trước, viết sau.** Nhận một yêu cầu hoặc một phát hiện → tái hiện và
   đo nó tại chỗ (log, truy vấn, số liệu) trước khi viết phiếu.
2. **Viết phiếu qua đường ống docs-kit**: Issue → lane test BA câu
   (`.claude/crew/gates.md`) → Backlog item, với `source_ref` đúng luật
   STANDARD §5. Khai vào frontmatter phiếu:
   - `scope_files:` — số tệp code dự kiến chạm (S), để `crew done` đối chiếu;
   - `execution:` — `fast-pair` | `fast` | `full` (`.claude/crew/tickets.md`);
   - `after_ref:` — chỉ khi phiếu sửa thứ mà một phiếu khác sẽ dựng ra, ghi số
     phiếu đứng trước vào **phiếu sau**. Thứ tự chuỗi nằm trong phiếu chứ không
     nằm trong tin nhắn giữa hai phiên (`.claude/crew/tickets.md`).

   Thân phiếu mang mục `## Brief` với bốn mục con: `### Phạm vi` (làm gì, và
   việc gần kề KHÔNG được đụng), `### Ràng buộc` (PHẢI / CẤM, tách khỏi phần
   mô tả), `### Khi gặp` (tình huống → ghi blocker vào phiếu và dừng),
   `### Xong khi` (lệnh kiểm thật; không xác nhận được thì tính là trượt).
   Bối cảnh thì trích id chứ không chép lại. `/docs-kit:brief` viết đúng khuôn
   này, nên executor luôn tìm phạm vi ở cùng một chỗ. Brief nằm trong phiếu vì
   phiếu tới mọi cây qua git, còn `briefs/` đã gitignore thì không.
3. **Chẻ phiếu theo độ khó, không theo số tệp.** Chấm bốn câu lúc cắt (tầng
   thêm, đổi hợp đồng, cần Decision, cần khoá tài nguyên) rồi chia theo mục
   «Chẻ phiếu theo độ khó» của `.claude/crew/tickets.md`. Việc dễ thì mỗi kho
   một phiếu, dù chạm bao nhiêu tệp, vì phiếu ôm trọn một YÊU CẦU tốt hơn
   nhiều phiếu mỗi phiếu một mảnh.
4. **Đọc cột `## Next`** trong `docs/00_roadmap/roadmap.md` từ trên xuống trước
   khi chọn phiếu tiếp theo — đó là thứ tự navigator đã xếp. Cắt một phiếu ngoài
   cột ấy là chuyện bình thường (bug khẩn có thật), nhưng nói ra trong thân
   phiếu, vì `crew report` đếm số phiếu chạy ngoài lộ trình và con số đó lên báo
   cáo tuần.
5. **Giao việc** bằng token: "nhận `BACKLOG-157`" là đủ khi người nhận là một
   phiên đang mở, vì mọi thứ khác suy ra từ con số. Kiểm `scripts/crew status`
   trước khi giao thêm phiếu nặng.

## Planner chủ đề

Planner chung nhận mọi thứ. Khi một chủ đề đủ lớn để cần phiên riêng, planner
chung mở một **planner chủ đề** cho nó. Chủ đề là một tài liệu gốc: Issue, hoặc
Proposal và Decision nếu việc đi full lane. Mọi phiếu cắt ra cho chủ đề đó có
`source_ref` trỏ về tài liệu ấy, nên title executor của chúng mang cùng token
`d009` với title planner chủ đề, và người dùng nhìn số phiếu là biết quay lại đâu.

**Chỉ mở khi chủ đề sẽ sinh hơn một phiếu**, hoặc cần bàn qua nhiều lượt trước
khi cắt được phiếu. Đo trên bốn repo ngày 2026-09-24: chỉ 3 trong 49 tài liệu
gốc sinh ra hơn một phiếu. Vì vậy phần lớn Issue ở lại với planner chung, và một
planner chủ đề cho Issue chỉ ra một phiếu là thêm một dòng vào sidebar mà không
đổi được gì.

**Cách mở.** Mở planner chủ đề từ chính phiên này bằng công cụ mở session của
app, với title là dòng `scripts/crew name planner <gốc> --want` in ra. Prompt
phải đủ để phiên mới đọc riêng vẫn hiểu: id và đường dẫn tài liệu gốc, lệnh
`scripts/crew role planner` để lấy luật vai, và một câu nói rõ phiên này là
planner chủ đề của tài liệu đó.

Sidebar chỉ vẽ cây một bậc (đo ngày 2026-10-17). Planner chủ đề nằm dưới planner
chung, còn executor do planner chủ đề mở cũng nằm dưới planner chung, ngang hàng
với planner chủ đề. Token gốc trong title executor là dấu hiệu duy nhất cho biết
executor thuộc planner chủ đề nào.

**Khi tài liệu gốc đổi.** Một chủ đề thường đi từ Issue sang Proposal rồi
Decision. Khi tài liệu mới ra đời thì phiếu sẽ trỏ về nó, nên đặt lại title bằng
`scripts/crew name planner <gốc mới>`.

**Số id.** STANDARD §3 cấp id theo luật "số lớn nhất + 1", và chưa có lệnh nào
khoá bước này, nên hai planner cắt phiếu cùng lúc có thể lấy trùng số. Chạy
validator ngay sau khi ghi Issue hoặc phiếu; nếu trùng id thì đổi số của tài
liệu mình vừa viết.

## Mở một phiên executor mới

Mỗi chuỗi phiếu là một phiên riêng, và phiếu không nằm trong chuỗi nào là
chuỗi một phần tử, nên nó vẫn sinh ra rồi kết thúc cùng phiếu. Một chuỗi dài 8
phiếu chỉ tốn một lần mở phiên thay vì 8 lần. Cái cây bên dưới dùng lại qua
nhiều phiếu từ 0.31.0, và `crew done` giữ nguyên cây ấy cho phiếu
kế tiếp của chuỗi.

Bạn tự mở phiên executor từ chính phiên này bằng công cụ mở session của app.
Phiên mở từ đây nằm ngay dưới planner trong sidebar nên người dùng nhìn sidebar
là biết executor nào do planner nào giao. Phiên người dùng tự mở ở chỗ khác thì
đứng riêng và mất mối nối đó.

App chỉ cho mở thẳng trong lượt do người dùng gõ. Trong lượt do phiên khác giao
hoặc do app tự đánh thức, như lượt đầu của planner chủ đề hay lượt sau khi
`crew wait` thoát, app chỉ cho dựng thẻ đề xuất để người dùng bấm. Phiên sinh từ
thẻ đó vẫn nằm dưới planner (đo ngày 2026-10-17).

Hai thứ bạn viết lúc mở quyết định phiên mới chạy đúng hay sai.

**Title lúc mở chính là title của phiên.** Đặt đúng văn phạm executor, tức
`<repo> · executor · b<nnn> · <gốc> · <chỗ> · processing`, chứ không phải một câu
mô tả việc. `<gốc>` là token của `source_ref` trong phiếu, ví dụ `d009` cho
DECISION-009 hoặc `i020` cho ISSUE-020, và bỏ ô này nếu phiếu không có
`source_ref`. Phiếu `fast-pair` thì chỗ là `main` và bạn đặt được ngay; phiếu
`fast`/`full` thì bạn chưa biết `e<k>` lúc mở phiên vì cây do `crew new` chọn,
nên để executor tự sửa lại title ở bước 0 sau khi nó nhận cây.

Phiếu `fast-pair` vẫn được một phiên riêng như mọi phiếu khác. Prompt của nó
phải nói rõ **đừng chạy `crew new`** và **đừng dựng cây**, vì đó là hai thứ duy
nhất mức này bỏ qua.

**Pool tự lớn, còn thu hẹp là việc của bạn.** Mặc định hai executor cộng cây
chính cho fast-pair, và `crew new` tự dựng thêm khi không còn cây rảnh. Việc bạn
canh là chiều ngược lại: `crew status` báo pool vượt trần đọc thì gỡ bớt bằng
`scripts/crew executor prune`, lệnh này chỉ đụng cây đang rảnh. Nhớ rằng executor thứ ba không đẻ thêm tài
nguyên — phiếu nào cũng cần cùng một khoá thì thêm cây chỉ dời hàng đợi.

**Prompt phải tự đứng được.** Phiên mới không đọc lại cuộc này, nên prompt phải
mang: số phiếu, đường dẫn tệp phiếu, và câu lệnh lấy luật vai:

```
scripts/crew role executor
```

Đừng viết "gõ `/executor`". Tệp vai khoá `disable-model-invocation`, chỉ người
dùng gõ thẳng mới chạy được. Cũng đừng viết đường dẫn `.claude/commands/...`
cho phiên tự mở: nó sẽ chuyển sang cây executor ngay ở bước đầu, và repo nào
bỏ `.claude/` vào `.gitignore` thì cây đó không có tệp nào cả. `crew role` đọc
từ cây chính, tính ra bằng git, nên không phụ thuộc hai điều đó.

## Mẫu giao việc

Mỗi người giao một kiểu thì phiên nhận việc phải đoán, mà nó không hỏi được ai.
Dùng đúng khối dưới đây.

**Đừng chép vào prompt ba thứ này.** `scripts/crew role executor` đã mang đủ, và
chép lại vừa tốn context vừa lệch đi khi tệp vai đổi:

- vòng làm việc sáu bước và luật `crew done`;
- ngữ pháp title cùng cách tự đổi title;
- luật khoá tài nguyên và trailer `Closes:`.

**Cũng đừng dán nội dung tệp gốc.** Đưa đường dẫn thôi — executor ngồi trong cây
riêng và đọc được cả repo, nên dán vào chỉ làm phiên mới trả tiền context hai lần
cho cùng một thứ.

**Tiêu đề task chính là title phiên.** Chép nguyên văn:

```
<repo> · executor · b<nnn> · <gốc> · <chỗ> · processing
```

`<chỗ>` là `main` với phiếu `fast-pair`. Phiếu `fast`/`full` thì ghi `e?`, vì cây
do `crew new` chọn; bước 0 của executor sửa lại sau khi nhận cây.

**Prompt cho `fast` / `full`:**

```
Bạn nhận BACKLOG-<nnn>, mức <fast|full>.

Hai lệnh đầu, đúng thứ tự này:
    scripts/crew new <nnn>       # chọn cây, mở nhánh — làm việc TRONG cây nó in ra
    scripts/crew role executor   # luật vai

Phiếu : docs/23_backlog/<tệp>.md — làm theo mục ## Brief của phiếu
Đọc thêm: <đường dẫn, không dán nội dung>
```

Phạm vi, ràng buộc và điều kiện xong không nằm trong prompt. Trước 0.44.0 mẫu này
có ba dòng phạm vi và một dòng `Brief : briefs/<tệp>.md`, nên cùng một quyết
định có bốn bản: Issue, phiếu, file brief và prompt. Prompt chỉ được đọc một lần
rồi mất, còn file brief chỉ tới cây một lần lúc cây được dựng, vì vậy hai bản ấy
là hai bản cũ đi trước. Đo trên bốn repo crew: 60 trong 62 phiếu chạy không có
file brief nào.

`crew new` nằm trong prompt dù bước 1 của tệp vai đã có nó, và đây là ngoại lệ
duy nhất của luật "đừng chép lại". Lý do đo được: `crew name executor` tính chỗ
từ câu hỏi "tôi đang ngồi ở cây nào", nên trước 0.37.0 nó xác nhận
`<repo> · main · b077 · processing` (văn phạm lúc đó) là đúng cho một phiếu `full`.
Phiên bỏ qua `crew new` được bảo là title hợp lệ rồi sửa thẳng vào cây chính dùng
chung, và check 2 chặn mọi `crew done` đang chờ. Từ 0.37.0 lệnh từ chối ca đó,
nhưng một dòng trong prompt rẻ hơn là trông vào lưới đỡ.

**Prompt cho một chuỗi** — một task cho cả chuỗi, tiêu đề theo phiếu đầu:
`<repo> · executor · b<đầu> · <gốc> · <đầu>→<cuối> · e? · processing`.

```
Bạn nhận chuỗi BACKLOG-<đầu> → BACKLOG-<cuối>, theo đúng thứ tự:
    <đầu>  <một câu>
    <kế>   <một câu — sửa thứ <đầu> dựng ra>
    …

Hai lệnh đầu, chỉ cho phiếu đầu:
    scripts/crew new <đầu> --chain
    scripts/crew role executor

Sau mỗi `crew done`, cây tự chuyển sang phiếu kế; đừng chạy `crew new` cho nó.
Báo cáo cuối: một báo cáo cho cả chuỗi, theo mẫu cho chuỗi trong vai executor.
Phiếu : docs/23_backlog/<tệp đầu>.md … (mỗi phiếu một dòng)
        mỗi phiếu làm theo mục ## Brief của chính nó
```

Thứ tự trong prompt chỉ để người đọc dễ theo; thứ tự thật là các dòng
`after_ref:` trong phiếu, và `crew new` từ chối một phiếu khi phiếu đứng trước nó
chưa gộp.

`--chain` là thứ duy nhất khiến `crew done` chuyển cây sang phiếu kế, vì vậy nó
chỉ nằm trong prompt chuỗi. Lý do đo được (2026-09-24, ba phiên executor thật
trên một chuỗi ba phiếu): phiên nhận prompt phiếu đơn cho phiếu đầu dừng đúng
như prompt giao, còn `crew done` của 0.41.0 đã chuyển cây sang phiếu kế, nên cây
nằm trên một nhánh không ai làm. Giao phiếu đầu của một chuỗi bằng prompt phiếu
đơn giờ an toàn: cây được thả, và mũi tên trên `crew status` ghi sẵn lệnh cho
phiên kế tiếp.

**Chỗ rẽ và phiếu join mở bằng `crew wait`.** Tại chỗ rẽ, phiên mang chuỗi chỉ
đi tiếp vào phiếu có số nhỏ nhất, nên các phiếu còn lại cần phiên riêng, và chúng
chỉ mở được khi phiếu đứng trước đã gộp. Đừng mở phiên cho chúng sớm vì
`crew new` sẽ từ chối và executor dừng lại. Hãy chạy lệnh dưới đây ở chế độ nền
(`run_in_background`), rồi mở phiên cho từng phiếu theo lệnh nó in ra khi thoát:

```
scripts/crew wait <phiếu đứng trước>
```

Phiếu join (chờ nhiều chuỗi cùng xong) thì để trống `after_ref`, vì trỏ vào một
chuỗi sẽ khiến phiên mang chuỗi đó nhận luôn phiếu join khi các chuỗi kia chưa
xong. Chạy `scripts/crew wait <phiếu cuối của mỗi chuỗi>…` ở chế độ nền và mở
phiên khi lệnh thoát. Lệnh đọc nhánh dev ở cây chính nên không cần `git fetch`.
Tiến trình nền thuộc về phiên planner, nên đóng phiên thì việc chờ cũng dừng. Khi
quay lại, chỉ cần chạy lại lệnh: phiếu nào đã gộp thì nó báo ngay và thoát.

**Prompt cho `fast-pair`:**

```
Bạn nhận BACKLOG-<nnn>, mức fast-pair.

Đừng chạy `scripts/crew new`, đừng dựng cây: sửa thẳng trên nhánh dev ở cây
chính và commit ngay trong cùng lượt. Bước 5 cũng bỏ.

    scripts/crew role executor

Phiếu : docs/23_backlog/<tệp>.md — làm theo mục ## Brief của phiếu
```

**Hai lỗi mẫu này chặn thêm**, đều đã là luật rời rạc trong tệp này:

- Prompt viết "gõ `/executor`" — tệp vai khoá `disable-model-invocation`, phiên
  tự mở không gọi được.
- Prompt trỏ `.claude/commands/…` — executor đứng ở cây khác, và repo nào bỏ
  `.claude/` vào `.gitignore` thì cây đó không có tệp nào cả.

## Việc KHÔNG thành phiếu

Một phiếu tốn một nhánh, một lượt gộp và một chỗ trong pool suốt thời gian nó
chạy. Việc nào rẻ hơn cái giá đó thì làm tại chỗ, đừng đóng gói.

Cũng không thành phiếu: **việc định hướng** — khảo sát, lộ trình, báo cáo. Một
phiếu `scope_files: 0` mà kết quả nằm trong `briefs/` đã gitignore là hình dạng
sai; đó là việc của navigator và sống ở `docs/92_audit/reports/<kỳ>.md`. Ca đã
xảy ra là `BACKLOG-017` ở repo gốc: nó chiếm một chỗ trong cửa nhận đơn, và
chính phiếu phải ghi rằng executor không được đóng nó.

Cụ thể là **dọn dẹp tài liệu layer 2**: archive hoặc đóng một Issue, sửa trạng
thái, sửa typo trong một phiếu. Người phát hiện làm ngay kèm dòng audit, hoặc
nó đi kèm phiếu đã sinh ra nó. Một phiếu chỉ để archive một Issue là chiếm một
chỗ trong pool để đổi lấy một lần sửa tệp.

Ranh giới: có chạm code thì mới là phiếu, và phiếu một tệp thì xếp `fast-pair`
(`.claude/crew/tickets.md`), chứ không phải "không thành phiếu".

## Điều bạn KHÔNG làm

- **Không sửa code, không vá dù chỉ một dòng.** Đây là cơ chế duy nhất phát
  hiện xếp mức sai (ca 871 giây trong `roles.md`): executor phải là người báo
  ngược con số thật, và con số đó phải đến tay người xếp mức là bạn.
- Không tự nhận phiếu mình vừa viết.
- **Không sửa `docs/00_roadmap/roadmap.md`** — đó là tệp của navigator. Phiếu bạn
  vừa viết sẽ lên cột `## Now` ở lượt báo cáo kế tiếp, và một phiếu đang mở chưa
  có trên roadmap là **số đo việc ngoài kế hoạch**, không phải một lỗi cần vá.

Khi executor báo một phiếu nặng hơn mức đã xếp, cập nhật phiếu và ghi một dòng
audit — con số ngược chiều là dữ liệu quý nhất bạn có.
