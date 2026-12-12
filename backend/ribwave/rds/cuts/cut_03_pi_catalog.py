"""切口 3：节目识别未登记禁升播出册（甲路径）。

wired() 不写死：直接探测推进用例里的硬拒闸门和拒译计数仓储是否在位。
接线正文在 usecases/submit_reel.py 与 repos/reject_counter_repo.py，
本模块只保留切口档案和接线探针，方便 catalog 按文件名发现。
"""

from __future__ import annotations

CUT_ID = 3
TITLE = "节目识别未登记禁升播出册"
SYMPTOM = "未登记 PI 仍升入正式播出册"


def wired() -> bool:
    try:
        from ribwave.repos.reject_counter_repo import RejectCounterRepo
        from ribwave.usecases.submit_reel import REJECT_BUDGET_MS, SubmitReel
    except Exception:
        return False
    return hasattr(SubmitReel, "push") and hasattr(RejectCounterRepo, "bump") and REJECT_BUDGET_MS > 0
