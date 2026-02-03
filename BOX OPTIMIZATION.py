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
st.title("📦 برنامج محاكاة تعظيم حجم الصندوق (نسخة ديناميكية)")
st.markdown("""
هذا التطبيق يحل مسألة **Optimization** الكلاسيكية:
*لدينا قطعة كرتون بأبعاد متغيرة، نريد قص مربعات بمقدار $x$ من الزوايا لصنع صندوق مفتوح بأكبر حجم ممكن.*
""")
st.divider()

# --- القائمة الجانبية للمدخلات (Sidebar) ---
with st.sidebar:
    st.header("أبعاد قطعة الكرتون")
    # القيم الافتراضية
    L_sheet = st.number_input("طول الورقة (Length)", value=16.0, step=1.0)
    W_sheet = st.number_input("عرض الورقة (Width)", value=12.0, step=1.0)
    
    st.info("قم بتحريك المؤشر أدناه لتغيير قيمة القص")
    
    # أقصى قيمة لـ x هي نصف الضلع الأصغر
    max_x_cut = min(L_sheet, W_sheet) / 2.0
    
    # المؤشر (Slider) الذي يتحكم فيه الطالب
    x_val = st.slider("قيمة طول القص (x)", 0.0, max_x_cut - 0.1, 1.0, 0.05)

# --- الحسابات الرياضية ---
def calculate_volume(x, L, W):
    return x * (L - 2*x) * (W - 2*x)

# حساب القيمة العظمى رياضياً
# المشتقة: V' = 12x^2 - 4(L+W)x + LW = 0
a = 12
b = -4 * (L_sheet + W_sheet)
c = L_sheet * W_sheet
delta = b**2 - 4*a*c

if delta >= 0:
    root1 = (-b - np.sqrt(delta)) / (2*a)
    optimal_x = root1
else:
    optimal_x = 0

max_volume = calculate_volume(optimal_x, L_sheet, W_sheet)
current_volume = calculate_volume(x_val, L_sheet, W_sheet)

# أبعاد الصندوق الحالية
box_length = L_sheet - 2*x_val
box_width = W_sheet - 2*x_val

# --- عرض النتائج الرقمية ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("قيمة x الحالية", f"{x_val:.2f}")
col2.metric("الحجم الحالي", f"{current_volume:.2f}")
col3.metric("القيمة العظمى (أفضل x)", f"{optimal_x:.2f}", delta_color="off")
col4.metric("أقصى حجم ممكن", f"{max_volume:.2f}", delta_color="off")

st.divider()

# --- الرسم البياني والمحاكاة ---
c1, c2 = st.columns([1, 1])

# الرسم الأول: محاكاة قطعة الكرتون
with c1:
    st.subheader("1. محاكاة القص (Visualizing the Cut)")
    fig_shape, ax_shape = plt.subplots(figsize=(5, 4))
    
    rect_main = patches.Rectangle((0, 0), L_sheet, W_sheet, linewidth=2, edgecolor='#2c3e50', facecolor='#ecf0f1')
    ax_shape.add_patch(rect_main)
    
    corners = [
        (0, 0), (L_sheet-x_val, 0), (0, W_sheet-x_val), (L_sheet-x_val, W_sheet-x_val)
    ]
    for corner in corners:
        rect_cut = patches.Rectangle(corner, x_val, x_val, linewidth=1, edgecolor='red', facecolor='#e74c3c', alpha=0.6)
        ax_shape.add_patch(rect_cut)
        
    base_rect = patches.Rectangle((x_val, x_val), box_length, box_width, linewidth=2, linestyle='--', edgecolor='blue', facecolor='none')
    ax_shape.add_patch(base_rect)
    
    ax_shape.set_xlim(-1, L_sheet + 1)
    ax_shape.set_ylim(-1, W_sheet + 1)
    ax_shape.set_aspect('equal')
    ax_shape.set_title(f"Base Dimensions: {box_length:.1f} x {box_width:.1f}")
    st.pyplot(fig_shape)

# الرسم الثاني: منحنى الدالة
with c2:
    st.subheader("2. منحنى دالة الحجم (Optimization Graph)")
    fig_graph, ax_graph = plt.subplots(figsize=(5, 4))
    
    x_range = np.linspace(0, max_x_cut, 100)
    y_range = calculate_volume(x_range, L_sheet, W_sheet)
    
    ax_graph.plot(x_range, y_range, label='V(x)', color='#3498db', linewidth=2)
    ax_graph.scatter([optimal_x], [max_volume], color='green', zorder=5, label='Max Value')
    ax_graph.scatter([x_val], [current_volume], color='red', s=100, zorder=5, label='Current Point')
    
    ax_graph.set_xlabel('x')
    ax_graph.set_ylabel('Volume')
    ax_graph.grid(True, linestyle='--', alpha=0.5)
    ax_graph.legend()
    st.pyplot(fig_graph)

# --- المعادلات الديناميكية (الجزء المعدل) ---
st.divider()
st.subheader("شرح المعادلات (يتم التحديث تلقائياً):")

# دالة مساعدة لتنسيق الأرقام (حذف .0 اذا كان الرقم صحيح)
def fmt(num):
    return f"{int(num)}" if num.is_integer() else f"{num:.1f}"

# تجهيز القيم للمعادلة
L_str = fmt(L_sheet)
W_str = fmt(W_sheet)
coeff_b_val = fmt(4 * (L_sheet + W_sheet)) # معامل x في المشتقة
coeff_c_val = fmt(L_sheet * W_sheet)       # الحد المطلق في المشتقة

# معادلة الحجم
st.markdown("##### 1. دالة الحجم بناءً على الأبعاد المدخلة:")
st.latex(rf"V(x) = x({L_str} - 2x)({W_str} - 2x)")

# معادلة المشتقة
st.markdown("##### 2. المشتقة الأولى لإيجاد النقاط الحرجة:")
st.markdown(f"نقوم بفك الأقواس والاشتقاق لنحصل على المعادلة $12x^2 - 4(L+W)x + LW = 0$:")
st.latex(rf"\frac{{dV}}{{dx}} = 12x^2 - {coeff_b_val}x + {coeff_c_val} = 0")

st.markdown(f"""
عند حل هذه المعادلة التربيعية، نجد أن قيمة **x** التي تعطي أكبر حجم هي **{optimal_x:.2f}**.
""")
