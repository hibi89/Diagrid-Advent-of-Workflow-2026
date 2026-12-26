# AFTERIMAGE · Final design v1.0

[Advent of Workflow 2026](https://github.com/diagrid-labs/advent-of-workflow) · [한국어](DESIGN.ko.md)

> Did a retry send two parcels or produce two observations of one dispatch?

## Design inputs

Lab 12R recovery, Lab 40 confirmation timing, TRACEBACK attempt history and ORBIT timeline concepts. These are design references. The public deliverable must run independently of private services and unpublished code.

## New capability and processing sequence

Run the twelve prescribed Dapr exercises separately. For exercises with external effects, record a clean run and an interrupted run against a synthetic receipt store. Group attempts by business key, logical step and effect type. Compare causal predecessors, ignoring wall-clock drift and legal parallel reordering.

## Decision rules and failure handling

Count distinct durable receipt IDs within the same operation. A repeated observation is not a second dispatch. Two independent receipts indicate duplicate effects. Missing evidence stays unresolved. Surface the first divergent step without initiating a retry.

## Interactive proof

Drop the response after persistence. Contrast two attempts and one receipt with two independent receipts. Remove receipt access to exercise the unknown state.

## Evaluation plan

Compare with an alert on every retry. Track false alarms, missed duplicate effects and first-divergence accuracy. Test reordered events and replayed observations.

Freeze inputs and versions before comparing. Preserve the changed condition, expected decision, observed result, supporting evidence and unresolved cases for each run. Keep unseen counterexamples separate. Investigate every new critical failure before release.

## Delivery checklist

Dapr 1.19+ and Dev Dashboard evidence per challenge. Use the official challenge fork and one leaderboard issue per exercise. This companion repository does not replace them. Track optional Diagrid work separately.

## Scope

This design baseline contains no implementation, live credentials, third-party datasets or benchmark results. Verify current event rules and asset permissions before release.
