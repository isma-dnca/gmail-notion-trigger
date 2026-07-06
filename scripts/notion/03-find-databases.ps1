# Purpose:
# Search visible Notion databases and print their titles, IDs, and URLs.
#
# When to use:
# Run after token works.
#
# Why this matters:
# Database IDs from browser URLs, old skills, or screenshots can be confusing.
# This script asks Notion directly which databases the token can see.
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
  query = "DB"
  filter = @{
    property = "object"
    value = "database"
  }
  page_size = 20
} | ConvertTo-Json -Depth 5

$result = Invoke-RestMethod `
  -Method Post `
  -Uri "https://api.notion.com/v1/search" `
  -Headers $headers `
  -Body $body

$result.results |
  Select-Object `
    object,
    id,
    @{Name="title"; Expression={($_.title | ForEach-Object { $_.plain_text }) -join ""}},
    url |
  Format-Table -Auto