# Purpose:
# Test whether the Notion token is valid and can see at least one object.
#
# When to use:
# Run after 01-load-env.ps1.
#
# What success means:
# The token is valid and has access to some Notion content.
#
# What failure means:
# 401 = token invalid/revoked/not loaded.
# Empty results = token valid but cannot see content.
#
# Safety:
# Read-only. Uses POST /v1/search only.

$ErrorActionPreference = "Stop"

if (-not $env:NOTION_TOKEN) {
  throw "NOTION_TOKEN is missing. Run scripts/notion/01-load-env.ps1 first."
}

$headers = @{
  "Authorization" = "Bearer $env:NOTION_TOKEN"
  "Notion-Version" = "2022-06-28"
  "Content-Type" = "application/json"
}

$body = @{
  page_size = 1
} | ConvertTo-Json -Depth 5

$result = Invoke-RestMethod `
  -Method Post `
  -Uri "https://api.notion.com/v1/search" `
  -Headers $headers `
  -Body $body

if ($result.results.Count -eq 0) {
  "Token is valid, but no Notion content is visible to it."
} else {
  "Token works. Visible object:"
  $result.results | Select-Object object, id, url
}