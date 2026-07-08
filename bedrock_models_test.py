# import boto3
# import os

# # Set the API key as an environment variable
# #os.environ['AWS_BEARER_TOKEN_BEDROCK'] = "9cb998d7900094df09edc651bcbbed2228516b661632b7bd"

# # Create the Bedrock client
# client = boto3.client(
#     service_name="bedrock-runtime",
#     region_name="us-east-1"
# )

# # Define the model and message
# model_id = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
# messages = [{"role": "user", "content": [{"text": "Hello! Can you tell me about Amazon Bedrock?"}]}]

# # Make the API call
# response = client.converse(
#     modelId=model_id,
#     messages=messages,
# )

# # Print the response
# print(response['output']['message']['content'][0]['text'])

import os
import json
import boto3
import botocore.session
from botocore.exceptions import ClientError

def test_client_bedrock_converse():
    # 1. Provide the exact key from your client (include prefixes like ABSK if it has it)
    # Replace 'api-key' with the actual string they gave you.
    os.environ['AWS_BEARER_TOKEN_BEDROCK'] = "9cb998d7900094df09edc651bcbbed2228516b661632b7bd"
    
    # 2. Force boto3 to drop your personal config and prioritize the bearer token
    # We pass an empty botocore session config to cleanly isolate it.
    bc_session = botocore.session.get_session()
    session = boto3.Session(
        region_name="us-east-1",
        botocore_session=bc_session
    )
    
    # 3. Initialize the runtime client using the isolated session
    client = session.client(service_name="bedrock-runtime")

    # 4. Define the exact model ID provided by your client
    model_id = "anthropic.claude-sonnet-4-5-20250929-v1:0"
    
    # Official Converse format message structure
    messages = [
        {
            "role": "user", 
            "content": [{"text": "Hello! Can you tell me about Amazon Bedrock?"}]
        }
    ]

    print(f"Invoking {model_id} via Converse API using client token...")
    try:
        # Make the official API call
        response = client.converse(
            modelId=model_id,
            messages=messages,
        )

        # Print the response matching the official layout
        print("\n--- Model Response ---")
        print(response['output']['message']['content'][0]['text'])
        print("----------------------")
        
    except ClientError as e:
        print(f"\nAPI Error: {e.response['Error']['Message']}")
    except Exception as e:
        print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    test_client_bedrock_converse()
