# sciindex-lab

Kiểm chứng số học chính xác (số nguyên/`Fraction`, thư viện chuẩn thuần) các con số
headline của **Science Intelligence Index (SII)** — benchmark đo khả năng agent LLM tự
khám phá mẫu qua thí nghiệm của chính mình và biến thành chương trình chạy trên dữ
liệu chưa thấy, không có người hướng dẫn trong lúc chạy.

Nguồn duy nhất đã đọc: abstract arXiv:2612.44011 (Hejia Geng, Zesen Huang; nộp
27/12/2026). Lab **không** tái lập benchmark gốc; nó hình thức hoá những gì các con
số đã công bố hàm ý, chặn được, hoặc còn để ngỏ. Abstract không nêu thang điểm của
chỉ số, trọng số task, điểm tuyệt đối của từng agent, mẫu số của tập ý tưởng
"không gợi ý", hay định nghĩa "gần hoà".

Số liệu abstract công bố: 10 agent, 124 task, 39 lĩnh vực, tối đa 4 giờ/task;
25.886 phiên bản trung gian và 1.240 bài nộp cuối chấm trên dữ liệu niêm phong;
360 ý tưởng; khoảng cách áp dụng top-3 vs bottom-3 lớn nhất 48 điểm phần trăm khi
task không gợi ý; trong các ý tưởng đã thử, top-3 triển khai đầy đủ 80%, bottom-3
46%; bỏ 17 task gắn cờ "mẫu phản ánh cách dữ liệu được tạo" làm lợi thế 20 điểm
của agent dẫn đầu thành gần hoà.

## Phát hiện chính

- **Bỏ 17/124 task không thể xoá lợi thế 20 điểm nếu điểm mỗi task trong [0, 100]
  và trọng số đều:** nhóm gắn cờ chỉ chiếm 17/124 ≈ 13,71% task nên đóng góp tối
  đa vào lợi thế trung bình là 13,71 điểm. Để phần còn lại hoà đúng, chênh lệch
  trung bình trên 17 task gắn cờ phải là 20·124/17 ≈ 145,9 điểm — vượt thang
  100. Ngay cả khi phần còn lại còn chênh +5 điểm, vẫn cần ≈114,4. Vậy ít nhất
  một giả định sai: thang điểm rộng hơn 100 (chỉ số chuẩn hoá lại sau khi bỏ
  task), task có trọng số (nhóm gắn cờ phải mang ≥20% tổng trọng số, gấp
  ≈1,46 lần mức đều), hoặc "20 điểm" không phải chênh lệch trung bình trên cả
  124 task. Đây là câu hỏi đầu tiên cần đối chiếu toàn văn.
- **Census khớp thiết kế đầy đủ:** 1.240 = 10 × 124 đúng một bài nộp cuối cho mỗi
  cặp agent–task; 25.886 phiên bản trung gian là ≈20,88 phiên bản cho mỗi bài
  cuối, ≈208,8 cho mỗi task, và trần thời gian là 4.960 giờ-agent
  (≈5,22 phiên bản/giờ-agent nếu mọi lần chạy dùng hết 4 giờ). 360 ý tưởng là
  ≈2,90 ý tưởng/task; 124 task trên 39 lĩnh vực là ≈3,18 task/lĩnh vực.
- **Khoảng cách áp dụng 48 điểm hàm ý odds ratio ≥ 8,10** bất kể mức nền: OR nhỏ
  nhất tại bottom-3 = 26%, top-3 = 74% là (37/13)² ≈ 8,101; ở bottom 10% OR là
  12,43, ở bottom 50% OR là 49. Nhưng mẫu số tập "không gợi ý" không được nêu,
  và ý tưởng cụm theo chỉ 3 agent/nhóm: đồ chơi nhị thức độc lập chỉ cần 9 ý
  tưởng/nhóm cho gap này, trong khi design effect với cụm 120 ý tưởng/agent và
  ICC 0,05 đã phình phương sai ×6,95 (360 ý tưởng chỉ còn ≈52 hiệu dụng).
- **Triển khai đầy đủ 80% vs 46%:** gap 34 điểm, tỉ lệ 40/23 ≈ 1,74, OR = 108/23
  ≈ 4,70; phía thất bại chênh rõ hơn: 20% vs 54%, gấp đúng 2,7 lần. Đồ chơi
  đường ống hai tầng (áp dụng × triển khai, giả định cùng mẫu số — abstract
  không khẳng định): gap ý tưởng thành chương trình đầy đủ nằm trong
  [38,40; 56,08] điểm tuỳ mức áp dụng nền của bottom-3 trong [0%, 52%].
- **"Gần hoà" khó chứng nhận hơn "dẫn 20 điểm" rất nhiều:** đồ chơi chuẩn với SD
  chênh lệch ghép cặp 20 điểm cần chỉ 4 task để khoảng tin cậy hẹp bằng lợi thế
  20 điểm, nhưng 271 task để chứng nhận hoà trong biên ±2 điểm (TOST 5%) — gấp
  ~68 lần, và vượt cả 107 task còn lại. "Gần hoà" trong abstract là mô tả điểm
  ước lượng, không phải kết luận tương đương thống kê.
- **Winner's curse của 20,88 phiên bản:** đồ chơi chuẩn, max của ~21 phiên bản
  kỳ vọng ≈1,89 SD trên trung bình; nếu bài cuối được chọn theo điểm dữ liệu
  luyện, điểm niêm phong kỳ vọng hồi quy xuống một phần của khoảng đó. Việc
  chấm độc lập cả 25.886 phiên bản trên dữ liệu niêm phong là thiết kế đúng để
  đo độ hồi quy này — nhưng abstract không báo con số đó.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 23 test
python3 benchmarks/run_benchmarks.py        # 7 bảng kiểm chứng
```

## English summary

Exact-arithmetic audit of the Science Intelligence Index headline numbers
(arXiv:2612.44011, abstract only). Key finding: removing 17 of 124 flagged tasks
cannot erase a 20-point lead if per-task scores lie in [0, 100] with equal
weights — the flagged group can contribute at most 13.71 points, and a tied
remainder would require a 145.9-point average gap on flagged tasks. So the
index scale, task weights, or the lead's denominator must differ from the naive
reading. Also: 1,240 = 10×124 finals exactly, ≈20.88 intermediate versions per
final, the 48-point no-hint adoption gap implies an odds ratio of at least 8.10
at any base rate, 80% vs 46% full implementation is OR 108/23 ≈ 4.70 with a
2.7× failure-rate ratio, and certifying a "near tie" within ±2 points needs
~68× more tasks than detecting the 20-point lead in a normal toy model.
