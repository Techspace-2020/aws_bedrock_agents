import os
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError


@dataclass
class BedrockAgentConfig:
    agent_id: str
    agent_alias_id: str
    region_name: str = "us-east-1"
    session_id: Optional[str] = None


class BedrockHotelAgent:
    """Thin wrapper around the Bedrock Agent Runtime invoke_agent API."""

    def __init__(self, config: BedrockAgentConfig):
        self.config = config
        self._client = boto3.client("bedrock-agent-runtime", region_name=config.region_name)

    def ask(self, user_input: str, session_state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        session_id = self.config.session_id or str(uuid.uuid4())

        payload: Dict[str, Any] = {
            "agentId": self.config.agent_id,
            "agentAliasId": self.config.agent_alias_id,
            "sessionId": session_id,
            "inputText": user_input,
            "enableTrace": True,
        }

        if session_state:
            payload["sessionState"] = session_state

        try:
            response = self._client.invoke_agent(**payload)
            output_text, traces = self._parse_completion(response.get("completion"))
            return {
                "text": output_text or "I could not generate a response. Please try again.",
                "trace": traces,
                "session_id": session_id,
            }
        except (ClientError, BotoCoreError) as exc:
            return {
                "text": f"⚠️ Bedrock request failed: {exc}",
                "trace": [],
                "session_id": session_id,
            }

    @staticmethod
    def _parse_completion(completion_stream: Any) -> tuple[str, List[Dict[str, Any]]]:
        if not completion_stream:
            return "", []

        chunks: List[str] = []
        traces: List[Dict[str, Any]] = []

        for event in completion_stream:
            if "chunk" in event:
                chunk_bytes = event["chunk"].get("bytes", b"")
                chunks.append(chunk_bytes.decode("utf-8", errors="ignore"))
            elif "trace" in event:
                traces.append(event["trace"])

        return "".join(chunks).strip(), traces


def init_state() -> None:
    defaults = {
        "messages": [
            {
                "role": "assistant",
                "content": "👋 Welcome! I can help you search hotels, compare options, and prepare booking details.",
                "timestamp": datetime.utcnow().isoformat(),
            }
        ],
        "session_id": str(uuid.uuid4()),
        "trace_enabled": False,
        "trace_events": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_header() -> None:
    st.set_page_config(page_title="Hotel Booking Concierge", page_icon="🏨", layout="wide")
    st.markdown(
        """
        <style>
            .main {
                background: radial-gradient(circle at top right, #f0f7ff 0%, #f8f9fb 40%, #ffffff 100%);
            }
            .block-container {padding-top: 1.5rem;}
            .stChatMessage {
                border-radius: 14px;
                border: 1px solid rgba(0,0,0,0.06);
                box-shadow: 0 8px 24px rgba(0,0,0,0.04);
            }
            .pill {
                display: inline-block;
                padding: 4px 10px;
                border-radius: 999px;
                border: 1px solid #d6e4ff;
                background: #f4f8ff;
                color: #234;
                margin-right: 8px;
                font-size: 0.85rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("🏨 Hotel Booking Concierge")
    st.caption("A polished Streamlit chat interface for your AWS Bedrock Hotel_Booking_Agent.")


def render_sidebar() -> BedrockAgentConfig:
    with st.sidebar:
        st.header("⚙️ Agent Connection")
        st.caption("Provide Bedrock agent details. You can store defaults in environment variables.")

        region = st.text_input("AWS Region", value=os.getenv("AWS_REGION", "us-east-1"))
        agent_id = st.text_input("Agent ID", value=os.getenv("BEDROCK_AGENT_ID", ""), placeholder="e.g. ABCDEFGHIJ")
        alias_id = st.text_input(
            "Agent Alias ID", value=os.getenv("BEDROCK_AGENT_ALIAS_ID", ""), placeholder="e.g. TSTALIASID"
        )

        c1, c2 = st.columns(2)
        with c1:
            if st.button("🔄 New Session", use_container_width=True):
                st.session_state.session_id = str(uuid.uuid4())
                st.session_state.trace_events = []
                st.success("Started a new conversation session.")
        with c2:
            st.session_state.trace_enabled = st.toggle("Trace", value=st.session_state.trace_enabled)

        st.markdown("---")
        st.markdown("<span class='pill'>Session</span>", unsafe_allow_html=True)
        st.code(st.session_state.session_id)

        st.markdown("---")
        st.subheader("💡 Quick prompts")
        prompt_options = [
            "Find me 4-star hotels in Seattle for this weekend.",
            "Compare two hotel options for a family of 4 in Miami.",
            "What cancellation policy does my selected hotel have?",
        ]
        for prompt in prompt_options:
            if st.button(prompt, use_container_width=True):
                st.session_state["queued_prompt"] = prompt

    return BedrockAgentConfig(
        agent_id=agent_id.strip(),
        agent_alias_id=alias_id.strip(),
        region_name=region.strip(),
        session_id=st.session_state.session_id,
    )


def render_messages() -> None:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("timestamp"):
                st.caption(datetime.fromisoformat(msg["timestamp"]).strftime("%b %d, %Y %H:%M:%S UTC"))


def append_message(role: str, content: str) -> None:
    st.session_state.messages.append(
        {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


def run_chat(config: BedrockAgentConfig) -> None:
    queued = st.session_state.pop("queued_prompt", None)
    user_prompt = queued or st.chat_input("Ask about hotel availability, pricing, amenities, or policies...")

    if not user_prompt:
        return

    append_message("user", user_prompt)
    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Checking hotels and policies..."):
            if not config.agent_id or not config.agent_alias_id:
                response_text = (
                    "Please provide **Agent ID** and **Agent Alias ID** in the sidebar to connect to Bedrock."
                )
                trace = []
            else:
                agent = BedrockHotelAgent(config)
                result = agent.ask(user_prompt)
                response_text = result["text"]
                trace = result.get("trace", [])

            st.markdown(response_text)

    append_message("assistant", response_text)

    if st.session_state.trace_enabled and trace:
        st.session_state.trace_events.extend(trace)


def render_trace_panel() -> None:
    if st.session_state.trace_enabled:
        with st.expander("🔍 Agent Trace Events", expanded=False):
            if not st.session_state.trace_events:
                st.info("Trace is enabled. Send a message to inspect orchestration details.")
            else:
                st.json(st.session_state.trace_events[-10:])


def render_footer() -> None:
    st.markdown("---")
    st.caption(
        "Tip: set `BEDROCK_AGENT_ID`, `BEDROCK_AGENT_ALIAS_ID`, and `AWS_REGION` as environment variables for quicker startup."
    )


def main() -> None:
    init_state()
    render_header()
    config = render_sidebar()
    render_messages()
    run_chat(config)
    render_trace_panel()
    render_footer()


if __name__ == "__main__":
    main()
