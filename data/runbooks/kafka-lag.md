# Kafka consumer lag

## Symptoms

Events are processed late and the lag of a consumer group keeps growing.

## Diagnosis

Check the lag per partition. A single hot partition points to a skewed key. Frequent rebalances suggest that processing exceeds the poll interval.

## Remediation

Add consumers up to the number of partitions, reduce the batch size, and make handlers idempotent so messages can be retried.

