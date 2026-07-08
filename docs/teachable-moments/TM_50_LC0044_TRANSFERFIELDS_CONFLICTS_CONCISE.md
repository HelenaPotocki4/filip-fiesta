# TM #50: LC0044 Usually Means Bad `TransferFields` Between Non-Compatible Headers

## Problem

LinterCop `LC0044` stayed high even after the mechanical cleanup. The remaining errors
all traced back to `TransferFields` calls between header tables that do **not** share a
stable field contract:

- `Retail Header-RetBET` -> posted retail headers
- `Sales Cr.Memo Header` -> `Retail Header-RetBET`

## Root Cause

`TransferFields` assumes field IDs/names/types line up safely. Here they did not:

- `Retail Header-RetBET` fields `107/108` meant **No. Series / Posting No. Series**
- posted retail headers used `107/108` for **Pre-Assigned No. Series / No. Series**
- `Sales Cr.Memo Header` overlapped many low IDs/names with unrelated retail fields

That made `TransferFields` both analyzer-hostile and semantically unsafe.

## Fix

Use the least expensive fix that matches the conflict:

1. **If the conflict is only a bad field-ID overlap inside your own tables**\
   move the conflicting custom field IDs.

1. **If the conflict is between unrelated table contracts**\
   replace `TransferFields` with explicit assignments for the fields actually needed.

Applied here:

- moved `Retail Header-RetBET` field IDs `107/108` -> `9003/9004`
- replaced `FromRetailHeader.TransferFields(FromSalesCrMemoHeader)` with explicit mapping

## Rule

**`LC0044` is usually not a naming problem. It is a table-contract problem.**

When you see it, inspect the `TransferFields` call first. Do **not** blindly rename fields
or suppress the rule.

## Impact

This collapsed the final analyzer backlog from the last structural block down to a clean
ruleset-backed main-app compile, leaving only known `AD0001` analyzer-loader warnings.
