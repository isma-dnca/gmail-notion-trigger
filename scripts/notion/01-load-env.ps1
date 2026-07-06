# Purpose:
# Load local environment variables from .env into the current PowerShell process.
#
# When to use:
# Run this first in every new terminal session before calling Notion API scripts.
#
# Safety:
# Read-only. Does not call Notion. Does not print secrets.

$ErrorActionPreference = "Stop"

$envFile = ".env"

if (-not (Test-Path $envFile)) {
  throw ".env file not found. Create it locally with NOTION_TOKEN and database IDs."
}

Get-Content $envFile | ForEach-Object {
  if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
    $key = $matches[1].Trim()
    $value = $matches[2].Trim()
    [Environment]::SetEnvironmentVariable($key, $value, "Process")
  }
}

if ($env:NOTION_TOKEN) {
  "Token loaded"
} else {
  "Token missing"
}

if ($env:NOTION_SOCIETES_DATABASE_ID) {
  "NOTION_SOCIETES_DATABASE_ID loaded"
} else {
  "NOTION_SOCIETES_DATABASE_ID missing"
}

if ($env:NOTION_DEALFLOW_DATABASE_ID) {
  "NOTION_DEALFLOW_DATABASE_ID loaded"
} else {
  "NOTION_DEALFLOW_DATABASE_ID missing"
}