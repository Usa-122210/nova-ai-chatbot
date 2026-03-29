# Nova AI Chatbot — Architecture & Flowchart

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER (Browser)                           │
│                    Opens S3 Website URL                         │
└──────────────────────────┬──────────────────────────────────────┘
                           │  HTTP POST /chat
                           │  { message, session_id }
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Amazon S3 (Static Hosting)                    │
│                        index.html                               │
│              HTML + CSS + JavaScript Frontend                   │
└──────────────────────────┬──────────────────────────────────────┘
                           │  fetch() API call
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│               Amazon API Gateway (REST API)                     │
│                  POST /prod/chat endpoint                       │
│              CORS enabled — Regional endpoint                   │
└──────────────────────────┬──────────────────────────────────────┘
                           │  Triggers Lambda
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                  AWS Lambda (Python 3.12)                       │
│                   nova-ai-chatbot function                      │
│                                                                 │
│  1. Extract message + session_id from event                     │
│  2. Query DynamoDB for past chat history                        │
│  3. Build full conversation context string                      │
│  4. Call Amazon Bedrock Nova Lite model                         │
│  5. Parse AI reply from response                                │
│  6. Save new message + reply to DynamoDB                        │
│  7. Return AI reply to API Gateway                              │
└──────────┬───────────────────────────────────┬──────────────────┘
           │                                   │
           ▼                                   ▼
┌──────────────────────┐           ┌───────────────────────────┐
│   Amazon Bedrock     │           │   Amazon DynamoDB         │
│   Nova Lite v1       │           │   Table: chat-history     │
│                      │           │                           │
│  AI model generates  │           │  Partition Key: session_id│
│  natural language    │           │  Sort Key:     timestamp  │
│  response            │           │  Stores full history      │
└──────────────────────┘           └───────────────────────────┘
           │
           └──────────────────────────────────────────────────────┐
                                                                  ▼
                                              API Gateway returns response
                                                                  │
                                                                  ▼
                                              Frontend displays AI reply
```

---

## Request/Response Flowchart

```
START
  │
  ▼
User types message in chat UI
  │
  ▼
JavaScript sends POST request to API Gateway
  │
  ├── Request Body:
  │     { "message": "...", "session_id": "user-xyz" }
  │
  ▼
API Gateway receives request
  │
  ▼
Lambda function triggered
  │
  ▼
Lambda queries DynamoDB
  │
  ├── Key: session_id = "user-xyz"
  ├── Returns: all previous messages for this session
  │
  ▼
Lambda builds conversation context
  │
  ├── Format:
  │     User: [past message 1]
  │     Assistant: [past reply 1]
  │     User: [current message]
  │     Assistant:
  │
  ▼
Lambda calls Amazon Bedrock (Nova Lite)
  │
  ├── Model: amazon.nova-lite-v1:0
  ├── maxTokens: 500
  ├── temperature: 0.7
  │
  ▼
Bedrock returns AI-generated reply
  │
  ▼
Lambda saves to DynamoDB
  │
  ├── session_id: "user-xyz"
  ├── timestamp: "1720000000"
  ├── user_message: "..."
  ├── ai_reply: "..."
  │
  ▼
Lambda returns response to API Gateway
  │
  ├── statusCode: 200
  ├── body: { "message": "...", "session_id": "user-xyz" }
  │
  ▼
API Gateway sends response to frontend
  │
  ▼
JavaScript parses response and displays AI reply
  │
  ▼
END
```

---

## AWS Services Interaction Map

```
                    ┌─────────────┐
                    │  IAM Role   │
                    │nova-ai-role │
                    └──────┬──────┘
                           │ grants permissions to
                           ▼
┌──────────┐    invoke   ┌──────────┐   invoke_model  ┌──────────────┐
│   API    │ ──────────► │ Lambda   │ ──────────────► │   Bedrock    │
│ Gateway  │             │ Function │                  │  Nova Lite   │
└──────────┘             └────┬─────┘                  └──────────────┘
                              │
                    query /   │  put_item
                    put_item  │
                              ▼
                         ┌──────────┐
                         │ DynamoDB │
                         │  Table   │
                         └──────────┘
```

---

## DynamoDB Data Model

```
Table: chat-history

┌─────────────────┬──────────────┬──────────────────────┬──────────────────────────┐
│   session_id    │  timestamp   │    user_message       │        ai_reply          │
│  (Partition Key)│  (Sort Key)  │                       │                          │
├─────────────────┼──────────────┼──────────────────────┼──────────────────────────┤
│ user-abc123     │ 1720000001   │ Hello!                │ Hi! How can I help you?  │
│ user-abc123     │ 1720000045   │ What is Lambda?       │ AWS Lambda is a...       │
│ user-xyz789     │ 1720000100   │ Tell me about S3      │ Amazon S3 is a...        │
└─────────────────┴──────────────┴──────────────────────┴──────────────────────────┘

- Each session_id groups one user's full conversation
- timestamp (Unix epoch string) sorts messages chronologically
- ScanIndexForward=True returns messages oldest-first for context building
```

---

## Cost Estimate (AWS Free Tier)

| Service | Free Tier | Typical Usage |
|---|---|---|
| Lambda | 1M requests/month free | Very low cost |
| DynamoDB | 25 GB storage free | Near zero |
| API Gateway | 1M calls/month free | Near zero |
| Bedrock | Pay per token | ~$0.0002 per 1K tokens |
| S3 | 5 GB free | Near zero |

> For a personal project with light usage, monthly cost is typically **under $1**.
