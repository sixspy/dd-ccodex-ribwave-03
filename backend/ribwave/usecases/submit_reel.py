"""推进一条带轴。

入册口径（甲路径，全台唯一）：名录外节目识别（PI 非零且不在 pi_catalog）
在任何带轴/播出/废组落账之前硬拒，HTTP 403、不留分组载荷，只累增未备案拒译
计数；合法 PI 再走预览，可播写播出槽，否则写废组堆。
"""

from __future__ import annotations

from time import perf_counter

from ribwave.config import Settings, isoformat, utc_now
from ribwave.domain.group_codec import CodecError, GroupCodec
from ribwave.repos.air_repo import AirRepo
from ribwave.repos.base import DeskConnection
from ribwave.repos.reel_repo import ReelRepo
from ribwave.repos.pi_repo import PiRepo
from ribwave.repos.power_repo import PowerRepo
from ribwave.repos.reject_counter_repo import RejectCounterRepo
from ribwave.repos.scrap_repo import ScrapRepo
from ribwave.repos.staff_repo import StaffRepo
from ribwave.usecases.faults import DeskFault
from ribwave.usecases.preview_group import PreviewGroup

LANES = {
    "主值": "主编码",
    "备值": "备编码",
    "夜班": "监听编码",
}

# 单次名录外 PI 拒升判定的耗时预算（毫秒）。闸门前置、只查一条主键索引。
REJECT_BUDGET_MS = 50.0


class SubmitReel:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.preview = PreviewGroup(settings)
        self.reels = ReelRepo()
        self.air = AirRepo()
        self.scrap = ScrapRepo()
        self.staff = StaffRepo()
        self.programs = PiRepo()
        self.reject_counter = RejectCounterRepo()
        self.codec = GroupCodec()
        # 测试/台面可核对最近一次硬拒判定的实际耗时，不写库、不影响账实。
        self.last_reject_ms: float | None = None

    def push(self, badge: str, reel_no: str, hex_body: str, note: str = "", when: str | None = None) -> dict:
        cleaned_no = (reel_no or "").strip()
        if not cleaned_no:
            raise DeskFault(400, "带号是空的")
        if len(cleaned_no) > 40:
            raise DeskFault(400, "带号太长")
        moment = when or isoformat(utc_now())
        remark = (note or "").strip()[:200]

        # 甲路径闸门：先把组解出来拿 PI，再查目录。名录外即刻硬拒，
        # 不进带轴、不进播出册、不进废组匣，载荷一处不留，只累增拒译计数。
        # 报文本身解不出来（畸形/短帧）不在本闸职责内，交给下面的预览判语进废组匣。
        try:
            group = self.codec.parse(hex_body)
        except CodecError:
            group = None
        started = perf_counter()
        if group is not None:
            with DeskConnection(self.settings.db_path) as gate_con:
                registered = group.pi != 0 and self.programs.get(gate_con, group.pi_hex) is not None
                if not registered:
                    self.reject_counter.bump(gate_con, group.pi_hex, moment)
            self.last_reject_ms = (perf_counter() - started) * 1000.0
            if not registered:
                raise DeskFault(
                    403,
                    f"节目识别 {group.pi_hex} 未在本台目录登记，硬拒升册；请上游换发已备案识别码分组",
                )
        else:
            self.last_reject_ms = None

        with DeskConnection(self.settings.db_path) as con:
            view = self.preview.run(con, hex_body)
            person = self.staff.get_by_badge(con, badge)
            lane = LANES.get(str(person["desk"]), "未排班") if person else "未排班"
            segment_addr, segment_text = _segment(view)
            verdict = "aired" if view["airable"] else "scrapped"
            reel = self.reels.insert(
                con,
                reel_no=cleaned_no,
                hex_body=str(view.get("normalized") or ""),
                note=remark,
                badge=badge,
                received_at=moment,
                verdict=verdict,
                pi_hex=str(view.get("pi_hex") or ""),
                group_label=str(view.get("group_code") or ""),
                ps_text=segment_text,
            )
            aired = None
            piled = None
            if view["airable"]:
                slot = self.air.place(
                    con,
                    {
                        "reel_id": reel["id"],
                        "pi_hex": view["pi_hex"],
                        "group_code": view["group_code"],
                        "group_type": int(view["group_type"]),
                        "version": view["version"],
                        "pty": int(view["pty"]),
                        "pty_name": view["pty_name"],
                        "tp": int(view["tp"] or 0),
                        "ta": -1 if view["ta"] is None else int(view["ta"]),
                        "music": -1 if view["music"] is None else int(view["music"]),
                        "segment_addr": segment_addr,
                        "segment_text": segment_text,
                        "af_codes": ",".join(str(item["code"]) for item in view["af"]),
                        "af_text": " / ".join(str(item["label"]) for item in view["af"]),
                        "encoder_lane": lane,
                        "crc_mode": view["crc_mode"],
                        "aired_at": moment,
                    },
                )
                aired = slot.as_dict()
            else:
                reasons = view["reasons"] or [{"code": "REJECT", "text": "不能进槽"}]
                ticket = self.scrap.pile(
                    con,
                    reel_id=int(reel["id"]),
                    reason_code=str(reasons[0]["code"]),
                    reason_text="；".join(str(item["text"]) for item in reasons),
                    pi_hex=str(view.get("pi_hex") or ""),
                    hex_body=str(view.get("normalized") or ""),
                    piled_at=moment,
                )
                piled = ticket.as_dict()
                piled["reel_no"] = cleaned_no
        return {"reel": reel, "on_air": aired, "scrap": piled, "preview": view}


def _segment(view: dict) -> tuple[int, str]:
    if view.get("ps_address") is not None and view.get("ps_pair"):
        return int(view["ps_address"]), str(view["ps_pair"])
    radio = view.get("radiotext") or None
    if radio and radio.get("clean") and radio.get("text"):
        return int(radio["address"]), str(radio["text"])
    clock = view.get("clock") or None
    if clock and clock.get("ok") and clock.get("iso"):
        return 0, str(clock["iso"])
    if view.get("ps_pair"):
        return int(view.get("ps_address") or 0), str(view["ps_pair"])
    return 0, ""
