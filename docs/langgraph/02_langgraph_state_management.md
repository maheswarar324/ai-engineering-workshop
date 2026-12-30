# LangGraph â€“ State Management

**Workshop:** AI Engineering Workshop
**Topic:** 2 â€“ State Management
**Environment:** Python 3.13 Â· LangGraph 1.3.6

State management is the mechanism LangGraph uses to carry information through a workflow. Nodes read the current state and return updates; LangGraph applies those updates so later nodes can use the resulting information.

## 1. Key concepts and terminology

| Term | Meaning |
|---|---|
| **Graph state** | The shared data structure maintained during graph execution. |
| **State schema** | The definition of the fields and types that make up the graph state. |
| **`TypedDict`** | A Python typing construct that describes the expected keys and value types of a dictionary. It provides static type information, not runtime validation. |
| **Pydantic model** | A model that can validate and parse data at runtime. It is an alternative when runtime validation is required. |
| **State update** | The values returned by a node to change one or more state fields. |
| **Partial update** | An update containing only the fields a node intends to change; the node does not need to return the complete state. |
| **Reducer** | A function that determines how an incoming update is combined with the existing value for a state field. |
| **Default update behaviour** | For a field without a custom reducer, the incoming value replaces the existing value for that field. Other fields are preserved. |
| **`Annotated`** | A typing construct used to associate additional metadata, such as a reducer, with a state field's type. |
| **`operator.add`** | A reducer commonly used to concatenate lists or strings rather than replace the existing value. |
| **`add_messages`** | A LangGraph message reducer that adds messages and handles message updates using message IDs. |
| **Shared state** | The common workflow data through which nodes exchange information without directly calling one another. |

## 2. How state updates work

A node receives the current state and returns an update:

```python
def generate_answer(state: GraphState) -> dict:
    return {"answer": f"Answering: {state['question']}"}
```

The node returns only the `answer` field. LangGraph applies that update to the existing state; fields not included in the update remain unchanged.

For a field without a reducer, the new value replaces the previous value. A reducer changes this behaviour for the field on which it is configured.

### Reducers

Reducers are configured per state field. For example:

```python
import operator
from typing import Annotated, TypedDict


class GraphState(TypedDict):
    messages: Annotated[list[str], operator.add]
```

Here, `operator.add` combines the existing list with the incoming list. It does not apply automatically to every field in the graph.

For message-based workflows, LangGraph also provides `add_messages`:

```python
from typing import Annotated
from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages


class MessageState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
```

`add_messages` is designed for message state and supports updating an existing message when the message ID matches, rather than treating every update as a simple list append.

## 3. Practical implementation reference

**Implementation file:**
`src/ai_engineering_workshop/langgraph/state_management.py`

The workshop implementation uses a small `TypedDict` state:

```python
from typing import TypedDict


class GraphState(TypedDict):
    question: str
    answer: str
```

The node reads `question` and returns an `answer` update:

```python
def generate_answer(state: GraphState) -> dict:
    return {"answer": f"Answering: {state['question']}"}
```

The workflow is constructed with `StateGraph`, the node is registered, and normal edges connect `START` to the node and the node to `END`. The builder is compiled by `build_state_workflow()`.

Example invocation:

```python
workflow = build_state_workflow()

result = workflow.invoke({"question": "What is LangGraph?", "answer": ""})
```

The resulting state retains the original question and contains the generated answer.

**Implementation boundary:** The exercise demonstrates `TypedDict`, shared state and a partial update. Pydantic schemas and message-specific reducers are useful related concepts, but are not part of this small implementation.

## 4. Testing

**Test file:**
`tests/unit/langgraph/test_state_management.py`

The pragmatic test verifies that:

- The workflow can be constructed and invoked.
- The input question is preserved.
- The answer is generated and present in the final state.

**Recorded result:** 1 test passed.

Run the focused test:

```powershell
uv run pytest tests/unit/langgraph/test_state_management.py -v
```

## 5. Technical interview preparation

### Q1. What is state in LangGraph?

State is the shared data structure that maintains information during graph execution. Nodes read values from it and return updates that modify it.

### Q2. Why use `TypedDict` for graph state?

`TypedDict` provides a lightweight way to describe the expected dictionary keys and value types. It supports static type checking and fits naturally with dictionary-based state updates. It does not validate values at runtime.

### Q3. When might you use Pydantic instead?

I would use Pydantic when the application needs runtime validation, parsing or stronger guarantees about incoming data. `TypedDict` is suitable when static type information and a lightweight state definition are sufficient.

### Q4. Does a node need to return the complete state?

No. A node can return only the fields it wants to update. LangGraph applies that partial update to the existing state.

### Q5. What happens when a node updates an existing field?

Without a custom reducer, the incoming value replaces the existing value for that field. Other fields not included in the update remain unchanged.

### Q6. What is a reducer?

A reducer defines how updates are combined for a particular state field. For example, `operator.add` can concatenate list values rather than replacing the existing list.

### Q7. Are reducers configured for the entire state?

No. Reducers are associated with individual state fields. Different fields can have different update behaviours.

### Q8. What is the purpose of `Annotated` in a state schema?

`Annotated` associates metadata with a type. In LangGraph state definitions, it can be used to associate a reducer with a field, such as `Annotated[list[str], operator.add]`.

### Q9. What is `add_messages`?

`add_messages` is a reducer designed for LangGraph message state. It adds messages and can update an existing message when the message ID matches.

### Q10. How do nodes communicate through state?

A node returns an update to the shared state. LangGraph applies the update, and subsequent nodes receive the updated state. This allows nodes to collaborate without directly depending on each other's implementation.

### Q11. What should you consider when multiple nodes update the same field?

The reducer configured for that field determines how updates are combined. For concurrent updates, the reducer must support the intended combination behaviour; otherwise, updates may not produce the result the application expects.

### Q12. Why is state management important in agentic workflows?

Agentic workflows often involve multiple steps, tools and intermediate decisions. Shared state preserves the information those steps need, allowing the workflow to maintain context and coordinate processing.

## 6. Practical interview scenarios

### Scenario 1: Preserve an input while generating a result

A node needs to add an answer without changing the original question.

**Expected approach:** Return a partial update containing only `answer`. LangGraph preserves the other state fields.

### Scenario 2: Accumulate items from multiple steps

Several steps contribute items to a list in state.

**Expected approach:** Configure a reducer for that field, such as `operator.add`, and consider how updates are produced if nodes can execute concurrently.

### Scenario 3: Maintain conversation messages

A workflow needs to add messages and support updates to existing messages.

**Expected approach:** Define a message state field with `add_messages` as its reducer. This provides message-aware update behaviour rather than basic list replacement.

## 7. Quick revision

- State is shared workflow data.
- `TypedDict` describes dictionary structure but does not perform runtime validation.
- Nodes can return partial updates.
- The default behaviour replaces the updated field's value.
- Reducers customise updates per field.
- `Annotated` can associate a reducer with a state field.
- `add_messages` is designed for message state.

**Core concept:** Nodes exchange information through shared state; reducers determine how updates to individual fields are applied.
