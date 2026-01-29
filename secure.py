import streamlit as st
import google.generativeai as genai
from PyPDF2 import PdfReader
from fpdf import FPDF
import io

# --- 1. CONFIG (Must be first line of code) ---
st.set_page_config(page_title="Vantage Juris AI")
# AIzaSyCF4LhAaaUgh-svf9fX3bREnUJjHJ1qSVY
# API Setup
API_KEY = "AIzaSyAO3QZChIHgOp8t9n5eqWZVowNfAZYUplI" 
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

# Initialize Session State
if "biz_chat" not in st.session_state:
    st.session_state.biz_chat = []

# --- 2. HELPERS ---
def extract_text(file):
    try:
        reader = PdfReader(file)
        return "".join([p.extract_text() for p in reader.pages if p.extract_text()])
    except:
        return ""

def get_pdf_bytes(content):
    # Fixed for fpdf2 - no .encode() needed
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    clean_text = content.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 10, txt=clean_text)
    return bytes(pdf.output())

# --- 3. SIDEBAR NAVIGATION ---
st.sidebar.title("🛡️ Vantage Juris AI")
choice = st.sidebar.selectbox("Select Module", ["🏠 Home Hub", "⚖️ Legal Handler", "🤝 Business Guardian"])

# --- 4. PAGES ---
# if choice == "🏠 Home Hub":
#     st.title("🛡️ Vantage Juris AI")
#     st.write("Welcome! Use the sidebar to select your module.")
if choice == "🏠 Home Hub":
    # Logo Integration
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        # Assumes the file is saved as 'logo.png' in the same directory
        try:
            st.image("logo.png", use_container_width=True)
        except Exception:
            st.info("Logo placeholder: Please ensure 'logo.png' is in the project folder.")
    
    st.title("🛡️ Vantage Juris AI")
    st.markdown("""
    ### Redefining Legal & Business Intelligence
    Welcome to your autonomous AI workforce. **Vantage Juris AI** is designed to transform 
    complex documentation into actionable strategy.
    
    **Get Started:**
    * **⚖️ Legal Handler:** Navigate litigation with precedent scouting and trial simulation.
    * **🤝 Business Guardian:** Audit contracts for scams and generate brand-aligned prompts.
    """)

elif choice == "⚖️ Legal Handler":
    st.title("⚖️ Legal Handler")
    st.markdown("### *Advanced Precedent Scouting & Victory Architecture*")
    
    # Mode selection and Jurisdiction from Model 1
    mode = st.radio("Select Legal Mode", ["🔍 Precedent Scout", "🏛️ Victory Architect"], horizontal=True)
    jurisdiction = st.selectbox("Jurisdiction", ["India", "USA", "UK"])

    if mode == "🔍 Precedent Scout":
        st.subheader("Landmark Case Analysis")
        up = st.file_uploader("Upload Past Judgment (PDF)", type="pdf", key="scout_upload")
        
        # Using Model 2's chat_input style
        q = st.chat_input("Ask about the judgment...")
        
        if q and up:
            with st.spinner("Scouting precedents..."):
                context = extract_text(up)
                prompt = f"System: Acting as {jurisdiction} Legal Expert. Analyze this judgment. Context: {context}. User: {q}"
                res = model.generate_content(prompt).text
                st.markdown(res)
                # Model 2's Download Feature
                st.download_button("📥 Download Analysis", get_pdf_bytes(res), "Legal_Analysis.pdf")

    else: # Victory Architect Mode
        st.subheader("🏛️ Case Strategic Evaluator")
        col_a, col_b = st.columns(2)
        
        with col_a:
            side = st.selectbox("Your Side", ["Petitioner/Prosecution", "Respondent/Defense"])
            case_copy = st.file_uploader("Upload Case Filing/FIR (PDF)", type="pdf", key="case_copy")
            evidence_files = st.file_uploader("Upload Evidence Soft Copies (PDFs)", type="pdf", accept_multiple_files=True)
        
        with col_b:
            witness_notes = st.text_area("Witness Statements", placeholder="E.g. Witness A: Claims dacoity at 11pm.")
            num_witnesses = st.number_input("No. of Witnesses", min_value=0, step=1)

        if st.button("Architect Victory Strategy", use_container_width=True, type="primary"):
            if case_copy:
                with st.spinner("Simulating trial and mapping articles..."):
                    main_case_text = extract_text(case_copy)
                    evidence_text = ""
                    if evidence_files:
                        for doc in evidence_files:
                            evidence_text += f"\n--- Evidence Doc ---\n{extract_text(doc)}"
                    
                    eval_prompt = f"""
                    You are a Senior Trial Strategist. Role: Representing the {side} in {jurisdiction}.
                    CASE: {main_case_text} | EVIDENCE: {evidence_text} | WITNESSES: {witness_notes}
                    
                    TASK: Output in these exact sections:
                    1. THE WINNING PITCH: Frame opening/closing arguments.
                    2. BATTLE TABLE: Comparison of 'With' vs 'Against' arguments.
                    3. APPLICABLE ARTICLES: Rules for both sides.
                    4. EVIDENCE AUDIT: Strengths/Weaknesses.
                    """
                    full_text = model.generate_content(eval_prompt).text
                    
                    # --- STRATEGY DASHBOARD (Model 1 Logic) ---
                    st.divider()
                    st.header("🛡️ Victory Strategy Dashboard")
                    t1, t2, t3, t4 = st.tabs(["🎤 The Pitch", "⚔️ Battle Table", "⚖️ Legal Articles", "🔍 Evidence Audit"])
                    
                    with t1:
                        st.markdown(full_text.split("2. BATTLE TABLE")[0])
                    with t2:
                        if "2. BATTLE TABLE" in full_text:
                            st.markdown("2. BATTLE TABLE" + full_text.split("2. BATTLE TABLE")[1].split("3. APPLICABLE ARTICLES")[0])
                    with t3:
                        if "3. APPLICABLE ARTICLES" in full_text:
                            st.markdown("3. APPLICABLE ARTICLES" + full_text.split("3. APPLICABLE ARTICLES")[1].split("4. EVIDENCE AUDIT")[0])
                    with t4:
                        if "4. EVIDENCE AUDIT" in full_text:
                            st.markdown("4. EVIDENCE AUDIT" + full_text.split("4. EVIDENCE AUDIT")[1])
                    
                    # Integrated Download for the whole Strategy
                    st.download_button("📥 Download Full Strategy", get_pdf_bytes(full_text), "Victory_Strategy.pdf")
            else:
                st.warning("Please upload a case file first.")

elif choice == "🤝 Business Guardian":
    st.title("🤝 Business Guardian")
    tab1, tab2, tab3 = st.tabs(["🛡️ Part 1: Verifier", "🎨 Part 2: Creative Architect", "📊 Part 3: Risk Score"])

    with tab1:
        st.subheader("Document Verifier & Scam Alert")
        b_up = st.file_uploader("Upload Contract/Will", type=["pdf", "png", "jpg"])
        if st.button("Audit Document") and b_up:
            with st.spinner("Scanning..."):
                txt = extract_text(b_up) if b_up.name.endswith('pdf') else "Image"
                prompt = f"Classify (Will/Job/Land). Find scams. List RED ALERT lines. Context: {txt}"
                res = model.generate_content(prompt).text
                st.markdown(res)
                st.download_button("📥 Download Audit", get_pdf_bytes(res), "Scam_Audit.pdf")

    with tab2:
        st.subheader("Business Architect Chat")
        # Display conversation history
        for m in st.session_state.biz_chat:
            with st.chat_message(m["role"]): st.write(m["content"])
    
        p = st.chat_input("Draft something or describe a logo concept...")
        if p:
            st.session_state.biz_chat.append({"role": "user", "content": p})
            with st.chat_message("user"): st.write(p)
        
            with st.chat_message("assistant"):
                if "logo" in p.lower():
                    # Logic to generate a professional Image Generation Prompt
                    image_prompt_request = (
                        f"Create a highly detailed, professional image generation prompt for a logo based on: {p}. "
                        "The prompt should specify style, lighting, colors, and 'minimalist professional' aesthetic. "
                        "Make it ready to be copied into Nano Banana."
                    )
                    ans = model.generate_content(image_prompt_request).text
                    st.info("🚀 **Logo Prompt Generated!** Copy and paste this into an image generator:")
                else:
                    # Standard drafting logic
                    ans = model.generate_content(f"Business draft: {p}").text
            
                st.write(ans)
                st.session_state.biz_chat.append({"role": "assistant", "content": ans})

    with tab3:
        st.subheader("Safety Scoreboard")
        s_up = st.file_uploader("Upload for Risk Scoring", type="pdf", key="score")
        if st.button("Get Risk Score") and s_up:
            res = model.generate_content(f"Score safety 1-10 for: {extract_text(s_up)}").text
            st.metric("Safety Score", f"{res[:2].strip()}/10")
            st.write(res)