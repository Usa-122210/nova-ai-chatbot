# Nova AI Chatbot — Troubleshooting Guide

---

## How to Check Lambda Logs

Every Lambda error is logged to **CloudWatch**. Always check here first.

1. Go to **Lambda → nova-ai-chatbot → Monitor tab**
2. Click **View CloudWatch Logs**
3. Open the latest **Log Stream**
4. Look for `ERROR` lines

---

## Common Errors & Fixes

---

### 1. `AccessDeniedException` — Bedrock

**Error message:**
```
An error occurred (AccessDeniedException) when calling the InvokeModel operation:
You don't have access to the model with the specified model ID.
```

**Cause:** You haven't enabled Nova Lite model access in Bedrock.

**Fix:**
1. Go to **Amazon Bedrock → Model Access**
2. Click **Manage Model Access**
3. Find **Amazon Nova Lite** → check the box
4. Click **Request Model Access**
5. Wait for status: **Access Granted**

---

### 2. `ResourceNotFoundException` — DynamoDB

**Error message:**
```
An error occurred (ResourceNotFoundException) when calling the Query operation:
Requested resource not found
```

**Cause:** DynamoDB table name doesn't match what's in the Lambda code (`chat-history`).

**Fix:**
1. Go to **DynamoDB → Tables**
2. Confirm the table is named exactly: `chat-history`
3. Confirm it's in region `us-east-1`
4. If the name is different, either rename the table or update the Lambda code:
   ```python
   table = dynamodb.Table('your-actual-table-name')
   ```

---

### 3. CORS Error in Browser

**Error message (browser console):**
```
Access to fetch at 'https://...' from origin 'http://...' has been blocked by CORS policy
```

**Cause:** CORS is not properly configured on API Gateway, or the API wasn't redeployed after enabling CORS.

**Fix:**
1. Go to **API Gateway → your API → /chat resource**
2. Click **Actions → Enable CORS**
3. Click **Enable CORS and replace existing CORS headers**
4. Click **Yes, replace existing values**
5. **IMPORTANT:** Go to **Actions → Deploy API → prod** and redeploy
6. Also verify the Lambda function returns CORS headers (not needed when using Lambda Proxy integration with API Gateway CORS enabled)

---

### 4. `502 Bad Gateway`

**Error message:**
```
{"message": "Internal server error"}
```

**Cause:** Lambda function crashed or threw an unhandled exception.

**Fix:**
1. Check **CloudWatch Logs** for the actual Python error
2. Common sub-causes:
   - Wrong model ID → verify `amazon.nova-lite-v1:0` is correct
   - DynamoDB table missing → see fix #2
   - IAM role missing permissions → see fix #6

---

### 5. Lambda Timeout

**Error message:**
```
Task timed out after 3.00 seconds
```

**Cause:** Default Lambda timeout is 3 seconds. Bedrock calls can take longer.

**Fix:**
1. Go to **Lambda → nova-ai-chatbot → Configuration → General Configuration**
2. Click **Edit**
3. Set **Timeout** to `30` seconds
4. Click **Save**

---

### 6. IAM Permission Errors

**Error message:**
```
An error occurred (AccessDeniedException) when calling the PutItem operation
```

**Cause:** Lambda's IAM role is missing DynamoDB or Bedrock permissions.

**Fix:**
1. Go to **IAM → Roles → nova-ai-lambda-role**
2. Click **Add Permissions → Attach Policies**
3. Add:
   - `AmazonDynamoDBFullAccess`
   - `AmazonBedrockFullAccess`
4. Click **Add Permissions**

---

### 7. S3 Website Shows 403 Forbidden

**Cause:** S3 bucket is not public or bucket policy is missing.

**Fix:**
1. Go to **S3 → nova-ai-frontend → Permissions**
2. Under **Block public access**, click **Edit**
3. **Uncheck** "Block all public access" → Save
4. Under **Bucket Policy**, paste:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Principal": "*",
         "Action": "s3:GetObject",
         "Resource": "arn:aws:s3:::nova-ai-frontend/*"
       }
     ]
   }
   ```
5. Click **Save changes**

---

### 8. API Returns `{"message": "Missing Authentication Token"}`

**Cause:** The URL path is wrong — you're hitting a non-existent route.

**Fix:**
- Make sure the URL ends with `/prod/chat`
- Correct format: `https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/prod/chat`
- Check that you deployed to the `prod` stage

---

### 9. Chat History Not Loading (Empty Responses)

**Cause:** DynamoDB query is failing silently (the code catches the exception and returns empty).

**Fix:**
1. Check CloudWatch logs for `DynamoDB Query Error:` lines
2. Verify the table has both `session_id` (Partition Key) and `timestamp` (Sort Key)
3. Verify the Lambda is in the same region as DynamoDB (`us-east-1`)

---

### 10. Frontend Shows "Connection error. Check API or CORS settings"

**Cause:** The `fetch()` call in `index.html` failed.

**Fix checklist:**
- [ ] API URL in `index.html` is correct and ends with `/prod/chat`
- [ ] API Gateway is deployed to `prod` stage
- [ ] CORS is enabled and API is redeployed after enabling CORS
- [ ] Resource policy is saved and API is redeployed
- [ ] Lambda function is not throwing errors (check CloudWatch)

---

## Quick Diagnostic Checklist

```
[ ] Lambda timeout set to 30 seconds
[ ] IAM role has DynamoDB + Bedrock + CloudWatch permissions
[ ] DynamoDB table named exactly: chat-history
[ ] DynamoDB table has session_id (PK) and timestamp (SK)
[ ] Bedrock Nova Lite model access is granted
[ ] API Gateway CORS is enabled
[ ] API Gateway is deployed to prod stage after every change
[ ] Resource policy is saved and API redeployed
[ ] S3 bucket is public and has bucket policy
[ ] index.html has correct API URL
[ ] All services are in us-east-1
```
