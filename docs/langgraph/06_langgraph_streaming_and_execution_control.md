# LangGraph – Streaming and Execution Control

## 1. Overview

Streaming and execution control are important capabilities in LangGraph that allow applications to observe workflow progress, control execution paths dynamically and distribute work across multiple processing tasks.

Unlike a standard graph invocation using `invoke()`, streaming allows applications to receive intermediate execution information as the workflow progresses.

LangGraph provides several mechanisms to support this:

- `stream()` for synchronous streaming.
- `astream()` for asynchronous streaming.
- Streaming modes for controlling the information returned during execution.
- `Command` for combining state updates with execution routing.
- `Send` for dynamically dispatching tasks to graph nodes.
- Execution configuration for controlling workflow execution behaviour.

These capabilities are particularly useful when building agentic applications that require dynamic execution, parallel processing and visibility into intermediate results.

This topic covers the concepts through focused exercises and an integrated workflow implementation.

## 2. Introduction to the Core Concepts

### 2.1 Graph Invocation and Streaming

LangGraph supports different approaches to executing a compiled graph.

**Standard invocation**

```python
result = workflow.invoke(initial_state)
```

The graph executes and returns its final state after execution completes.

**Streaming invocation**

```python
for update in workflow.stream(initial_state):
    print(update)
```

The graph exposes intermediate execution information as nodes execute.

This allows applications to observe workflow progress rather than waiting for the entire graph to finish.

### 2.2 Synchronous and Asynchronous Streaming

LangGraph provides two primary streaming interfaces.

| Method | Description |
|---|---|
| `stream()` | Synchronously streams graph execution events. |
| `astream()` | Asynchronously streams graph execution events. |

Synchronous streaming:

```python
for event in workflow.stream(initial_state):
    print(event)
```

Asynchronous streaming:

```python
async for event in workflow.astream(initial_state):
    print(event)
```

`astream()` is useful when integrating graph execution into asynchronous applications where other operations need to remain non-blocking.

The choice depends on the execution model of the application.

### 2.3 Streaming Modes

LangGraph supports different streaming modes that determine what information is exposed.

| Mode | Description |
|---|---|
| `updates` | Returns state updates produced by individual nodes. |
| `values` | Returns the complete graph state after each execution step. |
| `messages` | Streams LLM message chunks and associated metadata. |

**Updates mode**

```python
for update in workflow.stream(
    initial_state,
    stream_mode="updates",
):
    print(update)
```

This mode is useful for observing which nodes execute and what state changes they produce.

**Values mode**

```python
for state in workflow.stream(
    initial_state,
    stream_mode="values",
):
    print(state)
```

This exposes the complete graph state after each step.

**Messages mode**

```python
for message, metadata in workflow.stream(
    initial_state,
    stream_mode="messages",
):
    print(message)
```

This is particularly useful when streaming LLM-generated responses.

The important distinction is that `updates` exposes changes, whereas `values` exposes the accumulated state.

### 2.4 Command

`Command` combines state updates and execution routing into a single return value from a graph node.

It is useful when a node needs to update the graph state and determine the next execution destination.

Example:

```python
from langgraph.types import Command


def process_request(state):
    return Command(
        update={
            "status": "validated",
        },
        goto="process_data",
    )
```

The two important arguments are:

| Argument | Purpose |
|---|---|
| `update` | Updates the graph state. |
| `goto` | Specifies the next node to execute. |

Without `Command`, state updates and routing can be implemented separately using node return values and conditional edges.

`Command` provides a convenient way to combine these operations when the routing decision belongs to the node itself.

### 2.5 Send

`Send` supports dynamic task dispatch in LangGraph.

It allows a graph node to send different state payloads to another node dynamically.

This is useful when the number of processing tasks depends on the input rather than being known when the graph is defined.

Example:

```python
from langgraph.types import Send


def dispatch_tasks(state):
    return [
        Send(
            "process_document",
            {"document": document},
        )
        for document in state["documents"]
    ]
```

In this example, the `process_document` node receives separate state payloads for individual documents.

This allows the graph to distribute work across multiple executions of the same node.

### 2.6 State Reducers and Parallel Results

When multiple tasks update the same graph state field, a reducer determines how the updates are combined.

For example:

```python
from typing import Annotated
import operator


class WorkflowState(TypedDict):
    results: Annotated[list[str], operator.add]
```

The `operator.add` reducer combines list updates rather than allowing each update to replace the previous result.

This is particularly important when using `Send` to dispatch multiple processing tasks.

Without an appropriate reducer, parallel worker updates may not be aggregated as intended.

### 2.7 Execution Configuration

LangGraph supports execution configuration through the `config` argument.

Example:

```python
result = workflow.invoke(
    initial_state,
    config={
        "configurable": {
            "thread_id": "workflow-001",
        },
        "recursion_limit": 25,
    },
)
```

Important configuration options include:

| Configuration | Purpose |
|---|---|
| `thread_id` | Identifies a workflow thread, particularly when checkpointing is configured. |
| `recursion_limit` | Limits the number of graph supersteps during execution. |
| `callbacks` | Allows integrations to observe execution events. |
| `configurable` | Provides configuration values to graph execution and configurable components. |
| `checkpointer` | Configures persistence through a compiled graph's checkpointer, rather than being an ordinary configurable value. |

Configuration options support execution management, observability and persistence.

A `thread_id` alone does not provide persistence. A checkpointer must also be configured.

## 3. Streaming and Dynamic Execution Models

### 3.1 Standard Graph Execution

A conventional workflow follows a predefined execution path.

```text
START
  |
  v
validate_input
  |
  v
process_data
  |
  v
generate_report
  |
  v
 END
```

Execution proceeds through the configured nodes.

### 3.2 Streaming Execution

Streaming provides visibility into intermediate execution steps.

```text
START
  |
  v
validate_input
  |
  |---- Stream update
  |
  v
process_data
  |
  |---- Stream update
  |
  v
generate_report
  |
  |---- Stream update
  |
  v
 END
```

Streaming does not change the underlying graph structure. It changes how execution information is exposed to the caller.

### 3.3 Dynamic Routing with Command

`Command` allows a node to determine the next execution destination while updating state.

```text
             START
               |
               v
        validate_request
               |
               v
          Command
               |
        +------+------+
        |             |
        v             v
   process_data    handle_error
        |             |
        +------+------+
               |
               v
              END
```

The routing decision is returned by the node through `Command`.

### 3.4 Dynamic Task Dispatch with Send

`Send` allows one graph node to dispatch multiple processing tasks.

```text
              START
                |
                v
          prepare_tasks
                |
                v
          dispatch_tasks
                |
        +-------+-------+
        |       |       |
        v       v       v
      Task A  Task B  Task C
        |       |       |
        v       v       v
      Worker  Worker  Worker
        |       |       |
        +-------+-------+
                |
                v
        Aggregate Results
                |
                v
               END
```

Each worker receives its own task-specific state.

The results are combined through the configured reducer.

This approach is useful when processing independent inputs.

## 4. Key Mechanisms in LangGraph

The main mechanisms introduced in this topic serve different responsibilities.

| Mechanism | Responsibility |
|---|---|
| `stream()` | Exposes synchronous execution updates. |
| `astream()` | Exposes asynchronous execution updates. |
| `stream_mode` | Determines which execution information is returned. |
| `Command` | Combines state updates and routing. |
| `Send` | Dynamically dispatches tasks to nodes. |
| State reducers | Combine updates from multiple executions. |
| Execution configuration | Controls aspects of graph execution. |

These mechanisms can be combined within a single workflow.

For example, an application can use `Command` to determine the next processing stage, `Send` to distribute independent tasks and `stream()` to expose progress to the caller.

The important architectural distinction is that:

- Streaming provides execution visibility.
- Command provides execution control.
- Send provides dynamic task dispatch.
- Reducers manage state updates from multiple executions.

## 5. Node Registration and Graph Configuration

### 5.1 State Definition

The integrated workshop workflow uses a shared graph state to maintain the request, processing information, intermediate results and final report.

The state is passed between graph nodes.

The implementation uses `TypedDict` to define the state structure and `Annotated` with a reducer where multiple worker updates need to be aggregated.

The reducer is particularly important for the results produced through dynamic task dispatch.

### 5.2 Node Registration

The integrated workflow separates processing responsibilities into individual nodes.

The main processing responsibilities include:

- Request validation.
- CSV processing.
- Trend analysis.
- Comparison.
- Report generation.

Each node performs a specific operation and returns the appropriate state updates.

### 5.3 Command-Based Routing

`Command` is used to combine state updates with routing decisions.

The node can update the processing state and direct execution towards the appropriate next stage.

This avoids separating the state update and routing decision when both belong to the same operation.

### 5.4 Send-Based Dispatch

The workflow uses `Send` to distribute independent processing tasks.

Instead of creating a separate node for every input, the workflow dynamically dispatches tasks to the relevant processing node.

Each dispatched task receives its own payload.

### 5.5 Result Aggregation

The dispatched workers return their processing results.

The configured reducer aggregates these updates into the shared graph state.

This allows subsequent nodes to access the combined results without requiring the dispatching node to manage each worker individually.

### 5.6 Graph Compilation

After registering the nodes and configuring the execution paths, the workflow is compiled.

The compiled graph can then be invoked or streamed.

The integrated implementation demonstrates how `Command`, `Send` and streaming can work together within a single graph.

## 6. Workflow Execution and Behaviour

### 6.1 Integrated Workflow Execution

The integrated implementation brings together the concepts introduced throughout Topic 6.

Its execution follows this general sequence:

1. Receive the initial workflow state.
2. Validate the request.
3. Prepare the required processing tasks.
4. Use `Command` to update state and determine the next execution stage.
5. Use `Send` to dynamically dispatch processing tasks.
6. Execute the dispatched workers.
7. Aggregate worker results through the configured reducer.
8. Continue with the remaining processing stages.
9. Generate the final report.
10. Expose intermediate execution updates through streaming.

This demonstrates how graph execution can be controlled dynamically while maintaining visibility into workflow progress.

### 6.2 Streaming the Integrated Workflow

The integrated workflow uses:

```python
workflow.stream(
    initial_state,
    stream_mode="updates",
)
```

The caller receives node-level state updates as the graph executes.

This makes it possible to observe the workflow without waiting for the final state.

### 6.3 Dynamic Dispatch Behaviour

The `Send` mechanism allows the workflow to dispatch multiple independent tasks.

The individual worker executions can proceed independently, subject to LangGraph's execution scheduling.

Their updates are aggregated through the configured reducer.

The order in which parallel worker results are observed should not be treated as a guaranteed business ordering.

Applications that require a specific presentation order should explicitly sort or otherwise order the aggregated results.

### 6.4 Execution Configuration Considerations

Execution configuration becomes particularly important as workflows become more complex.

For example:

- Recursion limits provide an additional safeguard against excessive graph execution.
- Thread identifiers are important when checkpointing is introduced.
- Callbacks can provide execution observability.
- Asynchronous execution can support applications built around asynchronous processing.

These configuration capabilities should be selected according to the requirements of the application.

## 7. Practical Implementation Reference

### 7.1 Implementation Location

The Topic 6 implementation is organised within the existing LangGraph package.

```text
src/
└── ai_engineering_workshop/
    └── langgraph/
        ├── streaming.py
        ├── command.py
        ├── send.py
        └── streaming_execution.py
```

The individual modules demonstrate the concepts independently, while `streaming_execution.py` brings the main mechanisms together.

### 7.2 Individual Exercises

**Streaming – `streaming.py`**

Demonstrates graph streaming and observing intermediate execution information.

**Command – `command.py`**

Demonstrates combining state updates and routing through `Command`.

**Send – `send.py`**

Demonstrates dynamic task dispatch and aggregation of worker results using a reducer.

The individual exercises isolate the behaviour of each mechanism before combining them.

### 7.3 Integrated Implementation

**File:** `streaming_execution.py`

The integrated implementation demonstrates:

- Shared workflow state.
- Request validation and processing.
- Dynamic routing using `Command`.
- Dynamic task dispatch using `Send`.
- Multiple worker executions.
- Result aggregation using a reducer.
- Streaming graph updates.

This implementation demonstrates the interaction between the mechanisms rather than introducing unnecessary abstractions.

### 7.4 Demo

**File:** `examples/langgraph/streaming_execution_demo.py`

The demo executes the integrated workflow and displays its streaming updates.

The demonstrated execution includes three dispatched document-processing tasks.

The worker results are:

```text
Processed: Document A
Processed: Document B
Processed: Document C
```

The integrated workflow was runtime-verified, including dynamic dispatch, worker execution, reducer aggregation and streaming updates.

### 7.5 Important Implementation Considerations

- Use `stream()` when synchronous streaming is appropriate.
- Use `astream()` when the application requires asynchronous graph execution.
- Select the streaming mode according to the information the caller needs.
- Use `Command` when a node needs to combine state updates and routing.
- Use `Send` when the number of tasks is determined dynamically.
- Configure reducers appropriately when multiple workers update shared state.
- Do not assume a guaranteed execution order for independent parallel tasks.
- Keep individual node responsibilities focused.
- Treat recursion limits and application-level termination conditions as separate concerns.
- Do not assume that streaming automatically provides persistence.

## 8. Testing and Results

### 8.1 Test Location

```text
tests/
└── unit/
    └── langgraph/
        └── test_streaming_execution.py
```

### 8.2 Test Coverage

The integrated workflow tests focus on the important behaviours.

| Test scenario | Purpose |
|---|---|
| Successful workflow execution | Verifies that the integrated graph completes successfully. |
| Dynamic task dispatch | Verifies that all three documents are processed. |
| Result aggregation | Verifies that worker results are combined correctly. |
| Streaming updates | Verifies that execution updates are exposed through streaming. |

### 8.3 Testing Strategy

The tests focus on observable workflow behaviour.

They verify that:

- The graph executes successfully.
- All expected processing tasks are dispatched.
- Worker outputs are aggregated.
- Streaming exposes the expected execution updates.

The intention is to validate the important orchestration behaviour without unnecessarily testing LangGraph's internal implementation.

### 8.4 Execution Verification

The integrated workflow was runtime-verified.

The verification covered:

- Command-based routing.
- Send-based dispatch.
- Three worker executions.
- Reducer-based result aggregation.
- Streaming execution updates.
- Final workflow state.

The individual streaming, Command and Send exercises were also runtime-verified.

## 9. Key Concepts and Technical Interview Preparation

### 9.1 Key Concepts

| Concept | Important Point |
|---|---|
| `stream()` | Synchronous graph streaming. |
| `astream()` | Asynchronous graph streaming. |
| `updates` | Exposes individual node updates. |
| `values` | Exposes the accumulated graph state. |
| `messages` | Exposes LLM message chunks and metadata. |
| `Command` | Combines state updates and routing. |
| `Send` | Dynamically dispatches tasks to graph nodes. |
| Reducer | Combines multiple state updates. |
| Parallel execution | Allows independent tasks to execute within the graph. |
| Execution configuration | Controls execution-related settings. |
| `thread_id` | Identifies a workflow thread when used with persistence. |
| `recursion_limit` | Limits graph supersteps. |

### 9.2 Technical Interview Questions

**Q1. What is the difference between `invoke()` and `stream()` in LangGraph?**

`invoke()` executes a graph and returns its final state after execution completes.

`stream()` exposes intermediate execution information as the graph progresses.

Streaming is useful when an application needs visibility into execution progress or intermediate results.

**Q2. What is the difference between `stream()` and `astream()`?**

`stream()` provides synchronous streaming, whereas `astream()` provides asynchronous streaming.

`astream()` is particularly useful when integrating LangGraph into asynchronous applications where blocking the execution flow should be avoided.

**Q3. What is the difference between `updates` and `values` streaming modes?**

`updates` exposes the state updates produced by individual nodes.

`values` exposes the complete accumulated graph state after each execution step.

Updates are useful for observing individual node behaviour, whereas values are useful when the caller needs the complete state.

**Q4. What is the purpose of Command in LangGraph?**

`Command` combines state updates and execution routing.

A node can return a `Command` containing an `update` and a `goto` destination.

This is useful when the node itself determines both the information to update and the next execution destination.

**Q5. What is Send in LangGraph?**

`Send` provides a mechanism for dynamically dispatching tasks to graph nodes.

It allows a node to create multiple execution tasks with different state payloads.

This is particularly useful when processing collections of inputs where the number of tasks is determined at runtime.

**Q6. How does LangGraph handle results from multiple Send executions?**

A state reducer determines how updates from multiple executions are combined.

For example, `operator.add` can combine list updates into a single aggregated list.

The reducer allows independent workers to contribute results to shared workflow state.

**Q7. Does using Send automatically guarantee parallel execution?**

`Send` enables dynamic task dispatch and fan-out execution within the graph.

The graph runtime manages execution scheduling.

However, applications should not assume a guaranteed completion or result ordering for independent tasks.

**Q8. When would you use Command instead of conditional edges?**

Conditional edges are useful when routing is defined separately from node processing.

`Command` is useful when a node needs to return a state update and determine the next execution destination together.

The choice depends on where the routing responsibility belongs.

**Q9. What is the purpose of recursion_limit?**

`recursion_limit` provides a runtime safeguard by limiting the number of graph supersteps.

It helps prevent workflows from executing indefinitely when graph routing creates repeated execution paths.

It is not a replacement for appropriate application-level termination conditions.

**Q10. Does thread_id automatically make a LangGraph workflow persistent?**

No.

A thread identifier identifies a workflow thread, but persistence requires a configured checkpointer.

The checkpointer stores workflow state so execution can be resumed or inspected where supported.

### 9.3 Practical Engineering Scenarios

| Scenario | LangGraph Mechanism |
|---|---|
| Displaying workflow progress | `stream()` |
| Asynchronous agent execution | `astream()` |
| Streaming LLM responses | `messages` mode |
| Dynamic processing decisions | `Command` |
| Processing multiple documents | `Send` |
| Parallel data processing | `Send` with reducers |
| Aggregating worker outputs | State reducers |
| Managing execution limits | `recursion_limit` |
| Resuming workflow execution | Checkpointing with thread identifiers |
| Monitoring execution | Streaming and callbacks |

## 10. Scope Boundaries and Limitations

This workshop implementation demonstrates the fundamental mechanics of streaming, execution control and dynamic task dispatch.

The following capabilities are outside the scope of the current integrated implementation:

- Production LLM-powered workflow execution.
- External API or database integrations.
- Persistent graph checkpointing.
- Human-in-the-loop approval.
- Distributed task execution infrastructure.
- Production monitoring and observability.
- Production error recovery and retry strategies.
- Production deployment and scaling.

The integrated workflow uses deterministic processing to isolate and demonstrate the LangGraph orchestration mechanisms.

The individual exercises and integrated implementation are learning examples, not a production-ready agent architecture.

These additional capabilities can be explored in subsequent topics where appropriate.

## 11. Key Takeaways

- `stream()` exposes intermediate graph execution information synchronously.
- `astream()` provides asynchronous graph streaming.
- Streaming modes determine which execution information is returned.
- `updates` exposes individual node updates.
- `values` exposes the accumulated graph state.
- `messages` supports streaming LLM message chunks and metadata.
- `Command` combines state updates and routing decisions.
- `Send` supports dynamic task dispatch.
- Reducers aggregate updates from multiple worker executions.
- Dynamic task dispatch is useful for processing independent inputs.
- Execution configuration supports workflow execution management.
- Streaming, routing and task dispatch address different responsibilities.
- These mechanisms can be combined to build more capable agentic workflows.

**Topic 6 – Streaming and Execution Control: Implementation, Testing, Explanation and Technical Interview Preparation completed.**