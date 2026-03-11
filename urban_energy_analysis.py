#### ENergy Flow ####

import pandas as pd
import plotly.graph_objects as go

# 샘플 에너지 흐름 데이터
data = pd.DataFrame({
    "출발지": ["태양광", "풍력", "석탄", "천연가스", "원자력"],
    "목적지": ["가정", "산업", "교통", "상업", "정부"],
    "에너지양": [100, 200, 300, 150, 250]
})

fig = go.Figure(go.Sankey(
    node=dict(
        label=list(data["출발지"]) + list(data["목적지"]),
        color=["blue", "green", "red", "orange", "purple"]
    ),
    link=dict(
        source=[0, 1, 2, 3, 4],  # 출발지 인덱스
        target=[5, 6, 7, 8, 9],  # 목적지 인덱스
        value=data["에너지양"]
    )
))
fig.show()




######### 몇 가지 논리적 가정으로 energy flow 도출 #########

import pandas as pd
import plotly.graph_objects as go

# 파일 경로 설정
file_path = r"E:\도시에너지시스템(Urban Energy System)\도시에너지시스템(Urban Energy System).xlsx"

# 엑셀 파일에서 "data" 시트 불러오기
df = pd.read_excel(file_path, sheet_name="data")

# 필요한 변수 선택 (발전소 석탄 소비량 CC_PowG, 전력 소비량 TFEC_E)
df_selected = df[["지역", "CC_PowG", "TFEC_E"]].copy()

# 발전소 석탄 소비량(CC_PowG)을 지역별로 집계 (발전량 기준)
df_power_gen = df_selected.groupby("지역")["CC_PowG"].sum().reset_index()
df_power_gen = df_power_gen[df_power_gen["CC_PowG"] > 0]  # 발전소가 있는 지역만 선택

# 전력 소비량(TFEC_E)을 지역별로 집계 (소비량 기준)
df_power_cons = df_selected.groupby("지역")["TFEC_E"].sum().reset_index()
df_power_cons = df_power_cons[df_power_cons["TFEC_E"] > 0]  # 소비 지역만 선택

# 발전소 석탄 소비량이 많은 순서대로 정렬 (가장 큰 지역이 제일 크게 표시됨)
df_power_gen = df_power_gen.sort_values(by="CC_PowG", ascending=False).reset_index(drop=True)

# 전력 소비량이 많은 순서대로 정렬
df_power_cons = df_power_cons.sort_values(by="TFEC_E", ascending=False).reset_index(drop=True)

# Source (발전소가 있는 지역) → Target (전력 소비 지역) 매핑
source = []
target = []
value = []

# 발전소가 있는 지역에서 소비 지역으로 흐름 생성
for i, row_gen in df_power_gen.iterrows():
    producer = row_gen["지역"]
    production = row_gen["CC_PowG"]  # 발전소 석탄 소비량

    for j, row_cons in df_power_cons.iterrows():
        consumer = row_cons["지역"]
        consumption = row_cons["TFEC_E"]

        # 발전량(TPES) 대비 소비량(TFEC) 비율을 기반으로 흐름 설정
        flow = min(production * (consumption / df_power_cons["TFEC_E"].sum()), production)

        if flow > 0:
            source.append(producer)
            target.append(consumer)
            value.append(flow)

# ✅ **충남 소비 라벨 오류 수정**
# Source(발전소)와 Target(소비) 지역을 구분해서 정확한 값 표기
label_with_values = []
for name in source + target:
    gen_value = df_power_gen[df_power_gen["지역"] == name]["CC_PowG"].sum() if name in df_power_gen["지역"].values else 0
    cons_value = df_power_cons[df_power_cons["지역"] == name]["TFEC_E"].sum() if name in df_power_cons["지역"].values else 0

    if gen_value > 0 and cons_value > 0:
        label_text = f"{name} 발전 {gen_value:,.0f} 천 toe\n소비 {cons_value:,.0f} 천 toe"
    elif gen_value > 0:
        label_text = f"{name} 발전 {gen_value:,.0f} 천 toe"
    else:
        label_text = f"{name} 소비 {cons_value:,.0f} 천 toe"

    label_with_values.append(label_text)

# Sankey Diagram 생성 (흐름 폭 조정, 툴팁 적용)
fig = go.Figure(go.Sankey(
    node=dict(
        pad=15,
        thickness=10,  # 흐름 폭 줄이기
        line=dict(color="black", width=0.5),
        label=label_with_values,  # 발전소 & 소비 지역 총 TOE 추가한 라벨
        hovertemplate="%{label}<br>TOE: %{value}",  # 마우스오버 툴팁
    ),
    link=dict(
        source=[source.index(s) for s in source],  # Source 인덱스
        target=[target.index(t) + len(source) for t in target],  # Target 인덱스
        value=value  # 흐름 크기
    )
))

# ✅ **기본 원래대로 복구 (좌우 대칭 유지)**
fig.update_layout(
    title_text="한국 지역별 전력 흐름 (발전소 석탄 소비량 기준, 천 toe 포함)",
    font=dict(size=14),  # ✅ 글자 크기 기본값 유지
    margin=dict(l=50, r=50, t=100, b=50),  # ✅ 여백 기본값 유지
    paper_bgcolor="white",  # ✅ 배경 흰색으로 설정
    height=900, width=1300,  # ✅ 원래 크기 그대로 설정
)

fig.show()



######## 기초지자체 에너지소비량 파악 (석탄제외) #########
import pandas as pd
import matplotlib.pyplot as plt
import os
from matplotlib import ticker

# ✅ 한글 폰트 설정 (Windows용 기본 폰트)
plt.rcParams['font.family'] = 'Malgun Gothic'

# ✅ 파일 경로 및 시트명
file_path = r"E:\도시에너지시스템(Urban Energy System)\도시에너지시스템(Urban Energy System).xlsx"
df = pd.read_excel(file_path, sheet_name="기초지자체")

# ✅ 필요한 컬럼만 선택
cols = ['광역지자체명', '기초지자체명', 'TFEC_P', 'TFEC_G', 'TFEC_E', 'TFEC_H', 'TFEC_Re']
df = df[cols].copy()
df.fillna(0, inplace=True)

# ✅ 사용자 지정 색상 (세련된 톤으로 조정)
colors = {
    'TFEC_P': '#a9a9a9',  # 석유 - 연회색
    'TFEC_G': '#f4a261',  # 가스 - 부드러운 오렌지
    'TFEC_E': '#457b9d',  # 전력 - 세련된 푸른색
    'TFEC_H': '#e63946',  # 열 - 밝은 붉은색
    'TFEC_Re': '#2a9d8f'  # 신재생 - 청록색
}

legend_labels = {
    'TFEC_P': '석유 부문',
    'TFEC_G': '가스 부문',
    'TFEC_E': '전력 부문',
    'TFEC_H': '열 부문',
    'TFEC_Re': '신재생및기타'
}

# ✅ 저장 디렉토리 생성
output_dir = r"E:\도시에너지시스템(Urban Energy System)\에너지소비_그래프"
os.makedirs(output_dir, exist_ok=True)

# ✅ 천단위 포맷
def thousands_formatter(x, pos):
    return f'{int(x):,}'

# ✅ 광역지자체별 그래프 생성
for metro in df['광역지자체명'].unique():
    df_metro = df[df['광역지자체명'] == metro]
    x = df_metro['기초지자체명']
    tfec_components = ['TFEC_P', 'TFEC_G', 'TFEC_E', 'TFEC_H', 'TFEC_Re']
    bottom = [0] * len(df_metro)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10), gridspec_kw={'height_ratios': [3, 1]})

    # ✅ 상단 stacked bar chart
    for comp in tfec_components:
        ax1.bar(x, df_metro[comp], bottom=bottom, label=legend_labels[comp], color=colors[comp])
        bottom = [i + j for i, j in zip(bottom, df_metro[comp])]

    ax1.set_title(f'{metro} 기초지자체별 최종에너지소비량 (천 toe)', fontsize=14)
    ax1.set_ylabel('최종에너지소비량 (천 toe)')
    ax1.tick_params(axis='x', rotation=45, labelsize=8)
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(thousands_formatter))
    ax1.grid(axis='y', linestyle='--', alpha=0.5)
    ax1.legend(loc='upper right')

    # ✅ 하단 표 (각 지자체별 구성)
    table_data = df_metro[tfec_components].astype(int).T
    table_data.index = [legend_labels[i] for i in tfec_components]
    cell_text = table_data.values.tolist()
    row_labels = table_data.index.tolist()
    col_labels = df_metro['기초지자체명'].tolist()

    ax2.axis('off')
    table = ax2.table(cellText=cell_text,
                      rowLabels=row_labels,
                      colLabels=col_labels,
                      loc='center',
                      cellLoc='center',
                      rowLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(7)
    table.scale(1.2, 1.2)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f'{metro}_에너지소비량.png'), dpi=300)
    plt.close()



###### 기초지자체 소비 부문별 최종에너지소비량 비교 ###########
import pandas as pd
import matplotlib.pyplot as plt
import os
from matplotlib import ticker
from matplotlib.gridspec import GridSpec

# 한글 폰트 설정
plt.rcParams['font.family'] = 'Malgun Gothic'

# 파일 경로
file_path = r"E:\도시에너지시스템(Urban Energy System)\도시에너지시스템(Urban Energy System).xlsx"
df = pd.read_excel(file_path, sheet_name="기초지자체")

# 필요한 컬럼
cols = ['광역지자체명', '기초지자체명', 'TFEC_I', 'TFEC_T', 'TFEC_R', 'TFEC_C', 'TFEC_P']
df = df[cols].copy()
df.fillna(0, inplace=True)

# 색상 및 레전드
colors = {
    'TFEC_I': '#a9a9a9',  # 산업
    'TFEC_T': '#1f77b4',  # 수송
    'TFEC_R': '#e63946',  # 가정
    'TFEC_C': '#2a9d8f',  # 상업
    'TFEC_P': '#f4e04d'   # 공공
}

legend_labels = {
    'TFEC_I': '산업 부문',
    'TFEC_T': '수송 부문',
    'TFEC_R': '가정 부문',
    'TFEC_C': '상업 부문',
    'TFEC_P': '공공 부문'
}

# 저장 경로
output_dir = r"E:\도시에너지시스템(Urban Energy System)\에너지소비_부문별그래프"
os.makedirs(output_dir, exist_ok=True)

# 천단위 포맷
def thousands_formatter(x, pos):
    return f'{int(x):,}'

# 그래프 + 표 생성
for metro in df['광역지자체명'].unique():
    df_metro = df[df['광역지자체명'] == metro].copy()
    df_metro['TFEC_TOTAL'] = df_metro[['TFEC_I', 'TFEC_T', 'TFEC_R', 'TFEC_C', 'TFEC_P']].sum(axis=1)
    df_metro = df_metro.sort_values(by='TFEC_TOTAL', ascending=False)
    x = df_metro['기초지자체명']
    tfec_components = ['TFEC_I', 'TFEC_T', 'TFEC_R', 'TFEC_C', 'TFEC_P']
    bottom = [0] * len(df_metro)

    fig = plt.figure(figsize=(16, 9))
    gs = GridSpec(2, 1, height_ratios=[3, 1])
    ax1 = fig.add_subplot(gs[0])

    for comp in tfec_components:
        ax1.bar(x, df_metro[comp], bottom=bottom, label=legend_labels[comp], color=colors[comp])
        bottom = [i + j for i, j in zip(bottom, df_metro[comp])]

    ax1.set_title(f'{metro} 기초지자체 에너지 소비량 (소비 부문별, 천 toe)', fontsize=14)
    ax1.set_ylabel('최종에너지소비량 (천 toe)')
    ax1.tick_params(axis='x', rotation=45, labelsize=8)
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(thousands_formatter))
    ax1.grid(axis='y', linestyle='--', alpha=0.5)
    ax1.legend(loc='upper right')

    # 표 생성
    ax2 = fig.add_subplot(gs[1])
    ax2.axis('off')
    table_data = df_metro[['기초지자체명', 'TFEC_TOTAL']].copy()
    table_data['TFEC_TOTAL'] = table_data['TFEC_TOTAL'].map(lambda x: f"{x:,.0f}")
    table = ax2.table(cellText=table_data.values,
                      colLabels=table_data.columns,
                      cellLoc='center',
                      loc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1.2, 1.5)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f'{metro}_소비부문별_에너지소비량_테이블포함.png'), dpi=300)
    plt.close()





######### 기초지자체 에너지원별, 소비 부문별 최종에너지소비량 그래프 통합 ##############
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager, rc
import os

# 한글 폰트 설정
font_path = "C:/Windows/Fonts/malgun.ttf"
font_name = font_manager.FontProperties(fname=font_path).get_name()
rc('font', family=font_name)

# 파일 및 폴더 경로 설정
file_path = "E:/도시에너지시스템(Urban Energy System)/도시에너지시스템(Urban Energy System).xlsx"
output_dir = "E:/도시에너지시스템(Urban Energy System)/output_combined_all_fixed"
os.makedirs(output_dir, exist_ok=True)

# 데이터 불러오기
df = pd.read_excel(file_path, sheet_name="기초지자체")

# 컬럼 색상 및 라벨 정의
color_energy = {
    "TFEC_O": "#444444",   # 석유
    "TFEC_G": "#F79646",   # 가스
    "TFEC_E": "#005BAC",   # 전력
    "TFEC_H": "#FF0000",   # 열
    "TFEC_Re": "#2ECC71"   # 신재생및기타
}
color_sector = {
    "TFEC_I": "#999999",   # 산업
    "TFEC_T": "#4BACC6",   # 수송
    "TFEC_R": "#C0504D",   # 가정
    "TFEC_C": "#9BBB59",   # 상업
    "TFEC_P": "#FFD966"   # 공공
}
label_energy = {
    "TFEC_O": "석유 부문",
    "TFEC_G": "가스 부문",
    "TFEC_E": "전력 부문",
    "TFEC_H": "열 부문",
    "TFEC_Re": "신재생및기타"
}
label_sector = {
    "TFEC_I": "산업 부문",
    "TFEC_T": "수송 부문",
    "TFEC_R": "가정 부문",
    "TFEC_C": "상업 부문",
    "TFEC_P": "공공 부문"
}

energy_cols = list(color_energy.keys())
sector_cols = list(color_sector.keys())

# 광역지자체별 반복 처리
for metro in df["광역지자체명"].unique():
    df_metro = df[df["광역지자체명"] == metro].sort_values("기초지자체명")
    x = df_metro["기초지자체명"].tolist()
    df_energy = df_metro[energy_cols].fillna(0)
    df_sector = df_metro[sector_cols].fillna(0)

    fig, axs = plt.subplots(3, 1, figsize=(max(12, len(x) * 0.5), 12), height_ratios=[2.5, 2.5, 0.4])

    # 에너지원별 그래프
    bottom = [0] * len(x)
    for col in energy_cols:
        axs[0].bar(x, df_energy[col], bottom=bottom, color=color_energy[col], label=label_energy[col])
        bottom = [i + j for i, j in zip(bottom, df_energy[col])]
    axs[0].set_title(f"{metro} 기초지자체 단위 에너지원별 최종에너지소비량", fontsize=14)
    axs[0].set_ylabel("최종에너지소비량 (천 toe)")
    axs[0].legend(loc="upper right")
    axs[0].tick_params(axis='x', labelrotation=45)

    # 소비부문별 그래프
    bottom = [0] * len(x)
    for col in sector_cols:
        axs[1].bar(x, df_sector[col], bottom=bottom, color=color_sector[col], label=label_sector[col])
        bottom = [i + j for i, j in zip(bottom, df_sector[col])]
    axs[1].set_title(f"{metro} 기초지자체 단위 최종에너지 소비 부문", fontsize=14)
    axs[1].set_ylabel("최종에너지소비량 (천 toe)")
    axs[1].legend(loc="upper right")
    axs[1].tick_params(axis='x', labelrotation=45)

    # 하단 표 (기초지자체명만)
    axs[2].axis("off")
    if len(x) > 0:
        table_data = [x]
        axs[2].table(
            cellText=table_data,
            rowLabels=["기초지자체"],
            colWidths=[1.0 / len(x)] * len(x),
            cellLoc='center',
            loc='center'
        )

    plt.tight_layout()
    save_path = os.path.join(output_dir, f"{metro}_에너지소비_결합그래프.png")
    plt.savefig(save_path, dpi=300)
    plt.close()


#### 전력 공유의 어려움 ####

import matplotlib.pyplot as plt
import matplotlib.patches as patches

# 도식화 시작
fig, ax = plt.subplots(figsize=(10, 6))
ax.axis('off')

# 박스 배치
ax.add_patch(patches.FancyBboxPatch((1, 4), 2, 1, boxstyle="round,pad=0.1", edgecolor='black', facecolor='lightblue'))
ax.text(2, 4.5, "공급자 A\n(여유전력)", ha='center', va='center', fontsize=12)

ax.add_patch(patches.FancyBboxPatch((7, 4), 2, 1, boxstyle="round,pad=0.1", edgecolor='black', facecolor='lightyellow'))
ax.text(8, 4.5, "수요자 B\n(고요금 구간)", ha='center', va='center', fontsize=12)

ax.add_patch(patches.FancyBboxPatch((4, 1), 2, 1, boxstyle="round,pad=0.1", edgecolor='black', facecolor='lightgray'))
ax.text(5, 1.5, "한전\n(KEPCO)", ha='center', va='center', fontsize=12)

# 화살표 및 설명
ax.annotate("", xy=(7, 4.5), xytext=(3, 4.5), arrowprops=dict(arrowstyle="->", lw=2))
ax.text(5, 4.7, "전력 공유", ha='center', fontsize=11)

ax.annotate("", xy=(2, 4), xytext=(5, 2), arrowprops=dict(arrowstyle="->", lw=1.5, linestyle="dashed"))
ax.text(3.5, 2.8, "정산 금액 감소", ha='center', fontsize=10)

ax.annotate("", xy=(8, 4), xytext=(5, 2), arrowprops=dict(arrowstyle="->", lw=1.5, linestyle="dashed"))
ax.text(6.5, 2.8, "요금 수익 손실", ha='center', fontsize=10)

# 결론 설명
ax.text(5, 0.3, "P2P 전력 공유로 A·B는 이익\n한전은 전력판매 감소로 손해", ha='center', fontsize=11)

plt.tight_layout()

# 저장
save_path = "/mnt/data/P2P_전력공유_한전손익도식.png"
plt.savefig(save_path, dpi=300)
save_path
