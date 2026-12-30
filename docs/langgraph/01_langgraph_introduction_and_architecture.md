# LangGraph â€“ Introduction and Architecture

**Workshop:** AI Engineering Workshop
**Topic:** 1 â€“ Introduction to LangGraph
**Environment:** Python 3.13 Â· LangGraph 1.3.6

This reference introduces LangGraph's purpose, graph-based architecture and execution lifecycle. It focuses on the concepts needed to understand why LangGraph is useful and how its main components fit together.

## 1. Key concepts and terminology

| Term | Meaning |
|---|---|
| **LangGraph** | A framework for building stateful, multi-step workflows and agentic applications using graph-based orchestration. |
| **Graph-based workflow** | A workflow represented as nodes connected by edges. The graph describes the work to perform and the execution path. |
| **State** | Shared data maintained during graph execution. Nodes read the current state and return updates. |
| **Node** | An individual unit of work in a graph, commonly implemented as a Python function. |
| **Edge** | A connection that determines how execution moves from one graph component to another. |
| **`StateGraph`** | The graph builder used to define a workflow and its state schema. |
| **`START`** | Special marker identifying the graph's entry point. |
| **`END`** | Special marker identifying workflow termination. |
| **`compile()`** | Builds an executable graph from the graph definition. |
| **`invoke()`** | Executes a compiled graph with an input state and returns the result. |
| **Reducer** | Defines how updates to a particular state field are combined with its existing value. |
| **Orchestration** | Coordinating the order and conditions under which workflow steps execute. |

## 2. Architecture and execution model

LangGraph separates a workflow into three fundamental concerns:

- **State** carries information between processing steps.
- **Nodes** perform the processing.
- **Edges** define the execution flow.

A simplified workflow looks like this:

```text
Input state
    |
   START
    |
  Node A
    |
  Node B
    |
   END
    |
Final state
```

The graph is defined before it is executed. A typical lifecycle is:

1. Define the state schema.
2. Create a `StateGraph` builder.
3. Implement and register node functions.
4. Connect nodes using edges.
5. Compile the graph.
6. Invoke the compiled graph with an initial state.
7. Read the final state returned by execution.

`compile()` and `invoke()` have different responsibilities: compilation prepares the workflow; invocation runs it.

## 3. LangGraph and LangChain

LangChain and LangGraph solve related but different problems.

| LangChain | LangGraph |
|---|---|
| Provides components and abstractions for LLM applications, such as models, prompts, tools and output parsers. | Provides graph-based orchestration for stateful workflows and agents. |
| Useful for composing model and application operations. | Useful when execution needs explicit state, branching, iteration or controlled progression. |
| Often used to build individual operations or runnable sequences. | Coordinates how workflow operations execute and share state. |

They are complementary. LangChain components can be used inside LangGraph nodes, but LangGraph can also be used directly with Python functions and integrations that do not depend on LangChain.

## 4. Practical architecture reference

When designing a workflow, identify:

- The information that must be carried through execution (state).
- The individual responsibilities that need to be performed (nodes).
- The order or decisions that connect those responsibilities (edges).
- The entry and completion points (`START` and `END`).

Keep node responsibilities clear. A workflow should be split into nodes when doing so makes responsibilities, testing or execution flow easier to understandâ€”not simply to maximise the number of nodes.

The introductory example is deliberately simple. Conditional routing, cycles, persistence, streaming and human-in-the-loop execution are capabilities of the wider framework, but are covered in their dedicated workshop topics rather than implemented here.

## 5. Technical interview preparation

### Q1. What is LangGraph?

LangGraph is a framework for building stateful, multi-step workflows and agentic applications. It represents an application as nodes connected by edges, with shared state carrying information through execution.

### Q2. Why use LangGraph when LangChain is available?

LangChain provides useful LLM and application components. LangGraph adds explicit workflow orchestration when an application needs shared state, controlled execution paths, branching or iterative processing. They complement one another.

### Q3. What is a graph-based workflow?

It is a workflow model in which nodes represent units of work and edges represent the relationships that determine execution flow. This makes the structure and progression of a multi-step application explicit.

### Q4. What are the main building blocks of LangGraph?

The core building blocks are state, nodes and edges. `START` and `END` identify the workflow boundaries, while `StateGraph` is used to define the graph.

### Q5. What is `StateGraph`?

`StateGraph` is the builder used to define the graph structure and state schema. We register nodes and connect them before compiling the definition into an executable graph.

### Q6. What is the difference between defining and executing a graph?

Defining a graph means specifying its state schema, nodes and edges. `compile()` prepares that definition for execution; `invoke()` runs the compiled graph with an input state.

### Q7. Does LangGraph require LangChain?

No. LangGraph can be used independently with Python functions, model-provider integrations and other components. LangChain components can also be used inside LangGraph nodes.

### Q8. When would you choose LangGraph over a simple sequential chain?

I would consider LangGraph when the workflow needs explicit shared state, branching based on results, iterative execution, persistence or human approval. For a straightforward fixed sequence with no meaningful workflow-state requirements, a simpler composition may be sufficient.

### Q9. How do state, nodes and edges work together?

State carries the data, nodes read and update that data, and edges determine which node executes next. Together they define both the information flow and the execution flow.

### Q10. How would you explain LangGraph's value in an agentic application?

An agentic application often needs to perform several steps, use tools, inspect intermediate results and decide what to do next. LangGraph provides an explicit orchestration model for coordinating those steps and maintaining the state needed across them.

## 6. Quick revision

- **State** is the workflow's shared information.
- **Nodes** perform work.
- **Edges** define execution flow.
- **`StateGraph`** defines the workflow.
- **`compile()`** prepares the executable graph.
- **`invoke()`** executes it.
- LangChain supplies useful application components; LangGraph coordinates stateful workflow execution.

**Scope note:** This topic establishes the overall architecture. State schema details are covered in Topic 2, and node registration and edge construction are covered in Topic 3.
