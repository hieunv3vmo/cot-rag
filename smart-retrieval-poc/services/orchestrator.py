import json
import re
from services.llm_service import LLMService
from services.wikipedia_service import WikipediaService
from utils.logger import RealTimeLogger

class SearchOrchestrator:
    def __init__(self, logger: RealTimeLogger):
        self.llm = LLMService()
        self.wiki = WikipediaService()
        self.logger = logger

    def process_query(self, user_query: str) -> dict:
        if not self.llm.is_configured():
            self.logger.log("LLM keys missing. Cannot proceed.", "ERROR")
            return {"answer": "Error: API Keys missing.", "sources": []}

        self.logger.log(f"Starting analysis for: '{user_query}'", "START")

        # --- Phase 1: Explore (Broad Search) ---
        search_queries = self._decompose_query(user_query)
        if not search_queries:
            return {"answer": "Failed to decompose query.", "sources": []}
        
        phase1_sources = self._perform_search(search_queries)
        
        # Check for immediate clarification need (e.g. Disambiguation)
        for s in phase1_sources:
            if s.get("type") == "clarification":
                return {
                    "answer": f"I found multiple meanings for '{s['original_query']}'. Did you mean:",
                    "sources": [],
                    "clarification_options": s["options"]
                }
        
        if not phase1_sources:
             self.logger.log("No relevant content found in Phase 1.", "WARN")
        
        # --- Phase 2: Expand (Refine & Deep Dive) ---
        self.logger.log("Analyzing retrieved info to check for gaps...", "THINK")
        new_queries = self._refine_query(user_query, phase1_sources)
        
        phase2_sources = []
        if new_queries:
            self.logger.log(f"Identified missing info. New queries: {new_queries}", "PLAN")
            phase2_sources = self._perform_search(new_queries)
        else:
            self.logger.log("Information looks sufficient.", "ok")

        # Combine sources
        all_sources = phase1_sources + phase2_sources
        
        if not all_sources:
             return {"answer": "Could not find information.", "sources": []}

        # --- Phase 3: Synthesis ---
        # --- Phase 3: Synthesis ---
        self.logger.log(f"Synthesizing final answer...", "THINK")
        final_answer, final_sources = self._synthesize_answer(user_query, all_sources)
        self.logger.log("Answer generated.", "DONE")
        
        return {
            "answer": final_answer,
            "sources": final_sources
        }

    def _perform_search(self, queries: list[str]) -> list[dict]:
        import concurrent.futures
        from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx


        
        results = []
        
        def search_single_query(query):
            self.logger.log(f"Searching Wikipedia for: '{query}'", "SEARCH")
            titles = self.wiki.search_titles(query)
            if not titles:
                self.logger.log(f"No results for '{query}'", "WARN")
                return []
            
            top_titles = titles[:2]
            # Create clickable links for the log
            linked_titles = [f"[{t}](https://en.wikipedia.org/wiki/{t.replace(' ', '_')})" for t in top_titles]
            self.logger.log(f"Found pages for '{query}': {', '.join(linked_titles)}", "FOUND")
            
            local_results = []
            for title in top_titles:
                data = self.wiki.get_page_content(title)
                if data:
                    if data["type"] == "disambiguation":
                         # Return specialized disambiguation result
                         return [{
                             "type": "clarification",
                             "original_query": title,
                             "options": data["options"]
                         }]
                    
                    snippet = data["content"][:2000] # Limit context size
                    url = f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
                    local_results.append({
                        "title": title,
                        "url": url,
                        "content": snippet,
                        "type": "content"
                    })
            return local_results

        # Execute searches in parallel
        # Capture current context
        ctx = get_script_run_ctx()
        
        def task_wrapper(q):
            # Re-attach context in the new thread
            add_script_run_ctx(ctx=ctx)
            return search_single_query(q)

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            future_to_query = {executor.submit(task_wrapper, q): q for q in queries}
            
            for future in concurrent.futures.as_completed(future_to_query):
                try:
                    query_results = future.result()
                    if query_results:
                         # Check for clarification immediately
                         for res in query_results:
                             if res.get("type") == "clarification":
                                 return [res] # Bubble up immediately
                    
                    results.extend(query_results)
                except Exception as e:
                    self.logger.log(f"Search error: {e}", "ERROR")

        return results

    def _decompose_query(self, user_query: str) -> list[str]:
        prompt = f"""
        You are a smart search assistant.
        Task: Break down the user's complex query into simple, keyword-based search queries optimized for Wikipedia.
        
        Return a JSON object with two keys:
        - "thought": A natural language explanation of your strategy (e.g. "I need to compare X and Y, so I will search for...").
        - "queries": An array of search strings.

        User Query: "{user_query}"
        
        Example:
        {{
            "thought": "The user wants to compare employee counts. I'll search for Apple's stats first, then Google's.",
            "queries": ["Apple Inc. number of employees", "Alphabet Inc. number of employees"]
        }}
        """
        response = self.llm.generate_text(prompt)
        try:
            clean_response = response.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_response)
            
            # Log the thought
            if "thought" in data:
                self.logger.log(data["thought"], "THINK")
            
            queries = data.get("queries", [])
            self.logger.log(f"Plan: {queries}", "PLAN")
            return queries

        except Exception as e:
            # Fallback for old/simple format or errors
            self.logger.log(f"Falling back to simple parse due to: {e}", "WARN")
            try:
                # Try parsing as simple list just in case
                if "[" in clean_response:
                    return json.loads(clean_response)
            except:
                pass
            return []

    def _refine_query(self, user_query: str, current_sources: list[dict]) -> list[str]:
        # Format sources for LLM
        context_str = ""
        for s in current_sources:
            context_str += f"Source: {s['title']}\nContent: {s['content']}...\n\n"
        context_str = context_str[:6000]

        prompt = f"""
        You are a smart researcher.
        User Query: "{user_query}"
        
        Current Information Found:
        {context_str}
        
        ---
        Task:
        1. Analyze if the Current Information is sufficient to fully answer the User Query.
        2. If YES, return an empty JSON list [].
        3. If NO (e.g., missing specific numbers, missing entities from a list, ambiguity), return a JSON list of NEW, specific search queries.
        
        Examples:
        - Found "List of ASEAN countries" -> Need "Population of Indonesia", "Population of Vietnam", etc. -> Return ["Population of Indonesia", "Population of Vietnam", ...]
        - Found "Apple has 150k employees" -> Need Google's -> Return ["Google number of employees"]
        
        Output a JSON object:
        {{
            "thought": "I have found X, but I am missing Y because...",
            "new_queries": ["query 1", "query 2"] (or [] if done)
        }}
        """
        response = self.llm.generate_text(prompt)
        try:
            clean_response = response.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_response)
            
            if "thought" in data:
                self.logger.log(data["thought"], "THINK")
                
            new_queries = data.get("new_queries", [])
            return new_queries
            
        except Exception as e:
            self.logger.log(f"Refinement failed: {e}", "WARN")
            return []

    def _synthesize_answer(self, user_query: str, sources: list[dict]) -> tuple[str, list[dict]]:
        # Format sources for LLM with explicit IDs
        context_str = ""
        for i, s in enumerate(sources):
            context_str += f"Source [{i+1}]: {s['title']}\nContent: {s['content']}...\n\n"

        prompt = f"""
        You are a smart assistant.
        Task: Answer the user's question based strictly on the provided context.
        
        Return a JSON object:
        {{
            "thought": "I will combine X from source A and Y from source B...",
            "answer": "The final answer string..."
        }}
        
        IMPORTANT:
        - In the 'answer', cite sources using [ID] format inline (e.g. "Apple has more employees [1][3].").
        - Use ONLY the provided sources.
        - Be concise and direct in the answer.

        Context:
        {context_str}

        Question: "{user_query}"
        """
        response = self.llm.generate_text(prompt)
        try:
            clean_response = response.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_response)
            
            if "thought" in data:
                self.logger.log(data["thought"], "THINK")
                
            raw_answer = data.get("answer", "Error parsing answer.")
            
            # --- Citation Processing ---
            # 1. Extract all citation indices used in the answer e.g. [1], [3]
            used_indices = set()
            matches = re.findall(r'\[(\d+)\]', raw_answer)
            for m in matches:
                used_indices.add(int(m))
            
            # 2. Filter sources and create a map from Old ID -> New ID
            filtered_sources = []
            id_map = {} # Old -> New
            
            # Sort to maintain relative order
            sorted_used_indices = sorted(list(used_indices))
            
            for new_idx, old_idx in enumerate(sorted_used_indices):
                # old_idx is 1-based, list is 0-based
                if 0 <= old_idx - 1 < len(sources):
                    filtered_sources.append(sources[old_idx - 1])
                    id_map[old_idx] = new_idx + 1
            
            # 3. Re-write the answer with new indices
            def replace_match(match):
                old_val = int(match.group(1))
                if old_val in id_map:
                    return f"[{id_map[old_val]}]"
                return "" # Remove invalid citations

            final_answer = re.sub(r'\[(\d+)\]', replace_match, raw_answer)
            
            return final_answer, filtered_sources

        except Exception as e:
            self.logger.log(f"Synthesis failed: {e}. Raw: {response}", "ERROR")
            return "Could not generate answer.", []
