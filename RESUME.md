# Nova AI Chatbot — Resume Description

---

## One-Line Summary (for resume headline / LinkedIn)

> Built a production-style serverless AI chatbot on AWS using Lambda, Amazon Bedrock, DynamoDB, API Gateway, and S3.

---

## Resume Bullet Points

Use these in your resume under Projects or Experience:

**Nova AI Chatbot | AWS Serverless Project**

- Designed and deployed a fully serverless AI chatbot on AWS using Lambda (Python), Amazon Bedrock (Nova Lite LLM), DynamoDB, API Gateway, and S3 static website hosting
- Implemented session-based conversation memory by storing and retrieving chat history from DynamoDB using partition key + sort key schema
- Built a CORS-enabled REST API with API Gateway and configured resource policies for secure public access
- Developed a responsive single-page chat UI in HTML/CSS/JavaScript with real-time API integration and typing animation
- Reduced infrastructure cost to near-zero by leveraging AWS serverless free tier — no servers, no idle costs
- Tested API endpoints using Hoppscotch with structured JSON request/response validation

---

## LinkedIn Project Description

**Nova AI Chatbot — AWS Serverless AI Assistant**

Built a fully serverless AI chatbot using AWS cloud services. The project demonstrates end-to-end cloud architecture design, backend development, and frontend integration.

Tech Stack: AWS Lambda · Amazon Bedrock (Nova Lite) · DynamoDB · API Gateway · S3 · Python · HTML/CSS/JavaScript

Key highlights:
• Serverless backend — zero server management, auto-scaling
• Persistent chat memory — DynamoDB stores full conversation history per session
• AI-powered responses — Amazon Bedrock Nova Lite generates natural language replies
• Public REST API — API Gateway with CORS and resource policy configuration
• Static frontend — Hosted on S3 with public website hosting

GitHub: https://github.com/Usa-122210/nova-ai-chatbot

---

## Skills Demonstrated

| Category | Skills |
|---|---|
| Cloud Architecture | Serverless design, multi-service AWS integration |
| Backend Development | Python, AWS Lambda, REST API design |
| AI/ML | Amazon Bedrock, LLM prompt engineering, conversation context management |
| Database | DynamoDB, NoSQL schema design, query patterns |
| API Development | API Gateway, CORS, resource policies, REST |
| Frontend | HTML, CSS, JavaScript, Fetch API, async/await |
| DevOps | IAM roles, least-privilege permissions, CloudWatch logging |
| Testing | API testing with Hoppscotch, browser testing |

---

## Interview Talking Points

**"Tell me about a project you built on AWS."**

> "I built Nova AI, a fully serverless chatbot on AWS. The user sends a message from an HTML frontend hosted on S3. That triggers an API Gateway endpoint which invokes a Lambda function written in Python. Lambda queries DynamoDB to load the session's chat history, builds a conversation context, and sends it to Amazon Bedrock's Nova Lite model. The AI response is saved back to DynamoDB and returned to the user. The whole thing runs without any servers — it scales automatically and costs almost nothing on the free tier."

**"How did you handle conversation memory?"**

> "I used DynamoDB with session_id as the partition key and timestamp as the sort key. Each Lambda invocation queries all past messages for that session, builds a full conversation string, and passes it to Bedrock as context. This gives the AI memory of the entire conversation."

**"What challenges did you face?"**

> "The main challenges were CORS configuration — I had to enable it on API Gateway and remember to redeploy after every change — and Bedrock model access, which needs to be explicitly granted in the console. I also had to increase the Lambda timeout from 3 to 30 seconds because Bedrock calls can take a few seconds."
