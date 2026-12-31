import streamlit as st
from PIL import Image
@st.dialog("Capture or Upload Photos")
def add_photos_dialog():
    st.write("Add classroom photos to scan for attendance")

    if "photo_tab" not in st.session_state:
        st.session_state.photo_tab="camera"

    t1,t2=st.columns(2)
    with t1:
        if st.button("Capture Photo",type="primary",width="stretch"):
            st.session_state.photo_tab="camera"
            

    with t2:
        if st.button("Upload Photos",type="primary",width="stretch"):
            st.session_state.photo_tab="upload"
            

    if st.session_state.photo_tab=="camera":
        cam_photo=st.camera_input("Take Snapshot",key="dialog_cam",resolution="1080p")
        if cam_photo:
            st.session_state.attendance_images.append(Image.open(cam_photo))
            st.toast("Image Captured")
            st.rerun()

    if st.session_state.photo_tab=="upload":
        uploaded_files=st.file_uploader("Upload photos",type=["jpg","png","jpeg"],key="dialog_upload",accept_multiple_files=True)
        if uploaded_files:
            for f in uploaded_files:
                st.session_state.attendance_images.append(Image.open(f))

            st.toast("Photos Uploaded Successfully")
            st.rerun()

    st.divider()
    if st.button("Done",type="primary",width="stretch"):
        st.rerun()