import streamlit as st
import os
import time
from dotenv import load_dotenv
from services.orchestrator import SearchOrchestrator
from utils.logger import RealTimeLogger

# Load env
load_dotenv()

st.set_page_config(page_title="Smart Retrieval PoC", page_icon="🧠")

st.title("🧠 Smart Wikipedia Retrieval")
st.markdown("Ask complex questions. I will break them down, search Wikipedia, and synthesize an answer.")

# Sidebar for config/status
with st.sidebar:
    st.header("Configuration")
    if os.getenv("GOOGLE_API_KEY") or os.getenv("OPENAI_API_KEY"):
        st.success("Mr. Hoang's API Key Detected ✅")
    else:
        st.error("Missing API Key ❌")
        st.info("Please add GOOGLE_API_KEY or OPENAI_API_KEY to .env")
    
    st.divider()
    
    st.subheader("Methodology (TL;DR)")
    st.markdown("""
    **For Developers:**
    This app follows a 3-stage **Agentic Result Augmentation** pattern:
    
    1. **Decompose**: The `Orchestrator` breaks complex queries into atomic Wikipedia search terms.
    2. **Parallel Search**: Multiple worker threads fetch Wikipedia pages concurrently to speed up retrieval.
    3. **Refine & Synthesize**: 
       - An agent analyzes initial results to find information gaps.
       - If needed, a second search wave is triggered.
       - Finally, the LLM synthesizes an answer with **strict inline citations** from the retrieved segments.
    """)

# Session handling for examples
if "query_input" not in st.session_state:
    st.session_state.query_input = ""

def set_query(q):
    st.session_state.query_input = q

st.subheader("⚡ Quick Try")
col1, col2 = st.columns(2)
with col1:
    if st.button("👥 Apple vs Google Employees"):
        set_query("Who has more employees: Apple or Google in 2024?")
    if st.button("🏎️ F1 Champion 2023"):
        set_query("Who won the 2023 F1 World Championship and what team were they driving for?")
with col2:
    if st.button("🏙️ ASEAN Population & Capital"):
        set_query("What is the capital of the country with the largest population in ASEAN?")
    if st.button("📱 iPhone 15 vs S24 Battery"):
        set_query("Compare the battery life of iPhone 15 Pro vs Samsung Galaxy S24.")

# Main Interface
query = st.text_input("Enter your question:", value=st.session_state.query_input, placeholder="e.g., Who has more employees: Apple or Google?")

if st.button("Search & Answer") and query:
    # Logger container
    status_container = st.container()
    with status_container:
        st.subheader("Thinking Process 💭")
        
    logger = RealTimeLogger(status_container)
    orchestrator = SearchOrchestrator(logger)
    
    with st.spinner("Processing..."):
        start_time = time.time()
        result = orchestrator.process_query(query)
        end_time = time.time()
        duration = end_time - start_time
    
    st.divider()
    
    # Show duration
    st.caption(f"⏱️ Total time: {duration:.2f} seconds")
    
    # Handle Clarification
    if "clarification_options" in result:
        st.warning("🤔 I need your help to be more specific.")
        st.write(result["answer"])
        cols = st.columns(2)
        for i, option in enumerate(result["clarification_options"]):
            # Display options as buttons
            if cols[i % 2].button(option, key=f"opt_{i}"):
                set_query(f"Using the context of {option}, answer: {query}")
                st.rerun() # Refresh to let user search detailed query
    else:
        st.subheader("Final Answer 📝")
        st.write(result["answer"])
        
        # Show sources
        if result["sources"]:
            with st.expander("📚 Sources Used"):
                for i, source in enumerate(result.get("sources", [])):
                     if source.get("type") == "content":
                        st.markdown(f"**[{i+1}] [{source['title']}]({source['url']})**")
                        st.caption(source["content"][:300] + "...")
                        st.divider()
