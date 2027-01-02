import smtplib
from email.message import EmailMessage
import streamlit as st
from src.database.config import supabase

def notify_absent_parents(attendance_logs):
    sender_email=st.secrets.get("SENDER_EMAIL")
    sender_password=st.secrets.get("SENDER_PASSWORD")

    if not sender_email or not sender_password:
        return

    absent_logs=[log for log in attendance_logs if not log.get("is_present")]

    if not absent_logs:
        return

    subject_id=absent_logs[0]["subject_id"]
    response=supabase.table("subjects").select("name").eq("subject_id",subject_id).execute()
    if response.data:
        subject_res=response.data[0]
        subject_name=subject_res["name"]
    else:
        subject_name="Class"

    try:
        host=".".join(["smtp","gmail","com"])
        with smtplib.SMTP_SSL(host,465) as smtp:
            smtp.login(sender_email,sender_password)

            for log in absent_logs:
                response=supabase.table("students").select("name,parent_email").eq("student_id",log["student_id"]).execute()

                if response.data:
                    stu_res=response.data[0]
                    stu_name=stu_res["name"]

                    if stu_res["parent_email"]:
                        date_str=log["timestamp"].split("T")[0]

                        msg=EmailMessage()
                        msg["Subject"]=f"Absence alert:{stu_name}-{subject_name}"
                        msg["From"]=sender_email
                        msg["To"]=stu_res["parent_email"]
                        msg.set_content(f"Dear Parent,\n\nThis is to inform you that your ward, {stu_name}, was marked ABSENT.\nfor {subject_name} on {date_str}.\n\nRegards,\nPresence AI Attendance System")
                        smtp.send_message(msg)
    except Exception as e:
        st.warning(f"Attendance saved, but email notification failed: {e}")