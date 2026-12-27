import streamlit as st

def footer_home():
    logo_url="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTglAFqawbZlMtvlfkvKvt3vU0Rm9m0Z8RebQLPnMuvuauFeuhaTTKD58-n&s=10"
    st.markdown(f""" 
        <div style="display:flex;justify-content:center;items-align:center; color:white; margin-top:2rem; gap:6px;">
        <p>Created with ❤️ by </p>
        <img src="{logo_url}" style="max-height:25px"/>
        </div>
    """,unsafe_allow_html=True)

def footer_dashboard():
    logo_url="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTglAFqawbZlMtvlfkvKvt3vU0Rm9m0Z8RebQLPnMuvuauFeuhaTTKD58-n&s=10"
    st.markdown(f""" 
        <div style="display:flex;justify-content:center;items-align:center;color:black; margin-top:2rem; gap:6px;">
        <p>Created with ❤️ by </p>
        <img src="{logo_url}" style="max-height:25px"/>
        </div>
    """,unsafe_allow_html=True)