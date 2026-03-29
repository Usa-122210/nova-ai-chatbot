import json
import boto3
import time
from boto3.dynamodb.conditions import Key

# Bedrock Client
bedrock = boto3.client(
    service_name='bedrock-runtime',
    region_name='us-east-1'
)

# DynamoDB Client
dynamodb = boto3.resource(
    service_name='dynamodb',
    region_name='us-east-1'
)

# DynamoDB Table
table = dynamodb.Table('chat-history')


def lambda_handler(event, context):

    # Get User Input
    user_message = event.get('message', 'Hello!')
    session_id = event.get('session_id', 'default-session')

    print("Region:", dynamodb.meta.client.meta.region_name)
    print("Table:", table.table_name)

    # Load Chat History
    try:
        response = table.query(
            KeyConditionExpression=Key('session_id').eq(session_id),
            ScanIndexForward=True
        )
    except Exception as e:
        print("DynamoDB Query Error:", str(e))
        response = {"Items": []}

    chat_history = ""

    # Build Chat History
    for item in response.get('Items', []):
        chat_history += f"User: {item['user_message']}\n"
        chat_history += f"Assistant: {item['ai_reply']}\n"

    # Add Current Message
    chat_history += f"User: {user_message}\nAssistant:"

    # Call Bedrock (Nova Lite Model)
    bedrock_response = bedrock.invoke_model(
        modelId='amazon.nova-lite-v1:0',
        contentType="application/json",
        accept="application/json",
        body=json.dumps({
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "text": chat_history
                        }
                    ]
                }
            ],
            "inferenceConfig": {
                "maxTokens": 500,
                "temperature": 0.7,
                "topP": 0.9
            }
        })
    )

    response_body = json.loads(bedrock_response['body'].read())

    ai_reply = response_body['output']['message']['content'][0]['text']

    # Save Conversation
    table.put_item(
        Item={
            'session_id': session_id,
            'timestamp': str(int(time.time())),
            'user_message': user_message,
            'ai_reply': ai_reply
        }
    )

    # Return Response
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': ai_reply,
            'session_id': session_id
        })
    }
