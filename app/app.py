"""Streamlit frontend for Project Mentor AI.

Provides a sidebar to choose agents and toggles and a chat-like interface.
"""
from __future__ import annotations

import streamlit as st
from typing import Dict, Any
import os
import sys

# Add project root to path for absolute imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from agents import meta_agent, math_agent, cs_agent, language_agent, english_agent, general_agent, memory_agent, kb_agent
from utils import constants


def init_session():
    if "history" not in st.session_state:
        st.session_state.history = []
    if "selected_agent" not in st.session_state:
        st.session_state.selected_agent = "teacher"
    if "toggles" not in st.session_state:
        st.session_state.toggles = {
            "math": True,
            "cs": True,
            "language": True,
            "english": True,
            "general": True,
            "memory": True,
            "kb": True,
        }


def route_query(user_input: str, config: Dict[str, Any], selected_agent: str):
    """Route the query based on selected agent."""
    if selected_agent == "teacher":
        resp = meta_agent.meta_agent(user_input, options=config)
    elif selected_agent == "kb":
        resp = kb_agent.kb_agent(user_input, model_id=config.get("bedrock_model"))
    elif selected_agent == "memory":
        resp = memory_agent.memory_agent(user_input, options=config)
    else:
        resp = general_agent.general_agent(user_input)
    return resp


def main():
    st.set_page_config(page_title="Project Mentor AI", layout="wide")
    init_session()

    with st.sidebar:
        st.header("Project Mentor AI")
        selected = st.selectbox("Active agent", ["teacher", "memory", "kb"], index=0)
        st.session_state.selected_agent = selected

        st.markdown("---")
        st.subheader("Enable specialized agents")
        toggles = st.session_state.toggles
        toggles["math"] = st.checkbox("Math", value=toggles["math"])
        toggles["cs"] = st.checkbox("CS / Programming", value=toggles["cs"])
        toggles["language"] = st.checkbox("Language / Translate", value=toggles["language"])
        toggles["english"] = st.checkbox("English / Writing", value=toggles["english"])
        toggles["general"] = st.checkbox("General", value=toggles["general"])
        toggles["memory"] = st.checkbox("Memory (OpenSearch)", value=toggles["memory"])
        toggles["kb"] = st.checkbox("Knowledge Base (Bedrock)", value=toggles["kb"])

        st.markdown("---")
        st.subheader("Bedrock")
        bedrock_model = st.selectbox("Bedrock model", constants.DEFAULT_BEDROCK_MODELS, index=0)
        custom = st.text_input("Or custom Bedrock model ID", value=os.getenv("BEDROCK_MODEL", ""))
        if custom:
            bedrock_model = custom

    st.title("Project Mentor AI — Chat")

    # Input box
    user_input = st.text_input("Ask a question or type a command:")
    if st.button("Send") and user_input:
        config = {
            "math_enabled": toggles["math"],
            "cs_enabled": toggles["cs"],
            "language_enabled": toggles["language"],
            "english_enabled": toggles["english"],
            "general_enabled": toggles["general"],
            "memory_enabled": toggles["memory"],
            "kb_enabled": toggles["kb"],
            "bedrock_model": bedrock_model,
        }

        # If memory not configured, disable memory toggle
        from utils.helpers import get_opensearch_client

        if get_opensearch_client() is None:
            config["memory_enabled"] = False
            st.sidebar.warning("OpenSearch not configured — memory disabled")

        # store user input
        st.session_state.history.append({"role": "user", "text": user_input})

        # Route via selected agent
        resp = route_query(user_input, config, st.session_state.selected_agent)
        st.session_state.history.append({"role": "agent", "text": str(resp)})

    # Chat display
    for msg in st.session_state.history:
        if msg["role"] == "user":
            st.markdown(f"**You:** {msg['text']}")
        else:
            st.markdown(f"**Agent:** {msg['text']}")


if __name__ == "__main__":
    main()
