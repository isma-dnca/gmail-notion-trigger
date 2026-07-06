# Notion Scripts

These scripts are read-only helpers for schema discovery.

Run order:

1. 01-load-env.ps1
2. 02-test-token.ps1
3. 03-find-databases.ps1
4. 04-get-schemas.ps1
5. 05-get-select-options.ps1

if PowerShell blocks script execution, run scripts like this instead of changing machine policy:
`powershell -ExecutionPolicy Bypass -File .\scripts\notion\01-load-env.ps1`

But if you run each script as a separate PowerShell process, environment variables from 01-load-env.ps1 won’t persist to the next process. Best for now: run them from the same terminal with:
`. .\scripts\notion\01-load-env.ps1`
That leading dot is called “dot-sourcing”; it keeps variables/env loaded in the current session.