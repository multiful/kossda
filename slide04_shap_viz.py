"""
Slide 04 Q1 보조 — SHAP 변수 중요도 (RandomForest, 침해any)
구조변수 6개 중 어떤 것이 침해 예측에 가장 기여하는지 설명
design.md 준수: 제목 없음, ACCENT/BLUE1 2색, footer 출처, annotate 금지
"""
import pyreadstat
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.font_manager as fm
from sklearn.ensemble import RandomForestClassifier
import shap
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

BASE = '/Users/baiohelseu/Desktop/Project/kossda/'
df_raw, _ = pyreadstat.read_sav(
    BASE + 'data/교원 인권상황 실태조사,2024/kor_data_20240073.sav'
)

# ── 피처 구성 (Track A와 동일 구조변수) ──────────────────────
df = pd.DataFrame()
df['초등학교']   = (df_raw['SQ2'] == 2).astype(int)
df['중학교']     = (df_raw['SQ2'] == 3).astype(int)
df['학교 규모']  = pd.to_numeric(df_raw['SQ5'], errors='coerce')
df['사립학교']   = (df_raw['SQ4'] == 2).astype(int)
df['기간제 교원']= (pd.to_numeric(df_raw['SQ8'], errors='coerce') >= 2).astype(int)
df['남성']       = (df_raw['SQ9'] == 1).astype(int)

# 침해any = 학생·보호자·관리자 중 하나라도
for v in ['B2_1', 'B3_1', 'B5_1']:
    df_raw[v] = pd.to_numeric(df_raw[v], errors='coerce')
df['침해any'] = ((df_raw['B2_1'] == 1) |
                  (df_raw['B3_1'] == 1) |
                  (df_raw['B5_1'] == 1)).astype(int)
df = df.dropna()

features = ['초등학교', '중학교', '학교 규모', '사립학교', '기간제 교원', '남성']
X = df[features]
y = df['침해any']

# ── RandomForest ─────────────────────────────────────────────
rf = RandomForestClassifier(
    n_estimators=300, max_depth=6,
    random_state=42, n_jobs=-1
)
rf.fit(X, y)
print(f'RF 학습 완료 | 샘플 n={len(X):,} | 침해율 {y.mean()*100:.1f}%')

# ── SHAP ─────────────────────────────────────────────────────
sample = X.sample(n=min(4000, len(X)), random_state=42)
explainer   = shap.TreeExplainer(rf)
sv_raw = explainer.shap_values(sample)
# shap 0.49+: shape (samples, features, classes) → 침해(1) 클래스 추출
if sv_raw.ndim == 3:
    sv_pos = sv_raw[:, :, 1]
else:                      # 구버전: list[class1]
    sv_pos = sv_raw[1]

mean_abs    = np.abs(sv_pos).mean(axis=0)         # 평균 |SHAP|
mean_signed = sv_pos.mean(axis=0)                 # 부호 (방향)

shap_df = pd.DataFrame({
    'label':     features,
    'importance': mean_abs,
    'direction':  np.sign(mean_signed),
})
# r 크기 내림차순 → barh는 아래→위이므로 오름차순 정렬
shap_df = shap_df.sort_values('importance', ascending=True).reset_index(drop=True)

colors = [ACCENT if d >= 0 else BLUE1 for d in shap_df['direction']]

# ── 시각화 ───────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5), facecolor='white')
fig.patch.set_facecolor('white')
ax.set_facecolor('#FAFAFA')

ax.barh(shap_df['label'], shap_df['importance'],
        color=colors, height=0.55,
        edgecolor='white', linewidth=0.8)

# 수치 라벨 (막대 바깥)
xmax = shap_df['importance'].max()
for i, (val, col) in enumerate(zip(shap_df['importance'], colors)):
    ax.text(val + xmax * 0.02, i, f'{val:.4f}',
            va='center', fontsize=10, color=col, fontweight='bold')

ax.set_xlim(0, xmax * 1.28)
ax.set_xlabel('평균 |SHAP 값| — 침해 예측 기여도 (클수록 중요)',
              fontsize=9, color=MUTED, labelpad=6)
ax.xaxis.grid(True, color='#EEEEEE', linewidth=0.8)
ax.set_axisbelow(True)
ax.spines[['top', 'right', 'left']].set_visible(False)
ax.spines['bottom'].set_color('#DDDDDD')
ax.tick_params(axis='x', labelsize=9,  colors=MUTED, length=0)
ax.tick_params(axis='y', labelsize=11, colors=DARK,  length=0)

legend = [
    mpatches.Patch(color=ACCENT, label='침해 위험 ↑ 요인'),
    mpatches.Patch(color=BLUE1,  label='침해 위험 ↓ 요인'),
]
ax.legend(handles=legend, loc='lower right', fontsize=9, frameon=False)

fig.text(0.5, -0.04,
         'D1 교원 인권상황 실태조사 2024 (KOSSDA A1-2024-0073, n=10,888)  |  '
         'RandomForest (n_estimators=300, max_depth=6)  |  SHAP TreeExplainer',
         ha='center', fontsize=8, color=MUTED, style='italic')

plt.tight_layout(pad=0.5)
out = BASE + 'output/slide04_4-4_SHAP중요도.png'
fig.savefig(out, dpi=200, bbox_inches='tight', facecolor='white')
print(f'저장: {out}')
plt.close(fig)
print('✅ 완료')
