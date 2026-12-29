"""Hình thức hoá các con số headline của Science Intelligence Index (SII).

Nguồn duy nhất: abstract arXiv:2612.44011 (Hejia Geng, Zesen Huang; nộp
27/12/2026). Mọi tỉ lệ dùng Fraction chính xác; các mô hình đồ chơi (toy)
được ghi rõ là đồ chơi, không phải tái lập benchmark gốc.

Số liệu abstract công bố:
- 10 agent, 124 task khoa học/kỹ thuật, 39 lĩnh vực, tối đa 4 giờ/task.
- 25.886 phiên bản trung gian và 1.240 bài nộp cuối được chấm độc lập
  trên dữ liệu niêm phong.
- 360 ý tưởng nhận diện bằng cách so sánh các lần chạy; khoảng cách áp
  dụng (adoption) lớn nhất giữa top-3 và bottom-3 là 48 điểm phần trăm,
  xảy ra khi task không gợi ý ý tưởng.
- Trong các ý tưởng đã thử, top-3 triển khai đầy đủ 80%, bottom-3 46%.
- Bỏ 17 task bị gắn cờ "mẫu phản ánh cách dữ liệu được tạo" làm lợi thế
  20 điểm của agent dẫn đầu so với agent thứ hai thành gần hoà.
"""
from fractions import Fraction
from math import ceil, sqrt
from statistics import NormalDist

AGENTS = 10
TASKS = 124
FIELDS = 39
HOURS_PER_TASK = 4
INTERMEDIATE = 25886
FINALS = 1240
IDEAS = 360
ADOPTION_GAP = Fraction(48, 100)      # điểm phần trăm -> tỉ lệ
IMPL_TOP = Fraction(80, 100)
IMPL_BOTTOM = Fraction(46, 100)
FLAGGED = 17
LEAD_POINTS = Fraction(20)            # điểm trên thang (chưa rõ thang)

__all__ = [
    "census", "max_removable_lead", "min_flagged_weight",
    "flagged_avg_diff_needed", "adoption_or", "adoption_or_min",
    "implementation_stats", "pipeline_gap", "rounding_interval",
    "min_ideas_for_gap", "design_effect", "expected_max_blom",
    "tasks_for_lead", "equivalence_tasks",
]


def census() -> dict:
    """Census chính xác của thiết kế đánh giá."""
    return {
        "finals_per_agent_task": Fraction(FINALS, AGENTS * TASKS),
        "intermediate_per_final": Fraction(INTERMEDIATE, FINALS),
        "intermediate_per_agent": Fraction(INTERMEDIATE, AGENTS),
        "intermediate_per_task": Fraction(INTERMEDIATE, TASKS),
        "tasks_per_field": Fraction(TASKS, FIELDS),
        "ideas_per_task": Fraction(IDEAS, TASKS),
        "max_agent_hours": AGENTS * TASKS * HOURS_PER_TASK,
        "versions_per_agent_hour_at_cap": Fraction(
            INTERMEDIATE, AGENTS * TASKS * HOURS_PER_TASK),
        "flagged_share": Fraction(FLAGGED, TASKS),
        "remaining_tasks": TASKS - FLAGGED,
        "top_bottom_agents": 6,
        "middle_agents": AGENTS - 6,
    }


def max_removable_lead(flagged: int = FLAGGED, tasks: int = TASKS,
                       score_range: Fraction = Fraction(100)) -> Fraction:
    """Lợi thế trung bình tối đa có thể biến mất khi bỏ `flagged` task,
    nếu điểm mỗi task nằm trong khoảng độ dài `score_range` và mọi task
    trọng số đều: flagged/tasks * score_range."""
    return Fraction(flagged, tasks) * score_range


def min_flagged_weight(lead: Fraction = LEAD_POINTS,
                       score_range: Fraction = Fraction(100)) -> Fraction:
    """Trọng số tổng tối thiểu của nhóm task bị gắn cờ để việc bỏ chúng
    xoá được `lead` điểm, nếu chênh lệch trên nhóm đó tối đa score_range
    và phần còn lại hoà đúng."""
    return lead / score_range


def flagged_avg_diff_needed(remaining_lead: Fraction = Fraction(0),
                            lead: Fraction = LEAD_POINTS) -> Fraction:
    """Chênh lệch trung bình trên 17 task bị gắn cờ cần thiết để lợi thế
    toàn bộ 124 task là `lead` trong khi 107 task còn lại chênh
    `remaining_lead` (trọng số đều)."""
    total = lead * TASKS
    rest = remaining_lead * (TASKS - FLAGGED)
    return (total - rest) / FLAGGED


def adoption_or(bottom: Fraction, gap: Fraction = ADOPTION_GAP) -> Fraction:
    """Odds ratio áp dụng khi bottom-3 áp dụng tỉ lệ `bottom` và top-3
    cao hơn `gap`. bottom phải trong (0, 1-gap)."""
    top = bottom + gap
    if not (0 < bottom < 1 - gap):
        raise ValueError("bottom ngoài (0, 1-gap)")
    return (top / (1 - top)) / (bottom / (1 - bottom))


def adoption_or_min(gap: Fraction = ADOPTION_GAP) -> tuple[Fraction, Fraction]:
    """OR nhỏ nhất tương thích với khoảng cách `gap`: đạt tại điểm giữa
    bottom = (1-gap)/2, top = (1+gap)/2. Trả (bottom_tại_đó, OR_min)."""
    bottom = (1 - gap) / 2
    return bottom, adoption_or(bottom, gap)


def implementation_stats() -> dict:
    """Đại số chính xác của 80% vs 46% triển khai đầy đủ."""
    return {
        "gap_points": (IMPL_TOP - IMPL_BOTTOM) * 100,
        "ratio": IMPL_TOP / IMPL_BOTTOM,
        "odds_ratio": (IMPL_TOP / (1 - IMPL_TOP))
                      / (IMPL_BOTTOM / (1 - IMPL_BOTTOM)),
        "failure_top": 1 - IMPL_TOP,
        "failure_bottom": 1 - IMPL_BOTTOM,
        "failure_ratio": (1 - IMPL_BOTTOM) / (1 - IMPL_TOP),
    }


def pipeline_gap(bottom_adoption: Fraction) -> dict:
    """Đồ chơi đường ống hai tầng: áp dụng (không gợi ý) rồi triển khai
    đầy đủ có điều kiện đã thử. Giả định 'adoption' = đã thử và tỉ lệ
    triển khai áp dụng cho cùng tập ý tưởng — abstract không khẳng định
    hai mẫu số trùng nhau, nên đây chỉ là đồ chơi."""
    top_adoption = bottom_adoption + ADOPTION_GAP
    top_full = top_adoption * IMPL_TOP
    bottom_full = bottom_adoption * IMPL_BOTTOM
    return {
        "top_adoption": top_adoption,
        "top_full": top_full,
        "bottom_full": bottom_full,
        "gap_points": (top_full - bottom_full) * 100,
    }


def rounding_interval(percent: int) -> tuple[Fraction, Fraction]:
    """Khoảng làm tròn [x-0,5; x+0,5) điểm phần trăm của một số nguyên %."""
    return Fraction(2 * percent - 1, 2), Fraction(2 * percent + 1, 2)


def min_ideas_for_gap(gap: Fraction = ADOPTION_GAP, z: float = 1.96) -> int:
    """Đồ chơi nhị thức độc lập, phương sai xấu nhất p=1/2 cả hai nhóm:
    số ý tưởng/nhóm tối thiểu để khoảng cách `gap` đạt |z| cho trước.
    Bỏ qua cụm theo agent (chỉ 3 agent/nhóm) nên là cận lạc quan."""
    # SE = sqrt(0.5/n); cần gap/SE >= z  ->  n >= 0.5*(z/gap)^2
    return ceil(0.5 * (z / float(gap)) ** 2)


def design_effect(cluster_size: int, icc: float) -> float:
    """Hệ số phình phương sai do cụm: 1 + (m-1)*ICC. Cỡ mẫu hiệu dụng
    = n / design_effect."""
    return 1.0 + (cluster_size - 1) * icc


def expected_max_blom(n: int) -> float:
    """Xấp xỉ Blom cho kỳ vọng max của n biến chuẩn hoá độc lập:
    Phi^-1((n-0,375)/(n+0,25)). Đồ chơi 'winner's curse' khi chọn phiên
    bản tốt nhất trên dữ liệu luyện."""
    return NormalDist().inv_cdf((n - 0.375) / (n + 0.25))


def tasks_for_lead(sd_diff: float, lead_points: float = 20.0,
                   z: float = 1.96) -> int:
    """Số task để khoảng tin cậy của chênh lệch ghép cặp có nửa độ rộng
    bằng chính lợi thế (đồ chơi chuẩn): n = (z*sd/lead)^2."""
    return ceil((z * sd_diff / lead_points) ** 2)


def equivalence_tasks(sd_diff: float, margin_points: float = 2.0,
                      z: float = 1.645) -> int:
    """Số task để chứng nhận 'gần hoà' trong biên ±margin (TOST một phía
    5%, đồ chơi chuẩn, chênh lệch thật = 0): n = (z*sd/margin)^2."""
    return ceil((z * sd_diff / margin_points) ** 2)


def _se_diff_worst(n: int) -> float:
    return sqrt(0.5 / n)
