import os
import re
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="AI Code Review & Rewrite Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar Theme Selector (Toggle)
st.sidebar.markdown("### 🎨 Visual Theme")
dark_mode = st.sidebar.toggle("Dark Mode", value=True)

if dark_mode:
    # Premium Dark CSS Styling Injection (LeetCode Dark Palette)
    st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

    /* Global styling - LeetCode Dark Mode Palette */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
        background-color: #1a1a1a !important;
        color: #eff1f6 !important;
        font-family: 'Inter', sans-serif;
    }

    /* Force all text in main content to light grey for readability */
    p, span, label, li, [data-testid="stWidgetLabel"], [data-testid="stMarkdownContainer"] p {
        color: #eff1f6 !important;
    }

    /* Header & Navigation blur */
    [data-testid="stHeader"] {
        background: rgba(26, 26, 26, 0.8) !important;
        backdrop-filter: blur(8px);
    }

    /* Headings gradient - LeetCode Orange Accent */
    h1, h2, h3 {
        font-family: 'Inter', sans-serif;
        font-weight: 700 !important;
        background: linear-gradient(135deg, #ffa116 0%, #ff8c00 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        margin-bottom: 0.5rem !important;
    }

    h4, h5, h6 {
        color: #eff1f6 !important;
        font-family: 'Inter', sans-serif;
    }

    /* Container Card Look - LeetCode Card Background */
    div[data-testid="stExpander"], div.stAlert, .block-container > div {
        background: #282828 !important;
        border: 1px solid #3c3c3c !important;
        border-radius: 8px !important;
        color: #eff1f6 !important;
    }

    /* Sidebar modification - LeetCode Sidebar Background */
    [data-testid="stSidebar"] {
        background-color: #242424 !important;
        border-right: 1px solid #3c3c3c !important;
    }

    /* Sidebar text colors */
    [data-testid="stSidebar"] p, 
    [data-testid="stSidebar"] span, 
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
        color: #b3b3b3 !important;
    }

    /* Run Button styling - LeetCode Submit Green */
    div.stButton > button {
        background: #2cbb5d !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 6px !important;
        padding: 12px 24px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 10px rgba(44, 187, 93, 0.15) !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        width: 100%;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    div.stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 15px rgba(44, 187, 93, 0.3) !important;
        background: #249b4c !important;
    }

    /* Text area monospaced code entry - LeetCode Editor Background */
    [data-testid="stTextArea"] textarea {
        font-family: 'JetBrains Mono', monospace !important;
        background-color: #1e1e1e !important;
        color: #eff1f6 !important;
        border: 1px solid #3c3c3c !important;
        border-radius: 6px !important;
        font-size: 14px !important;
    }

    /* Tabs styling */
    button[data-baseweb="tab"] {
        color: #8a8a8a !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #ffa116 !important;
        border-bottom-color: #ffa116 !important;
    }

    /* Dropdowns / Selectboxes */
    div[data-baseweb="select"] > div {
        background-color: #1e1e1e !important;
        color: #eff1f6 !important;
        border: 1px solid #3c3c3c !important;
        border-radius: 6px !important;
    }

    /* Code block styling overrides */
    code {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Sleek thin banner image styling */
    [data-testid="stImage"] img {
        max-height: 120px !important;
        object-fit: cover !important;
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)
else:
    # Premium Light CSS Styling Injection (LeetCode Light Palette)
    st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

    /* Global styling - LeetCode Light Mode Palette */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
        background-color: #f7f9fa !important;
        color: #262626 !important;
        font-family: 'Inter', sans-serif;
    }

    /* Force all text in main content to dark grey for readability */
    p, span, label, li, [data-testid="stWidgetLabel"], [data-testid="stMarkdownContainer"] p {
        color: #262626 !important;
    }

    /* Header & Navigation blur */
    [data-testid="stHeader"] {
        background: rgba(247, 249, 250, 0.8) !important;
        backdrop-filter: blur(8px);
    }

    /* Headings gradient - LeetCode Orange Accent */
    h1, h2, h3 {
        font-family: 'Inter', sans-serif;
        font-weight: 700 !important;
        background: linear-gradient(135deg, #e68a00 0%, #ff8c00 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        margin-bottom: 0.5rem !important;
    }

    h4, h5, h6 {
        color: #1a1a1a !important;
        font-family: 'Inter', sans-serif;
    }

    /* Container Card Look - LeetCode Card Background */
    div[data-testid="stExpander"], div.stAlert, .block-container > div {
        background: #ffffff !important;
        border: 1px solid #d9d9d9 !important;
        border-radius: 8px !important;
        color: #262626 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05) !important;
    }

    /* Sidebar modification - LeetCode Sidebar Background */
    [data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 1px solid #e5e5e5 !important;
    }

    /* Sidebar text colors */
    [data-testid="stSidebar"] p, 
    [data-testid="stSidebar"] span, 
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
        color: #3c3c3c !important;
    }

    /* Run Button styling - LeetCode Submit Green */
    div.stButton > button {
        background: #2cbb5d !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 6px !important;
        padding: 12px 24px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 10px rgba(44, 187, 93, 0.1) !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        width: 100%;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    div.stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 15px rgba(44, 187, 93, 0.2) !important;
        background: #249b4c !important;
    }

    /* Text area monospaced code entry - LeetCode Editor Background */
    [data-testid="stTextArea"] textarea {
        font-family: 'JetBrains Mono', monospace !important;
        background-color: #ffffff !important;
        color: #262626 !important;
        border: 1px solid #d9d9d9 !important;
        border-radius: 6px !important;
        font-size: 14px !important;
        box-shadow: inset 0 1px 3px rgba(0,0,0,0.02) !important;
    }

    /* Tabs styling */
    button[data-baseweb="tab"] {
        color: #767676 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #ffa116 !important;
        border-bottom-color: #ffa116 !important;
    }

    /* Dropdowns / Selectboxes */
    div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #262626 !important;
        border: 1px solid #d9d9d9 !important;
        border-radius: 6px !important;
    }

    /* Code block styling overrides */
    code {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Sleek thin banner image styling */
    [data-testid="stImage"] img {
        max-height: 120px !important;
        object-fit: cover !important;
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- Helper Functions -----------------

def review_code(code_input, language="Auto-detect", focus_area="All-round"):
    """
    Sends the user's code to the GROQ API (llama-3.3-70b-versatile) for analysis.
    """
    if not client:
        raise ValueError("GROQ Client is not initialized. Please ensure your API key is correctly provided.")

    system_prompt = (
        "You are an expert Senior Code Reviewer and Software Architect with 20+ years of industry experience.\n"
        "Your task is to analyze the user's code, identify issues, and return an improved, rewritten version.\n\n"
        "Ensure you analyze the code for:\n"
        "1. Bugs & Logic Errors: Unexpected execution flow, incorrect conditionals, edge cases, off-by-one errors.\n"
        "2. Security Vulnerabilities: Hardcoded credentials, SQL injection, buffer overflows, insecure libraries.\n"
        "3. Performance Bottlenecks: Time/space complexity problems, redundant queries, excessive object creation, unclosed resources.\n"
        "4. Style, Readability & Maintainability: Compliance with best practices (e.g. PEP 8, clean code rules), naming conventions, inline documentation.\n\n"
        f"Language Context: {language}\n"
        f"Focus Area: {focus_area}\n\n"
        "You MUST partition your response EXACTLY as follows:\n\n"
        "[REVIEW_COMMENTS]\n"
        "Write your review comments and feedback here as bullet points. Organize by categories (Bugs, Security, Performance, Style). Use clean markdown. Do not include any code block of the rewritten code in this section.\n\n"
        "[REWRITTEN_CODE]\n"
        "Provide ONLY the final, complete, improved/rewritten code here. Do not wrap this section in markdown code backticks (```). Just output the raw, runnable code."
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Please review this code:\n\n{code_input}"}
        ],
        temperature=0.1,  # Lower temperature for deterministic/reliable code generation
        max_tokens=4096,
    )
    return response


def review_response(response):
    """
    Parses and cleans the raw GROQ API response to split it into Review Comments and Rewritten Code.
    """
    # Extract string content from ChatCompletion response
    response_text = response.choices[0].message.content.strip()

    comments = ""
    rewritten = ""

    # Parse using explicit delimiters
    if "[REVIEW_COMMENTS]" in response_text and "[REWRITTEN_CODE]" in response_text:
        parts = response_text.split("[REWRITTEN_CODE]")
        comments = parts[0].replace("[REVIEW_COMMENTS]", "").strip()
        rewritten = parts[1].strip()

        # Strip any accidental triple backtick code blocks wrapped by the LLM
        if rewritten.startswith("```"):
            lines = rewritten.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            rewritten = "\n".join(lines).strip()
    else:
        # Fallback parsing strategy in case LLM missed delimiters
        # Look for code blocks inside the text
        code_blocks = re.findall(r"```(?:\w+)?\n(.*?)\n```", response_text, re.DOTALL)
        if code_blocks:
            rewritten = max(code_blocks, key=len).strip()
            comments = response_text.replace(rewritten, "").strip()
            comments = re.sub(r"```(?:\w+)?", "", comments).strip()
        else:
            comments = response_text
            rewritten = f"# Could not separate code block automatically.\n# Displaying full output below:\n\n{response_text}"

    return comments, rewritten


def get_extension_for_lang(language):
    """
    Returns file extension based on selected language for download option.
    """
    extensions = {
        "Python": "py",
        "JavaScript": "js",
        "TypeScript": "ts",
        "C++": "cpp",
        "Java": "java",
        "Go": "go",
        "Rust": "rs",
        "HTML/CSS": "html",
        "SQL": "sql",
        "Auto-detect": "txt"
    }
    return extensions.get(language, "txt")


# ----------------- Configuration & Initialization -----------------

# API Key check: loaded from dotenv first
api_key = os.getenv("GROQ_API_KEY")

# Sidebar Configuration Layout
st.sidebar.markdown("### ⚙️ Engine Settings")
sidebar_key = st.sidebar.text_input(
    "GROQ API Key override:",
    type="password",
    placeholder="gsk_...",
    help="Enter your GROQ API key here if not specified in your .env file."
)

final_api_key = sidebar_key if sidebar_key else api_key

# Instantiate GROQ client
client = None
if final_api_key:
    try:
        client = Groq(api_key=final_api_key)
    except Exception as e:
        st.sidebar.error(f"Error configuring GROQ Client: {e}")
else:
    st.sidebar.warning("⚠️ API key is missing. Set it in .env or enter it above to enable functionality.")

# Add language and focus configuration options in the sidebar
language = st.sidebar.selectbox(
    "Programming Language:",
    ["Auto-detect", "Python", "JavaScript", "TypeScript", "C++", "Java", "Go", "Rust", "HTML/CSS", "SQL"]
)

focus_area = st.sidebar.selectbox(
    "Review Focus:",
    ["All-round", "Security & Vulnerabilities", "Performance & Optimization", "Code Style & Readability"]
)

# Info Footer in Sidebar
st.sidebar.markdown("---")
st.sidebar.markdown(
    "🚀 **Model:** `llama-3.3-70b-versatile`\n\n"
    "Created by prashanth and team."
)

# ----------------- Main UI Layout -----------------

# Display Header Banner
if os.path.exists("banner.png"):
    st.image("banner.png", use_container_width=True)
else:
    # Fallback to visual styling divider
    st.markdown("<hr style='border: 2px solid #7c3aed;'>", unsafe_allow_html=True)

# Main Title & Subheading
st.title("🛡️ AI Code Review & Rewrite Agent")
st.markdown(
    "Optimize your codebase instantly. Submit your code block to run automatic security checks, style audits, "
    "performance reviews, and output a refactored version using state-of-the-art AI."
)

# Prompt for key if not set
if not final_api_key:
    st.error("🔑 **GROQ API Key is missing!** Provide it in a `.env` file (e.g. `GROQ_API_KEY=gsk_...`) or input it in the sidebar.")

# User Code Input Block
st.markdown("### 📝 Code Input")
tab_paste, tab_upload = st.tabs(["📄 Paste Code", "📤 Upload File"])
code_input = ""

with tab_paste:
    code_input = st.text_area(
        "Paste your code here:",
        height=320,
        placeholder="def calculate_factorial(n):\n    if n == 0:\n        return 1\n    else:\n        return n * calculate_factorial(n-1)",
        label_visibility="collapsed"
    )

with tab_upload:
    uploaded_file = st.file_uploader(
        "Upload a source code file:",
        type=["py", "js", "ts", "cpp", "java", "go", "rs", "html", "css", "sql", "txt"],
        label_visibility="collapsed"
    )
    if uploaded_file is not None:
        try:
            code_input = uploaded_file.read().decode("utf-8")
            st.success(f"Successfully loaded {uploaded_file.name}")
        except Exception as file_err:
            st.error(f"Error reading file: {file_err}")

# Review trigger button
submit_btn = st.button("🚀 Analyze & Refactor Code")

# Action Phase
if submit_btn:
    if not final_api_key:
        st.error("❌ Cannot execute review: GROQ API Key is missing. Check the sidebar or your `.env` file configuration.")
    elif not code_input.strip():
        st.error("❌ Cannot execute review: The code input is empty. Please enter or upload some code.")
    else:
        try:
            with st.spinner("🧠 Analyzing code & generating improvements with llama-3.3-70b-versatile..."):
                # Call Groq API
                api_response = review_code(code_input, language, focus_area)
                
                # Parse Response
                comments, rewritten = review_response(api_response)

            # Verification of parsed outputs
            if not comments.strip() and not rewritten.strip():
                st.warning("⚠️ Received an empty response from the AI model. Try submitting again.")
            else:
                st.success("✅ Code review completed successfully!")
                
                # Columns for side-by-side display
                col_comments, col_code = st.columns([2, 3])
                
                with col_comments:
                    st.markdown("### 📋 Review Comments")
                    st.markdown(comments if comments.strip() else "No review comments provided by the assistant.")
                
                with col_code:
                    st.markdown("### 💻 Rewritten Code")
                    highlight_lang = language.lower() if language != "Auto-detect" else "python"
                    st.code(rewritten, language=highlight_lang)
                    
                    # Provide download button for rewritten code
                    st.download_button(
                        label="📥 Download Rewritten Code",
                        data=rewritten,
                        file_name=f"rewritten_code.{get_extension_for_lang(language)}",
                        mime="text/plain"
                    )

        except Exception as e:
            st.error(f"❌ An error occurred during API communication or processing:\n\n`{str(e)}`")
            st.info("💡 Make sure your GROQ API Key is valid and you have internet access.")
