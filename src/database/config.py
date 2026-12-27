
import streamlit as st

try:
    from supabase import Client, create_client
except Exception as e:
    st.error(
        f"Supabase import failed: {type(e).__name__}: {e}"
    )
    st.stop()

supabase: Client = create_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"]
)
