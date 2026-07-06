# Purpose:
# Print all select and multi_select options for DB Sociétés and DB Dealflow.
#
# When to use:
# Run after schema retrieval works.
#
# Why this matters:
# Notion select values must match existing options exactly.
# Sending a typo or invented option can pollute the production CRM schema.
#
# Safety:
# Read-only.
# Uses:
# - GET /v1/databases/{database_id}
# - GET /v1/data_sources/{data_source_id}

$ErrorActionPreference = "Stop"

if (-not $env:NOTION_TOKEN) {
  throw "NOTION_TOKEN is missing. Run scripts/notion/01-load-env.ps1 first."
}

$headers = @{
  "Authorization" = "Bearer $env:NOTION_TOKEN"
  "Notion-Version" = "2026-03-11"
  "Content-Type" = "application/json"
}

$socDb = Invoke-RestMethod `
  -Method Get `
  -Uri "https://api.notion.com/v1/databases/$env:NOTION_SOCIETES_DATABASE_ID" `
  -Headers $headers

$dealDb = Invoke-RestMethod `
  -Method Get `
  -Uri "https://api.notion.com/v1/databases/$env:NOTION_DEALFLOW_DATABASE_ID" `
  -Headers $headers

$societes = Invoke-RestMethod `
  -Method Get `
  -Uri "https://api.notion.com/v1/data_sources/$($socDb.data_sources[0].id)" `
  -Headers $headers

$dealflow = Invoke-RestMethod `
  -Method Get `
  -Uri "https://api.notion.com/v1/data_sources/$($dealDb.data_sources[0].id)" `
  -Headers $headers

"DB Sociétés select and multi_select options:"
foreach ($p in $societes.properties.PSObject.Properties) {
  $type = $p.Value.type
  if ($type -in @("select", "multi_select", "status")) {
    ""
    "PROPERTY: $($p.Name) [$type]"
    $p.Value.$type.options |
      Select-Object name, id, color |
      Format-Table -Auto
  }
}

"DB Dealflow select and multi_select options:"
foreach ($p in $dealflow.properties.PSObject.Properties) {
  $type = $p.Value.type
  if ($type -in @("select", "multi_select", "status")) {
    ""
    "PROPERTY: $($p.Name) [$type]"
    $p.Value.$type.options |
      Select-Object name, id, color |
      Format-Table -Auto
  }
}