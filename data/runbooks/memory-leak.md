# Memory leak and OOM kills

## Symptoms

Containers restart with exit code 137. Memory climbs steadily between restarts and never returns to its baseline.

## Diagnosis

Compare heap snapshots taken ten minutes apart. Common causes are unbounded caches, listeners that are never removed, and large objects held by global variables.

## Remediation

Raise the memory limit only as a temporary measure. Add an eviction policy to the cache and ship a fix.

