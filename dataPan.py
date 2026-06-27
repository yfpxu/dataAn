import streamlit as st
import pandas as pd
import plotly.express as px

# 1. 移动端页面全局配置
st.set_page_config(page_title="移动智能 BI 数据可视化工作台", page_icon="📱", layout="wide", initial_sidebar_state="collapsed")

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
        font-size: 13px; /* 适配手机短标题 */
        white-space: nowrap;
    }
    .stTabs [aria-selected="true"] { 
        background-color: #007AFF !important; /* iOS 经典蓝色 */
        color: white !important;
    }
    
    /* 移动端筛选面板美化 */
    .filter-box {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #007AFF;
        margin-bottom: 0.8rem;
    }
    </style>
""", unsafe_allow_html=True)

# 3. 【核心修复】具备多编码/多引擎自适应容错的文件读取函数
@st.cache_data(show_spinner=False)  # 移动端加入缓存，防止频繁滑动或改数时手机重复读取文件发烫
def safe_load_data(uploaded_file):
    file_name = uploaded_file.name
    
    # ---- 处理 CSV 文件 ----
    if file_name.endswith('.csv'):
        # 依次尝试：UTF-8, GBK, GB18030, UTF-8-SIG (能剥离Excel导出的不可见BOM头)
        encodings = ['utf-8', 'gbk', 'gb18030', 'utf-8-sig', 'latin1']
        
        for enc in encodings:
            try:
                # 【关键动作】：每次尝试前，必须把文件读取指针拨回开头
                uploaded_file.seek(0)  
                df = pd.read_csv(uploaded_file, encoding=enc)
                return df, enc
            except (UnicodeDecodeError, Exception):
                continue # 如果这种编码报错，捕获异常并悄悄尝试下一种
                
        # 如果穷举所有编码都失败，再抛出人工提示
        raise ValueError("无法使用常见编码（如 UTF-8, GBK 等）解析该 CSV 文件。")
        
    # ---- 处理 Excel 文件 ----
    else:
        # Excel 主要应对版本过老或依赖库缺失引起的引擎故障
        engines = ['openpyxl', 'xlrd']
        for engine in engines:
            try:
                uploaded_file.seek(0)
                df = pd.read_excel(uploaded_file, engine=engine)
                return df, f"Excel ({engine})"
            except Exception:
                continue
        raise ValueError("无法解析该 Excel 文件，请确保其未加密且格式正确。")

# 4. 移动端主界面顶导
st.markdown("<h3 style='text-align: center; margin-bottom: 0;'>📱 移动智能数据看板</h3>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray; font-size: 12px; margin-bottom: 1.5rem;'>多文件多编码自适应，随时随地洞察数据</p>", unsafe_allow_html=True)

# 将文件上传和路由从侧边栏移到主屏幕顶部，更符合手机单手操作
uploaded_files = st.file_uploader(
    "📁 批量选择或拖入数据文件 (支持多个)", 
    type=['xlsx', 'xls', 'csv'], 
    accept_multiple_files=True
)

selected_file = None
if uploaded_files:
    if len(uploaded_files) > 1:
        # 手机端的清爽文件切换器
        selected_file = st.selectbox(
            "🗂️ 切换当前分析的目标文件：",
            options=uploaded_files,
            format_func=lambda x: x.name,
            key="mobile_file_selector"
        )
    else:
        selected_file = uploaded_files[0]

# 5. 数据联动及可视化逻辑
if selected_file is not None:
    try:
        # 接入上方定义的安全容错函数读取
        df, parse_method = safe_load_data(selected_file)
        
        if df.empty:
            st.error("⚠️ 读取到的数据集为空，请检查文件内容。")
        else:
            # 轻量级成功提示横幅（手机上用 toast 比大面积的 warning 体验好）
            st.toast(f"成功解码并加载: {selected_file.name} ({parse_method.upper()})", icon="✅")
            st.markdown(f"<p style='color:#2b579a; font-size:12px; text-align:center;'>当前激活文件: <b>{selected_file.name}</b> ({df.shape[0]}行 × {df.shape[1]}列)</p>", unsafe_allow_html=True)
            
            # 移动端超紧凑分段标签
            tab1, tab2, tab3 = st.tabs(["💡 智能生成", "🛠️ 改数与筛选", "📋 原始预览"])
            
            # 公用字段嗅探
            current_cols = df.columns.tolist()
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            categorical_cols = df.select_dtypes(exclude=['number']).columns.tolist()
            
            # --- Tab 1: 智能推荐 (手机即开即用) ---
            with tab1:
                st.caption("✨ 根据表头维度，AI 自动为您生成的洞察图表：")
                if numeric_cols and categorical_cols:
                    fig_bar = px.bar(df, x=categorical_cols[0], y=numeric_cols[0], template="plotly_white")
                    # 移动端图表视效极致微调：去除过宽白边，开启触摸平移，关闭右上角工具条防误触
                    fig_bar.update_layout(margin=dict(l=10, r=10, t=30, b=10), dragmode="pan")
                    st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False})
                else:
                    st.info("数据表维度不足以自动生成图表，请尝试在【改数与筛选】中手动配置。")
                    
            # --- Tab 2: 动态编辑 + 筛选 + 最终子集预览 (三剑合璧) ---
            with tab2:
                st.caption("✏️ 双击下方表格即可改数，向下滑动可新增行：")
                
                # 【步骤一】数据动态编辑器（限制在手机上的最大高度为240px，防止无限向下滚动）
                edited_df = st.data_editor(df, use_container_width=True, num_rows="dynamic", height=240, key=f"mob_edit_{selected_file.name}")
                
                if not edited_df.empty:
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    # 【步骤二】移动端折叠式筛选面板
                    with st.expander("🔍 展开/收起 数据条件筛选面板", expanded=True):
                        st.markdown('<div class="filter-box">', unsafe_allow_html=True)
                        t2_cols = edited_df.columns.tolist()
                        filter_col_t2 = st.selectbox("1. 要过滤的字段", t2_cols, index=0, key=f"mob_fcol_{selected_file.name}")
                        
                        unique_values_t2 = edited_df[filter_col_t2].dropna().unique().tolist()
                        selected_values_t2 = st.multiselect(
                            "2. 勾选保留的数据项", 
                            options=unique_values_t2, 
                            default=unique_values_t2[:min(3, len(unique_values_t2))],
                            key=f"mob_ms_{selected_file.name}"
                        )
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                    # 计算经过编辑和筛选的“黄金交集数据”
                    t2_filtered_df = edited_df[edited_df[filter_col_t2].isin(selected_values_t2)] if selected_values_t2 else edited_df.copy()
                    
                    if t2_filtered_df.empty:
                        st.warning("⚠️ 当前过滤条件下的有效数据为空，请重新勾选。")
                    else:
                        # 【步骤三】折叠预览“修改+过滤”后的真实子集，让手机用户心里有底
                        with st.expander(f"👁️ 查看筛选后用于绘图的纯净数据 (剩 {t2_filtered_df.shape[0]} 行)", expanded=False):
                            st.dataframe(t2_filtered_df, use_container_width=True, hide_index=True, height=180)
                        
                        # 【步骤四】移动端紧凑的图表配置项
                        with st.expander("🎨 图表呈现维度配置", expanded=False):
                            chart_type = st.selectbox("选择样式", ["柱状图", "折线图", "面积图", "饼图"], key=f"mob_type_{selected_file.name}")
                            x_axis = st.selectbox("横坐标 (X轴)", t2_cols, key=f"mob_x_{selected_file.name}")
                            
                            t2_num_cols = t2_filtered_df.select_dtypes(include=['number']).columns.tolist()
                            default_y_idx = t2_cols.index(t2_num_cols[0]) if t2_num_cols else 0
                            y_axis = st.selectbox("纵坐标 (Y轴)", t2_cols, index=default_y_idx, key=f"mob_y_{selected_file.name}")
                            
                        # 【步骤五】渲染移动端最优图表
                        try:
                            title_str = f"<b>{chart_type}</b>：{y_axis} 随 {x_axis}"
                            if "柱" in chart_type:
                                fig = px.bar(t2_filtered_df, x=x_axis, y=y_axis, title=title_str, template="plotly_white", color_discrete_sequence=px.colors.qualitative.Safe)
                            elif "折线" in chart_type:
                                fig = px.line(t2_filtered_df, x=x_axis, y=y_axis, title=title_str, template="plotly_white", color_discrete_sequence=px.colors.qualitative.Safe)
                            elif "面积" in chart_type:
                                fig = px.area(t2_filtered_df, x=x_axis, y=y_axis, title=title_str, template="plotly_white", color_discrete_sequence=px.colors.qualitative.Safe)
                            else:
                                fig = px.pie(t2_filtered_df, names=x_axis, values=y_axis, title=title_str, template="plotly_white", color_discrete_sequence=px.colors.qualitative.Safe)
                                
                            fig.update_layout(margin=dict(l=10, r=10, t=40, b=10))
                            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
                        except Exception:
                            st.error("绘图失败，请检查选定的轴与数据类型是否匹配。")
                            
            # --- Tab 3: 全量原始预览 ---
            with tab3:
                st.caption("📊 文件上传时的原始全量快照：")
                st.dataframe(df, use_container_width=True, hide_index=True)

    except Exception as e:
        # 万一终极兜底策略也失效了，给出一个友好的错误提示
        st.error(f"❌ 容错系统竭力拦截：由于深层文件格式破坏或损坏，应用无法继续加载此文件。详情: {e}")
else:
    # 移动端专属：无文件上传时的“原生感”引导大面积卡片
    st.markdown("""
        <div style='text-align: center; margin-top: 5vh; padding: 2.5rem 1rem; border: 2px dashed #ced4da; border-radius: 12px; background-color: #f8f9fa;'>
            <p style='font-size: 48px; margin-bottom:0;'>📥</p>
            <h4 style='color: #495057; font-weight: 600; margin-top: 10px;'>等待导入数据</h4>
            <p style='color: #6c757d; font-size: 13px;'>您可以在手机上选择或跨 App 分享 Excel / CSV 报表至此处。应用自带强大抗错机制，确保移动端不闪退。</p>
        </div>
    """, unsafe_allow_html=True)
