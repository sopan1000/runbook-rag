# High CPU on a service

## Symptoms

CPU usage stays above 85 percent for more than five minutes. Request latency rises and the autoscaler keeps adding instances.

## Diagnosis

Check whether traffic increased or only CPU did. Take a profile of one busy instance. Look for a recent deployment, a runaway loop, or a regular expression with catastrophic backtracking.

## Remediation

If a release introduced the problem, roll back to the previous revision. If traffic is genuine, raise the instance limit. Do not restart every instance at once.

