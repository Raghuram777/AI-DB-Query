# Test Backend API

Testing the AI Query Optimizer Backend API at http://localhost:8000

## Test 1: Health Check
$response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health" -Method Get
$response | ConvertTo-Json -Depth 5

## Test 2: Validate Query
$validateQuery = @{
    query = "SELECT * FROM users WHERE id = 1"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/query/validate?query=SELECT+*+FROM+users" -Method Get
$response | ConvertTo-Json -Depth 5

## Test 3: Get Learning Concepts
$response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/learning/concepts" -Method Get
$response | ConvertTo-Json -Depth 3
