<#
.SYNOPSIS
  Builds the MEDUSA database on SQL Server from the DDL in this project and loads the mock dataset.
.EXAMPLE
  .\Scripts\Deploy.ps1                                  # SQL Server Express on this PC
  .\Scripts\Deploy.ps1 -Server "(localdb)\MSSQLLocalDB" # LocalDB instead
  .\Scripts\Deploy.ps1 -SkipData                        # schema only
#>
param(
    [string]$Server = "lpc:.\SQLEXPRESS",
    [string]$Database = "MEDUSA",
    [switch]$SkipData
)
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent

function Invoke-Sql([string]$file, [string]$db = $Database) {
    Write-Host ("  " + $file.Substring($root.Length + 1))
    & sqlcmd -S $Server -E -C -I -b -d $db -i $file
    if ($LASTEXITCODE -ne 0) { throw "Failed: $file" }
}

# Tables in foreign-key order (same order as the load scripts)
$order = Get-ChildItem "$root\Scripts\Load\*.sql" | Sort-Object Name | ForEach-Object { $_.BaseName -replace "^\d+_", "" }

Write-Host "1. Create database $Database on $Server"
& sqlcmd -S $Server -E -C -b -d master -Q "IF DB_ID(N'$Database') IS NOT NULL BEGIN ALTER DATABASE [$Database] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [$Database]; END; CREATE DATABASE [$Database];"
if ($LASTEXITCODE -ne 0) { throw "Could not create database" }

Write-Host "2. Tables (logical design: keys, foreign keys, CHECK constraints)"
foreach ($t in $order) { Invoke-Sql "$root\Tables\$t.sql" }

Write-Host "3. Indexes, views, triggers (physical design and business rules)"
Invoke-Sql "$root\Indexes\Indexes.sql"
foreach ($v in "vw_ENCOUNTER_SERVICE_CHARGE", "vw_CLAIM_TOTAL", "vw_CHRONIC_CARE_FOLLOWUP", "vw_RULE_EXCEPTIONS") { Invoke-Sql "$root\Views\$v.sql" }
Get-ChildItem "$root\Triggers\*.sql" | Sort-Object Name | ForEach-Object { Invoke-Sql $_.FullName }

if (-not $SkipData) {
    Write-Host "4. Load data from data/csv (generated INSERT scripts)"
    Get-ChildItem "$root\Scripts\Load\*.sql" | Sort-Object Name | ForEach-Object { Invoke-Sql $_.FullName }
    Write-Host "5. Verify"
    Invoke-Sql "$root\Scripts\Verify.sql"
}
Write-Host "Done."
