# Test script for session API endpoints
$baseUrl = "http://localhost:8000/api/v1"

Write-Host "🔐 Testing authentication..." -ForegroundColor Yellow

# Test login
$loginBody = @{
    username = "admin"
    password = "admin"
} | ConvertTo-Json

try {
    $loginResponse = Invoke-WebRequest -Uri "$baseUrl/auth/login/" -Method POST -Headers @{"Content-Type"="application/json"} -Body $loginBody
    $loginData = $loginResponse.Content | ConvertFrom-Json
    
    if ($loginData.success) {
        Write-Host "✅ Login successful!" -ForegroundColor Green
        $accessToken = $loginData.data.access_token
        Write-Host "Token: $($accessToken.Substring(0, 20))..." -ForegroundColor Cyan
        
        # Test session creation
        Write-Host "`n📱 Testing session creation..." -ForegroundColor Yellow
        
        $sessionBody = @{
            device_name = "Test Device"
            device_type = "desktop"
            browser = "Chrome"
            os = "Windows"
            ip_address = "127.0.0.1"
            location = "Test Location"
            user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        } | ConvertTo-Json
        
        $sessionHeaders = @{
            "Authorization" = "Bearer $accessToken"
            "Content-Type" = "application/json"
        }
        
        try {
            $sessionResponse = Invoke-WebRequest -Uri "$baseUrl/user-sessions/sessions/" -Method POST -Headers $sessionHeaders -Body $sessionBody
            Write-Host "✅ Session creation successful!" -ForegroundColor Green
            Write-Host "Status: $($sessionResponse.StatusCode)" -ForegroundColor Cyan
            $sessionData = $sessionResponse.Content | ConvertFrom-Json
            Write-Host "Session ID: $($sessionData.id)" -ForegroundColor Cyan
            Write-Host "Session Key: $($sessionData.session_key)" -ForegroundColor Cyan
            
            # Test update activity
            Write-Host "`n🔄 Testing update activity..." -ForegroundColor Yellow
            
            try {
                $activityResponse = Invoke-WebRequest -Uri "$baseUrl/user-sessions/sessions/update_activity/" -Method POST -Headers $sessionHeaders
                Write-Host "✅ Update activity successful!" -ForegroundColor Green
                Write-Host "Status: $($activityResponse.StatusCode)" -ForegroundColor Cyan
                $activityData = $activityResponse.Content | ConvertFrom-Json
                Write-Host "Message: $($activityData.message)" -ForegroundColor Cyan
                Write-Host "Last Activity: $($activityData.last_activity)" -ForegroundColor Cyan
                
            } catch {
                Write-Host "❌ Update activity failed!" -ForegroundColor Red
                Write-Host "Status: $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Red
                Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
            }
            
        } catch {
            Write-Host "❌ Session creation failed!" -ForegroundColor Red
            Write-Host "Status: $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Red
            Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
            
            # Try to get more details about the error
            if ($_.Exception.Response) {
                $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
                $responseBody = $reader.ReadToEnd()
                Write-Host "Response Body: $responseBody" -ForegroundColor Red
            }
        }
        
    } else {
        Write-Host "❌ Login failed!" -ForegroundColor Red
        Write-Host "Message: $($loginData.message)" -ForegroundColor Red
    }
    
} catch {
    Write-Host "❌ Login request failed!" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n🏁 Test completed!" -ForegroundColor Yellow
