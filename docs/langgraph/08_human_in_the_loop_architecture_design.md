# LangGraph Topic 8 -- Human-in-the-Loop

## Stage 5: Explain -- Question 12: End-to-End Production Architecture

**Purpose:** Reference material for the AI Engineering Workshop and
future Senior/Principal Engineer system-design interviews.

**Scenario:** Design a production-grade order approval platform using
LangGraph. It must support thousands of concurrent workflows, human
approvals that may take several days, multiple application workers,
PostgreSQL persistence, external payment integration, crash recovery,
duplicate event delivery, workflow versioning, auditability and
regulatory requirements.

------------------------------------------------------------------------

## 1. Architecture questions

The exercise is divided into six areas:

1.  [12.1 Workflow orchestration](#121-workflow-orchestration)
2.  [12.2 PostgreSQL persistence](#122-postgresql-persistence)
3.  [12.3 Human approval](#123-human-approval)
4.  [12.4 Distributed execution](#124-distributed-execution)
5.  [12.5 External integrations](#125-external-integrations)
6.  [12.6 Operations](#126-operations)

It concludes with a complete architecture review, failure scenarios,
reliability guarantees and a consolidated interview answer.

------------------------------------------------------------------------

## 2. High-level architecture

``` text
                    API Gateway / Application API
                  (authentication, order creation)
                               |
                               v
                       Message Broker
                 (execution and resume requests)
                               |
                  +------------+------------+
                  |                         |
                  v                         v
             Worker A                  Worker B
           LangGraph runtime         LangGraph runtime
                  |                         |
                  +------------+------------+
                               |
                               v
                           PostgreSQL
          +--------------------+--------------------+
          |                    |                    |
      Checkpoints        Business metadata      Coordination
      Workflow state     Orders and approvals   Leases / tokens
                         Inbox / outbox
                               |
                 +-------------+-------------+
                 |                           |
                 v                           v
          Human Approval Service       Payment Service
          (decisions, expiry)          (idempotent payments)

       Cross-cutting: logging, tracing, metrics, alerting and audit
```

### Responsibility boundaries

-   **API layer:** accepts and validates business requests.
-   **Orchestration layer:** LangGraph coordinates workflow execution.
-   **Execution layer:** workers execute graph nodes.
-   **Persistence layer:** PostgreSQL stores durable workflow and
    business information.
-   **Integration layer:** approval and payment services own their
    respective business operations.
-   **Operations layer:** provides observability, governance, security
    and recovery.

------------------------------------------------------------------------

## 12.1 Workflow orchestration

### Question

How would you implement workflow orchestration using LangGraph?

Consider:

-   What belongs in the shared workflow state?
-   What should the graph nodes represent?
-   How should conditional routing work?
-   How should human approval interrupt and resume execution?

### Reference answer

I would represent the order lifecycle as a LangGraph state graph, with
each node responsible for a specific business operation.

The shared state would contain the order identifier, customer
information, order details, calculated value, risk assessment, approval
status, approval reference, payment status, idempotency key, error
information and workflow version.

I would create separate nodes for order validation, risk assessment,
approval determination, payment processing, completion and failure
handling. Conditional edges would determine whether the order requires
human approval, can proceed directly to payment, or should be rejected.

For human approval, I would use LangGraph's `interrupt()` mechanism. The
workflow would pause at the approval node, with its state persisted
through a durable checkpointer. Once an authorised human decision is
recorded, the application would resume the workflow using
`Command(resume=...)`.

I would keep external side effects outside the approval interrupt
boundary wherever possible, and make operations idempotent because
interrupted nodes can execute again when resumed.

### Example workflow

``` text
START
  |
  v
validate_order
  |
  v
assess_risk
  |
  v
determine_approval
  |
  v
conditional routing
  |
  +---- approval not required --------+
  |                                   |
  +---- approval required              |
           |                           |
           v                           |
     request_approval                  |
       interrupt()                     |
           |                           |
     wait for decision                 |
           |                           |
       resume workflow                 |
           |                           |
     approved / rejected               |
           |                           |
           +---- approved -------------+
           |
        rejected
           |
      reject_order

  approved / no approval
           |
           v
     process_payment
           |
           v
      complete_order
           |
          END
```

### Example shared state

  Field                       Purpose
  --------------------------- ----------------------------------------
  `order_id`                  Business order identifier
  `customer_id`               Customer reference
  `order_details`             Order information
  `order_value`               Calculated order amount
  `risk_level`                Risk assessment
  `approval_status`           Pending, approved, rejected or expired
  `approval_id`               Approval record reference
  `payment_idempotency_key`   Prevent duplicate payment
  `payment_status`            Payment outcome
  `workflow_version`          Workflow implementation version
  `error_details`             Relevant failure information

Keep graph state serialisable. Avoid storing database connections, API
clients or other transient resources in checkpoints.

### Important design decisions

-   Keep graph state serialisable.
-   Separate business logic into focused nodes.
-   Use conditional edges for routing.
-   Use stable thread identifiers.
-   Persist workflow version information.
-   Avoid non-idempotent side effects in nodes that may be re-executed.

------------------------------------------------------------------------

## 12.2 PostgreSQL persistence

### Question

How would you implement durable workflow persistence and recovery?

Consider:

-   PostgreSQL-backed LangGraph checkpointer.
-   Durable checkpoints.
-   Workflow metadata.
-   Thread IDs and business order IDs.
-   Transaction boundaries.
-   Database indexes and connection pooling.
-   Recovery after application or worker crashes.

### Reference answer

I would use PostgreSQL as the durable persistence layer, integrating it
with LangGraph through a PostgreSQL-backed checkpointer.

Each order workflow would have a stable `thread_id`, which identifies
its LangGraph execution. The checkpointer would persist workflow
checkpoints, including state and execution progress, allowing workflows
to resume after worker crashes or application restarts.

In addition to LangGraph checkpoints, I would maintain separate business
tables for order records, workflow metadata, approval records, execution
status, inbox events and outbox events.

I would distinguish between workflow state and business state. LangGraph
checkpoints represent orchestration progress, whereas business tables
represent authoritative business transactions and their outcomes.

I would use database transactions to ensure that related business
updates are committed atomically. Appropriate indexes, connection
pooling, transaction isolation and retention policies would support
performance and operational reliability.

If a worker crashes, another worker can retrieve the persisted workflow
and resume it from the latest valid checkpoint, subject to concurrency
controls.

### Suggested persistence responsibilities

  Component                Responsibility
  ------------------------ -------------------------------------------
  LangGraph checkpointer   Workflow state and execution recovery
  Order table              Authoritative order information
  Workflow metadata        Status, version and lifecycle information
  Approval table           Approval decisions and audit details
  Inbox table              Duplicate event detection
  Outbox table             Reliable event publication

### Important design decisions

-   Use a stable `thread_id` for each workflow.
-   Separate orchestration state from authoritative business state.
-   Use transactions for related business updates.
-   Apply appropriate indexes and connection pooling.
-   Define checkpoint and business-data retention policies.
-   Test recovery from worker and application crashes.

**Important distinction:** A checkpoint is not a replacement for a
transactional business database. They have different responsibilities.

------------------------------------------------------------------------

## 12.3 Human approval

### Question

How would you implement secure and reliable human approval?

Consider:

-   `interrupt()` and `Command(resume=...)`.
-   Durable approval records.
-   Approval expiry.
-   Authorisation of approvers.
-   Duplicate approval events.
-   Rejection and timeout handling.
-   Audit records.

### Reference answer

I would implement human approval through a dedicated approval service
integrated with LangGraph.

When a workflow determines that approval is necessary, it would create a
durable approval request in PostgreSQL containing the order ID, approval
ID, requested approver or group, deadline and current status.

The workflow would then call `interrupt()` and persist its checkpoint.

The approval service would notify the appropriate human approvers
through the relevant communication channels.

When an approver submits a decision, the service would authenticate the
user, verify their authorisation, validate the approval request and
ensure that it has not already been decided or expired.

The decision would be stored transactionally, including the approver
identity, decision, timestamp and comments.

An event would then be published to trigger workflow resumption using
`Command(resume=...)`.

I would also implement approval expiry and escalation policies. Expired
requests would follow a defined business route rather than remain
suspended indefinitely.

Duplicate approval submissions would be rejected through database
constraints and idempotent decision handling.

### Important design decisions

-   Durable approval records.
-   Authenticated and authorised approvers.
-   Immutable approval history.
-   Approval deadlines.
-   Duplicate decision protection.
-   Controlled workflow resumption.
-   Rejection and expiry handling.

**Important distinction:** The approval service owns the authoritative
approval decision. LangGraph coordinates the workflow based on that
decision.

------------------------------------------------------------------------

## 12.4 Distributed execution

### Question

How would you support multiple workers and prevent concurrent execution
from corrupting the same workflow?

Consider:

-   Horizontal worker scaling.
-   Message broker.
-   Multiple workers receiving the same workflow event.
-   Per-thread concurrency protection.
-   Database leases.
-   Fencing tokens.
-   Worker crash recovery.
-   Stale worker protection.

### Reference answer

I would deploy multiple stateless LangGraph workers behind a message
broker to support horizontal scaling.

The broker would distribute workflow execution and resume requests
across available workers.

However, I would not assume that message delivery guarantees exclusive
execution. Multiple workers might receive duplicate messages or attempt
to process the same workflow concurrently.

To prevent this, I would implement per-thread concurrency control using
PostgreSQL-backed leases and fencing tokens.

A worker would acquire an execution lease for a particular workflow
thread before processing it. The lease would have an expiry time,
allowing another worker to recover the workflow if the original worker
crashes.

Every successful lease acquisition would receive a monotonically
increasing fencing token.

Database writes would validate that the worker still holds the latest
valid fencing token. If a worker loses its lease and another worker
acquires a newer token, the older worker would be prevented from
committing stale updates.

I would also use message acknowledgements, retry policies and visibility
timeouts to recover failed executions.

### Fencing token example

  Worker       Fencing token Result
  ---------- --------------- --------------------------------
  Worker A               101 Stale worker -- reject writes
  Worker B               102 Current worker -- allow writes

Worker A must not be permitted to write after Worker B acquires token
102.

### Important design decisions

-   Stateless workers.
-   Message broker for work distribution.
-   Per-thread execution ownership.
-   Lease expiry and recovery.
-   Monotonically increasing fencing tokens.
-   Database-enforced stale-write protection.

**Important distinction:** A distributed lock alone is insufficient if
an expired worker can continue executing. Fencing tokens protect against
stale workers, provided the protected write boundary validates them.

------------------------------------------------------------------------

## 12.5 External integrations

### Question

How would you reliably integrate with external payment services?

Consider:

-   Payment service integration.
-   Idempotency keys.
-   Retry policies.
-   Exponential backoff.
-   Transactional outbox.
-   Transactional inbox or deduplication.
-   Payment success followed by worker crash.
-   Reconciliation.

### Reference answer

I would integrate the payment service through a dedicated payment
integration layer rather than allowing arbitrary workflow nodes to
perform uncontrolled external operations.

Each payment request would use a stable idempotency key derived from the
business order or payment operation identifier.

The payment service would enforce idempotency so that retrying the same
payment request would not create duplicate charges.

I would implement bounded retries with exponential backoff and jitter
for transient failures. Permanent failures would be routed to an
appropriate failure-handling path.

To reliably publish events, I would use the transactional outbox
pattern. The application would update the relevant business record and
insert an outbox event in the same database transaction. A separate
publisher would deliver pending events to the message broker.

On the receiving side, I would use an inbox or deduplication table to
detect previously processed events.

Consider a particularly important failure scenario: payment succeeds,
but the worker crashes before recording the successful result in
PostgreSQL.

When the workflow resumes, it should retry using the same idempotency
key. The payment service should return the original transaction result
rather than execute another payment.

I would additionally implement reconciliation processes to identify
discrepancies between internal payment records and the external payment
provider.

### Important design decisions

-   Stable payment idempotency keys.
-   Retry with exponential backoff and jitter.
-   Transactional outbox.
-   Inbox-based event deduplication.
-   Payment status reconciliation.
-   Explicit handling of uncertain outcomes.

**Important distinction:** Exactly-once delivery across independent
distributed systems is generally not achievable simply through a message
broker. Design for at-least-once delivery with idempotent processing and
effectively-once business outcomes.

------------------------------------------------------------------------

## 12.6 Operations

### Question

How would you operate, monitor and maintain this platform in production?

Consider:

-   Monitoring and observability.
-   Structured logging.
-   Distributed tracing.
-   Metrics and alerting.
-   Workflow versioning.
-   Backward compatibility.
-   Handling persisted workflows during application deployments.
-   Auditability.
-   Data retention and regulatory requirements.

### Reference answer

I would implement comprehensive observability using structured logs,
distributed tracing and operational metrics.

Every workflow execution would include correlation IDs, order IDs,
thread IDs and workflow version information so that individual orders
could be traced across APIs, workers, PostgreSQL and external services.

I would monitor workflow execution duration, approval waiting time,
failure rates, retry counts, queue depth, worker availability, database
connection utilisation and payment integration latency.

I would configure alerts for stuck workflows, excessive failures,
expired approvals, queue backlogs and database resource constraints.

For workflow versioning, I would store the workflow version against each
execution and ensure that interrupted workflows can resume using a
compatible graph implementation.

I would maintain backward-compatible workflow versions during
deployments. Before retiring an older version, I would identify
outstanding executions using it and allow them to complete or explicitly
migrate or terminate them through a controlled process.

For regulatory requirements, I would maintain an immutable audit history
of order changes, approval decisions, payment operations and workflow
transitions.

Finally, I would implement data retention, access controls, encryption,
backup and disaster recovery policies.

### Operations design

  Area         Design
  ------------ ------------------------------------------------
  Logging      Structured logs with correlation IDs
  Tracing      End-to-end distributed tracing
  Metrics      Workflow, worker, database and payment metrics
  Alerting     Failure, latency and backlog alerts
  Versioning   Versioned graph implementations
  Auditing     Immutable business and approval history
  Security     Authentication, authorisation and encryption
  Retention    Defined data lifecycle and retention policies
  Recovery     Database backups and disaster recovery

------------------------------------------------------------------------

# 3. Final Principal Engineer architecture review

## 3.1 Complete high-level architecture

``` text
                   API Gateway / Application API
                               |
                               v
                       Message Broker
                               |
                 +-------------+-------------+
                 |                           |
                 v                           v
             Worker A                    Worker B
           LangGraph runtime           LangGraph runtime
                 |                           |
                 +-------------+-------------+
                               |
                               v
                           PostgreSQL
                 +-------------+-------------+
                 |             |             |
             Checkpoints   Business data  Coordination
                           Approvals      Leases/tokens
                           Inbox/outbox
                 |                           |
                 v                           v
          Approval Service              Payment Service

       Cross-cutting: monitoring, tracing, logging and audit
```

## 3.2 Critical production failure scenarios

A Principal Engineer should be able to explain what happens when things
go wrong, not just describe the happy path.

  -----------------------------------------------------------------------
  Failure scenario                    Expected protection
  ----------------------------------- -----------------------------------
  Worker crashes during execution     Recover from durable checkpoint

  Human takes several days to approve Persisted interrupt and approval
                                      record

  Approval event delivered twice      Inbox deduplication and unique
                                      constraints

  Two workers process the same thread Lease and fencing-token protection

  Worker crashes after payment        Retry with same payment idempotency
  succeeds                            key

  Message publication fails           Transactional outbox retries

  Database temporarily unavailable    Bounded retries and recovery

  Old workflow resumes after          Version-compatible graph
  deployment                          implementation

  Approval deadline expires           Expiry policy and conditional
                                      routing

  Payment provider response is        Reconciliation using payment
  uncertain                           reference
  -----------------------------------------------------------------------

## 3.3 Reliability guarantees and limitations

  -----------------------------------------------------------------------
  Requirement                         Guarantee / mechanism
  ----------------------------------- -----------------------------------
  Durable workflow progress           PostgreSQL checkpointer

  No duplicate business payment       Payment-service idempotency

  No duplicate event processing       Inbox and unique constraints

  Reliable event publication          Transactional outbox

  No stale worker writes              Fencing tokens enforced at the
                                      write boundary

  Human decision auditability         Durable approval records

  Workflow recovery                   Checkpoint recovery and retry

  Deployment compatibility            Workflow version management
  -----------------------------------------------------------------------

Important qualifications:

1.  A PostgreSQL transaction cannot atomically commit a payment in an
    independent external payment service.
2.  A LangGraph checkpoint does not automatically make external side
    effects exactly-once.
3.  A lease does not stop an expired worker from physically continuing
    to run. The fencing token must be checked by the protected resource.
4.  A transactional outbox guarantees durable publication intent, not
    exactly-once delivery.
5.  Workflow checkpointing and business transactions must be coordinated
    carefully; they are not automatically one atomic transaction.

These distinctions demonstrate production-level distributed systems
understanding.

------------------------------------------------------------------------

# 4. Consolidated Principal Engineer interview answer

I would design the platform around a durable, event-driven architecture
using LangGraph for workflow orchestration, PostgreSQL for persistence,
a message broker for distributed execution, and dedicated services for
human approval and payment processing.

### 1. Workflow orchestration

I would model the order lifecycle as a LangGraph state graph, with
individual nodes responsible for validation, risk assessment, approval
determination, payment processing and completion.

The shared state would contain the order identifier, customer
information, order value, risk assessment, approval status, payment
status, idempotency key and workflow version.

Conditional edges would control the execution path depending on whether
human approval is required, rejected or approved.

For human approval, I would use `interrupt()` to pause execution and
`Command(resume=...)` to resume it following an authorised human
decision.

### 2. Persistence

I would use PostgreSQL with a LangGraph-compatible checkpointer to
persist workflow checkpoints and enable recovery after worker crashes.

I would maintain separate business tables for orders, workflow metadata,
approval records, inbox events and outbox events.

A stable thread ID would identify each workflow execution. Business
state and orchestration state would have clearly separated
responsibilities.

Database transactions, appropriate indexing, connection pooling and
retention policies would support consistency and performance.

### 3. Human approval

A dedicated approval service would manage approval requests, approver
authorisation, decisions and expiry.

Approval records would be stored durably, including approver identity,
decision, timestamp and comments.

After a decision is recorded, an event would trigger workflow
resumption.

Duplicate decisions would be prevented through idempotent processing and
database constraints. Rejection, expiry and escalation would have
explicit business-handling paths.

### 4. Distributed execution

I would deploy multiple stateless LangGraph workers consuming execution
requests from a message broker.

To prevent concurrent execution of the same workflow, I would implement
per-thread execution leases using PostgreSQL.

Each lease acquisition would receive a monotonically increasing fencing
token. All protected writes would validate the latest token to reject
stale workers.

Lease expiry, message redelivery and checkpoint recovery would allow
another worker to continue processing after a failure.

### 5. External integrations

Payment processing would use a stable idempotency key so that retries do
not create duplicate charges.

Transient failures would be handled through bounded retries with
exponential backoff and jitter.

I would implement the transactional outbox pattern to ensure that
business updates and event publication requests are committed
atomically.

Consumers would use an inbox or deduplication mechanism to handle
repeated events.

For uncertain payment outcomes, I would reconcile against the external
payment provider before deciding whether further action is necessary.

### 6. Operations and governance

I would implement structured logging, distributed tracing, metrics and
alerting across the API, workers, database and external services.

Operational metrics would include workflow duration, approval waiting
time, execution failures, queue depth, retry counts and payment latency.

Every workflow would retain its implementation version so that
interrupted workflows could resume using a compatible graph
implementation.

Older workflow versions would only be retired after outstanding
executions had completed or undergone controlled migration.

Finally, I would implement immutable audit records, access controls,
encryption, backup, disaster recovery and data retention policies to
meet regulatory requirements.

### Conclusion

The key architectural principle is to separate workflow orchestration,
durable business state and distributed execution.

LangGraph coordinates the lifecycle, PostgreSQL provides durable
persistence and consistency controls, the message broker enables
horizontal scaling, and external services own their respective business
operations.

Reliability comes from combining checkpointing, idempotency,
transactional outbox/inbox patterns, concurrency controls, fencing
tokens and reconciliation.

This provides a scalable and recoverable architecture while
acknowledging that distributed systems generally require
effectively-once business processing rather than assuming exactly-once
message delivery.

------------------------------------------------------------------------

# 5. Interview revision checklist

Prioritise these ten concepts when revising this topic:

  Concept                What you should be able to explain
  ---------------------- ----------------------------------------------------
  LangGraph state        How nodes share and update workflow state
  Checkpointing          How interrupted workflows recover
  Interrupt/resume       How human approval works
  PostgreSQL             How durable business and workflow data is stored
  Message broker         How execution is distributed
  Idempotency            How duplicate operations are prevented
  Transactional outbox   How reliable event publication works
  Fencing tokens         How stale workers are prevented from writing
  Workflow versioning    How deployments support existing workflows
  Observability          How production workflows are monitored and audited

## 6. Suggested study approach

This document is a reference, not a requirement to implement another
project.

1.  Read sections 12.1--12.6.
2.  Understand the design decisions and trade-offs.
3.  Review the failure scenarios.
4.  Practise explaining the consolidated architecture aloud.
5.  Revisit any concepts that are unclear.
6.  Close Topic 8 and continue with the agreed workshop roadmap.

**Completion objective:** Demonstrate that you can explain, design and
defend a production-grade LangGraph workflow architecture in a
Senior/Principal Engineer interview.
