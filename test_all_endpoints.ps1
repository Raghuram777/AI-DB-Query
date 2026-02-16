# Comprehensive Backend API Test

Write-Host "`n[TEST] COMPREHENSIVE BACKEND API TEST" -ForegroundColor Cyan
Write-Host "================================`n" -ForegroundColor Cyan

$baseUrl = "http://localhost:8000"
$passed = 0
$failed = 0

function Test-Endpoint {
    param(
        [string]$Name,
        [string]$Url,
        [string]$Method = "GET"
    )
    
    Write-Host "Testing: $Name..." -NoNewline
    
    try {
        $response = Invoke-RestMethod -Uri $Url -Method $Method -ErrorAction Stop
        Write-Host " [PASS]" -ForegroundColor Green
        $script:passed++
        return $response
    }
    catch {
        Write-Host " [FAIL]" -ForegroundColor Red
        Write-Host "  Error: $($_.Exception.Message)" -ForegroundColor Red
        $script:failed++
        return $null
    }
}

Write-Host "[1] HEALTH CHECKS" -ForegroundColor Yellow
Write-Host "----------------" -ForegroundColor Yellow
Test-Endpoint "Root Endpoint" "$baseUrl/" | Out-Null
Test-Endpoint "Health Check" "$baseUrl/api/v1/health" | Out-Null

Write-Host "`n[2] QUERY VALIDATION" -ForegroundColor Yellow
Write-Host "-------------------" -ForegroundColor Yellow
$result = Test-Endpoint "Valid SQL Query" "$baseUrl/api/v1/query/validate?query=SELECT+*+FROM+users"
if ($result) {
    Write-Host "  Query is valid: $($result.is_valid)" -ForegroundColor Gray
    Write-Host "  Tables found: $($result.tables -join ', ')" -ForegroundColor Gray
}

Write-Host "`n[3] LEARNING SYSTEM" -ForegroundColor Yellow
Write-Host "------------------" -ForegroundColor Yellow
$concepts = Test-Endpoint "Get All Concepts" "$baseUrl/api/v1/learning/concepts"
if ($concepts) {
    Write-Host "  Total concepts: $($concepts.Count)" -ForegroundColor Gray
}

$tips = Test-Endpoint "Get Learning Tips" "$baseUrl/api/v1/learning/tips"
if ($tips) {
    Write-Host "  Total tips: $($tips.tips.Count)" -ForegroundColor Gray
}

Test-Endpoint "Get Specific Concept" "$baseUrl/api/v1/learning/concept/Sequential%20Scan" | Out-Null
Test-Endpoint "Search Concepts" "$baseUrl/api/v1/learning/search?query=index" | Out-Null
Test-Endpoint "Get Glossary" "$baseUrl/api/v1/learning/glossary" | Out-Null

Write-Host "`n[4] API DOCUMENTATION" -ForegroundColor Yellow
Write-Host "---------------------" -ForegroundColor Yellow
Test-Endpoint "OpenAPI Schema" "$baseUrl/openapi.json" | Out-Null

Write-Host "`n" -ForegroundColor White
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "TEST RESULTS" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "  Passed: $passed" -ForegroundColor Green
Write-Host "  Failed: $failed" -ForegroundColor $(if ($failed -gt 0) { "Red" } else { "Green" })
Write-Host "  Success Rate: $([math]::Round(($passed / ($passed + $failed)) * 100, 0))%" -ForegroundColor $(if ($failed -eq 0) { "Green" } else { "Yellow" })
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━`n" -ForegroundColor Cyan

if ($failed -eq 0) {
    Write-Host "[SUCCESS] ALL TESTS PASSED! Backend is fully functional!" -ForegroundColor Green
    Write-Host "API Documentation: $baseUrl/docs" -ForegroundColor Cyan
} else {
    Write-Host "[WARNING] Some tests failed. Check the errors above." -ForegroundColor Yellow
}

Write-Host ""
