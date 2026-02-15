# AWS App Runner Deployment Guide

**Author:** Fernando Rey
**Challenge:** Promtior Technical Challenge - RAG Chatbot

## Prerequisites

- AWS account with billing enabled
- AWS CLI v2 installed and configured (`aws configure`)
- Docker Desktop installed and running

## Step-by-Step Deployment

### 1. Fix AWS Credentials (if expired)

Open Command Prompt and run:

```cmd
"C:\Program Files\Amazon\AWSCLIV2\aws.exe" configure
```

Enter your:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (e.g., `us-west-2`)
- Default output format: `json`

Verify it works:
```cmd
"C:\Program Files\Amazon\AWSCLIV2\aws.exe" sts get-caller-identity
```

### 2. Create ECR Repository

AWS App Runner pulls images from Amazon ECR (Elastic Container Registry).

```cmd
"C:\Program Files\Amazon\AWSCLIV2\aws.exe" ecr create-repository --repository-name promtior-chatbot --region us-west-2
```

Note the `repositoryUri` from the output. It looks like:
```
123456789012.dkr.ecr.us-west-2.amazonaws.com/promtior-chatbot
```

### 3. Build the Docker Image

Open Command Prompt:

```cmd
cd /d J:\CodingProjects\PromtiorChallenge
docker build -t promtior-chatbot .
```

### 4. Tag and Push to ECR

First, authenticate Docker with ECR (replace `123456789012` and region if different):

```cmd
"C:\Program Files\Amazon\AWSCLIV2\aws.exe" ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-west-2.amazonaws.com
```

Then tag and push (replace `123456789012` with your account ID):

```cmd
docker tag promtior-chatbot:latest 123456789012.dkr.ecr.us-west-2.amazonaws.com/promtior-chatbot:latest

docker push 123456789012.dkr.ecr.us-west-2.amazonaws.com/promtior-chatbot:latest
```

### 5. Create App Runner Service via AWS Console

The easiest way to create the App Runner service is through the AWS Console:

1. Go to **AWS Console** > **App Runner** (https://console.aws.amazon.com/apprunner)
2. Click **Create service**
3. **Source**: Select **Container registry** > **Amazon ECR**
4. **Image URI**: Paste your ECR image URI:
   ```
   123456789012.dkr.ecr.us-west-2.amazonaws.com/promtior-chatbot:latest
   ```
5. **ECR access role**: Select **Create new service role** (App Runner needs permission to pull from ECR)
6. **Deployment settings**: Choose **Manual** (or Automatic if you want auto-deploy on image push)
7. Click **Next**
8. **Service name**: `promtior-chatbot`
9. **Port**: `8000`
10. **Environment variables**: Add:
    - Key: `OPENAI_API_KEY`, Value: your OpenAI API key
    - Key: `PORT`, Value: `8000`
11. **Health check path**: `/health`
12. **Instance**: 1 vCPU / 2 GB memory (sufficient for this app)
13. Click **Next** > **Create & deploy**

Wait 5-10 minutes for the deployment to complete.

### 6. Verify Deployment

App Runner will provide a URL like:
```
https://xxxxxxxxxx.us-west-2.awsapprunner.com
```

Open it in your browser to access the chat UI, or test the API:

```cmd
curl -X POST https://xxxxxxxxxx.us-west-2.awsapprunner.com/chat/invoke -H "Content-Type: application/json" -d "{\"input\":{\"question\":\"What services does Promtior offer?\"}}"
```

### Alternative: Create App Runner via CLI

If you prefer the CLI over the console:

```cmd
"C:\Program Files\Amazon\AWSCLIV2\aws.exe" apprunner create-service --service-name promtior-chatbot --source-configuration "{\"ImageRepository\":{\"ImageIdentifier\":\"123456789012.dkr.ecr.us-west-2.amazonaws.com/promtior-chatbot:latest\",\"ImageRepositoryType\":\"ECR\",\"ImageConfiguration\":{\"Port\":\"8000\",\"RuntimeEnvironmentVariables\":{\"OPENAI_API_KEY\":\"your-key-here\",\"PORT\":\"8000\"}}}}" --instance-configuration "{\"Cpu\":\"1024\",\"Memory\":\"2048\"}" --health-check-configuration "{\"Protocol\":\"HTTP\",\"Path\":\"/health\"}" --region us-west-2
```

## Estimated Cost

- **App Runner**: ~$5-15/month depending on traffic (pauses when idle if configured)
- **ECR**: ~$0.10/GB/month for storage (the image is ~500MB)
- **OpenAI API**: Pay-per-use for embeddings and chat completions

## Updating the Deployment

To push a new version:

```cmd
cd /d J:\CodingProjects\PromtiorChallenge
docker build -t promtior-chatbot .
docker tag promtior-chatbot:latest 123456789012.dkr.ecr.us-west-2.amazonaws.com/promtior-chatbot:latest
docker push 123456789012.dkr.ecr.us-west-2.amazonaws.com/promtior-chatbot:latest
```

Then trigger a new deployment in App Runner (automatic if configured, or manual via console/CLI).
