import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# إعداد صفحة التطبيق
st.set_page_config(page_title="Optimization Problem Solver", layout="wide")

# --- CSS لتنسيق النصوص العربية ودعم الاتجاه من اليمين لليسار ---
st.markdown("""
<style>
    .main { direction: rtl; }
    h1, h2, h3, p, div { text-align: right; }
    .stMetric { text-align: center; }
</style>
""", unsafe_allow_html=True)

# --- العنوان والمقدمة ---
st.title("📦 برنامج محاكاة تعظيم حجم الصندوق")
st.markdown("""
هذا التطبيق يحل مسألة **Optimization** الكلاسيكية:
*لدينا قطعة كرتون بأبعاد محددة، نريد قص مربعات بمقدار $x$ من الزوايا لصنع صندوق مفتوح بأكبر حجم ممكن.*
""")
st.divider()

# --- القائمة الجانبية للمدخلات (Sidebar) ---
with st.sidebar:
    st.header("أبعاد قطعة الكرتون")
    # القيم الافتراضية 16 و 12 كما في مسألتك
    L_sheet = st.number_input("طول الورقة (Length)", value=16.0, step=1.0)
    W_sheet = st.number_input("عرض الورقة (Width)", value=12.0, step=1.0)
    
    st.info("قم بتحريك المؤشر أدناه لتغيير قيمة القص")
    
    # أقصى قيمة لـ x هي نصف الضلع الأصغر
    max_x_cut = min(L_sheet, W_sheet) / 2.0
    
    # المؤشر (Slider) الذي يتحكم فيه الطالب/المستخدم
    x_val = st.slider("قيمة طول القص (x)", 0.0, max_x_cut - 0.1, 1.0, 0.05)

# --- الحسابات الرياضية ---
# معادلة الحجم: V = x * (L - 2x) * (W - 2x)
def calculate_volume(x, L, W):
    return x * (L - 2*x) * (W - 2*x)

# حساب القيمة العظمى رياضياً (باستخدام قانون المشتقة للمعادلة التربيعية)
# المعادلة بعد الضرب: V = 4x^3 - 2(L+W)x^2 + LWx
# المشتقة: V' = 12x^2 - 4(L+W)x + LW = 0
# الحل بالقانون العام
a = 12
b = -4 * (L_sheet + W_sheet)
c = L_sheet * W_sheet
delta = b**2 - 4*a*c
if delta >= 0:
    root1 = (-b - np.sqrt(delta)) / (2*a) # نأخذ الجذر الأصغر لأنه هو المقبول فيزيائياً
    optimal_x = root1
else:
    optimal_x = 0

max_volume = calculate_volume(optimal_x, L_sheet, W_sheet)
current_volume = calculate_volume(x_val, L_sheet, W_sheet)

# أبعاد الصندوق الحالية
box_length = L_sheet - 2*x_val
box_width = W_sheet - 2*x_val
box_height = x_val

# --- عرض النتائج الرقمية ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("قيمة x الحالية", f"{x_val:.2f} in")
col2.metric("الحجم الحالي", f"{current_volume:.2f} in³")
col3.metric("القيمة العظمى لـ x (الحل الأمثل)", f"{optimal_x:.2f} in", delta_color="off")
col4.metric("أقصى حجم ممكن", f"{max_volume:.2f} in³", delta_color="off")

st.divider()

# --- الرسم البياني والمحاكاة ---
c1, c2 = st.columns([1, 1])

# الرسم الأول: محاكاة قطعة الكرتون والقص
with c1:
    st.subheader("1. محاكاة القص (Visualizing the Cut)")
    fig_shape, ax_shape = plt.subplots(figsize=(5, 4))
    
    # رسم الورقة الأصلية
    rect_main = patches.Rectangle((0, 0), L_sheet, W_sheet, linewidth=2, edgecolor='#2c3e50', facecolor='#ecf0f1')
    ax_shape.add_patch(rect_main)
    
    # رسم المربعات المقصوصة (الزوايا)
    corners = [
        (0, 0),                 # أسفل يسار
        (L_sheet-x_val, 0),     # أسفل يمين
        (0, W_sheet-x_val),     # أعلى يسار
        (L_sheet-x_val, W_sheet-x_val) # أعلى يمين
    ]
    
    for corner in corners:
        rect_cut = patches.Rectangle(corner, x_val, x_val, linewidth=1, edgecolor='red', facecolor='#e74c3c', alpha=0.6)
        ax_shape.add_patch(rect_cut)
        
    # رسم خطوط الثني (قاعدة الصندوق)
    base_rect = patches.Rectangle((x_val, x_val), box_length, box_width, linewidth=2, linestyle='--', edgecolor='blue', facecolor='none')
    ax_shape.add_patch(base_rect)
    
    # إعدادات الرسم
    ax_shape.set_xlim(-1, L_sheet + 1)
    ax_shape.set_ylim(-1, W_sheet + 1)
    ax_shape.set_aspect('equal')
    ax_shape.set_title(f"Box Base: {box_length:.1f} x {box_width:.1f}")
    st.pyplot(fig_shape)

# الرسم الثاني: منحنى الدالة
with c2:
    st.subheader("2. منحنى دالة الحجم (Optimization Graph)")
    fig_graph, ax_graph = plt.subplots(figsize=(5, 4))
    
    # توليد بيانات المنحنى
    x_range = np.linspace(0, max_x_cut, 100)
    y_range = calculate_volume(x_range, L_sheet, W_sheet)
    
    # رسم المنحنى
    ax_graph.plot(x_range, y_range, label='V(x)', color='#3498db', linewidth=2)
    
    # نقطة القيمة العظمى
    ax_graph.scatter([optimal_x], [max_volume], color='green', zorder=5, label='Max Volume')
    ax_graph.text(optimal_x, max_volume + 5, f'Max at x={optimal_x:.2f}', color='green', fontsize=9)

    # النقطة الحالية (تتحرك مع المؤشر)
    ax_graph.scatter([x_val], [current_volume], color='red', s=100, zorder=5, label='Current x')
    
    ax_graph.set_xlabel('Cut Size (x)')
    ax_graph.set_ylabel('Volume')
    ax_graph.grid(True, linestyle='--', alpha=0.5)
    ax_graph.legend()
    st.pyplot(fig_graph)

# --- المعادلات (للشرح) ---
st.divider()
st.subheader("شرح المعادلات:")
st.latex(r'''
V(x) = x(16 - 2x)(12 - 2x)
''')
st.markdown("لإيجاد القيمة العظمى، نوجد المشتقة ونساويها بالصفر:")
st.latex(r'''
\frac{dV}{dx} = 12x^2 - 112x + 192 = 0
''')
