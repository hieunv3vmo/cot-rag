import streamlit as st
import time

class RealTimeLogger:
    def __init__(self, container=None):
        self.container = container
        self.logs = []

    def log(self, message: str, step: str = "INFO"):
        """Log a message to the UI and internal list."""
        formatted_msg = f"**[{step}]** {message}"
        self.logs.append(formatted_msg)
        print(f"[{step}] {message}") # Console fallback
        
        if self.container:
            with self.container:
                 st.markdown(formatted_msg)
                 time.sleep(0.1) # smooth UX
