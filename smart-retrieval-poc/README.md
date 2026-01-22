# 🧠 Smart Wikipedia Retrieval

A proof-of-concept **Agentic RAG (Retrieval-Augmented Generation)** system that intelligently searches Wikipedia to answer complex questions. Built with Streamlit and powered by LLMs (Google Gemini or OpenAI).

## ✨ Features

- **🔍 Intelligent Query Decomposition**: Breaks down complex questions into atomic search terms
- **⚡ Parallel Search**: Concurrent Wikipedia searches for faster retrieval
- **🎯 Iterative Refinement**: Automatically identifies information gaps and performs follow-up searches
- **📝 Citation-Backed Answers**: All answers include inline citations with source links
- **💬 Interactive Clarification**: Handles ambiguous queries with user-friendly disambiguation
- **🎨 Real-time Process Visualization**: See the AI's thinking process as it works

## 🏗️ Architecture

This application follows a **3-stage Agentic Result Augmentation** pattern:

### 1. **Decompose** 
The `SearchOrchestrator` analyzes the user's query and breaks it into optimal Wikipedia search terms.

### 2. **Parallel Search**
Multiple worker threads fetch Wikipedia pages concurrently to maximize speed and coverage.

### 3. **Refine & Synthesize**
- An agent analyzes initial results to identify information gaps
- If needed, a second search wave is triggered with refined queries
- The LLM synthesizes a final answer with **strict inline citations** from retrieved content

## 🚀 Quick Start

### Prerequisites

- Python 3.12 or higher
- [uv](https://github.com/astral-sh/uv) package manager (recommended) or pip
- API key from either:
  - [Google AI Studio](https://aistudio.google.com/app/apikey) (for Gemini), or
  - [OpenAI](https://platform.openai.com/api-keys)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd smart-retrieval-poc
   ```

2. **Install dependencies**

   Using `uv` (recommended):
   ```bash
   uv sync
   ```

   Or using pip:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Create a `.env` file in the project root:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your API key:
   ```env
   # Use one of these:
   GOOGLE_API_KEY=your_google_api_key_here
   # OR
   OPENAI_API_KEY=your_openai_api_key_here
   ```

### Running the Application

Using `uv`:
```bash
uv run streamlit run app.py
```

Or with standard Python:
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 Usage Examples

Try these sample queries to see the system in action:

- **Comparative Questions**: "Who has more employees: Apple or Google in 2024?"
- **Multi-step Reasoning**: "What is the capital of the country with the largest population in ASEAN?"
- **Specific Facts**: "Who won the 2023 F1 World Championship and what team were they driving for?"
- **Product Comparisons**: "Compare the battery life of iPhone 15 Pro vs Samsung Galaxy S24"

## 🧪 Testing

Verify LLM connectivity:
```bash
python verify_llm.py
```

Verify Wikipedia service:
```bash
python verify_wiki.py
```

## 📁 Project Structure

```
smart-retrieval-poc/
├── app.py                      # Streamlit UI entry point
├── services/
│   ├── orchestrator.py         # Main search orchestration logic
│   ├── llm_service.py          # LLM provider abstraction
│   └── wikipedia_service.py    # Wikipedia API wrapper
├── utils/
│   └── logger.py               # Real-time logging for UI
├── tests/                      # Evaluation and comparison scripts
├── pyproject.toml              # Project dependencies (uv format)
└── .env                        # Environment configuration (not in git)
```

## 🔧 Configuration

The system automatically detects which LLM provider to use based on available API keys:

- **Google Gemini**: Set `GOOGLE_API_KEY` (uses `gemini-1.5-flash`)
- **OpenAI**: Set `OPENAI_API_KEY` (uses `gpt-4o-mini`)

If both are set, Google Gemini takes precedence.

## 🛠️ Development

### Key Components

- **`SearchOrchestrator`**: Coordinates the entire search and synthesis pipeline
- **`LLMService`**: Provides a unified interface for Google Gemini and OpenAI
- **`WikipediaService`**: Handles Wikipedia searches and content extraction
- **`RealTimeLogger`**: Streams thinking process to the Streamlit UI

### Methodology

The system uses a **two-phase search strategy**:

1. **Phase 1 (Explore)**: Broad search based on decomposed queries
2. **Phase 2 (Expand)**: Targeted deep-dive searches to fill information gaps

This approach balances speed with thoroughness, avoiding unnecessary API calls while ensuring comprehensive coverage.

## 📝 License

This is a proof-of-concept project for educational and research purposes.

## 🤝 Contributing

Contributions are welcome! Feel free to:

- Report bugs or suggest features via issues
- Submit pull requests with improvements
- Share interesting use cases or query examples

## 🙏 Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Powered by [Google Gemini](https://ai.google.dev/) and [OpenAI](https://openai.com/)
- Data sourced from [Wikipedia](https://www.wikipedia.org/)
