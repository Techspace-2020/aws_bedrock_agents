# Intelligent Telecom Customer Support Agent

A polished Streamlit-based chatbot interface for an AWS Bedrock Agent Builder telecom customer support assistant.

## What this adds

- Conversational UI with chat history and timestamped messages.
- Sidebar configuration for Bedrock Agent ID, Alias ID, and AWS Region.
- Quick action buttons for common telecom support flows (plans, billing, troubleshooting).
- Optional Bedrock trace-event viewer for debugging orchestration behavior.
- Session reset support with a generated session ID.
- Elegant, responsive design optimized for telecommunication domain.
- Environment variable management via `.env` file.

## Project files

- `Teleco_customer_agent.py` – Main Streamlit app and Bedrock runtime integration.
- `requirements.txt` – Python dependencies.
- `.env` – Environment variables for configuration.
- `lambda_action.py` – AWS Lambda function for telecom agent actions.
- `streamlit_run.md` – Local setup and run instructions.

## Quick start

1. **Install dependencies:**
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   - Copy `.env` and update with your AWS Bedrock agent details:
     ```
     AWS_REGION=us-east-1
     BEDROCK_AGENT_ID=your-agent-id-here
     BEDROCK_AGENT_ALIAS_ID=your-agent-alias-id-here
     ```

3. **Run the application:**
   ```bash
   streamlit run Teleco_customer_agent.py
   ```

## Features

- **Responsive Design:** Modern UI with telecom-themed colors and gradients
- **Real-time Chat:** Interactive conversation with your Bedrock agent
- **Quick Actions:** Pre-built prompts for common telecom queries
- **Session Management:** Persistent sessions with unique IDs
- **Debug Support:** Optional trace viewing for agent orchestration
- **Secure Configuration:** Environment-based credential management

## AWS Setup

Ensure your AWS credentials include permission for `bedrock-agent-runtime:InvokeAgent`.

The agent should be configured with action groups for:
- Plan Management
- Data Usage Tracking
- Troubleshooting
- Service Requests
- Account Information

## Notes

This wrapper uses the Bedrock Agent Runtime API (`invoke_agent`) via `boto3`.

For production deployment, consider using Streamlit Cloud or AWS services with proper IAM roles.
