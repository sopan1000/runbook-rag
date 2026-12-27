# Errors after a deployment

## Symptoms

The rate of HTTP 500 responses jumps within minutes of a release.

## Diagnosis

Compare the error logs of the new and old revisions. Check for missing environment variables and schema changes that were not migrated.

## Remediation

Shift all traffic back to the last healthy revision first, then investigate. Re-release with a canary that receives five percent of traffic.

