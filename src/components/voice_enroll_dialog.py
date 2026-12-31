import streamlit as st
import time
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import update_student_voice
@st.dialog("Voice Enrollment")
def voice_enroll_dialog(student_id=None):
    st.write("Record a short phrase like: **' I am present, My name is..... '**")
    audio_data=None
    try:
        audio_data=st.audio_input("Record your voice sample")
    except Exception as e:
        st.error("Audio input failed")

    if st.button("Save your voice sample",width="stretch"):
        if not audio_data:
            st.warning("Please record your voice first.")
            return
        with st.spinner("Processing your voice profile"):
            voice_emb = get_voice_embedding(audio_data.read())
            if voice_emb is not None:
                if student_id is not None:
                    update_student=update_student_voice(student_id,voice_emb)
                    if update_student:
                        st.session_state.student_data=update_student
                        st.toast("Voice Profile Updated🎙️")
                        time.sleep(0.8)
                        st.rerun()
                    else:
                        st.error("Failed to save voice profile")
                else:
                    st.session_state["temp_voice_emb"]=voice_emb
                    st.toast("Voice Profile Updated🎙️")
                    time.sleep(0.8)
                    st.rerun()
            else:
                st.error("Could not extract voice features. Please try recording again.")

            
