# LangGraph – Cycles and Iterative Workflows

## 1. Learning Objectives

By completing this topic, you should understand:

- What cyclic workflows are and how they differ from sequential workflows.
- How LangGraph supports cyclic execution through graph connections.
- How conditional edges control iterative execution and termination.
- How graph state is maintained across repeated node executions.
- How to implement termination conditions to prevent unbounded execution.
- How cyclic workflows support practical agentic applications.

## 2. Core Concepts and Terminology

### 2.1 What is a Cyclic Workflow?

A cyclic workflow is a graph execution pattern in which processing can return to a previously executed node rather than following only a forward sequence.

Unlike a traditional sequential workflow, a cyclic workflow supports repeated processing until a specified condition is satisfied.

For example, an answer-improvement workflow may:

1. Generate an initial answer.
2. Evaluate the answer.
3. Determine whether the answer meets the quality threshold.
4. Improve the answer if the threshold is not met.
5. Evaluate the improved answer again.
6. Terminate when the quality threshold is achieved or the maximum iteration limit is reached.

### 2.2 Key Terminology

| Term | Description |
|---|---|
| Cycle | A graph execution path that returns to a previously executed node. |
| Iteration | One repetition of a processing cycle or evaluation step. |
| Conditional edge | Determines the next execution destination based on the current state. |
| Termination condition | A condition that determines when graph execution should stop. |
| Maximum iterations | An application-level limit on repeated processing. |
| State | Shared workflow data maintained across node executions. |

### 2.3 Cyclic Execution

A cycle is created through graph connections between nodes.

LangGraph does not require a special cyclic node type. Cyclic behaviour emerges from the graph structure and routing logic.

## 3. Sequential vs Cyclic Workflows

### 3.1 Sequential Workflow

A sequential workflow follows a forward execution path.

Example:

```text
START
  |
  v
process_input
  |
  v
generate_answer
  |
  v
format_response
  |
  v
 END
```

Each node executes according to the defined graph connections.

### 3.2 Cyclic Workflow

A cyclic workflow allows execution to revisit earlier nodes.

Example:

```text
START
  |
  v
generate_answer
  |
  v
evaluate_answer
  |
  v
conditional_routing
  |
  +---- Quality satisfied ----> END
  |
  +---- Quality not satisfied
                |
                v
          improve_answer
                |
                +-----------> evaluate_answer
```

### 3.3 Key Differences

| Aspect | Sequential Workflow | Cyclic Workflow |
|---|---|---|
| Execution | Forward progression | Repeated execution possible |
| Node execution | Typically once per path | Nodes may execute repeatedly |
| Routing | Fixed or conditional | Conditional routing can create iteration |
| Termination | Reaches END | Reaches END when termination conditions are satisfied |
| Typical use | Data processing pipelines | Refinement and iterative processing |

## 4. Key Mechanisms in LangGraph

Three mechanisms work together to implement cyclic workflows.

### 4.1 Graph Nodes

Nodes perform the actual processing.

In the workshop implementation, three nodes are defined:

- `generate_answer`
- `evaluate_answer`
- `improve_answer`

Each node receives the current graph state and returns a partial state update.

### 4.2 Graph Edges

Edges establish execution transitions between nodes.

The important connection creating the cycle is:

```python
workflow.add_edge("improve_answer", "evaluate_answer")
```

This returns execution to the evaluation node after the answer has been improved.

### 4.3 Conditional Edges

Conditional edges determine whether the workflow should continue iterating or terminate.

The routing function evaluates the current quality score and iteration count.

It returns one of two destinations:

- `improve_answer`
- `end`

The graph maps these destinations to their corresponding nodes or LangGraph's `END`.

### 4.4 State Management Across Iterations

LangGraph maintains the graph state throughout execution.

Nodes can return partial updates rather than reconstructing the complete state.

For example:

```python
return {
    "quality_score": score,
    "iteration": iteration,
    "status": "evaluated",
}
```

Fields not included in the update remain available in the existing state.

This allows the workflow to maintain information such as the original question, current answer, quality score and iteration count across repeated executions.

## 5. Node Registration and Graph Configuration

The workshop implementation uses `StateGraph` with a `TypedDict` state definition.

### 5.1 State Definition

The `CyclesState` defines the information maintained throughout the workflow.

```python
class CyclesState(TypedDict):
    """State for the iterative answer-improvement workflow."""

    question: str
    answer: str
    quality_score: int
    iteration: int
    max_iterations: int
    status: str
```

| Field | Purpose |
|---|---|
| `question` | Original question being answered. |
| `answer` | Current answer being generated and improved. |
| `quality_score` | Quality score assigned during evaluation. |
| `iteration` | Number of evaluations performed. |
| `max_iterations` | Maximum permitted evaluation count. |
| `status` | Current workflow processing status. |

`TypedDict` provides static type information for the state structure. It does not perform runtime validation of the values.

### 5.2 Node Registration

The nodes are registered with the graph:

```python
workflow.add_node("generate_answer", generate_answer)
workflow.add_node("evaluate_answer", evaluate_answer)
workflow.add_node("improve_answer", improve_answer)
```

### 5.3 Edge Configuration

The workflow defines the initial execution path:

```python
workflow.add_edge(START, "generate_answer")

workflow.add_edge(
    "generate_answer",
    "evaluate_answer",
)
```

The conditional edge controls the next destination:

```python
workflow.add_conditional_edges(
    "evaluate_answer",
    route_after_evaluation,
    {
        "improve_answer": "improve_answer",
        "end": END,
    },
)
```

The cycle is established by:

```python
workflow.add_edge(
    "improve_answer",
    "evaluate_answer",
)
```

### 5.4 Graph Compilation

The graph is compiled and returned through the factory function:

```python
return workflow.compile()
```

Compilation produces the executable graph that can be invoked with an initial state.

## 6. Graph Execution Lifecycle

The workflow follows this lifecycle:

1. The graph receives the initial state.
2. `generate_answer` generates the initial answer.
3. `evaluate_answer` evaluates the current answer and increments the iteration counter.
4. `route_after_evaluation` evaluates the termination conditions.
5. If the quality threshold is achieved, execution terminates.
6. If the maximum iteration count is reached, execution terminates.
7. Otherwise, `improve_answer` improves the answer.
8. Execution returns to `evaluate_answer`.
9. The cycle continues until one of the termination conditions is satisfied.

### 6.1 Execution Example

The implementation uses deterministic quality scores:

```python
scores = [45, 65, 75, 85]
```

With a quality threshold of 80 and a maximum iteration count of 5, execution follows this pattern:

| Evaluation | Quality Score | Iteration | Routing Decision |
|---|---:|---:|---|
| 1 | 45 | 1 | Improve answer |
| 2 | 65 | 2 | Improve answer |
| 3 | 75 | 3 | Improve answer |
| 4 | 85 | 4 | Terminate |

The initial answer is generated once. Subsequent iterations improve and re-evaluate the existing answer.

### 6.2 Termination Conditions

The routing function implements two termination conditions:

**Quality threshold**

```python
if state["quality_score"] >= 80:
    return "end"
```

**Maximum iteration limit**

```python
if state["iteration"] >= state["max_iterations"]:
    return "end"
```

If neither condition is satisfied:

```python
return "improve_answer"
```

These conditions ensure that the workflow has an explicit application-level termination strategy.

## 7. Practical Implementation Reference

### 7.1 Implementation Location

```text
src/
└── ai_engineering_workshop/
    └── langgraph/
        └── cycles.py
```

### 7.2 Building the Workflow

The `build_cycles_workflow()` function:

1. Creates a `StateGraph` using `CyclesState`.
2. Registers the three processing nodes.
3. Defines the initial execution path.
4. Configures conditional routing.
5. Creates the backward edge to support cyclic execution.
6. Compiles and returns the workflow.

### 7.3 Invoking the Workflow

The workflow can be executed using:

```python
workflow = build_cycles_workflow()

initial_state = {
    "question": "What is LangGraph?",
    "answer": "",
    "quality_score": 0,
    "iteration": 0,
    "max_iterations": 5,
    "status": "pending",
}

result = workflow.invoke(initial_state)
```

The returned result contains the final graph state after execution terminates.

### 7.4 Important Implementation Considerations

- The evaluation counter is incremented inside `evaluate_answer`.
- The routing function determines whether execution continues or terminates.
- The improvement node returns execution to the evaluation node.
- State updates are partial and preserve fields not explicitly modified.
- Quality scores are deterministic for this workshop demonstration.
- The implementation does not use an LLM-powered evaluation or improvement process.

## 8. Testing and Results

### 8.1 Test Location

```text
tests/
└── unit/
    └── langgraph/
        └── test_cycles.py
```

### 8.2 Test Coverage

The implementation has three pragmatic tests.

| Test | Purpose |
|---|---|
| `test_cycles_workflow_terminates_when_quality_threshold_is_met` | Verifies termination when the quality score reaches the required threshold. |
| `test_cycles_workflow_terminates_at_maximum_iterations` | Verifies termination when the iteration limit is reached. |
| `test_route_after_evaluation` | Verifies conditional routing decisions. |

### 8.3 Actual Test Results

**Topic 5 tests**

```text
3 passed
```

**Complete LangGraph test suite**

```text
14 passed
```

**Ruff linting**

```text
All checks passed!
```

**Ruff formatting**

```text
83 files already formatted
```

### 8.4 Testing Summary

The tests verify:

- Successful cyclic execution.
- Termination when the quality threshold is achieved.
- Termination when the maximum iteration count is reached.
- Correct conditional routing decisions.

The tests focus on the essential workflow behaviours rather than excessive implementation-level testing.

## 9. Key Concepts and Technical Interview Preparation

### 9.1 Key Concepts

| Concept | Important Point |
|---|---|
| Cyclic workflow | Allows repeated node execution. |
| Backward edge | Connects a node to an earlier execution step. |
| Conditional routing | Controls iteration and termination. |
| State persistence | Maintains workflow information across node executions. |
| Partial updates | Nodes update only the state fields they need to modify. |
| Termination condition | Determines when execution should stop. |
| Maximum iterations | Provides an application-level safeguard against unbounded repetition. |

### 9.2 Technical Interview Questions

**Q1. What are cyclic workflows in LangGraph?**

Cyclic workflows allow graph execution to return to previously executed nodes rather than following only a sequential execution path.

They are useful when a task requires repeated processing, evaluation and refinement.

**Q2. How do conditional edges enable iterative execution?**

Conditional edges evaluate the current graph state and determine the next execution destination.

They can route execution back to an earlier node to continue processing or route to `END` when termination conditions are satisfied.

**Q3. How is state maintained across iterations?**

LangGraph maintains the graph state throughout workflow execution.

Nodes return partial updates, which are merged into the existing state. Fields not explicitly updated remain available to subsequent nodes.

**Q4. How do you prevent infinite loops in a cyclic workflow?**

Implement explicit termination conditions using conditional routing.

For example, terminate when a quality threshold is achieved or a maximum iteration count is reached.

LangGraph's recursion limit can provide an additional execution safeguard.

**Q5. Where would you use cyclic workflows in a real-world agentic application?**

An automated code-generation and validation workflow is a practical example.

An agent generates code, tests are executed, and failures are evaluated. If corrections are required, execution returns to the code-improvement step with the test feedback.

The process repeats until the tests pass or the maximum iteration limit is reached.

### 9.3 Practical Engineering Scenarios

| Scenario | Cyclic Workflow Application |
|---|---|
| Answer refinement | Generate, evaluate and improve responses. |
| Code generation | Generate code, execute tests and correct failures. |
| Research agents | Identify information gaps and perform additional research. |
| Planning agents | Refine plans until requirements are satisfied. |
| Document processing | Review and revise documents against quality criteria. |

## 10. Scope Boundaries and Limitations

This workshop implementation demonstrates the fundamental mechanics of cyclic execution in LangGraph.

The following capabilities are intentionally outside its scope:

- LLM-powered answer generation.
- LLM-based quality evaluation.
- Dynamic quality scoring.
- Persistent graph checkpointing.
- Human-in-the-loop approval.
- External tool integration.
- Distributed or parallel agent execution.
- Production monitoring and observability.

The implementation uses deterministic scores and simulated answer improvements to isolate the orchestration concepts.

The application-level maximum iteration condition is distinct from LangGraph's runtime recursion limit. They serve complementary purposes.

These capabilities can be explored in later agentic workflow implementations where appropriate.

## 11. Key Takeaways

- Cyclic workflows allow nodes to execute repeatedly.
- Cycles are created through graph connections, not a special node type.
- Conditional edges control whether execution continues or terminates.
- LangGraph maintains state across repeated node executions.
- Partial state updates avoid unnecessary reconstruction of the complete state.
- Explicit termination conditions are essential for controlling iterative workflows.
- Maximum iteration limits help prevent unbounded application-level repetition.
- Cyclic workflows are particularly useful for iterative refinement and feedback-driven agentic applications.

**Topic 5 – Cycles and Iterative Workflows: Implementation, Testing, Explanation and Technical Interview Preparation completed.**