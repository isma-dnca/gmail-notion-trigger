# Purpose:
# Retrieve the live schemas for DB Sociétés and DB Dealflow.
#
# When to use:
# Run after 03-find-databases.ps1 confirms the database IDs.
#
# Why this matters:
# The schema tells us exact property names, property types, data source IDs,
# and relation targets. This is the source of truth before writing automation.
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

if (-not $env:NOTION_SOCIETES_DATABASE_ID) {
  throw "NOTION_SOCIETES_DATABASE_ID is missing in .env."
}

if (-not $env:NOTION_DEALFLOW_DATABASE_ID) {
  throw "NOTION_DEALFLOW_DATABASE_ID is missing in .env."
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

$socDataSourceId = $socDb.data_sources[0].id
$dealDataSourceId = $dealDb.data_sources[0].id

"DB Sociétés data source:"
$socDb.data_sources | Select-Object id, name | Format-Table -Auto

"DB Dealflow data source:"
$dealDb.data_sources | Select-Object id, name | Format-Table -Auto

$societes = Invoke-RestMethod `
  -Method Get `
  -Uri "https://api.notion.com/v1/data_sources/$socDataSourceId" `
  -Headers $headers

$dealflow = Invoke-RestMethod `
  -Method Get `
  -Uri "https://api.notion.com/v1/data_sources/$dealDataSourceId" `
  -Headers $headers

"DB Sociétés properties:"
$societes.properties.PSObject.Properties |
  Sort-Object Name |
  Select-Object `
    Name,
    @{Name="Id"; Expression={$_.Value.id}},
    @{Name="Type"; Expression={$_.Value.type}},
    @{Name="RelationDataSource"; Expression={$_.Value.relation.data_source_id}},
    @{Name="RelationDatabase"; Expression={$_.Value.relation.database_id}} |
  Format-Table -Auto

"DB Dealflow properties:"
$dealflow.properties.PSObject.Properties |
  Sort-Object Name |
  Select-Object `
    Name,
    @{Name="Id"; Expression={$_.Value.id}},
    @{Name="Type"; Expression={$_.Value.type}},
    @{Name="RelationDataSource"; Expression={$_.Value.relation.data_source_id}},
    @{Name="RelationDatabase"; Expression={$_.Value.relation.database_id}} |
  Format-Table -Auto