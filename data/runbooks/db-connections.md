# Database connection pool exhaustion

## Symptoms

Requests time out while waiting for a connection. The database reports too many clients.

## Diagnosis

Count open connections grouped by application. Look for long running transactions and code paths that do not release connections on errors.

## Remediation

Terminate idle transactions, then fix the leak. Put a pooler in front of the database and set a statement timeout.

