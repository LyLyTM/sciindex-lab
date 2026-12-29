"""In 7 bảng kiểm chứng từ các con số headline của SII (arXiv:2612.44011)."""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sciindex_lab.core import (  # noqa: E402
    adoption_or, adoption_or_min, census, design_effect,
    equivalence_tasks, expected_max_blom, flagged_avg_diff_needed,
    implementation_stats, max_removable_lead, min_flagged_weight,
    min_ideas_for_gap, pipeline_gap, tasks_for_lead,
)


def pct(fr: Fraction) -> str:
    return f"{float(fr) * 100:.2f}%"


print("== Bảng 1: census thiết kế ==")
c = census()
for k, v in c.items():
    print(f"{k}: {v} (~{float(v):.4f})" if isinstance(v, Fraction)
          else f"{k}: {v}")

print("\n== Bảng 2: bỏ 17 task gắn cờ vs lợi thế 20 điểm ==")
print(f"tỉ trọng task gắn cờ: {pct(c['flagged_share'])}")
print(f"lợi thế tối đa xoá được (điểm 0-100, trọng số đều): "
      f"{float(max_removable_lead()):.2f} điểm")
for rest in (Fraction(-2), Fraction(0), Fraction(2), Fraction(5)):
    print(f"phần còn lại chênh {float(rest):+.0f} -> chênh TB cần trên "
          f"17 task gắn cờ: {float(flagged_avg_diff_needed(rest)):.2f}")
print(f"trọng số tối thiểu của nhóm gắn cờ: {pct(min_flagged_weight())} "
      f"(gấp {float(min_flagged_weight() / c['flagged_share']):.3f}x đều)")

print("\n== Bảng 3: khoảng cách áp dụng 48 điểm (không gợi ý) ==")
bottom_mid, or_min = adoption_or_min()
print(f"OR nhỏ nhất tại bottom={pct(bottom_mid)}: {float(or_min):.3f}")
for b in (5, 10, 20, 26, 40, 50):
    print(f"bottom {b}% -> top {b + 48}%  OR={float(adoption_or(Fraction(b, 100))):.3f}")

print("\n== Bảng 4: triển khai đầy đủ 80% vs 46% ==")
for k, v in implementation_stats().items():
    print(f"{k}: {v} (~{float(v):.4f})")

print("\n== Bảng 5: đồ chơi đường ống áp dụng x triển khai ==")
for b in (0, 13, 26, 39, 52):
    p = pipeline_gap(Fraction(b, 100))
    print(f"bottom áp dụng {b}%: top đầy đủ {pct(p['top_full'])}, "
          f"bottom đầy đủ {pct(p['bottom_full'])}, "
          f"gap {float(p['gap_points']):.2f} điểm")

print("\n== Bảng 6: cỡ mẫu đồ chơi ==")
print(f"ý tưởng/nhóm tối thiểu cho gap 48 điểm (nhị thức độc lập): "
      f"{min_ideas_for_gap()}")
for icc in (0.01, 0.05, 0.1, 0.2):
    de = design_effect(120, icc)
    print(f"cụm 120 ý tưởng/agent, ICC={icc}: design effect {de:.2f}, "
          f"n hiệu dụng của 360 ý tưởng ~{360 / de:.1f}")
for sd in (10, 20, 30, 40):
    print(f"SD chênh lệch {sd}: task cho lợi thế 20 điểm "
          f"{tasks_for_lead(sd)}, cho 'gần hoà' ±2 điểm "
          f"{equivalence_tasks(sd)}")

print("\n== Bảng 7: winner's curse chọn phiên bản (đồ chơi chuẩn) ==")
for n in (2, 5, 10, 21, 50, 100):
    print(f"max của {n} phiên bản: kỳ vọng ~{expected_max_blom(n):.3f} SD")
print(f"phiên bản trung gian/final thực tế: "
      f"{float(c['intermediate_per_final']):.2f}")
