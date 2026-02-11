import streamlit as st
import plotly.graph_objects as go

# 1. 페이지 전체 설정
st.set_page_config(page_title="서울선정형외과 리포트", layout="centered")

# 2. CSS: 스트림릿 기본 하얀 박스들을 강제로 투명하게 만들거나 숨김
st.markdown("""
    <style>
    /* 전체 배경 회색 */
    [data-testid="stAppViewContainer"] { background-color: #f1f5f9; }
    [data-testid="stHeader"] { display: none; }
    
    /* 파일 업로더 배경 투명화 (작은 하얀 박스 제거 핵심!) */
    [data-testid="stFileUploader"] {
        background-color: transparent !important;
        border: none !important;
    }
    [data-testid="stFileUploader"] > section {
        background-color: transparent !important;
        border: 2px dashed #cbd5e1 !important;
    }

    /* 리포트 종이 한 장 디자인 */
    .paper {
        background-color: white !important;
        width: 100%;
        max-width: 800px;
        margin: 0 auto;
        padding: 50px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        border-radius: 2px;
        font-family: 'Noto Sans KR', sans-serif;
    }

    /* 타이틀 및 섹션 디자인 */
    .title-area { border-bottom: 3px solid #1e3a8a; padding-bottom: 15px; margin-bottom: 30px; display: flex; justify-content: space-between; align-items: flex-end; }
    .sec-h { font-size: 18px; font-weight: 800; color: #1e3a8a; background: #eff6ff; padding: 10px; border-left: 5px solid #2563eb; margin: 30px 0 15px 0; }
    
    /* 수치 카드 */
    .card-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 15px; }
    .card { background: #f8fafc; border: 1px solid #e2e8f0; padding: 12px; text-align: center; border-radius: 8px; }
    .card-lab { font-size: 11px; color: #64748b; font-weight: 700; }
    .card-val { font-size: 18px; font-weight: 900; color: #0f172a; margin-top: 5px; }

    /* 상태 뱃지 */
    .badge { display: inline-block; padding: 3px 10px; border-radius: 12px; font-size: 11px; font-weight: 800; color: white; margin-top: 5px; }
    .bg-red { background-color: #ef4444; }
    .bg-orange { background-color: #f97316; }
    .bg-green { background-color: #22c55e; }

    /* 인쇄 시 스트림릿 요소들 싹 제거 */
    @media print {
        [data-testid="stAppViewContainer"] { background-color: white !important; }
        .stFileUploader, [data-testid="stDecoration"] { display: none !important; }
        .paper { box-shadow: none !important; padding: 0 !important; margin: 0 !important; width: 100% !important; }
    }
    </style>
""", unsafe_allow_html=True)

# 3. 데이터 가공 함수
def fmt(v, is_pct=False):
    try:
        n = float(v)
        return f"{round(n * 100, 1)}%" if is_pct else round(n, 1)
    except: return v

def get_c(v):
    if v in ["매우높음", "높음", "나쁨"]: return "bg-red"
    if v in ["다소나쁨", "주의"]: return "bg-orange"
    return "bg-green"

def parse_csv(file):
    raw = file.getvalue().decode("utf-8")
    lines = [l.split(',') for l in raw.split('\n')]
    d = {}
    cl = lambda x: x.strip().replace('"', '').replace('=', '')
    map_k = {
        "TP": "TP", "LF": "LF", "HF": "HF", "VLF": "VLF",
        "누적피로도": "피로", "신체 스트레스": "신스", "신체 활력도": "신활",
        "SEF-90": "두성", "L_SEF-90": "좌뇌", "R_SEF-90": "우뇌", "두뇌스트레스": "뇌스",
        "Gamma 분포도": "G", "Alpha 분포도": "A", "Theta 분포도": "T",
        "H-Beta 분포도": "HB", "M-Beta 분포도": "MB", "L-Beta 분포도": "LB"
    }
    for i, row in enumerate(lines):
        rc = [cl(c) for c in row]
        for t in ["이름", "차트번호", "측정일시"]:
            if t in rc: d[t] = rc[rc.index(t)+1]
        for k, v in map_k.items():
            if k in rc:
                try: d[v] = cl(lines[i+1][rc.index(k)])
                except: pass
    return d

# 4. 앱 화면 구성
# 파일 업로드 부분 (배경을 투명하게 해서 "작은 상자" 느낌을 없앰)
uploaded = st.file_uploader("검사 결과 CSV를 여기에 드래그하세요", type=['csv'])

if uploaded:
    d = parse_csv(uploaded)
    
    # 리포트 시작 (오직 이 박스만 하얗게 나옵니다)
    st.markdown('<div class="paper">', unsafe_allow_html=True)

    # 헤더
    st.markdown(f"""
        <div class="title-area">
            <div style="font-size:26px; font-weight:900; color:#1e3a8a;">검사 결과 리포트</div>
            <div style="text-align:right; font-size:13px; color:#64748b;">
                <strong>{d.get('이름', '환자')}</strong> 님 ({d.get('차트번호', '-')})<br>
                {d.get('측정일시', '-')} | 서울선정형외과
            </div>
        </div>
    """, unsafe_allow_html=True)

    # [섹션 1]
    st.markdown('<div class="sec-h">1. 신체 활력 및 스트레스 분석</div>', unsafe_allow_html=True)
    st.markdown(f"""
        <div class="card-row">
            <div class="card"><div class="card-lab">TP(에너지)</div><div class="card-val">{fmt(d.get('TP'))}</div></div>
            <div class="card"><div class="card-lab">LF(교감)</div><div class="card-val">{fmt(d.get('LF'))}</div></div>
            <div class="card"><div class="card-lab">HF(부교감)</div><div class="card-val">{fmt(d.get('HF'))}</div></div>
            <div class="card"><div class="card-lab">VLF(활력)</div><div class="card-val">{fmt(d.get('VLF'))}</div></div>
        </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    for col, tit, k in zip([c1, c2, c3], ["신체 스트레스", "누적 피로도", "신체 활력도"], ["신스", "피로", "신활"]):
        with col:
            st.markdown(f"""
                <div class="card" style="padding:10px;">
                    <div class="card-lab">{tit}</div>
                    <div class="badge {get_c(d.get(k))}">{d.get(k, 'N/A')}</div>
                </div>
            """, unsafe_allow_html=True)

    # [섹션 2]
    st.markdown('<div class="sec-h">2. 두뇌 활성 및 뇌파 분석</div>', unsafe_allow_html=True)
    
    col_l, col_r = st.columns([1, 1.2])
    with col_l:
        st.markdown(f"""
            <div class="card" style="margin-bottom:12px; border-color:#bfdbfe; background:#f0f9ff;">
                <div class="card-lab" style="color:#1e40af;">종합 두뇌활성도</div>
                <div class="card-val" style="color:#2563eb; font-size:24px;">{fmt(d.get('두성'))} <span style="font-size:14px;">Hz</span></div>
            </div>
            <div class="card"><div class="card-lab">두뇌 스트레스</div><div class="card-val" style="font-size:16px;">{d.get('뇌스', 'N/A')}</div></div>
        """, unsafe_allow_html=True)
    
    with col_r:
        # 레이더 차트 (종이 안에서만 그려지도록 설정)
        cats = ['Gamma', 'Alpha', 'Theta', 'H-Beta', 'M-Beta', 'L-Beta']
        # 백분율 변환 수치들
        v_list = [float(fmt(d.get(x, 0), True).replace('%','')) for x in ['G','A','T','HB','MB','LB']]
        
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(r=v_list, theta=cats, fill='toself', line_color='#2563eb'))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 40])),
            showlegend=False, height=220, margin=dict(t=20,b=20,l=40,r=40),
            paper_bgcolor='white'
        )
        st.plotly_chart(fig, use_container_width=True)

    # 종합 소견
    st.markdown(f"""
        <div style="margin-top:30px; background:#f0fdf4; border:1px solid #16a34a; border-radius:10px; padding:20px;">
            <div style="font-weight:900; color:#166534; margin-bottom:5px;">👨‍⚕️ 분석 소견</div>
            <div style="font-size:14px; line-height:1.6;">
                현재 <strong>{d.get('이름')}</strong> 님의 신체 스트레스는 <span style="color:#ef4444; font-weight:bold;">{d.get('신스')}</span> 단계이며, 
                누적 피로도는 <span style="color:#ef4444; font-weight:bold;">{d.get('피로')}</span> 상태입니다. 
                두뇌 활성도는 {fmt(d.get('두성'))}Hz로 측정되었으므로 균형 잡힌 휴식이 권장됩니다.
            </div>
        </div>
        <div style="text-align:center; margin-top:30px; font-size:11px; color:#94a3b8;">서울선정형외과 뇌신경혈관클리닉</div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True) # 리포트 종료

else:
    st.info("파일을 업로드하면 아래에 하얀색 리포트 한 장이 생성됩니다.")