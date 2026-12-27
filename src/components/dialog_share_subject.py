import streamlit as st
import segno
import io

@st.dialog("Share class link")
def share_subject_dialog(subject_name,subject_code):
    app_domain="presence--ai-main.streamlit.app"
    join_url=f"{app_domain}/?join-code={subject_code}"

    st.header("Scan to Join")
    qr=segno.make(join_url)
    out=io.BytesIO()
    qr.save(out,kind="png",scale=10,border=1)
    col1,col2=st.columns(2)
    with col1:
        st.markdown("### Copy Link")
        st.code(join_url,language="text")
        st.code(subject_code,language="text")
        st.info("Copy this link to share on WhatsApp and Email")
    with col2:
        st.markdown("Scan to Join")
        st.image(out.getvalue(),caption="QR-CODE for joining the class")


    # st.write("Enter the detail of new subject")
    # sub_id=st.text_input("Enter Subject Code",placeholder="CS101")
    # sub_name=st.text_input("Enter Subject Name",placeholder="Introduction to Javascript")
    # sub_section=st.text_input("Enter Section",placeholder="A")

    # if st.button("Create Subject",width="stretch",type="primary"):
    #     if sub_id and sub_name and sub_section:
    #         try:
    #             create_subject(sub_id,sub_name,sub_section,teacher_id)
    #             st.toast("Subject Created Successfully")
    #             st.rerun()
    #         except Exception as e:
    #             print(f"Error{str(e)}")
    #     else:
    #         st.warning("Please fill all the fields")
