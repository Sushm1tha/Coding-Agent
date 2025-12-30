"""
Smart Coding Agent - Streamlit Frontend

A modern web interface for the AI-powered coding assistant.
"""
import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.coding_agent import CodingAgent
from tools.code_tools import CodeTools
from tools.file_tools import FileTools
from utils.llm_client import LLMClient
from config import Config

# Page configuration
st.set_page_config(
    page_title="Smart Coding Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
    }
    .feature-card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #667eea;
    }
    .stCodeBlock {
        border-radius: 10px;
    }
    .status-success {
        color: #28a745;
        font-weight: bold;
    }
    .status-error {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "agent" not in st.session_state:
        st.session_state.agent = None
    if "provider" not in st.session_state:
        st.session_state.provider = Config.LLM_PROVIDER
    if "model" not in st.session_state:
        st.session_state.model = Config.get_model()
    # Store API keys in session state (per-user, not shared)
    if "openai_api_key" not in st.session_state:
        st.session_state.openai_api_key = ""
    if "anthropic_api_key" not in st.session_state:
        st.session_state.anthropic_api_key = ""


def get_or_create_agent():
    """Get existing agent or create new one."""
    if st.session_state.agent is None:
        try:
            # Set API keys from session state before creating agent
            provider = st.session_state.provider
            if provider == "openai" and st.session_state.openai_api_key:
                Config.OPENAI_API_KEY = st.session_state.openai_api_key
            elif provider == "anthropic" and st.session_state.anthropic_api_key:
                Config.ANTHROPIC_API_KEY = st.session_state.anthropic_api_key
            st.session_state.agent = CodingAgent(provider=provider)
        except Exception as e:
            st.error(f"Failed to initialize agent: {e}")
            return None
    return st.session_state.agent


def render_sidebar():
    """Render the sidebar with settings and tools."""
    with st.sidebar:
        st.markdown("## ⚙️ Settings")

        # Provider selection
        st.markdown("### LLM Provider")

        # Check Ollama status
        ollama_status = Config.is_ollama_available()

        provider = st.selectbox(
            "Select Provider",
            options=["ollama", "openai", "anthropic"],
            index=["ollama", "openai", "anthropic"].index(st.session_state.provider),
            key="provider_select"
        )

        # Show provider status
        if provider == "ollama":
            if ollama_status:
                st.success("✅ Ollama is running")
            else:
                st.error("❌ Ollama not detected. Run `ollama serve`")

        # Model selection
        st.markdown("### Model")
        available_models = LLMClient.get_available_models(provider)

        if available_models:
            model = st.selectbox(
                "Select Model",
                options=available_models,
                index=0 if st.session_state.model not in available_models else available_models.index(st.session_state.model),
                key="model_select"
            )
        else:
            model = st.text_input(
                "Model Name",
                value=st.session_state.model,
                key="model_input"
            )

        # API Keys (for cloud providers) - stored in session state per user
        if provider == "openai":
            api_key = st.text_input(
                "OpenAI API Key",
                type="password",
                value=st.session_state.openai_api_key,
                key="openai_key"
            )
            st.session_state.openai_api_key = api_key

        elif provider == "anthropic":
            api_key = st.text_input(
                "Anthropic API Key",
                type="password",
                value=st.session_state.anthropic_api_key,
                key="anthropic_key"
            )
            st.session_state.anthropic_api_key = api_key

        # Apply settings button
        if st.button("Apply Settings", type="primary"):
            st.session_state.provider = provider
            st.session_state.model = model
            Config.LLM_PROVIDER = provider
            if provider == "ollama":
                Config.OLLAMA_MODEL = model
            elif provider == "openai":
                Config.OPENAI_MODEL = model
            else:
                Config.ANTHROPIC_MODEL = model

            # Reset agent with new settings
            st.session_state.agent = None
            st.success("Settings applied!")
            st.rerun()

        # Test connection
        if st.button("Test Connection"):
            with st.spinner("Testing..."):
                result = LLMClient.test_connection(provider, model)
                if result["success"]:
                    st.success(f"✅ Connected! Response: {result['response']}")
                else:
                    st.error(f"❌ Failed: {result['error']}")

        st.divider()

        # Quick actions
        st.markdown("### 🚀 Quick Actions")

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            if st.session_state.agent:
                st.session_state.agent.clear_history()
            st.rerun()

        st.divider()

        # Help section
        with st.expander("📖 Help"):
            st.markdown("""
            **Available Commands:**
            - Describe what code you need
            - Paste code for refactoring/fixing
            - Ask to explain code
            - Upload CSV/Excel for analysis

            **Examples:**
            - "Create a function to validate emails"
            - "Refactor this code: [paste code]"
            - "Fix the bug in this code: [paste code]"
            - "Explain how this works: [paste code]"
            """)


def render_chat_interface():
    """Render the main chat interface."""
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask me anything about coding..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        # Get agent response
        with st.chat_message("assistant"):
            agent = get_or_create_agent()
            if agent:
                with st.spinner("Thinking... (this may take a moment for complex requests)"):
                    try:
                        response = agent.chat(prompt)
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except TimeoutError as e:
                        error_msg = f"Request timed out. Try a simpler request or faster model."
                        st.error(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})
                    except ConnectionError as e:
                        error_msg = f"Connection error: {str(e)}"
                        st.error(error_msg)
                        st.info("Make sure Ollama is running: `ollama serve`")
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})
                    except Exception as e:
                        error_msg = f"Error: {str(e)}"
                        st.error(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})
            else:
                st.error("Agent not initialized. Please check your settings.")


def render_tools_tab():
    """Render the tools interface."""
    st.markdown("### 🛠️ Code Tools")

    tool_choice = st.selectbox(
        "Select Tool",
        ["Generate Code", "Refactor Code", "Fix Bugs", "Analyze Code",
         "Explain Code", "Generate Tests", "Convert Code", "Add Documentation"]
    )

    if tool_choice == "Generate Code":
        st.markdown("#### Generate Code from Description")
        description = st.text_area(
            "What would you like to create?",
            placeholder="e.g., A Python function that validates email addresses using regex"
        )
        language = st.selectbox("Language", ["python", "javascript", "typescript", "java", "go", "rust", "cpp"])
        include_tests = st.checkbox("Include unit tests")

        if st.button("Generate", type="primary"):
            if description:
                agent = get_or_create_agent()
                if agent:
                    with st.spinner("Generating code... (this may take a moment)"):
                        try:
                            result = agent.code_tools.generate_code(
                                description=description,
                                language=language,
                                include_tests=include_tests
                            )
                            st.code(result.get("code", ""), language=language)
                            if result.get("explanation"):
                                st.markdown("**Explanation:**")
                                st.markdown(result["explanation"])
                            if result.get("tests"):
                                st.markdown("**Tests:**")
                                st.code(result["tests"], language=language)
                        except Exception as e:
                            st.error(f"Error: {e}")

    elif tool_choice == "Refactor Code":
        st.markdown("#### Refactor Your Code")
        code = st.text_area("Paste your code here", height=300)
        refactor_type = st.selectbox("Focus", ["general", "performance", "readability", "security"])

        if st.button("Refactor", type="primary"):
            if code:
                agent = get_or_create_agent()
                if agent:
                    with st.spinner("Refactoring... (this may take a moment)"):
                        try:
                            result = agent.code_tools.refactor_code(code, refactor_type)
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown("**Original:**")
                                st.code(code)
                            with col2:
                                st.markdown("**Refactored:**")
                                st.code(result.get("refactored_code", ""))
                            if result.get("changes"):
                                st.markdown("**Changes:**")
                                for change in result["changes"]:
                                    st.markdown(f"- {change}")
                        except Exception as e:
                            st.error(f"Error: {e}")

    elif tool_choice == "Fix Bugs":
        st.markdown("#### Fix Bugs in Your Code")
        code = st.text_area("Paste your buggy code here", height=300)
        error_msg = st.text_input("Error message (optional)")

        if st.button("Fix Bugs", type="primary"):
            if code:
                agent = get_or_create_agent()
                if agent:
                    with st.spinner("Debugging... (this may take a minute for complex code)"):
                        try:
                            result = agent.code_tools.fix_bugs(code, error_message=error_msg)
                            if result.get("bugs_found"):
                                st.markdown("**Bugs Found:**")
                                for bug in result["bugs_found"]:
                                    st.warning(bug)
                            st.markdown("**Fixed Code:**")
                            st.code(result.get("fixed_code", ""))
                            if result.get("root_cause"):
                                st.markdown("**Root Cause:**")
                                st.info(result["root_cause"])
                        except TimeoutError as e:
                            st.error(f"Request timed out: {e}")
                            st.info("Try using a smaller/faster model or simpler code.")
                        except Exception as e:
                            st.error(f"Error: {e}")

    elif tool_choice == "Analyze Code":
        st.markdown("#### Analyze Code Quality")
        code = st.text_area("Paste code to analyze", height=300)
        analysis_type = st.selectbox("Analysis Type", ["full", "security", "performance", "complexity"])

        if st.button("Analyze", type="primary"):
            if code:
                agent = get_or_create_agent()
                if agent:
                    with st.spinner("Analyzing... (this may take a moment)"):
                        try:
                            result = agent.code_tools.analyze_code(code, analysis_type)
                            st.markdown(result.get("analysis", ""))
                        except Exception as e:
                            st.error(f"Error: {e}")

    elif tool_choice == "Explain Code":
        st.markdown("#### Explain Code")
        code = st.text_area("Paste code to explain", height=300)

        if st.button("Explain", type="primary"):
            if code:
                agent = get_or_create_agent()
                if agent:
                    with st.spinner("Explaining... (this may take a moment)"):
                        try:
                            explanation = agent.code_tools.explain_code(code)
                            st.markdown(explanation)
                        except Exception as e:
                            st.error(f"Error: {e}")

    elif tool_choice == "Generate Tests":
        st.markdown("#### Generate Unit Tests")
        code = st.text_area("Paste code to test", height=300)
        framework = st.selectbox("Test Framework", ["pytest", "unittest"])

        if st.button("Generate Tests", type="primary"):
            if code:
                agent = get_or_create_agent()
                if agent:
                    with st.spinner("Generating tests... (this may take a moment)"):
                        try:
                            result = agent.code_tools.generate_tests(code, framework)
                            st.code(result.get("tests", ""), language="python")
                        except Exception as e:
                            st.error(f"Error: {e}")

    elif tool_choice == "Convert Code":
        st.markdown("#### Convert Between Languages")
        code = st.text_area("Paste source code", height=300)
        col1, col2 = st.columns(2)
        with col1:
            source_lang = st.selectbox("From", ["python", "javascript", "java", "go", "rust", "cpp"])
        with col2:
            target_lang = st.selectbox("To", ["javascript", "python", "java", "go", "rust", "cpp"])

        if st.button("Convert", type="primary"):
            if code:
                agent = get_or_create_agent()
                if agent:
                    with st.spinner("Converting... (this may take a moment)"):
                        try:
                            result = agent.code_tools.convert_code(code, source_lang, target_lang)
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown(f"**Original ({source_lang}):**")
                                st.code(code, language=source_lang)
                            with col2:
                                st.markdown(f"**Converted ({target_lang}):**")
                                st.code(result.get("converted_code", ""), language=target_lang)
                        except Exception as e:
                            st.error(f"Error: {e}")

    elif tool_choice == "Add Documentation":
        st.markdown("#### Add Documentation to Code")
        code = st.text_area("Paste code to document", height=300)
        doc_style = st.selectbox("Documentation Style", ["google", "numpy", "sphinx"])

        if st.button("Document", type="primary"):
            if code:
                agent = get_or_create_agent()
                if agent:
                    with st.spinner("Documenting... (this may take a moment)"):
                        try:
                            result = agent.code_tools.add_documentation(code, doc_style)
                            st.code(result.get("documented_code", ""))
                        except Exception as e:
                            st.error(f"Error: {e}")


def render_data_tab():
    """Render the data operations interface."""
    st.markdown("### 📊 Data Operations")

    # File upload
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"]
    )

    if uploaded_file:
        # Save uploaded file temporarily
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(delete=False, suffix=uploaded_file.name) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_path = tmp_file.name

        try:
            file_tools = FileTools()

            # Read and display file info
            if uploaded_file.name.endswith('.csv'):
                result = file_tools.read_csv(tmp_path)
            else:
                result = file_tools.read_excel(tmp_path)

            if result.get("success"):
                st.success(f"✅ Loaded: {result['shape'][0]} rows × {result['shape'][1]} columns")

                # Show preview
                st.markdown("#### Data Preview")
                st.dataframe(result["data"].head(10))

                # Show columns info
                with st.expander("Column Information"):
                    for col, dtype in result["dtypes"].items():
                        st.text(f"{col}: {dtype}")

                # Show summary stats
                with st.expander("Summary Statistics"):
                    st.dataframe(result["data"].describe())

                # Data analysis
                st.markdown("#### Ask Questions About Your Data")
                analysis_request = st.text_input(
                    "What would you like to know?",
                    placeholder="e.g., Calculate average sales by region"
                )

                if st.button("Analyze"):
                    if analysis_request:
                        agent = get_or_create_agent()
                        if agent:
                            with st.spinner("Generating analysis code..."):
                                analysis_result = file_tools.analyze_data(tmp_path, analysis_request)
                                if analysis_result.get("success"):
                                    st.markdown("**Generated Code:**")
                                    st.code(analysis_result["code"], language="python")
                                else:
                                    st.error(analysis_result.get("error"))
            else:
                st.error(f"Failed to load file: {result.get('error')}")

        finally:
            # Clean up temp file
            os.unlink(tmp_path)


def main():
    """Main application entry point."""
    init_session_state()

    # Header
    st.markdown('<h1 class="main-header">🤖 Smart Coding Agent</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p style="text-align: center; color: #666;">Your AI-powered assistant for code generation, '
        'refactoring, debugging, and data analysis</p>',
        unsafe_allow_html=True
    )

    # Render sidebar
    render_sidebar()

    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "🛠️ Tools", "📊 Data"])

    with tab1:
        render_chat_interface()

    with tab2:
        render_tools_tab()

    with tab3:
        render_data_tab()


if __name__ == "__main__":
    main()
