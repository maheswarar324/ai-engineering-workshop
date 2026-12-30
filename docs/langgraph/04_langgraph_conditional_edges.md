
# LangGraph -- Conditional Edges

## 1. Learning objectives

This topic introduces conditional routing in LangGraph and explains how
workflow execution can follow different paths based on the current graph
state.

By the end of this topic, you should be able to:

- Explain conditional routing and its purpose.
- Understand the difference between normal and conditional edges.
- Implement a routing function that evaluates the current graph state.
- Register conditional edges using `add_conditional_edges()`.
- Understand how routing labels map to destination nodes.
- Implement a workflow with multiple execution paths.
- Build and test a conditional workflow.

## 2. Conditional routing

Conditional routing allows a LangGraph workflow to dynamically select
its next node based on the current graph state.

Unlike a normal edge, which defines a fixed transition between two
nodes, a conditional edge uses a routing function to determine which
destination should execute next.

For example, a workflow might validate an incoming question and then
select one of two paths:

- Valid question: proceed to answer generation.
- Invalid question: execute an invalid-input handler.

The routing decision is evaluated during graph execution.

Conditional routing is useful when an application needs to make
execution decisions based on validation results, task classification,
business rules or intermediate processing outcomes.

## 3. Normal edges versus conditional edges

LangGraph supports normal edges and conditional edges for defining
workflow execution.

### 3.1 Normal edges

A normal edge defines a fixed transition between graph components.

For example:

```python
builder.add_edge("process_question", "generate_answer")
```

This always directs execution from `process_question` to
`generate_answer` when that transition is reached.

### 3.2 Conditional edges

A conditional edge allows the next destination to depend on a routing
function's result.

For example:

```python
builder.add_conditional_edges(
    "process_question",
    route_question,
    {
        "valid": "generate_answer",
        "invalid": "handle_invalid",
    },
)
```

The routing function evaluates the current state and returns a logical
routing label.

The destination mapping translates that label into the actual node
name.

### 3.3 Comparison

| Aspect | Normal edge | Conditional edge |
|---|---|---|
| Execution flow | Fixed | Dynamic |
| Decision-making | No routing function required | Uses a routing function |
| Destination | Explicitly defined | Selected through routing output and mapping |
| Typical use | Sequential workflows | Branching workflows |

Both types of edges define workflow execution paths. The choice depends
on whether the next destination is fixed or needs to be determined
dynamically.

## 4. Routing functions

A routing function evaluates the current graph state and determines
which execution path should be followed.

It is commonly implemented as a Python function.

For example:

```python
def route_question(
    state: ConditionalWorkflowState,
) -> Literal["valid", "invalid"]:
    if len(state["processed_question"]) >= 10:
        return "valid"

    return "invalid"
```

The function:

1. Receives the current graph state.
2. Evaluates the processed question.
3. Checks whether its length is at least ten characters.
4. Returns either `valid` or `invalid`.

The routing function returns a logical decision rather than modifying
the graph state or directly executing another node.

### 4.1 Routing labels

A routing label represents the outcome of a routing decision.

In this implementation, the possible labels are:

- `valid`
- `invalid`

These labels are subsequently translated into destination node names
through the conditional edge mapping.

### 4.2 Literal type hints

The implementation uses:

```python
Literal["valid", "invalid"]
```

`Literal` communicates the permitted return values to Python's type
checking tools.

It makes the routing function's expected outcomes explicit and improves
readability.

It is a type annotation and does not, by itself, enforce runtime
validation of returned values.

## 5. Conditional edge registration

The `add_conditional_edges()` method registers conditional routing
between graph nodes.

Its relevant arguments in our implementation are:

```python
builder.add_conditional_edges(
    "process_question",
    route_question,
    {
        "valid": "generate_answer",
        "invalid": "handle_invalid",
    },
)
```

### 5.1 Components

| Component | Responsibility |
|---|---|
| `process_question` | Source node from which routing begins |
| `route_question` | Function that evaluates the current state |
| `valid` | Logical routing outcome for a valid question |
| `invalid` | Logical routing outcome for an invalid question |
| Destination mapping | Translates routing outcomes into node names |
| `generate_answer` | Destination for valid questions |
| `handle_invalid` | Destination for invalid questions |

### 5.2 Routing execution lifecycle

The execution follows these steps:

1. `process_question` executes and updates the processed question.
2. LangGraph invokes `route_question` using the current state.
3. The routing function evaluates the processed question.
4. The function returns either `valid` or `invalid`.
5. LangGraph resolves the returned label through the destination
   mapping.
6. The corresponding destination node executes.
7. The workflow reaches `END`.

The routing function determines the logical outcome. The destination
mapping identifies the actual graph node associated with that outcome.

## 6. Graph lifecycle

A conditional LangGraph workflow follows this lifecycle:

1. Define the state schema.
2. Create a graph builder using `StateGraph`.
3. Register the node functions using `add_node()`.
4. Connect the entry point using `add_edge()`.
5. Register conditional routing using `add_conditional_edges()`.
6. Connect the destination nodes to `END`.
7. Compile the graph using `compile()`.
8. Execute the compiled graph using `invoke()`.

| Component | Responsibility |
|---|---|
| `StateGraph` | Defines the graph structure and state schema |
| `add_node()` | Registers processing functions as nodes |
| `add_edge()` | Defines fixed execution transitions |
| `add_conditional_edges()` | Registers state-dependent routing |
| Routing function | Evaluates state and returns a routing outcome |
| Destination mapping | Resolves routing outcomes to node names |
| `START` | Marks the graph entry point |
| `END` | Marks workflow termination |
| `compile()` | Builds an executable graph |
| `invoke()` | Executes the compiled graph and returns the resulting state |

A routing function does not need to be registered as a graph node.
It is supplied to `add_conditional_edges()` as the function responsible
for determining the next execution path.

## 7. Practical implementation

### 7.1 Workflow objective

The practical exercise implements a conditional workflow that validates
a question and selects the appropriate execution path.

The workflow contains three graph nodes:

1. `process_question` -- removes leading and trailing whitespace.
2. `generate_answer` -- generates a simple response for a valid
   question.
3. `handle_invalid` -- returns an appropriate message for an invalid
   question.

The routing function is `route_question`.

The routing decision is based on the length of the processed question.

The execution flow is:

```text
                  START
                    |
             process_question
                    |
              route_question
                    |
             +------+------+
             |             |
           valid         invalid
             |             |
       generate_answer  handle_invalid
             |             |
            END           END
```

### 7.2 Implementation

**File:** `src/ai_engineering_workshop/langgraph/conditional_edges.py`

```python
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class ConditionalWorkflowState(TypedDict):
    question: str
    processed_question: str
    response: str


def process_question(state: ConditionalWorkflowState) -> dict:
    return {"processed_question": state["question"].strip()}


def route_question(
    state: ConditionalWorkflowState,
) -> Literal["valid", "invalid"]:
    if len(state["processed_question"]) >= 10:
        return "valid"

    return "invalid"


def generate_answer(state: ConditionalWorkflowState) -> dict:
    return {"response": f"Answering: {state['processed_question']}"}


def handle_invalid(state: ConditionalWorkflowState) -> dict:
    return {"response": "Invalid question. Please provide more details."}


def build_conditional_workflow():
    builder = StateGraph(ConditionalWorkflowState)

    builder.add_node("process_question", process_question)
    builder.add_node("generate_answer", generate_answer)
    builder.add_node("handle_invalid", handle_invalid)

    builder.add_edge(START, "process_question")

    builder.add_conditional_edges(
        "process_question",
        route_question,
        {
            "valid": "generate_answer",
            "invalid": "handle_invalid",
        },
    )

    builder.add_edge("generate_answer", END)
    builder.add_edge("handle_invalid", END)

    return builder.compile()
```

### 7.3 Understanding the implementation

**State definition**

`ConditionalWorkflowState` defines the information maintained
throughout workflow execution.

It contains:

- `question`: Original input question.
- `processed_question`: Question after whitespace processing.
- `response`: Final response produced by the selected destination node.

**Question processing**

`process_question` removes leading and trailing whitespace and returns
a partial state update.

**Routing decision**

`route_question` checks the length of the processed question.

A length of ten or more characters is considered valid in this
exercise. Otherwise, the question is considered invalid.

**Destination nodes**

`generate_answer` produces a response using the processed question.

`handle_invalid` produces an invalid-input message.

Each node has a focused responsibility and returns only the state field
that it updates.

### 7.4 Executing the workflow

The compiled workflow can be executed using `invoke()`.

For example:

```python
graph = build_conditional_workflow()

valid_result = graph.invoke({"question": "What is LangGraph?"})

invalid_result = graph.invoke({"question": "Hi"})

print(valid_result)
print(invalid_result)
```

Run the verification from the repository root:

```powershell
uv run python -c "from ai_engineering_workshop.langgraph.conditional_edges import build_conditional_workflow; graph = build_conditional_workflow(); print(graph.invoke({'question': 'What is LangGraph?'})); print(graph.invoke({'question': 'Hi'}))"
```

Expected results:

```python
{
    "question": "What is LangGraph?",
    "processed_question": "What is LangGraph?",
    "response": "Answering: What is LangGraph?",
}

{
    "question": "Hi",
    "processed_question": "Hi",
    "response": "Invalid question. Please provide more details.",
}
```

The original question remains in the graph state. The processing node
adds the processed question, and the selected destination node adds the
final response.

Only the destination selected by the routing function executes.

## 8. Testing

**Test file:** `tests/unit/langgraph/test_conditional_edges.py`

The implementation is covered by five pragmatic test cases.

| Test | Behaviour verified |
|---|---|
| `test_process_question_strips_whitespace` | The question is trimmed correctly. |
| `test_route_question_returns_valid_for_long_question` | A sufficiently long processed question returns the `valid` routing label. |
| `test_route_question_returns_invalid_for_short_question` | A short processed question returns the `invalid` routing label. |
| `test_conditional_workflow_routes_correctly` (valid input) | The valid destination produces the expected answer. |
| `test_conditional_workflow_routes_correctly` (invalid input) | The invalid destination produces the expected validation message. |

The two end-to-end cases are implemented using pytest parametrization.

### 8.1 Running the focused tests

```powershell
uv run pytest tests/unit/langgraph/test_conditional_edges.py -v
```

**Recorded result:** 5 tests passed.

### 8.2 Lint check

```powershell
uv run ruff check .
```

**Recorded result:** All checks passed.

### 8.3 Formatting check

```powershell
uv run ruff format --check .
```

**Recorded result:** 80 files already formatted.

Two existing documentation files were formatted during the repository
quality checks:

- `docs/langgraph/02_langgraph_state_management.md`
- `docs/langgraph/03_langgraph_nodes_and_edges.md`

No implementation changes were required as part of this formatting
correction.

## 9. Key concepts and interview preparation

### 9.1 Conditional routing

Conditional routing allows a workflow to select its next execution
destination dynamically based on the current graph state.

It is useful when a workflow needs to make decisions during execution,
such as validating input, classifying tasks or selecting an appropriate
processing path.

### 9.2 Normal edges versus conditional edges

A normal edge defines a fixed transition between graph components.

A conditional edge uses a routing function to determine the next
destination based on the current state.

### 9.3 Routing function versus destination mapping

A routing function evaluates the current state and returns a logical
routing label.

The destination mapping translates that label into the actual node
name that should execute next.

For example:

- `route_question()` returns `valid`.
- The mapping resolves `valid` to `generate_answer`.
- LangGraph executes `generate_answer`.

### 9.4 Graph state and routing

The routing function receives the current graph state. This allows
routing decisions to use information produced by earlier nodes.

In the practical implementation, `process_question` updates
`processed_question` before `route_question` evaluates its length.

This ensures that routing is based on the processed question rather
than the original input containing possible leading or trailing
whitespace.

### 9.5 Design scenario

Consider an AI-powered customer support application that processes
incoming customer requests.

The application needs to select one of three execution paths:

1. High-priority requests: `escalate_request`.
2. Normal requests: `process_request`.
3. Invalid requests: `request_clarification`.

A routing function could evaluate the current state and return one of
three logical labels:

- `high_priority`
- `normal`
- `invalid`

The destination mapping would translate these outcomes into the
corresponding graph nodes.

This keeps the routing decision separate from the processing
responsibilities of the destination nodes.

In a production application, the routing criteria would need to be
defined using appropriate validation rules, classification logic or
business requirements.

### 9.6 Technical interview questions

**Q1. What is conditional routing in LangGraph?**

Conditional routing allows a workflow to dynamically select its next
node based on the current graph state. It is useful when an application
needs branching execution paths based on validation, classification or
other decision-making logic.

**Q2. What is the difference between `add_edge()` and
`add_conditional_edges()`?**

`add_edge()` defines a fixed transition between graph components.
`add_conditional_edges()` registers a routing function that determines
the next destination based on the current state.

**Q3. What is the responsibility of a routing function?**

A routing function evaluates the current graph state against defined
criteria and returns a logical routing outcome. It does not need to
perform the processing responsibilities of the destination nodes.

**Q4. What is the purpose of the destination mapping?**

The destination mapping translates the routing function's return value
into the corresponding graph node name.

**Q5. Does a routing function need to be registered using
`add_node()`?**

No. A routing function is supplied directly to
`add_conditional_edges()`. It is responsible for determining the
execution path rather than acting as a normal processing node.

**Q6. Can a conditional edge have more than two possible destinations?**

Yes. A routing function can return multiple possible outcomes, and the
destination mapping can associate each outcome with its corresponding
node.

**Q7. Can conditional routing use information produced by an earlier
node?**

Yes. The routing function receives the current graph state and can
evaluate values updated by previously executed nodes.

**Q8. What happens after a destination node executes?**

Execution continues according to the edges connected to that
destination. In our implementation, both destination nodes connect to
`END`, so either path terminates the workflow.

**Q9. When would you use conditional routing in an agentic
application?**

I would use conditional routing when an application needs to select
different execution paths based on task classification, validation,
tool results, evaluation outcomes or business rules.

**Q10. How would you implement a customer support workflow with
multiple routing paths?**

I would define a routing function that evaluates the current request
state and returns a logical outcome. I would register it using
`add_conditional_edges()` and provide a destination mapping for each
outcome, directing high-priority, normal and invalid requests to their
respective processing nodes.

## 10. Scope boundaries

This topic covers:

- Conditional routing in LangGraph.
- Normal edges versus conditional edges.
- Routing functions.
- Logical routing labels.
- Destination mappings.
- `add_conditional_edges()`.
- Multiple execution paths.
- Conditional workflow implementation and testing.

The following are intentionally outside this topic and should be
covered in their relevant subsequent topics:

- Cyclic workflows and loops.
- Advanced routing and dynamic workflow construction.
- Parallel execution.
- Retry and recovery strategies.
- Human-in-the-loop workflows.
- Persistence and checkpointing.
- Production-grade LLM-based classification and routing.

The practical implementation uses a simple question-length condition.
It demonstrates conditional routing mechanics rather than implementing
a production-grade question validation or classification system.

## 11. Key takeaways

- Conditional routing allows a workflow to select its next node
  dynamically.
- `add_edge()` defines a fixed execution transition.
- `add_conditional_edges()` registers state-dependent routing.
- A routing function evaluates the current state and returns a logical
  routing outcome.
- A destination mapping translates routing outcomes into actual node
  names.
- Routing functions do not need to be registered as graph nodes.
- The selected destination node executes according to the graph's
  registered execution flow.
- Conditional routing supports branching workflows and more flexible
  agentic application orchestration.
- Focused routing logic and node responsibilities improve workflow
  readability, maintainability and testability.

**Topic status:** Complete --- implementation, five pragmatic tests,
linting and formatting checks passed.
