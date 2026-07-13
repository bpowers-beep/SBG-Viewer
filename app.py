import streamlit as st
import pandas as pd
import numpy as np
import csv
import io

# Updated to include the target/bullseye favicon for the browser tab and toolbar
st.set_page_config(page_title="SBG Conferencing Portal", page_icon="🎯", layout="wide")

# Custom CSS injected directly to build premium cards and the highlighted metric circle
st.markdown("""
<style>
    /* HIGHLIGHT & CIRCLE EFFECT FOR OVERALL SCORE */
    [data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        color: #1e293b !important;
    }
    [data-testid="stMetric"] {
        background-color: #f0fdf4; /* Light green subtle shading highlight */
        border: 3px solid #28a745;  /* Strong green border mimicking a clean hand-drawn circle */
        border-radius: 50px;       /* Heavily rounded corners to circle the data score */
        padding: 15px 25px !important;
        text-align: center;
        box-shadow: 0 0 15px rgba(40, 167, 69, 0.2); /* Soft glowing aura emphasis */
        display: inline-block;
    }
    
    /* SCI-FI SCIENCE MULTICOLOR GRADIENT TEXT FOR STUDENT NAME */
    .science-name {
        font-family: 'Courier New', Courier, monospace;
        font-size: 3.2rem;
        font-weight: 900;
        background: linear-gradient(45deg, #1d4ed8, #7e22ce, #ec4899, #f43f5e, #f97316);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -1px;
        margin-bottom: 0px;
        padding-bottom: 0px;
        display: inline-block;
    }
    
    /* Styling for the main outer standard category cards */
    .standard-card {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        border-top: 5px solid #6c757d;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    /* Assignment level inner cards */
    .assignment-card {
        background-color: #f8f9fa;
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 12px;
        border-left: 5px solid #d3d3d3;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    /* Pill shape badges for grading marks */
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: bold;
        color: white;
        margin-top: 6px;
    }
    .badge-rt { background-color: #28a745; } /* Green */
    .badge-ct { background-color: #ffc107; color: #212529; } /* Yellow */
    .badge-ts { background-color: #fd7e14; } /* Orange */
    .badge-ne { background-color: #dc3545; } /* Red */
    .badge-js { background-color: #ec4899; } /* Pink background for JS Badge */
    .badge-num { background-color: #17a2b8; } /* Teal */
</style>
""", unsafe_allow_html=True)

st.title("📊 SBG Mastery Conferencing Portal")
st.caption("One-on-One Student Data Dashboard")

# Initialize session state tracking
if "uploaded_file" not in st.session_state:
    st.session_state.uploaded_file = None
if "current_student" not in st.session_state:
    st.session_state.current_student = None

with st.sidebar:
    st.header("⚙️ Control Panel")
    file = st.file_uploader("Upload Practice Gradebook CSV", type=["csv"])
    if file:
        st.session_state.uploaded_file = file

if st.session_state.uploaded_file is None:
    st.info("👋 Welcome! Please upload your Edsby Gradebook CSV file in the left sidebar to begin.")
else:
    # Read using python's native csv engine to bypass row structure variant errors
    try:
        file_bytes = st.session_state.uploaded_file.getvalue()
        file_text = file_bytes.decode('utf-8', errors='ignore')
        
        raw_rows = []
        reader = csv.reader(io.StringIO(file_text))
        for row in reader:
            raw_rows.append(row)
            
        # Pad shorter lines dynamically to ensure full rectangular data integrity
        max_cols = max(len(r) for r in raw_rows)
        sanitized_rows = [r + [''] * (max_cols - len(r)) for r in raw_rows]
        
        # Build pandas DataFrame securely
        df = pd.DataFrame(sanitized_rows)
    except Exception as parse_err:
        st.error(f"Error parsing raw CSV records cleanly: {parse_err}")
        st.stop()
    
    assignment_names = df.iloc[0]          
    standards_row = df.iloc[2]             
    students_df = df.iloc[10:].copy()
    row_0_list = [str(x).strip() for x in df.iloc[0].tolist()]
    
    try:
        student_id_idx = row_0_list.index('Student ID')
        overall_avg_idx = row_0_list.index('Overall Average')
        first_name_idx = row_0_list.index('First Name')
        last_name_idx = row_0_list.index('Last Name')
    except ValueError as e:
        st.error(f"Missing required columns (Verify row 0 names like 'Student ID', 'Overall Average'): {e}")
        st.stop()
        
    t1_marker = 'Trimester 1 2025-26'
    t2_marker = 'Trimester 2 2025-26'
    t3_marker = 'Trimester 3 2025-26'
    
    t1_idx = row_0_list.index(t1_marker) if t1_marker in row_0_list else 999
    t2_idx = row_0_list.index(t2_marker) if t2_marker in row_0_list else 999
    t3_idx = row_0_list.index(t3_marker) if t3_marker in row_0_list else 999
    
    students_df['Clean_ID'] = students_df.iloc[:, student_id_idx].astype(str).str.extract(r'(\d+)')
    students_df['Clean_ID'] = students_df['Clean_ID'].fillna("").str.strip()
    
    students_df['Student_Name'] = (
        students_df.iloc[:, first_name_idx].astype(str).str.strip() + " " + 
        students_df.iloc[:, last_name_idx].astype(str).str.strip()
    )

    meta_indices = [0, first_name_idx, last_name_idx, row_0_list.index('Edsby ID') if 'Edsby ID' in row_0_list else -1, student_id_idx, overall_avg_idx]
    
    standards_dict = {}
    for idx in range(len(df.columns)):
        if idx not in meta_indices and idx < len(standards_row):
            raw_std = str(standards_row.iloc[idx]).strip()
            asm_name = str(assignment_names.iloc[idx]).strip()
            
            if raw_std and raw_std not in ['nan', '-1', '0', 'Assessment Column ID', 'Assessment Column ID ']:
                clean_std = raw_std.replace("MS.Science.8:", "")
                if clean_std not in standards_dict:
                    standards_dict[clean_std] = []
                standards_dict[clean_std].append((idx, asm_name))

    # Master UI Control Flow
    if st.session_state.current_student is None:
        st.write("---")
        st.subheader("🔑 Student Sign-In Terminal")
        code_input = st.text_input("Enter your Student ID Number:", key="student_gate")
        
        if code_input:
            cleaned_input = "".join(filter(str.isdigit, str(code_input)))
            if cleaned_input in students_df['Clean_ID'].values:
                st.session_state.current_student = cleaned_input
                st.rerun()
            else:
                st.error("ID Number not recognized.")
    else:
        student_row = students_df[students_df['Clean_ID'] == st.session_state.current_student].iloc[0]
        s_name = student_row['Student_Name']
        s_avg = student_row.iloc[overall_avg_idx]
        
        c1, c2 = st.columns([3, 1])
        with c1:
            # Replaced the icon with the custom multicolor scientific gradient class
            st.markdown(f'<div class="science-name">{s_name}</div>', unsafe_allow_html=True)
            st.write(f"**Student ID Number:** `{st.session_state.current_student}`")
        with c2:
            st.metric(label="Overall Grade Average", value=f"{s_avg}%")
            
        if st.button("🔄 Next Student / Reset Terminal", type="primary"):
            st.session_state.current_student = None
            st.rerun()
            
        st.write("---")
        st.markdown("### 🎯 Progress Breakdown By Standard Category")
        
        color_map = {
            "RT": ("🟢 Right on Target (RT)", "badge-rt", "#28a745"),
            "CT": ("🟡 Close to Target (CT)", "badge-ct", "#ffc107"),
            "TS": ("🟠 Target Support (TS)", "badge-ts", "#fd7e14"),
            "NE": ("🔴 No Evidence (NE)", "badge-ne", "#dc3545"),
            "JS": ("Just Starting (JS)", "badge-js", "#ec4899")
        }
        
        # Priority mapping for dynamic color sorting (RT top, NE bottom)
        priority_map = {"RT": 1, "CT": 2, "TS": 3, "JS": 4, "NE": 5, "No Code": 6}

        def render_cards_grid(items_list):
            if not items_list:
                st.caption("No evidence points logged for this timeframe.")
                return
            cols = st.columns(2)  
            for index, item in enumerate(items_list):
                target_col = cols[index % 2]
                with target_col:
                    st.markdown(f"""
                    <div class="assignment-card" style="border-left-color: {item['hex']};">
                        <span style="font-size:0.95rem; font-weight:600; color:#333;">{item['name']}</span><br/>
                        <span class="badge {item['badge_class']}">{item['score_label']}</span>
                    </div>
                    """, unsafe_allow_html=True)

        standard_categories = list(standards_dict.keys())
        
        # Gathering all card structures into an organized array first to sort them properly
        compiled_cards = []
        
        for standard_cat in standard_categories:
            assignments = standards_dict[standard_cat]
            cat_scores = []
            t1_items, t2_items, t3_items = [], [], []
            
            for idx, asm_name in assignments:
                raw_grade = str(student_row.iloc[idx]).strip()
                if raw_grade and raw_grade != 'nan' and raw_grade != '':
                    cfg = color_map.get(raw_grade, (f"Mark: {raw_grade}", "badge-num", "#17a2b8"))
                    item_data = {
                        "name": asm_name,
                        "score_label": cfg[0],
                        "badge_class": cfg[1],
                        "hex": cfg[2]
                    }
                    if raw_grade in color_map:
                        cat_scores.append(raw_grade)
                    
                    if idx < t1_idx: t1_items.append(item_data)
                    elif idx < t2_idx: t2_items.append(item_data)
                    else: t3_items.append(item_data)
            
            if t1_items or t2_items or t3_items:
                latest_mark = cat_scores[-1] if cat_scores else "No Code"
                badge_info = color_map.get(latest_mark, ("In Progress", "badge-js", "#ec4899"))
                sort_rank = priority_map.get(latest_mark, 6)
                
                compiled_cards.append({
                    "standard_cat": standard_cat,
                    "badge_info": badge_info,
                    "rank": sort_rank,
                    "t1_items": t1_items,
                    "t2_items": t2_items,
                    "t3_items": t3_items
                })
        
        # Reorders cards on the fly by rank (Green -> Yellow -> Orange -> Pink -> Red)
        compiled_cards = sorted(compiled_cards, key=lambda k: k["rank"])
        
        # Render the sorted deck into the two-column display layout
        grid_cols = st.columns(2)
        for index, card in enumerate(compiled_cards):
            target_grid_col = grid_cols[index % 2]
            
            with target_grid_col:
                st.markdown(f"""
                <div class="standard-card" style="border-top-color: {card['badge_info'][2]}; margin-bottom: 5px;">
                    <span style="font-size: 1.15rem; font-weight: bold; color: #1e293b;">📘 {card['standard_cat']}</span><br/>
                    <span style="font-size: 0.9rem; color: #64748b;">Current Status: </span><strong>{card['badge_info'][0]}</strong>
                </div>
                """, unsafe_allow_html=True)
                
                with st.expander("🔍 View Trimester Breakdown"):
                    st.markdown(f"**Evidence points for: `{card['standard_cat']}`**")
                    tab1, tab2, tab3 = st.tabs(["Tri 1", "Tri 2", "Tri 3"])
                    with tab1: render_cards_grid(card['t1_items'])
                    with tab2: render_cards_grid(card['t2_items'])
                    with tab3: render_cards_grid(card['t3_items'])
                
                st.write("")