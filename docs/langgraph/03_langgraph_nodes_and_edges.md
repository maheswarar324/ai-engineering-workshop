# LangGraph â€“ Nodes and Edges

**Workshop:** AI Engineering Workshop
**Topic:** 3 â€“ Nodes and Edges
**Environment:** Python 3.13 Â· LangGraph 1.3.6

Nodes perform the work in a LangGraph workflow. Edges connect those nodes and define the path execution follows. This topic focuses on constructing and running a basic sequential graph.

## 1. Key concepts and terminology

| Term | Meaning |
|---|---|
| **Node** | A unit of work in a graph, commonly a Python function that receives state and returns a state update. |
| **Node responsibility** | The specific processing task assigned to a node. A focused responsibility generally improves readability and testability. |
| **Node registration** | Adding a node function to the graph builder with a name using `add_node()`. |
| **Edge** | A connection that defines how execution moves from one graph component to another. |
| **Normal edge** | A fixed transition from a source node to a destination node. |
| **`add_node()`** | Registers a named node function with the graph builder. |
| **`add_edge()`** | Defines a fixed connection between graph components. |
| **`START`** | Special marker identifying the entry point of graph execution. |
| **`END`** | Special marker identifying the termination point of graph execution. |
| **Sequential workflow** | A workflow in which nodes execute in a defined order through normal edges. |
| **State propagation** | The updated state becoming available to subsequent nodes as execution progresses. |
| **`StateGraph`** | The builder used to define the state schema, nodes and graph connections. |
| **`compile()`** | Builds an executable graph from the graph definition. |
| **`invoke()`** | Runs the compiled graph with an input state and returns the final state. |

## 2. Nodes

A node is commonly implemented as a Python function. It receives the current graph state, performs its assigned operation and returns a state update.

```python
def process_question(state: WorkflowState) -> dict:
    return {"processed_question": state["question"].strip()}
```

The function above reads `question` and returns an update for `processed_question`.

A node can technically perform several operations, but assigning a clear responsibility to each node generally makes the workflow easier to understand, test and maintain.

Register a node with the graph builder:

```python
builder.add_node("process_question", process_question)
```

Registering a node makes it part of the graph definition. It must also be connected into the execution path for the workflow to reach it.

## 3. Edges and sequential execution

An edge defines the next execution step:

```python
builder.add_edge("process_question", "generate_answer")
```

This creates a fixed transition from `process_question` to `generate_answer`.

A sequential workflow connects nodes in a defined order:

```text
START
  |
process_question
  |
generate_answer
  |
format_response
  |
 END
```

`START` and `END` are special graph markers, not application node functions. A normal edge defines a fixed transition. Conditional routing and cycles are covered in later topics.

## 4. State propagation between nodes

Each node receives the current state and can return a partial update. LangGraph applies the update, and later nodes can read the values produced by earlier nodes.

For example, after `process_question` returns:

```python
{"processed_question": "What is LangGraph?"}
```

the next node can read `processed_question` from the state.

A node does not need to return every field. For a field without a reducer, the incoming value replaces the existing value for that field; other fields remain unchanged. Reducer behaviour is covered in Topic 2.

## 5. Graph construction and execution

| API or marker | Responsibility |
|---|---|
| `StateGraph(WorkflowState)` | Creates a graph builder using the state schema. |
| `add_node(name, function)` | Registers a named processing function. |
| `add_edge(source, destination)` | Defines a fixed transition. |
| `START` | Marks the entry point. |
| `END` | Marks the exit point. |
| `compile()` | Builds the executable graph. |
| `invoke(input_state)` | Executes the graph and returns the resulting state. |

The normal construction sequence is:

1. Define the state schema.
2. Create a `StateGraph` builder.
3. Implement and register the node functions.
4. Connect the nodes with normal edges.
5. Connect `START` to the first node and the final node to `END`.
6. Compile the graph.
7. Invoke it with an initial state.

## 6. Practical implementation reference

### Workflow objective

The workshop exercise implements three sequential nodes:

1. `process_question` â€“ removes leading and trailing whitespace from the question.
2. `generate_answer` â€“ creates a simple answer using the processed question.
3. `format_response` â€“ formats the answer as the final response.

**Implementation file:**
`src/ai_engineering_workshop/langgraph/nodes_and_edges.py`

**Demo file:**
`examples/langgraph/nodes_and_edges_demo.py`

**Graph construction:**

```python
builder = StateGraph(WorkflowState)

builder.add_node("process_question", process_question)
builder.add_node("generate_answer", generate_answer)
builder.add_node("format_response", format_response)

builder.add_edge(START, "process_question")
builder.add_edge("process_question", "generate_answer")
builder.add_edge("generate_answer", "format_response")
builder.add_edge("format_response", END)

graph = builder.compile()
```

**Invocation:**

```python
result = graph.invoke({"question": "  What is LangGraph?  "})
```

The final state contains:

```python
{
    "question": "  What is LangGraph?  ",
    "processed_question": "What is LangGraph?",
    "answer": "Answering: What is LangGraph?",
    "response": "Final response: Answering: What is LangGraph?",
}
```

The original question is preserved. Each node adds its own output, and subsequent nodes can use values produced earlier in the workflow.

Run the demo from the repository root:

```powershell
uv run python examples/langgraph/nodes_and_edges_demo.py
```

## 7. Testing

**Test file:**
`tests/unit/langgraph/test_nodes_and_edges.py`

Four pragmatic tests cover the implemented behaviour:

| Test | Behaviour verified |
|---|---|
| `test_process_question_strips_whitespace` | The question is trimmed correctly. |
| `test_generate_answer_uses_processed_question` | Answer generation uses the processed question. |
| `test_format_response_uses_generated_answer` | The final response uses the generated answer. |
| `test_workflow_executes_all_nodes_and_returns_final_state` | The sequential graph executes and returns the expected final state. |

Run the focused tests:

```powershell
uv run pytest tests/unit/langgraph/test_nodes_and_edges.py -v
```

**Recorded result:** 4 tests passed.

Lint check:

```powershell
uv run ruff check .
```

**Recorded result:** All checks passed.

## 8. Technical interview preparation

### Q1. What is a node in LangGraph?

A node is an individual unit of work, commonly implemented as a Python function. It receives the current state, performs an operation and returns a state update.

### Q2. What is an edge?

An edge defines how execution moves between graph components. A normal edge specifies a fixed transition from one node to another.

### Q3. What is the difference between `add_node()` and `add_edge()`?

`add_node()` registers a named function as a node. `add_edge()` connects graph components and defines the execution transition between them.

### Q4. Why are `START` and `END` used?

They make the workflow boundaries explicit. `START` identifies where execution begins, and `END` identifies where the workflow finishes.

### Q5. Does registering a node mean it will execute?

Not necessarily. The node must be reachable through the graph's connections from the entry point. A registered but unconnected node is not automatically part of the execution path.

### Q6. What is a sequential workflow?

It is a workflow in which normal edges connect nodes in a fixed order. Each node executes after the preceding node in the defined path.

### Q7. How does information pass from one node to the next?

Nodes read the current shared state and return updates. LangGraph applies those updates, making the resulting state available to subsequent nodes.

### Q8. Does each node need to return the complete state?

No. A node can return only the fields it wants to update. Other state fields are preserved unless they are also updated.

### Q9. What is the purpose of `compile()`?

`compile()` builds an executable graph from the graph definition. The compiled graph can then be invoked.

### Q10. What is the purpose of `invoke()`?

`invoke()` executes the compiled graph with the supplied input state and returns the resulting state after the workflow completes.

### Q11. Why give nodes focused responsibilities?

Focused nodes make the workflow easier to read, test and maintain. They also make it clearer which step is responsible for a particular state update.

### Q12. When would a sequential graph no longer be sufficient?

A fixed sequence is not sufficient when the next step must depend on a decision or when execution needs to repeat. Conditional routing and cyclic workflows address those requirements and are covered in later topics.

## 9. Practical interview scenario

**Scenario:** Design a workflow that accepts a question, cleans it, generates an answer and formats the response.

**Expected approach:**

- Define a state schema containing the question and the outputs needed by later steps.
- Create one node for each responsibility: question processing, answer generation and response formatting.
- Register the nodes with `add_node()`.
- Connect them in order with normal edges, from `START` through the three nodes to `END`.
- Compile the graph and invoke it with the initial question.
- Test both individual node behaviour and the final workflow result.

If the workflow later needs to evaluate an answer and retry generation when quality is insufficient, conditional routing or cycles could be introduced in the relevant later topics.

## 10. Quick revision and scope

- Nodes perform work; edges define the execution path.
- `add_node()` registers a function; `add_edge()` connects graph components.
- `START` and `END` mark the workflow boundaries.
- State carries information between sequential nodes.
- `compile()` prepares the executable graph; `invoke()` runs it.
- The workshop implementation uses three nodes and four pragmatic tests.

**Covered here:** node responsibilities, node registration, normal edges, sequential execution, `START`, `END`, compilation, invocation and state propagation.

**Covered later:** conditional edges and routing, cycles, parallel execution, streaming, checkpointing and human-in-the-loop workflows.

**Topic status:** Implementation and four pragmatic tests completed.
