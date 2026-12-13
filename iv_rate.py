"""iv_rate.py — Pure IV infusion rate calculations for the IV label tool.

No Streamlit imports, no I/O. Functions take plain numbers and return plain
values/dicts so they are easy to unit-test.

Formulas (gravity drip):
    cc/hr          = volume (mL) / time (hr)
    gtt/min        = cc/hr x drop factor (gtt/mL) / 60
    seconds/drop   = 60 / gtt/min  = 3600 / (cc/hr x drop factor)
"""

from __future__ import annotations

from datetime import datetime, timedelta

# Common IV set drop factors (gtt/mL).
DROP_FACTORS = {
    20: "일반 수액세트 (성인, 20 gtt/mL)",
    15: "수액세트 (15 gtt/mL)",
    10: "수혈세트 / 대구경 (10 gtt/mL)",
    60: "미세점적 세트 (소아·정밀, 60 gtt/mL)",
}

# Below this many seconds per drop, drops are too fast to count reliably.
FAST_DRIP_SECONDS = 1.0
# Above this many seconds per drop, flow is so slow the line may clot / stop.
SLOW_DRIP_SECONDS = 30.0


def calculate_iv_rate(
    volume_ml: float,
    hours: float,
    minutes: float = 0,
    drop_factor: int = 20,
) -> dict:
    """Return infusion rate values for a gravity IV.

    Args:
        volume_ml: Total volume to infuse, in mL (= cc).
        hours: Infusion time, hours part.
        minutes: Infusion time, minutes part.
        drop_factor: IV set drop factor in gtt/mL.

    Returns:
        dict with total_minutes, cc_per_hr, gtt_per_min, sec_per_drop,
        and a list of warnings (Korean strings).

    Raises:
        ValueError: if any input is non-positive / invalid.
    """
    if volume_ml is None or volume_ml <= 0:
        raise ValueError("수액 용량은 0보다 커야 합니다.")
    if hours is None or minutes is None or hours < 0 or minutes < 0:
        raise ValueError("주입 시간은 음수일 수 없습니다.")
    if drop_factor is None or drop_factor <= 0:
        raise ValueError("점적계수(gtt/mL)는 0보다 커야 합니다.")

    total_minutes = hours * 60 + minutes
    if total_minutes <= 0:
        raise ValueError("주입 시간은 0보다 커야 합니다.")

    cc_per_hr = volume_ml / (total_minutes / 60)
    gtt_per_min = cc_per_hr * drop_factor / 60
    sec_per_drop = 60 / gtt_per_min

    warnings = []
    if sec_per_drop < FAST_DRIP_SECONDS:
        warnings.append(
            "1초에 1방울보다 빨라 육안으로 세기 어렵습니다. "
            "인퓨전 펌프 사용 또는 처방 재확인을 권장합니다."
        )
    if sec_per_drop > SLOW_DRIP_SECONDS:
        warnings.append(
            f"{SLOW_DRIP_SECONDS:.0f}초 이상에 1방울로 매우 느립니다. "
            "라인 개방성(막힘) 확인 또는 미세점적 세트·펌프 사용을 고려하세요."
        )

    return {
        "volume_ml": volume_ml,
        "total_minutes": total_minutes,
        "drop_factor": drop_factor,
        "cc_per_hr": round(cc_per_hr, 1),
        "gtt_per_min": round(gtt_per_min, 1),
        "sec_per_drop": round(sec_per_drop, 1),
        "warnings": warnings,
    }


def end_time(start: datetime, total_minutes: float) -> datetime:
    """Return the expected finish time given a start time."""
    return start + timedelta(minutes=total_minutes)


def format_duration(total_minutes: float) -> str:
    """Format minutes as 'H시간 M분' (Korean)."""
    total = int(round(total_minutes))
    h, m = divmod(total, 60)
    if h and m:
        return f"{h}시간 {m}분"
    if h:
        return f"{h}시간"
    return f"{m}분"


def build_label_text(
    result: dict,
    fluid_name: str = "",
    start: datetime | None = None,
) -> str:
    """Build a plain-text IV label from a calculate_iv_rate() result."""
    lines = []
    if fluid_name.strip():
        lines.append(f"수액: {fluid_name.strip()}")
    lines.append(f"용량: {result['volume_ml']:g} mL")
    lines.append(f"주입 시간: {format_duration(result['total_minutes'])}")
    lines.append(f"주입 속도: {result['cc_per_hr']:g} cc/hr")
    lines.append(
        f"점적: {result['sec_per_drop']:g}초에 1방울 "
        f"({result['gtt_per_min']:g} gtt/min, {result['drop_factor']} gtt/mL 세트)"
    )
    if start is not None:
        finish = end_time(start, result["total_minutes"])
        lines.append(
            f"시작: {start:%m/%d %H:%M}  →  종료 예정: {finish:%m/%d %H:%M}"
        )
    return "\n".join(lines)
