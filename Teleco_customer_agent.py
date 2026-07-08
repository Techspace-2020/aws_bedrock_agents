import os
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

@dataclass
class BedrockAgentConfig:
    agent_id: str
    agent_alias_id: str
    region_name: str = "us-east-1"
    session_id: Optional[str] = None


class BedrockTelecomAgent:
    """Thin wrapper around the Bedrock Agent Runtime invoke_agent API for Telecom Customer Support."""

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
                "content": "📱 Welcome to the Platform! I'm here to help you with plans, data usage, billing, troubleshooting, service requests, account info and more..",
                "timestamp": datetime.now(timezone.utc).isoformat(),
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
    st.set_page_config(
        page_title="Agentic Troubleshooting Platform",
        page_icon="📱",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    st.markdown(
        """
        <style>
            .main {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                background-attachment: fixed;
            }
            .block-container {
                padding-top: 2rem;
                max-width: 1200px;
                margin: 0 auto;
            }
            .stChatMessage {
                border-radius: 18px;
                border: 1px solid rgba(255,255,255,0.1);
                box-shadow: 0 4px 20px rgba(0,0,0,0.1);
                backdrop-filter: blur(10px);
                background: rgba(255,255,255,0.95);
                color: #111;
            }
            .stChatMessage, .stChatMessage * {
                color: #111 !important;
            }
            .pill {
                display: inline-block;
                padding: 6px 12px;
                border-radius: 20px;
                border: 1px solid #4a90e2;
                background: linear-gradient(45deg, #4a90e2, #357abd);
                color: white;
                margin-right: 10px;
                font-size: 0.9rem;
                font-weight: 500;
            }
            .sidebar .sidebar-content {
                background: rgba(255,255,255,0.95);
                backdrop-filter: blur(10px);
            }
            .stButton>button {
                border-radius: 20px;
                background: linear-gradient(45deg, #4a90e2, #357abd);
                color: white;
                border: none;
                padding: 10px 20px;
                font-weight: 500;
            }
            .stButton>button:hover {
                background: linear-gradient(45deg, #357abd, #4a90e2);
                box-shadow: 0 4px 15px rgba(74, 144, 226, 0.3);
            }
            .stTextInput>div>div>input {
                border-radius: 20px;
                border: 2px solid #4a90e2;
            }
            .stChatInput {
                max-width: 1000px;
                margin: 0 auto !important;
            }
            .stChatInput>div>div>input {
                border-radius: 25px;
                border: 2px solid #4a90e2;
                background: rgba(255,255,255,0.9);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("📱 Agentic Troubleshooting Platform")
        st.caption("Your intelligent AI assistant for all telecommunication needs - plans, billing, support, and more.")
    with col2:
        st.markdown("<div style='text-align: right;'><h4 style='margin: 0;'>🌐 Connected</h4><p style='margin: 5px 0 0 0; color: #31a24c; font-weight: bold;'>✓ AWS Bedrock Agent Active</p></div>", unsafe_allow_html=True)


def render_sidebar() -> BedrockAgentConfig:
    with st.sidebar:
        st.header("⚙️ Agent Configuration")
        st.caption("Configure your AWS Bedrock agent connection.")

        region = st.text_input(
            "AWS Region",
            value=os.getenv("AWS_REGION", "us-east-1"),
            help="AWS region where your Bedrock agent is deployed"
        )
        agent_id = st.text_input(
            "Agent ID",
            value=os.getenv("BEDROCK_AGENT_ID", ""),
            placeholder="e.g. ABCDEFGHIJ",
            help="Your Bedrock agent ID"
        )
        alias_id = st.text_input(
            "Agent Alias ID",
            value=os.getenv("BEDROCK_AGENT_ALIAS_ID", ""),
            placeholder="e.g. TSTALIASID",
            help="Your Bedrock agent alias ID"
        )

        st.markdown("---")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 New Session", use_container_width=True, help="Start a new conversation session"):
                st.session_state.session_id = str(uuid.uuid4())
                st.session_state.trace_events = []
                st.success("New session started!")
        with col2:
            st.session_state.trace_enabled = st.toggle("Debug Trace", value=st.session_state.trace_enabled)

        st.markdown("---")
        st.markdown("<span class='pill'>Session ID</span>", unsafe_allow_html=True)
        st.code(st.session_state.session_id, language=None)

        st.markdown("---")
        st.subheader("💡 Quick Actions")
        prompt_options = [
            "Check my current plan and data usage",
            "Help me upgrade my mobile plan",
            "Troubleshoot slow internet connection",
            "View my billing history and charges",
            "Report a service outage in my area",
        ]
        for prompt in prompt_options:
            if st.button(prompt, use_container_width=True):
                st.session_state["queued_prompt"] = prompt

        st.markdown("---")
        st.subheader("📊 Service Status")
        st.info("✅ All services operational")
        st.caption("Last updated: " + datetime.now(timezone.utc).strftime("%H:%M UTC"))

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
                st.caption(f"🕒 {datetime.fromisoformat(msg['timestamp']).strftime('%b %d, %H:%M UTC')}")


def append_message(role: str, content: str) -> None:
    st.session_state.messages.append(
        {
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


def run_chat(config: BedrockAgentConfig) -> None:
    queued = st.session_state.pop("queued_prompt", None)
    user_prompt = queued or st.chat_input("Ask me about your telecom services, plans, billing, or technical support...")

    if not user_prompt:
        return

    append_message("user", user_prompt)
    print(f"User Prompt: {user_prompt}")  # Debug log for user input
    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        with st.spinner("🔄 Agent Processing your request..."):
            if not config.agent_id or not config.agent_alias_id:
                response_text = (
                    "⚠️ **Configuration Required**\n\n"
                    "Please provide your **Agent ID** and **Agent Alias ID** in the sidebar to connect to your AWS Bedrock agent."
                )
                trace = []
            else:
                agent = BedrockTelecomAgent(config)
                result = agent.ask(user_prompt)
                response_text = result["text"]
                trace = result.get("trace", [])
                print(f"Agent Response: {response_text}")  # Debug log for agent response
                #print(f"Agent Trace: {trace}")  # Debug log for agent trace

            st.markdown(response_text)

    append_message("assistant", response_text)

    if st.session_state.trace_enabled and trace:
        st.session_state.trace_events.extend(trace)


def render_trace_panel() -> None:
    if st.session_state.trace_enabled:
        with st.expander("🔍 Agent Trace & Debug Info", expanded=False):
            if not st.session_state.trace_events:
                st.info("Debug trace is enabled. Send a message to see orchestration details.")
            else:
                st.json(st.session_state.trace_events[-10:])


def render_footer() -> None:
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.caption("🔒 Secure AWS Bedrock Integration")
    with col2:
        st.caption("📞 24/7 AI Support Available")
    with col3:
        st.caption("⚡ Real-time Response Processing")

    # st.caption(
    #     "💡 **Tip:** Store your configuration in the `.env` file for automatic loading. "
    #     "Set `AWS_REGION`, `BEDROCK_AGENT_ID`, and `BEDROCK_AGENT_ALIAS_ID`."
    # )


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