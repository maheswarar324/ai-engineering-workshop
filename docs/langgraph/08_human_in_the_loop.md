# LangGraph – Human-in-the-Loop

**Workshop:** AI Engineering Workshop  
**Topic:** 8 – Human-in-the-Loop  
**Environment:** Python 3.13 · LangGraph 1.3.6  
**Status:** Understand, Practise, Implement, Test and Explain completed

This document consolidates the learning from Topic 8, including the implementation concepts, production considerations and Stage 5 explanation questions. The detailed Question 12 system-design exercise is maintained separately in `08_human_in_the_loop_architecture_design.md`.

---

## 1. Learning objectives

By completing this topic, you should be able to:

- Explain why an agentic workflow sometimes needs human intervention.
- Use `interrupt()` to pause a graph and collect an external decision.
- Resume an interrupted graph using `Command(resume=...)`.
- Explain the interaction between interrupts, checkpoints and `thread_id`.
- Implement approval and rejection paths.
- Account for node re-execution when an interrupted graph resumes.
- Design safe approval flows with validation, authorisation and auditability.
- Reason about retries, idempotency, persistence and distributed execution.

## 2. Key concepts and terminology

| Term | Meaning |
|---|---|
| Human-in-the-loop (HITL) | A workflow design in which a human supplies a decision, review or correction at a defined point. |
| `interrupt()` | Pauses graph execution and exposes a value that an external application can present for human input. |
| `Command(resume=...)` | Supplies the resume value used to continue an interrupted execution. |
| Checkpointer | Persists graph state so an execution can be resumed later. |
| `thread_id` | Identifies the logical graph execution/thread whose checkpoint is loaded and updated. |
| Interrupt payload | The data supplied to `interrupt()` to explain what decision or input is required. |
| Resume value | The value supplied by the caller when resuming the interrupted graph. |
| Conditional edge | Routes execution according to the decision recorded in graph state. |
| Idempotency key | A stable identifier used by a service to recognise retries of the same business operation. |
| Fencing token | A monotonically increasing ownership token used to reject writes from stale workers. |

## 3. Why human-in-the-loop is needed

An autonomous agent should not make every decision without oversight. Human intervention is appropriate when an action is sensitive, expensive, irreversible, legally significant or uncertain.

Examples include:

- Approving a high-value payment.
- Confirming a purchase or cancellation.
- Reviewing an externally visible communication.
- Accepting a proposed change to production infrastructure.
- Resolving an ambiguous or low-confidence result.

The workflow should pause at a deliberate decision boundary. The human decision becomes an explicit input to the workflow rather than an informal side-channel interaction.

## 4. Interrupt and resume lifecycle

A typical HITL lifecycle is:

```text
Start workflow
     |
Perform automated work
     |
Approval required?
     |
     v
interrupt(approval_request)
     |
Persist checkpoint and pause
     |
Human reviews request
     |
Application resumes same thread
using Command(resume=decision)
     |
Interrupted node continues
     |
Validate and record decision
     |
Conditional routing
   /       \
Approve   Reject
  |         |
Continue   Stop / reject
  \         /
    Final state
```

The application request that originally started the workflow does not need to remain open while a person considers the request. The graph can remain paused while the application handles other work. A later request resumes the same logical thread.

### 4.1 Why use `interrupt()` instead of a blocking approval function?

A blocking function such as `get_human_approval()` would keep the worker occupied while waiting. Human decisions may take minutes, hours or days.

`interrupt()` allows the graph to pause, persist its state and release the worker. The application can notify an approver and resume the workflow when a decision arrives. This separates the workflow lifecycle from the lifetime of an HTTP request or worker process.

### 4.2 What happens when an interrupted node resumes?

The node containing `interrupt()` is re-executed from its beginning when the graph resumes. Execution reaches the interrupt call again, and LangGraph supplies the resume value at that point.

This has an important consequence: code before `interrupt()` may run again. Do not place non-idempotent side effects before the interrupt unless they are protected against duplicate execution. Keep pre-interrupt work deterministic where possible, or make external operations idempotent.

## 5. Checkpointing and thread identity

An interrupt is useful only when the application can identify and recover the paused execution.

- Compile the graph with a checkpointer.
- Invoke it with a stable `thread_id` in the configurable execution context.
- When resuming, use the same `thread_id`.
- Pass the human decision through `Command(resume=...)`.
- Ensure the checkpointer is durable in production; an in-memory saver is suitable for a local demonstration, not process-independent recovery.

A different `thread_id` identifies a different logical execution. It will not resume the original paused workflow.

## 6. Approval and rejection design

The human decision should be represented explicitly in state and should drive a clear routing decision.

A robust approval flow should:

1. Present the approver with the relevant business context.
2. Authenticate the person submitting the decision.
3. Authorise that person for the requested operation.
4. Validate the decision and any accompanying comments.
5. Record the decision, actor and timestamp.
6. Route to the approval or rejection path.
7. Prevent duplicate or conflicting decisions.

The graph coordinates the workflow. In a production system, an approval service or application boundary should own authentication, authorisation and the authoritative approval record.

Approval and rejection should both be first-class outcomes. A rejection must not accidentally fall through to the success path.

## 7. Production considerations

### 7.1 Idempotency and node re-execution

Because an interrupted node starts again from its beginning, side effects must be considered carefully. For example, a payment operation must not be charged twice if the workflow is retried after a crash.

Use a stable business-operation idempotency key, such as `payment-order-12345`, and enforce it at the payment service. The service should return the original result when it receives a duplicate request with the same key.

`thread_id` identifies the workflow execution; it is not automatically a suitable idempotency key for every business operation. Each independently retryable operation should have its own stable key.

### 7.2 Recovering an uncertain external operation

Consider a payment that succeeds externally, followed by a failure to persist the result in the workflow checkpoint.

On recovery, query the payment service using the same idempotency key:

- `PENDING`: wait or poll with bounded backoff; do not submit a new payment.
- `SUCCEEDED`: record the known result and continue the workflow.
- `FAILED`: apply the defined business retry or failure policy.

The payment service is the source of truth for payment status. LangGraph checkpointing alone cannot guarantee exactly-once execution of an external side effect.

### 7.3 Approval expiry and escalation

A human may never respond. Production workflows therefore need explicit deadlines and policies:

- Expire an approval request after its deadline.
- Escalate to another authorised approver where appropriate.
- Route expired requests to a defined business outcome.
- Make expiry and escalation visible in the audit history.

A workflow should not remain suspended indefinitely without operational visibility.

### 7.4 Security and auditability

Never trust a resume payload merely because it arrives through the application. Verify the caller's identity and authority, validate that the approval is still pending, and associate the decision with the authenticated actor.

Persist an audit record containing the request, decision, actor, timestamp and relevant comments. Protect sensitive data in interrupt payloads and logs.

### 7.5 Workflow versioning

Long-running workflows may remain paused while application code is deployed several times. Treat workflow definitions and persisted state schemas as versioned contracts.

A safe retirement process should identify incomplete executions using the older version before removing support. Retain the legacy implementation while required, migrate state where this is safe and well-defined, or explicitly terminate the workflow with appropriate business-side reconciliation. Do not assume that deploying new code makes old checkpoints compatible automatically.

### 7.6 Distributed workers and stale execution

Multiple workers may process different workflow threads concurrently, but the same thread must not be updated by competing executions without coordination.

A production design can use per-thread leases and monotonically increasing fencing tokens. If Worker A owns token `101` and Worker B later acquires token `102`, persistence must reject writes from A. The persistence boundary must enforce token ordering; merely generating tokens does not provide protection.

---

## 8. Practical implementation

The Topic 8 workshop implementation is deliberately focused on the mechanics of interrupt/resume and approval routing.

**Implementation files**

- `src/ai_engineering_workshop/langgraph/human_in_the_loop.py`
- `examples/langgraph/human_in_the_loop_demo.py`
- `tests/unit/langgraph/test_human_in_the_loop.py`

**Implementation characteristics**

- Uses `interrupt()` to request human approval.
- Uses a checkpointer to retain the interrupted execution.
- Demonstrates resumption with `Command(resume=...)`.
- Uses approval/rejection outcomes to control the workflow path.
- Uses `InMemorySaver` for the local teaching example.

The in-memory checkpointer keeps the exercise self-contained. A production deployment that must survive process restarts or run across multiple workers needs a durable shared checkpointer and appropriate execution coordination.

## 9. Testing and verification

The completed implementation was verified with the following results:

| Check | Result |
|---|---:|
| Targeted HITL tests | 4 passed |
| Full LangGraph test suite | 31 passed |
| Ruff lint (`uv run ruff check .`) | Passed |
| Ruff format check (`uv run ruff format --check .`) | 85 files already formatted |

The tests focus on the essential workflow behaviours: interruption, resumption and the resulting approval/rejection outcomes. They are pragmatic tests of the implemented exercise, not a claim that distributed production concerns such as durable multi-worker recovery have been implemented by the in-memory demo.

## 10. Technical interview preparation – Stage 5 Explain

The following questions consolidate the core explanations and production scenarios discussed during Stage 5.

### Q1. Why use `interrupt()` instead of a blocking function that waits for human approval?

A blocking function occupies a worker while waiting. Human decisions may take hours or days, so this wastes resources and couples the worker/request lifecycle to the human response time.

`interrupt()` pauses graph execution and allows the state to be checkpointed. The application can notify the approver and resume the same workflow later with `Command(resume=...)`. This makes the interaction asynchronous and recoverable.

### Q2. Does a resumed workflow continue on the next line, or does the interrupted node execute again?

The interrupted node is re-executed from its beginning. When execution reaches the `interrupt()` call again, LangGraph provides the resume value.

This matters because statements before the interrupt can run more than once. Any side effects in that section must be safe to repeat, or moved behind an appropriate idempotency boundary.

### Q3. Why does an interrupted workflow need a checkpointer and a stable `thread_id`?

The checkpointer stores the graph state required to recover the paused execution. The `thread_id` identifies which logical execution owns that state.

The resume request must use the same thread identity so LangGraph can load the correct checkpoint. Without persistence, a process restart can lose the in-memory execution state; without the correct thread identity, the application may start or resume a different execution.

### Q4. How should an application deliver a human decision back to the graph?

The application should receive the decision through an authenticated endpoint or approval service, validate the caller's authority and the pending approval, then resume the graph using the same thread configuration and `Command(resume=decision)`.

The resume value should be validated as structured business input. The graph should then record the decision in state and route explicitly to the approval or rejection path. The application should not allow arbitrary callers to submit resume values.

### Q5. How do you prevent a payment from being executed twice if the external payment succeeds but checkpoint persistence fails?

Use a stable business-operation idempotency key, for example `payment-order-12345`, and enforce it durably at the payment service. If the workflow retries the same operation with the same key, the payment service returns the original result rather than creating another charge.

The `thread_id` identifies the workflow; the payment operation needs its own key. This protects against the failure window where the external payment succeeds but the workflow has not yet recorded that success.

### Q6. How should the workflow recover when it does not know whether a payment succeeded?

Query the payment service using the same idempotency key. If the status is `PENDING`, wait or poll with bounded backoff and do not submit another payment. If it is `SUCCEEDED`, record the result and continue. If it is `FAILED`, apply the business retry or failure policy.

The external payment service is authoritative for payment status. A checkpoint cannot independently establish whether an external side effect occurred.

### Q7. What should happen if an approver never responds?

The approval request should have a deadline and an explicit expiry policy. Depending on the business process, the system may escalate to another authorised approver, expire the request, reject it or route it for manual intervention.

The expiry decision should be durable and auditable. Operational monitoring should identify workflows waiting beyond their expected approval window.

### Q8. How do you prevent duplicate or unauthorised approval decisions?

Authenticate the approver and verify that they are authorised for the specific request. Persist the decision transactionally with the actor, timestamp and outcome. Enforce a state transition that only allows a pending approval to be decided once.

Use a unique approval identifier and idempotent request handling so duplicate submissions return the existing decision rather than creating a second one. The approval record, not an untrusted client payload, is the authoritative decision.

### Q9. What are the main production risks when a workflow is interrupted and later resumed?

The key risks include node re-execution, duplicate external side effects, lost or incompatible checkpoints, duplicate approval submissions, unauthorised resume requests, indefinite waits, and competing workers updating the same thread.

Mitigations include durable checkpointing, stable thread identity, idempotency keys enforced by external services, authenticated approval handling, deadlines and escalation, workflow versioning, and per-thread concurrency control.

### Q10. How would you safely deploy a new workflow version while older workflows are still interrupted?

Treat workflow definitions and state schemas as versioned contracts, similar to APIs. New executions can use the new version, while existing interrupted executions continue on a compatible version.

Before retiring an older version, identify whether any pending or incomplete executions still depend on it. Retain the old implementation, migrate persisted state where safe, or explicitly terminate the old workflow with business-side reconciliation. A version registry and lifecycle policy make this manageable.

### Q11. How would you prevent two workers from corrupting the same workflow while allowing different workflows to run concurrently?

Use per-thread execution ownership rather than a global lock. A worker acquires a lease for the target thread; other workers may process different thread IDs concurrently.

Leases allow recovery when a worker crashes. Fencing tokens protect against an old worker that resumes after its lease has expired. For example, if Worker A has token `101` and Worker B acquires token `102`, the persistence layer must reject A's stale writes. The database or protected persistence boundary must enforce the latest token.

### Q12. How would you design an end-to-end production order-approval platform using LangGraph?

This is the extended system-design exercise covering workflow orchestration, PostgreSQL persistence, human approval, distributed execution, external integrations and production operations.

**See the companion document:** `08_human_in_the_loop_architecture_design.md`

That document contains the six architecture subquestions (12.1–12.6), diagrams, failure scenarios, reliability considerations and a consolidated Senior/Principal Engineer interview answer.

---

## 11. Scope boundaries and limitations

The workshop implementation demonstrates the core LangGraph interrupt/resume mechanism and approval/rejection routing.

The following are production design considerations discussed during the topic, not capabilities claimed by the local demo:

- Durable PostgreSQL checkpointing.
- A separate approval service and authenticated approval API.
- Multi-worker execution leases and fencing-token enforcement.
- Payment-service idempotency and reconciliation.
- Transactional outbox/inbox processing.
- Workflow-version migration and lifecycle management.
- Production monitoring, alerting and operational escalation.

The example uses `InMemorySaver`; it should not be mistaken for a production persistence or distributed coordination strategy.

## 12. Key takeaways

- Human-in-the-loop introduces an explicit human decision into a workflow.
- `interrupt()` pauses execution without requiring a worker to block while waiting.
- `Command(resume=...)` supplies the value needed to resume the interrupted execution.
- The interrupted node starts again from its beginning, so pre-interrupt side effects require care.
- A checkpointer and the same `thread_id` are essential for resuming the intended execution.
- Approval decisions require authentication, authorisation, validation and auditability.
- Idempotency must be enforced at the external system that owns the side effect.
- Long-running workflows need expiry, escalation and versioning policies.
- Distributed execution needs per-thread coordination and stale-worker protection.
- LangGraph orchestrates the workflow; business services remain authoritative for approvals and external operations.

**Topic 8 – Human-in-the-Loop: Understand, Practise, Implement, Test and Explain completed.**
