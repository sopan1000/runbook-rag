# Jenkins builds stuck in the queue

## Symptoms

Jobs wait for an executor and never start. The build queue keeps growing.

## Diagnosis

See whether agents are offline and whether a label in the pipeline matches any agent. Look for hung jobs holding executors.

## Remediation

Abort hung jobs, reconnect the offline agents, and add a timeout to every pipeline stage.

