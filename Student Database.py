import streamlit as st
import pandas as pd
import os
import time

DB_FILE = 'students_db.csv'
TEMPLATE_FILE = 'student_template.xlsx'
DEFAULT_IMG = 'https://www.w3schools.com/howto/img_avatar.png'

st.set_page_config(page_title='Student Management System', layout='wide', initial_sidebar_state='expanded')

st.markdown('''
    <style>
    .stApp { background-color: #0e1117; color: white; }
    .student-card {
        background-color: #1e1e1e;
        border-radius: 12px;
        padding: 15px;
        text-align: center;
        border: 1px solid #333;
        margin-bottom: 10px;
        transition: transform 0.2s;
    }
    .student-card:hover { transform: scale(1.02); border-color: #4CAF50; }
    .student-name { font-weight: bold; font-size: 16px; color: #ffffff; margin-top: 8px; }
    .student-class { color: #aaaaaa; font-size: 13px; }
    </style>
    ''', unsafe_allow_html=True)

def load_data():
    if os.path.exists(DB_FILE):
        df = pd.read_csv(DB_FILE)
        return df.fillna('').to_dict('records')
    return []

def save_data(data_list):
    try:
        pd.DataFrame(data_list).to_csv(DB_FILE, index=False)
    except PermissionError:
        st.error(f'❌ Error: {DB_FILE} is open elsewhere.')

if 'student_data' not in st.session_state:
    st.session_state.student_data = load_data()
if 'view_mode' not in st.session_state:
    st.session_state.view_mode = 'grid'

with st.sidebar:
    st.title('⚙️ Admin Panel')
    if not os.path.exists(TEMPLATE_FILE):
        pd.DataFrame(columns=['Roll Number', 'Student Name', 'Class', 'Father Name', 'Mother Name', 'Maths', 'Science', 'English', 'Photo URL']).to_excel(TEMPLATE_FILE, index=False)
    with open(TEMPLATE_FILE, 'rb') as f:
        st.download_button('📥 Download Excel Template', f, file_name=TEMPLATE_FILE)
    st.divider()
    
    # --- यहाँ से एक्स्ट्रा बटन हटा दिया गया है ---
    uploaded_file = st.file_uploader("Choose Excel File", type=["xlsx"], key="excel_uploader")
    
    if uploaded_file:
        if "last_uploaded" not in st.session_state or st.session_state.last_uploaded != uploaded_file.name:
            try:
                my_bar = st.progress(0, text="प्रक्रिया शुरू हो रही है...")
                
                df = pd.read_excel(uploaded_file)
                my_bar.progress(30, text="फाइल पढ़ी जा रही है...")
                
                cols = ['Maths', 'Science', 'English']
                if all(c in df.columns for c in cols):
                    df['Total Marks'] = df[cols].sum(axis=1)
                    df['Result'] = df['Total Marks'].apply(lambda x: "Pass" if x >= 100 else "Fail")
                
                my_bar.progress(70, text="डेटा सुरक्षित किया जा रहा है...")
                
                df = df.fillna("")
                new_data = df.to_dict('records')
                
                st.session_state.student_data = new_data
                save_data(new_data)
                
                st.session_state.last_uploaded = uploaded_file.name
                
                my_bar.progress(100, text="✅ सफलता!")
                time.sleep(1)
                my_bar.empty()
                
                st.success("डेटा लोड हो गया!")
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ एरर: {e}")

if st.session_state.view_mode == 'detail':
    s = st.session_state.selected_student
    if st.button('⬅️ Back'):
        st.session_state.view_mode = 'grid'
        st.rerun()
    st.title(f'Profile: {s.get("Student Name", "N/A")}')
    col1, col2 = st.columns([1, 2])
    with col1:
        photo = str(s.get('Photo URL', '')).strip()
        st.image(photo if photo and photo.lower() != 'nan' else DEFAULT_IMG, use_container_width=True)
    with col2:
        clean_s = {k: (v if str(v) != '' and str(v).lower() != 'nan' else '-') for k, v in s.items()}
        st.table(pd.DataFrame(clean_s.items(), columns=['Field', 'Details']))
else:
    st.title('📚 Student Directory')
    search = st.text_input('', placeholder='🔍 Search...')
    filtered = [s for s in st.session_state.student_data if search.lower() in str(s.get('Student Name', '')).lower()]
    for i in range(0, len(filtered), 4):
        cols = st.columns(4)
        for j in range(4):
            if i + j < len(filtered):
                student = filtered[i + j]
                with cols[j]:
                    photo = str(student.get('Photo URL', '')).strip()
                    st.markdown(f'''<div class="student-card">
                        <img src="{photo if photo and photo.lower() != 'nan' else DEFAULT_IMG}" style="width:100%; height:140px; object-fit:cover; border-radius:8px;">
                        <div class="student-name">{student.get('Student Name', 'N/A')}</div>
                        <div class="student-class">Class: {student.get('Class', '-')}</div>
                        </div>''', unsafe_allow_html=True)
                    if st.button('View Profile', key=f'v_{i+j}'):
                        st.session_state.selected_student = student
                        st.session_state.view_mode = 'detail'
                        st.rerun()
