# Expired TLS certificate

## Symptoms

Clients report that the connection is not secure and API calls fail during the handshake.

## Diagnosis

Inspect the certificate's validity dates and confirm that the renewal job ran. Check that the full chain is served.

## Remediation

Issue a new certificate, reload the load balancer, and add an alert that fires thirty days before expiry.

