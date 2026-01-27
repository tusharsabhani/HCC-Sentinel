import streamlit as st
import asyncio
import os
from dotenv import load_dotenv
from core.workflow import run_pipeline
from infra.file_io import read_text_file
import pandas as pd

# Load environment variables
load_dotenv()

st.set_page_config(page_title="AI Medical Coder", layout="wide")

st.title("🏥 AI Medical Condition Extractor")
st.markdown("""
Extract ICD-10 conditions from clinical progress notes and validate HCC relevance.
""")

# Sidebar for configuration
with st.sidebar:
    st.header("Configuration")
    if os.getenv("GOOGLE_API_KEY"):
        st.success("Credentials Found")
    else:
        st.error("Ensure your `.env` file or environment variables are set correctly.")

# Multi-file upload
uploaded_files = st.file_uploader("Upload Clinical Progress Notes", accept_multiple_files=True)

# Path to HCC codes
HCC_CSV_PATH = os.path.join("codes_template", "HCC_relevant_codes.csv")

# Initialize session state for results
if "final_results" not in st.session_state:
    st.session_state.final_results = None

if uploaded_files:
    st.write(f"📂 **{len(uploaded_files)} files uploaded.**")
    
    if st.button("Process Files"):
        st.info("Processing files...")
        
        results = []

        async def process_all_files(files):
            # Process in batches of 4 as requested
            for i in range(0, len(files), 4):
                batch = files[i:i+4]
                tasks = []
                for f in batch:
                    content = read_text_file(f)
                    tasks.append(run_pipeline(content, HCC_CSV_PATH))
                
                batch_results = await asyncio.gather(*tasks)
                results.extend(batch_results)
            return results

        # Run the async loop and store in session state
        st.session_state.final_results = asyncio.run(process_all_files(uploaded_files))
        st.success("Analysis Complete!")
    
    # Display Results if they exist in session state
    if st.session_state.final_results:
        for idx, res in enumerate(st.session_state.final_results):
            # For robustness, handle case where uploaded_files might have changed
            if idx < len(uploaded_files):
                file_name = uploaded_files[idx].name
            else:
                file_name = f"File {idx+1}"

            with st.expander(f"Results for File: {file_name}", expanded=True):
                # Using columns to place toggle on the right, but defining toggle first
                col1, col2 = st.columns([3, 1])
                with col2:
                    show_all = st.toggle("Show all extracted data", value=False, key=f"toggle_{idx}")
                with col1:
                    if not show_all:
                        st.subheader("HCC Relevant Matches")
                    else:
                        st.subheader("Extracted Conditions (LLM)")

                hcc_matches = res.get("hcc_matches", [])
                regex_matches = res.get("regex_matches", [])
                extracted_conditions = res.get("extracted_conditions", [])
                
                # Union of all HCC codes found (for the HCC Matches table)
                all_hcc_codes = {c["icd_10_code"]: c["condition_name"] for c in hcc_matches + regex_matches}
                extracted_hcc_codes = [c.get("icd_10_code") for c in hcc_matches]

                if show_all:
                    # Show only Extracted Conditions with green/red coloring
                    if extracted_conditions:
                        df_extracted = pd.DataFrame(extracted_conditions)
                        df_extracted.index = df_extracted.index + 1
                        
                        def color_all_data(row):
                            # Green if it is an HCC match, Red otherwise
                            if row["icd_10_code"] in all_hcc_codes:
                                return ['background-color: rgba(0, 255, 0, 0.2)'] * len(row)
                            else:
                                return ['background-color: rgba(255, 0, 0, 0.2)'] * len(row)
                        
                        styled_extracted = df_extracted.style.apply(color_all_data, axis=1)
                        st.dataframe(styled_extracted, use_container_width=True)
                    else:
                        st.write("No conditions extracted by LLM.")
                else:
                    # Show only HCC Relevant Matches (Toggle OFF)
                    if all_hcc_codes:
                        df_data = []
                        for code, name in all_hcc_codes.items():
                            df_data.append({
                                "condition_name": name,
                                "icd_10_code": code
                            })
                        
                        df_display = pd.DataFrame(df_data)
                        df_display.index = df_display.index + 1
                        
                        def style_comparison(row):
                            # Green if LLM found it, Red if it was only found by Regex scanner
                            if row["icd_10_code"] in extracted_hcc_codes:
                                return ['background-color: rgba(0, 255, 0, 0.2)'] * len(row)
                            else:
                                return ['background-color: rgba(255, 0, 0, 0.2)'] * len(row)
                        
                        styled_df = df_display.style.apply(style_comparison, axis=1)
                        st.dataframe(styled_df, use_container_width=True)
                    else:
                        st.info("No HCC relevant codes found.")
else:
    # Clear results if no files are uploaded
    st.session_state.final_results = None
    st.info("Please upload text files containing clinical notes to begin.")
