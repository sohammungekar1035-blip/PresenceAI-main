import streamlit as st
from src.ui.base_layout import style_base_layout,style_dashboard_background
from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from src.pipelines.face_pipeline import predict_attendance,get_face_embeddings,train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from PIL import Image
import numpy as np
from src.database.db import get_all_students,create_student,get_student_subjects,get_student_attendance,unroll_student_to_subject,student_login,check_student_exist,update_student_biometrics
import time
from src.components.dialog_enroll import enroll_dialog
from src.components.subject_card import subject_card
from src.components.voice_enroll_dialog import voice_enroll_dialog



def student_dashboard():
    student_data=st.session_state.student_data
    student_id=student_data["student_id"]
    c1,c2=st.columns(2,vertical_alignment="center",gap="xxlarge")
    with c1:
        header_dashboard()
    with c2:
        st.subheader(f""" Welcome, {student_data["name"]}""")
        if st.button("Logout",type="secondary",key="gobckbtn",shortcut="control+backspace"):
            st.session_state["is_logged_in"]=False
            del st.session_state.student_data
            st.rerun()
    
    st.space()

    st.subheader("Your enrolled Subjects")
    btn1,btn2=st.columns(2)
    with btn1:
        has_voice=student_data.get("voice_embedding") is not None
        voice_label= "Voice Enrolled✅"if has_voice else "Add voice Profile" 
        if st.button(voice_label,width="stretch",type="primary",icon=":material/mic:"):
            voice_enroll_dialog(student_id=student_id)
    with btn2:
        if st.button("Enroll in Subjects",type="primary",width="stretch"):
            enroll_dialog()

    st.divider()

    with st.spinner("Loading Your Enrolled Subjects...."):
        subjects=get_student_subjects(student_id)
        logs=get_student_attendance(student_id)

    stats_map={}
    for log in logs:
        sid=log["subject_id"]
        if sid not in stats_map:
            stats_map[sid]={"total":0,"attended":0}

        stats_map[sid]["total"]+=1

        if log.get("is_present"):
            stats_map[sid]["attended"]+=1

    cols=st.columns(2)
    for i,sub_node in enumerate(subjects):
        sub=sub_node["subjects"]
        sid=sub[ "subject_id"]

        stats=stats_map.get(sid,{"total":0,"attended":0})
        def unenroll_btn():
            if st.button("Unenroll from this course",type="tertiary",width="stretch",icon=":material/delete_forever:",key=f"unenroll_btn_{sid}_{i}"):
                unroll_student_to_subject(student_id,sid)
                st.toast(f"Unenrolled from {sub['name']} successfully!")
                st.rerun()

        with cols [i%2]:
            subject_card(
                name=sub["name"],
                code=sub["subject_code"],
                section=sub["section"],
                stats=[

                    ("📅","Total",stats["total"]),
                    ("✅","Attended",stats["attended"]),
                ],
                footer_callbck=unenroll_btn
            )
    footer_dashboard()

def login_student(username,password):
    if not username or not password:
        return False
    student=student_login(username,password)
    if student:
        st.session_state.user_role="student"
        st.session_state.student_data=student
        st.session_state.is_logged_in=True
        return True
    return False

def student_screen_login():
    c1, c2 = st.columns(2, vertical_alignment="center", gap="xxlarge")
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type="secondary", key="gobckbtn1", shortcut="control+backspace"):
            st.session_state["login_type"] = None
            st.rerun()
    st.header("Login using password", text_alignment="center")

    st.space()
    st.space()

    student_username = st.text_input("Enter username", placeholder="@aarti")
    student_psswd = st.text_input("Enter password", placeholder="Enter password", type="password")

    st.divider()
    btn1,btn2=st.columns(2)
    with btn1:
        if st.button("Login",width="stretch",type="secondary",icon=":material/passkey:",shortcut="control+enter"):
            if login_student(student_username,student_psswd):
                student_name=st.session_state.student_data["name"]
                st.toast(f"Welcome {student_name}",icon="👋")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Invalid username and password")

    with btn2:
        if st.button("Register now",width="stretch",icon=":material/passkey:",type="primary"):
            st.session_state.student_login_type="register"
            st.rerun()

    footer_dashboard()


def register_student(student_username,student_name,student_psswd,student_conf_psswd,parent_email):
    if not student_name or not student_username or not student_psswd or not student_conf_psswd or not parent_email:
        return False,"All fields are required!"
    if check_student_exist(student_username):
        return False, "Username already taken"
    if student_psswd!=student_conf_psswd:
        return False,"Password doesn't match"
    try:
        create_student(student_name,student_psswd,student_username,parent_email)
        return True,"Registered Successfully"
    except Exception as e:
        return False,"Unexpected Error"

def student_screen_register():
    c1, c2 = st.columns(2, vertical_alignment="center", gap="xxlarge")
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type="secondary", key="gobckbtn", shortcut="control+backspace"):
            st.session_state["login_type"] = None
            st.rerun()

    st.header("Register using profile")

    st.space()
    st.space()

    student_username = st.text_input("Enter username", placeholder="@aarti")
    student_name = st.text_input("Enter name", placeholder="Aarti")
    parent_email=st.text_input("Enter parent Email",placeholder="Enter parent email")
    student_psswd = st.text_input("Enter password", placeholder="Enter password", type="password")
    student_conf_psswd = st.text_input("Confirm your password", placeholder="Enter password", type="password")

    st.divider()

    btn1,btn2=st.columns(2,)
    with btn1:
        if st.button("Register",width="stretch",icon=":material/passkey:",shortcut="control+enter"):
            success,message=register_student(student_username,student_name,student_psswd,student_conf_psswd,parent_email)
            if success:
                st.success(message)
                time.sleep(1)
                st.session_state.student_login_type="login"
                st.rerun()
            else:
                st.error(message)

    with btn2:
        if st.button("Login instead",width="stretch",icon=":material/passkey:",type="primary"):
            st.session_state.student_login_type="login"
            st.rerun()

    footer_dashboard()

def student_biometric_setup():
    student_data=st.session_state.student_data
    student_id=student_data["student_id"]
    c1, c2 = st.columns(2, vertical_alignment="center", gap="xxlarge")
    with c1:
        header_dashboard()
    with c2:
        st.subheader(f"Welcome back {student_data['name']}")
        if st.button("Logout", type="secondary", key="bio_logout_btn", shortcut="control+backspace"):
            st.session_state["is_logged_in"] = False
            st.session_state.pop("temp_voice_emb",None)
            del st.session_state.student_data
            st.rerun()

    st.divider()
    st.header("Face Enrollment",text_alignment="center")
    st.info("Capture face to unlock your dashboard. Voice enrollment is optional.")
    st.space()

    photos_source=st.camera_input("Postion your face in center",resolution="1080p")
    st.divider()
    btn1,btn2=st.columns(2,gap="medium")
    with btn1:
        voice_added="temp_voice_emb" in st.session_state
        voice_label="Voice Enrolled✅" if voice_added else "Voice Enrollment (optional)"
        if st.button(voice_label,width="stretch",icon=":material/mic:"):
            voice_enroll_dialog()

    with btn2:
        if st.button("Save & Continue",type="primary",width="stretch",icon=":material/check_circle:",shortcut="control+enter"):
            if not photos_source:
                st.warning("Please Capture your photo first")
                return
            
            img = np.array(Image.open(photos_source).convert("RGB"))
            with st.spinner("AI is scanning..."):
                detected, all_ids, num_faces = predict_attendance(img)

            if num_faces == 0:
                st.warning("No faces found. Please retake your photo.")
                return
            elif num_faces > 1:
                st.warning("Multiple faces found. Make sure only you are in the frame.")
                return
            elif detected:
                st.error("This face is already registered to another student!")
                return
        

            with st.spinner("Saving biometric profile..."):
                encodings = get_face_embeddings(img)
                if encodings:
                    face_emb = encodings[0].tolist()
                    voice_emb = st.session_state.get("temp_voice_emb", None)
                    updated_student = update_student_biometrics(student_id, face_emb, voice_emb)
                    if updated_student:
                        train_classifier()
                        st.session_state.student_data = updated_student
                        st.session_state.pop("temp_voice_emb", None)
                        st.toast(f"Biometrics saved! Welcome, {student_data['name']}", icon="✅")
                        time.sleep(1)
                        st.rerun()
                else:
                    st.error("Couldn't capture your facial features for registration.")

    footer_dashboard()


def student_screen():
    style_dashboard_background()
    style_base_layout()

    if "student_data" in st.session_state:
        if not st.session_state.student_data.get("face_embedding"):
            student_biometric_setup()
        else:
            student_dashboard()
        return
    elif "student_login_type" not in st.session_state or st.session_state.student_login_type=="login":
        student_screen_login()
    elif st.session_state.student_login_type=="register":
        student_screen_register()
    