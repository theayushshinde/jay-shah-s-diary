import streamlit as st
import vertexai
from scrapers import get_cricbuzz_commentary, get_fan_drama
from agents import run_multi_agent_pipeline
from db import save_generation_data
from pdf_generator import generate_script_pdf
import os

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="The Scriptwriter's Revenge",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CSS INJECTION FOR PREMIUM LOOK ---
st.markdown("""
<style>
    /* Dark theme with a red accent for the 'Conspiracy' / 'Leak' vibe */
    .stButton>button {
        background-color: #d32f2f;
        color: white;
        border-radius: 8px;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #b71c1c;
        border-color: #b71c1c;
        transform: scale(1.02);
    }
    .header-text {
        color: #ff5252;
        font-family: 'Courier New', Courier, monospace;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- HEADER ---
st.markdown('<h1 class="header-text">🏏 The Scriptwriter\'s Revenge</h1>', unsafe_allow_html=True)
st.markdown("*A highly confidential generative AI pipeline for scripting IPL matches.*")
st.divider()

# --- SIDEBAR (INPUTS & CONFIG) ---
with st.sidebar:
    st.header("⚙️ Configuration")
    project_id = st.text_input("GCP Project ID", value="", help="Enter your GCP Project ID to initialize Vertex AI")
    location = st.text_input("GCP Location", value="us-central1")
    
    st.divider()
    st.header("📡 Live Data Sources")
    cricbuzz_url = st.text_input("Cricbuzz Live URL", value="https://www.cricbuzz.com/live-cricket-scores/89775/rcb-vs-csk-match-68-indian-premier-league-2024")
    reddit_url = st.text_input("Reddit Match Thread (Optional)", value="", help="Leave blank to auto-fetch the latest Match Thread from r/Cricket")

# --- MAIN LOGIC ---
if st.button("🚨 GENERATE LEAKED SCRIPT 🚨", use_container_width=True):
    if not project_id:
        st.error("Please provide a GCP Project ID in the sidebar.")
        st.stop()
        
    try:
        vertexai.init(project=project_id, location=location)
    except Exception as e:
        st.error(f"Failed to initialize Vertex AI: {e}")
        st.stop()
        
    # --- PHASE 1: INGESTION ---
    st.subheader("Phase 1: Intelligence Gathering")
    col1, col2 = st.columns(2)
    
    with st.spinner("Intercepting Cricbuzz Commentary..."):
        raw_commentary = get_cricbuzz_commentary(cricbuzz_url)
    with col1:
        with st.expander("📝 Raw Commentary Intercepted"):
            st.text(raw_commentary)
            
    with st.spinner("Scraping Reddit Fan Drama..."):
        raw_drama = get_fan_drama(reddit_url)
    with col2:
        with st.expander("🎭 Raw Fan Drama Intercepted"):
            st.text(raw_drama)
            
    # --- PHASE 2: MULTI-AGENT PIPELINE ---
    st.divider()
    st.subheader("Phase 2: Multi-Agent AI Scripting")
    
    scout_output = ""
    analyst_output = ""
    scriptwriter_output = ""
    
    # We will show the process step by step
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    step_cols = st.columns(3)
    c1 = step_cols[0].empty()
    c2 = step_cols[1].empty()
    c3 = step_cols[2].empty()
    
    c1.info("🕵️‍♂️ The Scout: Waiting...")
    c2.warning("🧐 The Analyst: Waiting...")
    c3.error("✍️ The Scriptwriter: Waiting...")
    
    for agent, status, result in run_multi_agent_pipeline(raw_commentary, raw_drama):
        if agent == "scout":
            if not result:
                status_text.text("The Scout is analyzing the data...")
                progress_bar.progress(10)
            else:
                scout_output = result
                c1.success("🕵️‍♂️ The Scout: Summary Ready")
                with c1.expander("View Intel"):
                    st.write(scout_output)
                progress_bar.progress(33)
                
        elif agent == "analyst":
            if not result:
                status_text.text("The Analyst is finding conspiracy angles...")
                progress_bar.progress(50)
            else:
                analyst_output = result
                c2.success("🧐 The Analyst: Conspiracy Ready")
                with c2.expander("View Conspiracy"):
                    st.write(analyst_output)
                progress_bar.progress(66)
                
        elif agent == "scriptwriter":
            if not result:
                status_text.text("The Scriptwriter is finalizing the leaked script...")
                progress_bar.progress(90)
            else:
                scriptwriter_output = result
                c3.success("✍️ The Scriptwriter: Script Complete")
                # We do NOT put the final script in the expander, we show it below in big format.
                progress_bar.progress(100)
                status_text.text("Script generation complete!")
                
    # --- PHASE 3: THE FINAL LEAK ---
    st.divider()
    st.markdown('<h2 style="color: #d32f2f; text-align: center;">CONFIDENTIAL SCRIPT LEAK</h2>', unsafe_allow_html=True)
    
    # Store to Firestore
    save_id = save_generation_data(cricbuzz_url, raw_commentary, raw_drama, scout_output, analyst_output, scriptwriter_output)
    if save_id:
        st.caption(f"Audit log saved securely. ID: {save_id}")
    
    st.markdown("""
    <div style="background-color: #1e1e1e; padding: 20px; border: 2px solid red; border-radius: 10px; font-family: monospace;">
        {}
    </div>
    """.format(scriptwriter_output.replace('\n', '<br>')), unsafe_allow_html=True)
    
    st.divider()
    
    # --- PHASE 4: PDF DOWNLOAD ---
    with st.spinner("Generating official PDF document..."):
        try:
            pdf_bytes = generate_script_pdf(scriptwriter_output)
            st.download_button(
                label="📄 DOWNLOAD 'LEAKED' PDF",
                data=pdf_bytes,
                file_name="CONFIDENTIAL_MATCH_SCRIPT.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"Failed to generate PDF: {e}")

