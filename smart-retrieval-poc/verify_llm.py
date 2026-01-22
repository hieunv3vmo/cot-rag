from services.llm_service import LLMService

def test_llm():
    print("Initializing LLM Service...")
    start_llm = LLMService()
    
    if start_llm.is_configured():
        print(f"LLM Configured with provider: {start_llm.provider}")
        prompt = "Explain quantum computing in one sentence."
        print(f"Prompt: {prompt}")
        response = start_llm.generate_text(prompt)
        print(f"Response: {response}")
    else:
        print("LLM NOT configured. Missing keys.")

if __name__ == "__main__":
    test_llm()
