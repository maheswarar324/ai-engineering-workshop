# LangGraph Topic 7 -- Persistence and Checkpointing

**Workshop:** AI Engineering Workshop\
**Topic:** 7 -- Persistence and Checkpointing\
**Document status:** Working review document\
**Last updated:** 31 December 2026

------------------------------------------------------------------------

## 1. Topic progress

  Stage                                        Status
  -------------------------------------------- -------------
  Understand                                   Complete
  Practise                                     Complete
  Implement                                    Complete
  Automated testing                            Complete
  Explain and production-level system design   In progress
  Interview preparation                        Pending
  Final review                                 Pending

### Verified implementation and tests

-   Checkpointing implementation and demo were run and verified.
-   Targeted checkpointing test suite: **9/9 passed**.
-   Ruff lint: clean.
-   Ruff formatting check: clean (**96 files already formatted**).

This document records the concepts and explanations covered so far.
Sections marked **To complete** are deliberately left open for the
remaining discussion rather than presenting unreviewed material as
settled.

------------------------------------------------------------------------

## 2. LangGraph checkpointing: state and history

### 2.1 Does `workflow.get_state(config)` equal the first item from `workflow.get_state_history(config)`?

**Question:** Is the result of `workflow.get_state(config)` equivalent
to the first item returned by `workflow.get_state_history(config)`?

**Answer:** After a checkpoint has been created, the current state
snapshot returned by `get_state(config)` corresponds to the latest
checkpoint. State history is returned newest first, so the first
snapshot from `get_state_history(config)` represents that latest
checkpoint as well.

Conceptually:

``` python
current_snapshot = workflow.get_state(config)
history = list(workflow.get_state_history(config))

latest_historical_snapshot = history[0]
```

The two snapshots should describe the same latest checkpoint when
queried against the same thread/checkpoint context and when no
concurrent update changes the state between the calls. They are separate
reads, so do not assume they are an atomic comparison if another
execution can update the thread between them.

### 2.2 What is the return type of `build_checkpointing_workflow()`?

**Question:** What should the return type annotation be for a function
that builds and compiles a LangGraph workflow with a checkpointer?

**Answer:** The compiled graph is a LangGraph compiled state graph, not
the `StateGraph` builder. Use the concrete compiled-graph type exposed
by the installed LangGraph version, parameterised with the state schema
where supported. Confirm the exact import and generic signature in the
installed package rather than guessing a type name from memory.

Illustrative shape (the exact annotation should match the installed
version):

``` python
def build_checkpointing_workflow() -> CompiledStateGraph:
    ...
```

The important distinction is between the builder (`StateGraph`) and the
compiled executable graph returned by `.compile(...)`.

------------------------------------------------------------------------

## 3. Concurrent checkpoint updates: the problem

### 3.1 Do PostgreSQL transactions alone automatically prevent race conditions?

**Question:** Would using PostgreSQL transactions alone automatically
prevent the race condition where two application instances read and
update the same checkpoint?

**Answer:** No. Transactions provide atomicity and isolation for
database operations, but they do not automatically coordinate an entire
application-level workflow.

Example:

1.  Application A reads checkpoint version 1.
2.  Application B reads checkpoint version 1.
3.  A processes its message and prepares an updated state.
4.  B independently processes another message and prepares its own
    updated state.
5.  A writes its update.
6.  B writes its update.

Depending on the update strategy and database constraints, B can
overwrite A's change. This is a **lost update**.

Distinguish:

-   **Atomicity:** A transaction's database operations commit together
    or roll back together.
-   **Isolation/concurrency control:** Determines how concurrent
    transactions observe and modify database data.
-   **Workflow-level coordination:** Controls competing executions that
    act on the same logical conversation state, potentially across
    multiple transactions and external calls.

### 3.2 Can two `READ COMMITTED` transactions read the same checkpoint and then attempt conflicting updates?

**Answer:** Yes.

PostgreSQL's default `READ COMMITTED` isolation level gives each SQL
statement a view of rows committed before that statement began. A normal
`SELECT` does not lock a row against another transaction reading it.

Therefore, two transactions can both read the same committed checkpoint.
They can then independently process messages and attempt updates.

PostgreSQL coordinates conflicting writes using row-level locks, but
that does not necessarily preserve both application-level changes. For
example, an unconditional replacement update can still overwrite a value
based on stale state.

Example:

``` sql
BEGIN;

SELECT state
FROM checkpoints
WHERE thread_id = 'conversation-123';

-- Application performs work.

UPDATE checkpoints
SET state = :new_state
WHERE thread_id = 'conversation-123';

COMMIT;
```

A plain `SELECT` does not reserve the row for the transaction's later
update.

### 3.3 Does `SERIALIZABLE` solve the entire LangGraph concurrency problem?

**Answer:** No. `SERIALIZABLE` protects the consistency of database
transactions; it does not automatically coordinate an entire workflow
execution that spans multiple transactions and external operations.

PostgreSQL's `SERIALIZABLE` isolation guarantees that successfully
committed transactions have an outcome equivalent to some serial order.
It detects certain serialization anomalies and may abort a transaction
with a serialization failure. The application must handle retries
appropriately.

Consider this workflow:

1.  The application reads a checkpoint in a database transaction.
2.  It commits that transaction.
3.  It calls an external LLM and waits, perhaps for several seconds.
4.  It starts another transaction to save the result.

Another application instance may read the same original checkpoint and
process a different message during the LLM call. Because the read and
write happen in separate transactions, database isolation does not
automatically make the whole workflow a single serialised unit.

Keeping a database transaction open during the LLM call is generally
undesirable: it can hold connections and locks, create long-running
transactions, increase contention, and complicate operations.

**Interview takeaway:** Database transaction isolation and workflow
execution coordination are related but distinct. A production system
needs an explicit workflow-level concurrency strategy as well as
appropriate database isolation.

------------------------------------------------------------------------

## 4. Concurrency-control strategies

Several mechanisms can help, but they solve different parts of the
problem.

  -------------------------------------------------------------------------
  Mechanism                 Main purpose            Important limitation
  ------------------------- ----------------------- -----------------------
  `SELECT ... FOR UPDATE`   Locks a selected row    Holding a lock across a
                            while the transaction   slow LLM call is
                            holds the lock          generally undesirable

  Optimistic                Rejects a write based   Application must handle
  concurrency/version check on a stale version      conflicts and decide
                                                    whether to retry or
                                                    reconcile

  `SERIALIZABLE` isolation  Detects database        Does not span separate
                            serialization anomalies transactions and
                                                    external calls

  Per-thread distributed    Coordinates active      Requires leases, crash
  lock                      workflow executions for recovery and
                            one thread              stale-owner protection

  Message queue             Buffers work and can    Ordering and consumer
                            serialize processing by concurrency must be
                            thread key              configured correctly

  Idempotency               Makes retries and       Must cover the relevant
                            duplicate deliveries    state changes and
                            safe                    external side effects
  -------------------------------------------------------------------------

### 4.1 Optimistic concurrency using a version

A checkpoint can carry a monotonically increasing version. The writer
supplies the version it originally read:

``` sql
UPDATE checkpoints
SET state = :new_state,
    version = version + 1
WHERE thread_id = :thread_id
  AND version = :expected_version;
```

If zero rows are updated, the expected version was stale (or the row no
longer matched). The application detects the conflict instead of
silently replacing a newer checkpoint.

This is a detection mechanism, not a complete conflict-resolution
policy. The application must decide whether to reload, retry, reject, or
reconcile the work. Blindly rerunning an LLM call may be expensive or
produce a different result.

------------------------------------------------------------------------

## 5. Distributed locks: leases and fencing tokens

### 5.1 Would a distributed lock per `thread_id` help?

Yes. A per-thread distributed lock can ensure that only one application
instance at a time is authorised to process a particular conversation.
Different thread IDs can still be processed concurrently.

Illustrative sequence:

1.  Application A acquires the lock for `thread-123`.
2.  Application B requests the same lock and waits or backs off.
3.  A processes the message and persists the checkpoint.
4.  A releases the lock.
5.  B acquires the lock and reads the latest checkpoint before
    processing.

The lock must be shared across application instances; an in-process
mutex is insufficient when the service is horizontally scaled.

### 5.2 What if the lock holder crashes?

A lock that never expires can block progress indefinitely. A common
approach is a **lease**: ownership is granted for a limited period.

-   A acquires a lease.
-   A periodically renews it while it is healthy and still owns the
    lock.
-   If A crashes, it cannot renew the lease.
-   The lease expires and another worker can acquire ownership.

Lease expiry introduces another risk: the old owner might pause, lose
its lease, then resume and attempt a write after a new owner has taken
over.

### 5.3 What is a fencing token?

A fencing token is a monotonically increasing ownership number issued
for each successful lock acquisition.

Example:

  Owner             Fencing token
  --------------- ---------------
  Application A                41
  Application B                42

If B takes ownership with token 42, the persistence layer must reject a
later write from A carrying token 41.

**Important:** Generating a token is not enough. The protected resource
(for example, the checkpoint persistence layer) must enforce token
ordering. Fencing protects against stale lock holders; it does not by
itself provide message deduplication or recover unfinished workflow
work.

------------------------------------------------------------------------

## 6. Message queue and Transactional Outbox architecture

### 6.1 Why choose a message queue?

For a horizontally scalable system requiring buffering, independent
workers and reliable message processing, a queue is a strong
architectural option.

A queue can decouple request acceptance from workflow execution. It can
also support per-thread ordering when messages are partitioned or
grouped by `thread_id`.

A conceptual architecture:

``` text
Client
  |
  v
API instances
  |
  v
PostgreSQL transaction
  |-- persist incoming message
  `-- persist outbox event
  |
  v
Outbox publisher
  |
  v
Message queue (ordering key: thread_id)
  |
  v
Horizontally scaled LangGraph workers
  |
  v
Checkpoint persistence (PostgreSQL)
```

The queue is the work-delivery mechanism. PostgreSQL remains the durable
store for incoming requests, outbox records and workflow checkpoints,
according to the chosen data model.

### 6.2 Why use the Transactional Outbox Pattern?

Without an outbox, the application can encounter a dual-write problem:

-   Save the incoming message to PostgreSQL, then fail to publish the
    queue event. The request is stored but may never be processed.
-   Publish the queue event, then fail to commit the database
    transaction. A worker may receive an event for data that was not
    committed.

The outbox pattern writes the business record and the event record in
the **same database transaction**:

``` sql
BEGIN;

INSERT INTO incoming_messages (
    message_id,
    thread_id,
    content
)
VALUES (
    :message_id,
    :thread_id,
    :content
);

INSERT INTO outbox_events (
    event_id,
    aggregate_id,
    event_type,
    payload
)
VALUES (
    :event_id,
    :thread_id,
    'MESSAGE_RECEIVED',
    :payload
);

COMMIT;
```

A separate publisher reads pending outbox records and publishes them to
the queue. If publication fails, the event remains available for a later
attempt.

The publisher can publish the same event more than once. For example,
publication may succeed but the publisher may crash before marking the
outbox row as published. Therefore, consumers must be idempotent.

### 6.3 How do we preserve per-thread ordering?

Use `thread_id` as the queue's partitioning or grouping key.

Examples:

-   **Kafka:** use `thread_id` as the partition key. Messages for the
    same key are routed to the same partition, preserving partition
    order. Consumer-side asynchronous processing must not reintroduce
    overlapping or out-of-order execution for that key.
-   **Amazon SQS FIFO:** use `thread_id` as the `MessageGroupId`.
    Messages in a group are processed in order, subject to the
    consumer's handling and acknowledgement design.

A queue does not magically guarantee correct workflow ordering if the
consumer starts concurrent tasks for the same thread. The worker design
must preserve the intended sequential execution.

### 6.4 At-least-once delivery and idempotency

A practical distributed messaging design should expect duplicate
delivery.

Example:

1.  A worker receives message M1.
2.  The workflow processes M1.
3.  The checkpoint is saved.
4.  The worker crashes before acknowledging M1.
5.  The queue redelivers M1.

The second delivery must not cause an unsafe duplicate state transition
or repeat external side effects.

A message-processing record can help:

``` sql
CREATE TABLE processed_messages (
    message_id UUID PRIMARY KEY,
    thread_id TEXT NOT NULL,
    processed_at TIMESTAMPTZ NOT NULL
);
```

The consumer uses a stable message ID to identify duplicate deliveries.
The idempotency record and relevant database state changes need a
carefully designed transaction boundary; merely checking the table and
later inserting into it in separate uncoordinated operations can itself
race.

For external side effects (for example, sending an email or initiating a
payment), use the external service's idempotency mechanism where
available, or a durable effect/outbox workflow. A local database record
alone cannot guarantee exactly-once execution at an unrelated external
service.

------------------------------------------------------------------------

## 7. Question 14 -- Worker crash after checkpoint save but before queue acknowledgement

**Scenario:**

1.  Worker A receives queue message M1.
2.  Worker A starts a LangGraph workflow.
3.  LangGraph reads the latest PostgreSQL checkpoint.
4.  The LLM generates a response.
5.  LangGraph saves the updated checkpoint.
6.  Worker A crashes before acknowledging M1.
7.  The queue redelivers M1 to Worker B.

**Questions to resolve:**

1.  Should Worker B start the workflow from the beginning or resume from
    the latest checkpoint?
2.  How should Worker B determine whether M1 has already been processed?
3.  How can the design prevent duplicate LLM calls or duplicate external
    side effects?

**Status: To complete in the next discussion.**

Key distinction to explore: a durable LangGraph checkpoint records
workflow state and progress, while a queue acknowledgement records
message-delivery progress. They are separate systems and need an
explicit recovery and idempotency protocol.

------------------------------------------------------------------------

## 8. Remaining production system-design discussion

These sections are planned and will be completed after the corresponding
questions and explanations have been discussed.

### 8.1 Checkpoint consistency and recovery

**To complete:** Recovery boundaries, interrupted graph execution,
replay versus resume, checkpoint/message correlation, partial side
effects, retry policies and consistency across queue and checkpoint
stores.

### 8.2 Horizontal scaling and per-thread coordination

**To complete:** Worker scaling, partition assignment/rebalancing, hot
threads, backpressure, ordering guarantees, worker crashes and
operational trade-offs between queue-based coordination and distributed
locks.

### 8.3 Short-term and long-term memory lifecycle

**To complete:** LangGraph state/checkpointing as short-term
conversational or workflow state; durable long-term memory and
retrieval; memory creation, updates, provenance, relevance, access
control and lifecycle. RAG can support memory retrieval but is not
itself synonymous with memory.

### 8.4 Retention, archival and account deletion

**To complete:** Checkpoint and message retention, archival policies,
deletion propagation across checkpoints, long-term memory, vector
indexes, logs and backups, and how to verify deletion in accordance with
the system's retention obligations.

------------------------------------------------------------------------

## 9. Interview preparation

The final interview-preparation section will consolidate the discussion
into concise answers suitable for Senior/Principal Software Engineer
interviews.

Topics to cover:

-   Explain checkpointing and persistence in LangGraph.
-   Explain the difference between current state and state history.
-   Explain PostgreSQL isolation and lost updates.
-   Explain why database transactions do not automatically protect a
    multi-step workflow.
-   Compare optimistic concurrency, row locks, distributed locks and
    queues.
-   Explain leases and fencing tokens.
-   Explain the Transactional Outbox Pattern and its
    duplicate-publication behaviour.
-   Explain queue ordering and idempotent consumers.
-   Explain recovery after a worker crash.
-   Explain short-term versus long-term agent memory and its lifecycle.

**Status: To complete after the remaining discussion.**

------------------------------------------------------------------------

## 10. Final review checklist

-   [x] Understand, practise, implement and test checkpointing.
-   [x] Preserve the `get_state()` versus `get_state_history()`
    question.
-   [x] Preserve the compiled workflow return-type question.
-   [x] Discuss PostgreSQL transactions and `READ COMMITTED`.
-   [x] Discuss `SERIALIZABLE` and workflow boundaries.
-   [x] Discuss distributed locks, leases and fencing tokens.
-   [x] Select queue-based coordination as the preferred direction for
    further design.
-   [x] Discuss the Transactional Outbox Pattern.
-   [x] Discuss per-thread queue ordering and idempotency.
-   [ ] Complete worker-crash recovery and duplicate-processing design.
-   [ ] Complete remaining production system-design questions.
-   [ ] Complete interview preparation.
-   [ ] Review and finalise this document.

------------------------------------------------------------------------

## 11. Design principles to retain

1.  A database transaction is not the same thing as an entire workflow
    execution.
2.  `SERIALIZABLE` protects database transaction consistency; it does
    not automatically coordinate external calls between transactions.
3.  Per-thread coordination is important when multiple requests can
    update the same conversation.
4.  Leases help recover from crashed lock holders, but fencing is needed
    to protect against stale owners.
5.  A queue can provide durable buffering and per-key ordering, but
    consumer concurrency must preserve that ordering.
6.  The Transactional Outbox Pattern makes the database write and event
    creation atomic; it does not eliminate duplicate publication.
7.  At-least-once delivery requires idempotent consumers and careful
    handling of external side effects.
8.  Checkpoint persistence and queue acknowledgement are separate
    progress markers. Recovery must reconcile them explicitly.
9.  Short-term workflow state and long-term agent memory have different
    purposes and lifecycle requirements.
