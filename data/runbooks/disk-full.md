# Disk space exhausted

## Symptoms

Writes fail with no space left on device. Logging stops and the database may switch to read only.

## Diagnosis

Find the largest directories. Usual suspects are unrotated log files, old container images and temporary build artifacts.

## Remediation

Compress or remove rotated logs, prune unused images, and expand the volume. Configure log rotation so it does not recur.

