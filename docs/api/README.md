# API Documentation

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

All API requests should include the Authorization header:

```
Authorization: Bearer <token>
```

## Endpoints

### Health Check

**GET** `/health`

Check the health status of the API.

**Response:**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "environment": "development"
}
```

### Orchestrator

#### Get Orchestrator Status

**GET** `/orchestrator/status`

Get the current status of the orchestrator.

**Response:**
```json
{
  "status": "idle",
  "agents_count": 5,
  "workflows_count": 3,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Execute Workflow

**POST** `/orchestrator/workflows/{workflow_id}/execute`

Execute a workflow.

**Request Body:**
```json
{
  "parameters": {
    "source": "s3://bucket/data",
    "target": "snowflake://warehouse/database.schema"
  }
}
```

**Response:**
```json
{
  "execution_id": "exec-12345",
  "workflow_id": "workflow-1",
  "status": "running",
  "started_at": "2024-01-15T10:30:00Z"
}
```

#### Get Execution Status

**GET** `/orchestrator/executions/{execution_id}`

Get the status of a workflow execution.

**Response:**
```json
{
  "execution_id": "exec-12345",
  "workflow_id": "workflow-1",
  "status": "completed",
  "started_at": "2024-01-15T10:30:00Z",
  "completed_at": "2024-01-15T10:35:00Z",
  "result": {
    "records_processed": 1000,
    "success_rate": 0.99
  }
}
```

### Agents

#### List Agents

**GET** `/agents`

List all available agents.

**Response:**
```json
{
  "agents": [
    {
      "name": "planner",
      "type": "planner",
      "status": "active",
      "capabilities": ["analysis", "planning"]
    },
    {
      "name": "engineer",
      "type": "engineer",
      "status": "active",
      "capabilities": ["implementation", "coding"]
    }
  ]
}
```

#### Get Agent Details

**GET** `/agents/{agent_id}`

Get details of a specific agent.

**Response:**
```json
{
  "id": "agent-1",
  "name": "planner",
  "type": "planner",
  "status": "active",
  "capabilities": ["analysis", "planning"],
  "tools": ["llm", "knowledge_base"],
  "config": {
    "timeout": 300,
    "max_retries": 3
  }
}
```

### Pipelines

#### Create Pipeline

**POST** `/pipelines`

Create a new data pipeline.

**Request Body:**
```json
{
  "name": "etl-pipeline-01",
  "description": "ETL pipeline for data ingestion",
  "source": {
    "type": "s3",
    "location": "s3://bucket/data"
  },
  "transformations": [
    {
      "type": "filter",
      "condition": "status = 'active'"
    }
  ],
  "target": {
    "type": "snowflake",
    "location": "warehouse.database.schema"
  }
}
```

**Response:**
```json
{
  "id": "pipeline-1",
  "name": "etl-pipeline-01",
  "status": "created",
  "created_at": "2024-01-15T10:30:00Z"
}
```

## Error Responses

All error responses follow this format:

```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "Invalid request parameters",
    "details": {
      "field": "workflow_id",
      "issue": "not found"
    }
  }
}
```

## Common HTTP Status Codes

- `200 OK`: Request succeeded
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Authentication failed
- `403 Forbidden`: Access denied
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

## Rate Limiting

API requests are rate limited to 1000 requests per minute per API key.

Rate limit information is included in response headers:
- `X-RateLimit-Limit`: Maximum requests per minute
- `X-RateLimit-Remaining`: Remaining requests in current window
- `X-RateLimit-Reset`: Unix timestamp of rate limit reset
