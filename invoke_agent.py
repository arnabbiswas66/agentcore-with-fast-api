import boto3
import json
import os

account_id = os.getenv('ACCOUNT_ID')

agent_core_client = boto3.client('bedrock-agentcore', region_name='us-east-1')
payload = json.dumps({
    "input": {"prompt": "Explain machine learning in simple terms"}
})

response = agent_core_client.invoke_agent_runtime(
    agentRuntimeArn=f'arn:aws:bedrock-agentcore:us-east-1:{account_id}:runtime/fast_agent-FLapVyB35J',
    runtimeSessionId='dfmeoagmreaklgmrkleafremoigrmtesogmtrskhmtkrlshmt',  # Must be 33+ chars
    payload=payload,
    
)

response_body = response['response'].read()
response_data = json.loads(response_body)
print("Agent Response:", response_data)