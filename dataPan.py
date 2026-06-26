import streamlit as st
import pandas as pd
import plotly.express as px

# 1. 移动端页面全局配置 (使用宽屏模式配合CSS压缩边界)
st.set_page_config(page_title="移动数据看板", page_icon="📱", layout="wide", initial_sidebar_state="collapsed")

# 2. 移动端专属 CSS 沉浸式注入
st.markdown("""
    <style>
    /* 隐藏 Streamlit 默认的顶部菜单、页脚水印，制造 App 沉浸感 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* 极致压缩移动端页面的上下左右边距 */
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 1rem !important;
        padding-left: 0.8rem !important;
        padding-right: 0.8rem !important;
    }
    
    /* 美化移动端 Tab 按钮，使其更像底部导航栏或分段控件 */
    .stTabs [data-baseweb="tab-list"] {
        display: flex;
        justify-content: space-between;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        flex: 1;
        text-align: center;
        padding: 8px 4px;
        background-color: #f1f3f5;
        border-radius: 8px;
        font-size: 14px; /* 适配手机字体大小 */
        white-space: nowrap;
    }
    .stTabs [aria-selected="true"] { 
        background-color: #007AFF !important; /* iOS 经典蓝 */
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

# 3. 容错加载函数 (保持不变)
@st.cache_data(show_spinner=False) # 加入缓存，防止手机端频繁刷新导致发烫
def safe_load_data(uploaded_file):
    if uploaded_file.name.endswith('.csv'):
        encodings = ['utf-8', 'gbk', 'utf-8-sig']
        for enc in encodings:
            try:
                uploaded_file.seek(0)
                return pd.read_csv(uploaded_file, encoding=enc)
            except Exception:
                continue
        return pd.DataFrame()
    else:
        try:
            uploaded_file.seek(0)
            return pd.read_excel(uploaded_file)
        except Exception:
            return pd.DataFrame()

# 4. 移动端主界面设计
st.markdown("<h3 style='text-align: center; margin-bottom: 0;'>📊 移动数据看板</h3>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray; font-size: 12px;'>随时随地，洞察数据</p>", unsafe_allow_html=True)

# 将原本侧边栏的上传功能移到主界面顶部核心区
uploaded_file = st.file_uploader("📁 点击选择或拍摄上传数据表", type=['xlsx', 'csv'])

if uploaded_file is not None:
    df = safe_load_data(uploaded_file)
    
    if df.empty:
        st.error("文件解析失败，请检查格式。")
    else:
        st.success(f"✅ 加载成功: {df.shape[0]}行 × {df.shape[1]}列")
        
        # 移动端简化版 Tabs（精简文字，适应手机屏幕宽度）
        tab1, tab2, tab3 = st.tabs(["💡 智能", "✍️ 动态表", "🔍 筛选"])
        
        current_cols = df.columns.tolist()
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        
        # --- Tab 1: 智能推荐 (手机上最方便，无需配置) ---
        with tab1:
            st.caption("AI 自动侦测数据为您生成的图表：")
            categorical_cols = df.select_dtypes(exclude=['number']).columns.tolist()
            if numeric_cols and categorical_cols:
                fig_bar = px.bar(df, x=categorical_cols[0], y=numeric_cols[0], template="plotly_white")
                # 移动端图表优化：去除多余留白，开启触摸互动
                fig_bar.update_layout(margin=dict(l=10, r=10, t=30, b=10), dragmode="pan")
                st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False}) # 隐藏右上角工具条防误触
            else:
                st.info("维度不足，请尝试其他选项卡。")
                
        # --- Tab 2: 动态编辑与图表 (折叠式设计) ---
        with tab2:
            st.caption("双击下方单元格即可在手机上改数：")
            # 限制表格在手机上的高度，防止无限往下滚
            edited_df = st.data_editor(df, use_container_width=True, num_rows="dynamic", height=250)
            
            # 【移动端核心适配】将长长的配置项折叠起来，把屏幕让给图表
            with st.expander("⚙️ 展开图表配置面板 (配置完可收起)", expanded=True):
                chart_type = st.selectbox("类型", ["柱状图", "折线图", "饼图"])
                x_axis = st.selectbox("X轴", current_cols, key="t2_x")
                y_axis = st.selectbox("Y轴", current_cols, key="t2_y")
                
            try:
                if "柱" in chart_type:
                    fig = px.bar(edited_df, x=x_axis, y=y_axis, template="plotly_white")
                elif "折线" in chart_type:
                    fig = px.line(edited_df, x=x_axis, y=y_axis, template="plotly_white")
                else:
                    fig = px.pie(edited_df, names=x_axis, values=y_axis, template="plotly_white")
                
                fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
                st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
            except:
                st.error("数据类型不匹配，请重新配置。")

        # --- Tab 3: 高级筛选 ---
        with tab3:
            # 同样使用折叠面板收纳筛选器
            with st.expander("🔍 展开筛选器", expanded=True):
                filter_col = st.selectbox("筛选字段", current_cols)
                unique_vals = df[filter_col].dropna().unique().tolist()
                selected_vals = st.multiselect("保留项", unique_vals, default=unique_vals[:min(3, len(unique_vals))])
            
            filtered_df = df[df[filter_col].isin(selected_vals)] if selected_vals else df.copy()
            st.caption(f"当前筛选剩余: {filtered_df.shape[0]} 行")
            
            if not filtered_df.empty:
                chart_type_t3 = st.selectbox("图表", ["柱状图", "折线图"], key="t3_c")
                x_t3 = st.selectbox("X轴", current_cols, key="t3_x")
                y_t3 = st.selectbox("Y轴", current_cols, key="t3_y")
                
                try:
                    fig3 = px.bar(filtered_df, x=x_t3, y=y_t3, template="plotly_white") if "柱" in chart_type_t3 else px.line(filtered_df, x=x_t3, y=y_t3, template="plotly_white")
                    fig3.update_layout(margin=dict(l=10, r=10, t=10, b=10))
                    st.plotly_chart(fig3, use_container_width=True, config={'displayModeBar': False})
                except:
                    pass
