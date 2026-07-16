"""
Slide 04 Q1 — 고급 시각화 A+B
A: 학교급 × 침해유형·결과 히트맵
B: 최취약 프로파일 누적 리스크 워터폴
design.md 준수: 제목 없음, ACCENT/BLUE1/MUTED, annotate 금지, footer
"""
import pyreadstat
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
import statsmodels.formula.api as smf
import warnings
warnings.filterwarnings('ignore')

for fp in [
    '/Library/Fonts/NanumGothicBold.ttf',
    '/Library/Fonts/NanumGothic.ttf',
    '/System/Library/Fonts/Supplemental/AppleGothic.ttf',
]:
    try:
        fm.fontManager.addfont(fp)
        plt.rcParams['font.family'] = fm.FontProperties(fname=fp).get_name()
        break
    except Exception:
        pass
plt.rcParams['axes.unicode_minus'] = False

DARK   = '#1A1A2E'
MUTED  = '#6B6B7B'
ACCENT = '#D62728'
BLUE1  = '#1F77B4'
WHITE  = '#FFFFFF'

BASE = '/Users/baiohelseu/Desktop/Project/kossda/'
df_raw, _ = pyreadstat.read_sav(
    BASE + 'data/교원 인권상황 실태조사,2024/kor_data_20240073.sav'
)
for v in ['B2_1','B3_1','B5_1','A4','C4','SQ2','SQ4','SQ5','SQ8','SQ9']:
    df_raw[v] = pd.to_numeric(df_raw[v], errors='coerce')

# 학교급 분류
df_raw['학교급'] = df_raw['SQ2'].map({
    2: '초등학교', 3: '중학교', 4: '고등학교', 5: '고등학교'
})
d = df_raw[df_raw['학교급'].notna()].copy()

# ═══════════════════════════════════════════════════════════
# [A] 학교급 × 침해유형·결과 히트맵
# ═══════════════════════════════════════════════════════════
levels  = ['초등학교', '중학교', '고등학교']
cols    = ['학생\n침해', '보호자\n침해', '관리자\n침해', '이직\n고려', '자살\n사고']
metrics = ['B2_1', 'B3_1', 'B5_1', 'A4', 'C4']

matrix = np.zeros((3, 5))
for i, lv in enumerate(levels):
    g = d[d['학교급'] == lv]
    matrix[i, 0] = (g['B2_1'] == 1).mean() * 100
    matrix[i, 1] = (g['B3_1'] == 1).mean() * 100
    matrix[i, 2] = (g['B5_1'] == 1).mean() * 100
    matrix[i, 3] = (g['A4']   == 1).mean() * 100
    matrix[i, 4] = (g['C4']   == 1).mean() * 100

# 열별 정규화 (각 열의 min/max 기준)
norm_matrix = np.zeros_like(matrix)
for j in range(5):
    mn, mx = matrix[:, j].min(), matrix[:, j].max()
    norm_matrix[:, j] = (matrix[:, j] - mn) / (mx - mn + 1e-9)

# 커스텀 컬러맵: white → ACCENT
cmap_r = LinearSegmentedColormap.from_list('wr', [WHITE, ACCENT])
cmap_b = LinearSegmentedColormap.from_list('wb', [WHITE, BLUE1])

fig_a, ax = plt.subplots(figsize=(10, 3.8), facecolor='white')
fig_a.patch.set_facecolor('white')
ax.set_facecolor('white')

for i in range(3):
    for j in range(5):
        nv   = norm_matrix[i, j]
        cmap = cmap_b if j >= 3 else cmap_r    # 결과(이직·자살)은 BLUE1
        rgba = cmap(nv)
        rect = mpatches.FancyBboxPatch(
            (j + 0.04, 2 - i + 0.04), 0.92, 0.92,
            boxstyle='round,pad=0.02',
            facecolor=rgba, edgecolor='white', linewidth=2,
            zorder=2
        )
        ax.add_patch(rect)
        # 수치 텍스트: 어두운 셀=흰색, 밝은 셀=DARK
        txt_col = WHITE if nv > 0.55 else DARK
        ax.text(j + 0.5, 2 - i + 0.5,
                f'{matrix[i, j]:.1f}%',
                ha='center', va='center',
                fontsize=13, fontweight='bold', color=txt_col, zorder=3)

# 컬럼 구분선 (침해 vs 결과)
ax.axvline(3.0, color='#BBBBBB', lw=1.5, ls='--', zorder=1)

# 축 레이블
ax.set_xlim(0, 5)
ax.set_ylim(0, 3)
ax.set_xticks([j + 0.5 for j in range(5)])
ax.set_xticklabels(cols, fontsize=11, color=DARK, linespacing=1.4)
ax.set_yticks([0.5, 1.5, 2.5])
ax.set_yticklabels(['고등학교', '중학교', '초등학교'],
                   fontsize=12, color=DARK, fontweight='bold')
ax.tick_params(length=0)
ax.spines[['top','right','left','bottom']].set_visible(False)

# 열 그룹 레이블
# 침해유형: 위쪽 / 결과: 아래쪽 x=4.0(이직고려 tick=3.5와 분리)
ax.text(1.5, 3.10, '【 침해 유형 】', ha='center', fontsize=10,
        color=ACCENT, fontweight='bold')
ax.text(4.0, -0.40, '【 결과 】', ha='center', fontsize=10,
        color=BLUE1, fontweight='bold', clip_on=False)

# 범례
legend = [
    mpatches.Patch(color=ACCENT, label='침해율 높음'),
    mpatches.Patch(color=BLUE1,  label='결과 발현율 높음'),
]
ax.legend(handles=legend, loc='upper right', fontsize=9,
          frameon=False, bbox_to_anchor=(1.0, 1.18), ncol=2)

fig_a.text(0.5, -0.06,
           'D1 교원 인권상황 실태조사 2024 (KOSSDA A1-2024-0073, n=10,888)  |  '
           '학교급별 각 지표 경험률 (%)  |  열 내 색상 강도: 상대적 높낮이',
           ha='center', fontsize=8, color=MUTED, style='italic')

plt.tight_layout(pad=0.3)
out_a = BASE + 'output/slide04_Q1_A_히트맵.png'
fig_a.savefig(out_a, dpi=200, bbox_inches='tight', facecolor='white')
plt.close(fig_a)
print(f'[A] 저장: {out_a}')

# ═══════════════════════════════════════════════════════════
# [B] 최취약 프로파일 누적 리스크 워터폴
# ═══════════════════════════════════════════════════════════
df_m = pd.DataFrame()
df_m['초등']   = (df_raw['SQ2'] == 2).astype(float)
df_m['중학교'] = (df_raw['SQ2'] == 3).astype(float)
df_m['규모']   = df_raw['SQ5']
df_m['사립']   = (df_raw['SQ4'] == 2).astype(float)
df_m['기간제'] = (df_raw['SQ8'] >= 2).astype(float)
df_m['남성']   = (df_raw['SQ9'] == 1).astype(float)
df_m['침해any']= ((df_raw['B2_1']==1)|(df_raw['B3_1']==1)|(df_raw['B5_1']==1)).astype(float)
df_m = df_m.dropna()

model = smf.logit(
    '침해any ~ 초등 + 중학교 + 규모 + 사립 + 기간제 + 남성',
    data=df_m
).fit(disp=0)

규모_min = int(df_m['규모'].min())
규모_max = int(df_m['규모'].max())

# 5개 프로파일: 기준 → +초등 → +대형 → +여성 → +정규직
profiles = pd.DataFrame([
    {'초등':0,'중학교':0,'규모':규모_min,'사립':0,'기간제':1,'남성':1},
    {'초등':1,'중학교':0,'규모':규모_min,'사립':0,'기간제':1,'남성':1},
    {'초등':1,'중학교':0,'규모':규모_max,'사립':0,'기간제':1,'남성':1},
    {'초등':1,'중학교':0,'규모':규모_max,'사립':0,'기간제':1,'남성':0},
    {'초등':1,'중학교':0,'규모':규모_max,'사립':0,'기간제':0,'남성':0},
])
probs = model.predict(profiles).values * 100   # %

step_labels = [
    '기준\n(고등·소형\n남성·기간제)',
    '+ 초등학교',
    '+ 대형 학교\n(규모 최대)',
    '+ 여성 교원',
    '+ 정규직',
]
deltas   = np.diff(probs, prepend=0)
deltas[0] = probs[0]    # 첫 바는 baseline 전체 높이
bottoms  = np.concatenate([[0], probs[:-1]])

bar_colors = [MUTED] + [ACCENT] * 3 + [DARK]   # 기준=회색, 증가=빨강, 최종=네이비

fig_b, ax2 = plt.subplots(figsize=(11, 5.5), facecolor='white')
fig_b.patch.set_facecolor('white')
ax2.set_facecolor('#FAFAFA')

x = np.arange(5)

# 누적 총량 배경 바 (연한 색) — 누적 리스크 쌓임 느낌 강화
for i in range(5):
    ax2.bar(x[i], probs[i], width=0.58,
            color=bar_colors[i], alpha=0.15,
            edgecolor='none', zorder=2)

bars = ax2.bar(x, deltas, bottom=bottoms, width=0.58,
               color=bar_colors, edgecolor='white', linewidth=1.2, zorder=3)

# 커넥터 선 (바와 바 사이 수평 연결)
for i in range(4):
    y_line = probs[i]
    ax2.plot([i + 0.29, i + 0.71], [y_line, y_line],
             color='#BBBBBB', lw=1.2, ls='--', zorder=2)

# 수치 라벨 — 증분(+X%p)
for i, (bot, dlt, prob, col) in enumerate(zip(bottoms, deltas, probs, bar_colors)):
    # 누적 확률 (바 상단)
    ax2.text(x[i], prob + 0.8, f'{prob:.1f}%',
             ha='center', va='bottom', fontsize=11,
             fontweight='bold', color=col)
    # 증분 (바 중앙, 첫 바 제외)
    if i > 0:
        ax2.text(x[i], bot + dlt / 2, f'+{dlt:.1f}%p',
                 ha='center', va='center', fontsize=9.5,
                 color=WHITE, fontweight='bold')

ax2.set_xticks(x)
ax2.set_xticklabels(step_labels, fontsize=10.5, color=DARK, linespacing=1.4)
ax2.set_ylabel('예측 침해 확률 (%)', fontsize=10, color=MUTED, labelpad=6)
ax2.set_ylim(0, 105)
ax2.yaxis.grid(True, color='#EEEEEE', linewidth=0.8)
ax2.set_axisbelow(True)
ax2.spines[['top','right']].set_visible(False)
ax2.spines[['left','bottom']].set_color('#DDDDDD')
ax2.tick_params(axis='x', length=0, pad=6)
ax2.tick_params(axis='y', labelsize=9, colors=MUTED, length=0)

# 최취약 교사 텍스트 (정규직 바 위에 단순 텍스트, 박스 없음)
# probs[4]+0.8 위치에 수치 라벨이 있으므로 충분히 위로 올림
ax2.text(x[4], probs[4] + 5.5,
         '최취약 교사\n초등·대형·여성·정규직',
         ha='center', va='bottom', fontsize=9,
         color=DARK, fontweight='bold', zorder=5)

fig_b.text(0.5, -0.04,
           'D1 교원 인권상황 실태조사 2024 (KOSSDA A1-2024-0073, n=10,888)  |  '
           '이분형 로지스틱 회귀 예측확률 (침해any)  |  각 단계 = 프로파일 조건 1개 추가',
           ha='center', fontsize=8, color=MUTED, style='italic')

plt.tight_layout(pad=0.5)
out_b = BASE + 'output/slide04_Q1_B_워터폴.png'
fig_b.savefig(out_b, dpi=200, bbox_inches='tight', facecolor='white')
plt.close(fig_b)
print(f'[B] 저장: {out_b}')
print(f'\n예측 확률: {" → ".join([f"{p:.1f}%" for p in probs])}')
print('✅ 완료')
