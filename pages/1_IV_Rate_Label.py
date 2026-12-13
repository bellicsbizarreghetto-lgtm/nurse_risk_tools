"""IV rate label page — Streamlit UI only.

Enter fluid volume and infusion time; shows cc/hr and seconds-per-drop and
renders a printable label. All math lives in iv_rate.py.
"""

import html
from datetime import datetime

import streamlit as st

from iv_rate import DROP_FACTORS, build_label_text, calculate_iv_rate, end_time, format_duration

st.set_page_config(page_title="수액 주입 속도 라벨", page_icon="💧")

st.title("💧 수액 주입 속도 라벨")
st.caption("수액 용량과 주입 시간을 입력하면 cc/hr와 '몇 초에 1방울'을 계산해 라벨로 만듭니다.")
st.warning(
    "⚠️ 프로토타입이며 의료기기가 아닙니다. 투여 전 반드시 처방과 기관 지침으로 재확인하세요. "
    "환자 식별정보는 입력하지 마세요."
)

with st.form("iv_form"):
    fluid_name = st.text_input("수액명 (선택)", placeholder="예: N/S 1L, 5% D/W")
    volume_ml = st.number_input("수액 용량 (mL = cc)", min_value=0.0, value=1000.0, step=50.0)
    col_h, col_m = st.columns(2)
    hours = col_h.number_input("주입 시간 (시간)", min_value=0, value=8, step=1)
    minutes = col_m.number_input("주입 시간 (분)", min_value=0, max_value=59, value=0, step=5)
    drop_factor = st.selectbox(
        "수액세트 점적계수",
        options=list(DROP_FACTORS),
        format_func=lambda k: DROP_FACTORS[k],
    )
    use_start = st.checkbox("시작 시각 표시 (종료 예정 시각 계산)")
    start_time = st.time_input("시작 시각", value=datetime.now().time().replace(second=0, microsecond=0))
    submitted = st.form_submit_button("라벨 만들기", type="primary")

if submitted:
    try:
        result = calculate_iv_rate(volume_ml, hours, minutes, drop_factor)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    start = datetime.combine(datetime.now().date(), start_time) if use_start else None

    m1, m2, m3 = st.columns(3)
    m1.metric("시간당 주입량", f"{result['cc_per_hr']:g} cc/hr")
    m2.metric("점적 간격", f"{result['sec_per_drop']:g}초 / 1방울")
    m3.metric("분당 방울 수", f"{result['gtt_per_min']:g} gtt/min")

    for w in result["warnings"]:
        st.warning(w)

    # --- Printable label card ---
    rows = []
    if fluid_name.strip():
        rows.append(f"<div class='name'>{html.escape(fluid_name.strip())}</div>")
    rows.append(
        f"<div class='sub'>{result['volume_ml']:g} mL · {format_duration(result['total_minutes'])}"
        f" · {result['drop_factor']} gtt/mL 세트</div>"
    )
    rows.append(
        "<div class='big'>"
        f"<div><span>{result['cc_per_hr']:g}</span> cc/hr</div>"
        f"<div><span>{result['sec_per_drop']:g}</span>초에 1방울</div>"
        "</div>"
    )
    rows.append(f"<div class='sub'>({result['gtt_per_min']:g} gtt/min)</div>")
    if start is not None:
        finish = end_time(start, result["total_minutes"])
        rows.append(f"<div class='sub'>시작 {start:%H:%M} → 종료 예정 {finish:%m/%d %H:%M}</div>")
    rows.append("<div class='sign'>확인자: ____________</div>")

    style = """
    <style>
    .iv-label{border:3px solid #1f77b4;border-radius:12px;padding:16px 20px;max-width:360px;
      font-family:'Malgun Gothic',sans-serif;background:#fff;color:#111}
    .iv-label .name{font-size:22px;font-weight:700;margin-bottom:4px}
    .iv-label .sub{font-size:14px;color:#444;margin:2px 0}
    .iv-label .big{display:flex;gap:18px;margin:10px 0 4px;font-size:15px}
    .iv-label .big span{font-size:30px;font-weight:800;color:#1f4e9a}
    .iv-label .sign{margin-top:12px;font-size:13px;color:#555}
    </style>
    """
    label_html = style + "<div class='iv-label'>" + "".join(rows) + "</div>"

    st.subheader("라벨 미리보기")
    st.markdown(label_html, unsafe_allow_html=True)

    st.download_button(
        "🖨️ 인쇄용 라벨 (HTML) 다운로드",
        data=f"<!DOCTYPE html><html lang='ko'><meta charset='utf-8'><body onload='print()'>{label_html}</body></html>",
        file_name="iv_label.html",
        mime="text/html",
    )
    st.text_area("라벨 텍스트 (복사용)", build_label_text(result, fluid_name, start), height=150)

with st.expander("계산식"):
    st.markdown(
        "- **cc/hr** = 용량(mL) ÷ 주입 시간(hr)\n"
        "- **gtt/min** = cc/hr × 점적계수(gtt/mL) ÷ 60\n"
        "- **초/1방울** = 60 ÷ gtt/min = 3600 ÷ (cc/hr × 점적계수)\n\n"
        "예) 1000 mL를 8시간, 20 gtt/mL 세트 → 125 cc/hr, 41.7 gtt/min, **약 1.4초에 1방울**"
    )
