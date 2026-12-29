# LangChain Internal Architecture

**Reference date:** 29 December 2026\
**Purpose:** A practical engineering map of the LangChain Python
ecosystem, its packages, responsibilities, and relationships.

> This document describes the ecosystem at the **distribution-package
> level** first, then drills into the important Python modules inside
> those packages. Package names (for example, `langchain-core`) and
> import namespaces (for example, `langchain_core`) are related but are
> not interchangeable.

------------------------------------------------------------------------

## 1. How to read the architecture

LangChain is an ecosystem of independently distributed Python packages.
It is not one monolithic package containing every provider integration
and runtime feature.

The architecture can be understood in four broad areas:

1.  **Core abstractions** --- shared contracts and composition
    primitives.
2.  **Application framework and supporting libraries** --- higher-level
    agent/application building blocks and specialist utilities.
3.  **Provider and service integrations** --- packages that adapt
    external systems to LangChain interfaces.
4.  **Extended ecosystem** --- graph orchestration, developer tooling,
    observability, evaluation, and deployment.

### 1.1 Ecosystem overview

``` mermaid
flowchart TB
    APP["Your Python application"]

    subgraph FRAMEWORK["LangChain framework and supporting packages"]
      LC["langchain<br/>High-level agent and application APIs"]
      CLASSIC["langchain-classic<br/>Legacy chains and compatibility"]
      SPLIT["langchain-text-splitters<br/>Text chunking"]
      MCP["langchain-mcp-adapters<br/>MCP interoperability"]
      TESTS["langchain-tests<br/>Integration test utilities"]
    end

    subgraph CORE["Foundation"]
      COREPKG["langchain-core<br/>Abstractions, interfaces, Runnables"]
    end

    subgraph INTEGRATIONS["Standalone integration packages"]
      MODELS["Model providers<br/>Google · OpenAI · Anthropic · AWS · Ollama · ..."]
      DATA["Data and retrieval providers<br/>Vector stores · Embeddings · Document loaders · Retrievers"]
      TOOLS["Tool and service integrations"]
    end

    subgraph EXTENDED["Extended ecosystem"]
      LG["LangGraph<br/>Open-source stateful orchestration"]
      LS["LangSmith<br/>Tracing · evaluation · monitoring"]
      AS["LangSmith Agent Server<br/>Production runtime and APIs"]
    end

    APP --> LC
    APP --> COREPKG
    APP --> MODELS
    APP --> LG
    LC --> COREPKG
    CLASSIC --> COREPKG
    SPLIT --> COREPKG
    MCP --> COREPKG
    TESTS --> COREPKG
    MODELS --> COREPKG
    DATA --> COREPKG
    TOOLS --> COREPKG
    LC -. "agent runtime foundation" .-> LG
    LG --> AS
    LC -. "traces and evaluation" .-> LS
    LG -. "traces and evaluation" .-> LS
    AS -. "operational telemetry" .-> LS
```

**How to interpret this diagram**

-   `langchain-core` defines common abstractions. Provider integrations
    implement those abstractions so application code can use different
    providers through consistent interfaces.
-   `langchain` provides higher-level building blocks, including agent
    APIs. In the current architecture, LangChain's agent functionality
    uses LangGraph as its runtime foundation.
-   `langgraph` is also usable directly, independently of the high-level
    LangChain agent APIs.
-   LangSmith is a developer platform for tracing, evaluation, and
    monitoring. LangSmith Agent Server is the runtime/deployment
    offering for running agents in production; it is not the same thing
    as the open-source LangGraph library.
-   The arrows are conceptual dependency and integration relationships,
    not a complete representation of every optional dependency.

------------------------------------------------------------------------

## 2. Foundation: `langchain-core`

**Distribution:** `langchain-core`\
**Import namespace:** `langchain_core`

`langchain-core` contains the base abstractions that power the LangChain
ecosystem. It deliberately keeps provider-specific implementations out
of the core package. This allows providers and other integrations to
implement shared contracts without coupling the core abstractions to a
particular vendor.

### 2.1 Important modules

  -----------------------------------------------------------------------------------
  Python module                      Main responsibility     Examples
  ---------------------------------- ----------------------- ------------------------
  `langchain_core.messages`          Standard message types  `HumanMessage`,
                                     and message content     `SystemMessage`,
                                                             `AIMessage`,
                                                             `ToolMessage`

  `langchain_core.language_models`   Base interfaces for     `BaseChatModel`,
                                     chat models and LLMs    `BaseLLM`

  `langchain_core.prompts`           Prompt templates and    `PromptTemplate`,
                                     prompt construction     `ChatPromptTemplate`,
                                                             `MessagesPlaceholder`

  `langchain_core.output_parsers`    Convert model outputs   `StrOutputParser`,
                                     into                    `JsonOutputParser`,
                                     application-friendly    `PydanticOutputParser`
                                     values                  

  `langchain_core.runnables`         Common execution        `Runnable`,
                                     protocol and            `RunnableSequence`,
                                     composition             `RunnableLambda`,
                                                             `RunnableParallel`

  `langchain_core.tools`             Tool abstraction and    `BaseTool`, `tool`
                                     tool definitions        

  `langchain_core.documents`         Common document         `Document`
                                     representation          

  `langchain_core.retrievers`        Retriever interface     `BaseRetriever`

  `langchain_core.vectorstores`      Vector-store interface  `VectorStore`

  `langchain_core.embeddings`        Embedding interface     `Embeddings`

  `langchain_core.callbacks`         Callback interfaces and `BaseCallbackHandler`
                                     lifecycle events        

  `langchain_core.tracers`           Tracing-related         Tracer components
                                     interfaces and          
                                     implementations         

  `langchain_core.load`              Serialization and       Loading utilities
                                     deserialization support 

  `langchain_core.outputs`           Standard model and      `Generation`,
                                     generation result       `ChatGeneration`,
                                     structures              `LLMResult`

  `langchain_core.documents`         Document data model     `Document`
  -----------------------------------------------------------------------------------

The module list evolves between releases. Use the API reference matching
the installed version when relying on a specific symbol.

### 2.2 The Runnable abstraction and LCEL

One of the most important Core concepts is the **Runnable** protocol.

A Runnable is a component that follows a common invocation interface.
Runnables can be composed using LangChain Expression Language (LCEL),
commonly with the pipe operator (`|`).

``` python
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_template("Explain {concept} in two sentences.")

chain = prompt | model | StrOutputParser()

answer = chain.invoke({"concept": "dependency injection"})
```

Conceptually:

``` mermaid
flowchart LR
    INPUT["Input dictionary"] --> PROMPT["ChatPromptTemplate"]
    PROMPT --> MODEL["Chat model Runnable"]
    MODEL --> PARSER["StrOutputParser"]
    PARSER --> OUTPUT["String result"]
```

Each stage is a Runnable-compatible component. The composed sequence is
also a Runnable. Calling `invoke()` on the sequence starts execution;
the components perform their respective work.

**Important:** LCEL composition is supplied by LangChain Core's Runnable
abstractions. The model provider performs the actual model inference;
LangChain does not itself become the LLM.

### 2.3 Core is not a provider

For example:

``` python
from langchain_core.language_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
```

-   `BaseChatModel` is a common abstraction.
-   `ChatGoogleGenerativeAI` is a concrete Google integration that
    implements the chat-model contract.
-   The Google service performs inference.

This separation is a central architectural principle.

------------------------------------------------------------------------

## 3. Higher-level framework: `langchain`

**Distribution:** `langchain`\
**Import namespace:** `langchain`

The main `langchain` package provides higher-level implementations for
building LLM applications and agents. It builds on Core abstractions and
integrates with the broader LangChain ecosystem.

### 3.1 Main areas

  -----------------------------------------------------------------------
  Area                                Responsibility
  ----------------------------------- -----------------------------------
  Agents                              Build tool-using agents using
                                      model/tool interactions

  Middleware                          Add cross-cutting behaviour around
                                      agent execution

  Application components              Higher-level building blocks for
                                      common LLM application patterns

  Model integration points            Use provider chat models through
                                      common interfaces
  -----------------------------------------------------------------------

In current LangChain v1 code, the main agent API is exposed through the
`langchain.agents` area. Agent execution uses LangGraph under the hood.

Example:

``` python
from langchain.agents import create_agent

agent = create_agent(
    model=model,
    tools=tools,
    system_prompt="You are a helpful assistant.",
)

result = agent.invoke({"messages": [{"role": "user", "content": "What is LCEL?"}]})
```

The model and tools are supplied by the application. The agent framework
coordinates their use.

### 3.2 LangChain versus LangGraph

These are related, but they are not interchangeable names for the same
package.

  -----------------------------------------------------------------------
  `langchain`                         `langgraph`
  ----------------------------------- -----------------------------------
  Higher-level framework for building Lower-level orchestration framework
  LLM applications and agents         for stateful workflows and agents

  Offers a prebuilt agent API and     Offers explicit
  middleware                          graph/state/control-flow primitives

  Useful when the standard agent      Useful when the workflow needs
  abstraction fits                    custom routing, state transitions,
                                      persistence, or human approval

  Agent execution is built on         Can be used directly without
  LangGraph                           `create_agent`
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 4. Integration packages

Integrations connect LangChain abstractions to external model providers,
data systems, and services.

The modern integration model is based primarily on **standalone
packages**, often named `langchain-<provider-or-service>`.

The package implements the relevant Core interfaces, while the external
provider or service performs the underlying operation.

### 4.1 Model provider integrations

  -----------------------------------------------------------------------
  Package                             Integration
  ----------------------------------- -----------------------------------
  `langchain-google-genai`            Google Gemini through the Google
                                      Gen AI SDK

  `langchain-openai`                  OpenAI models and compatible APIs

  `langchain-anthropic`               Anthropic Claude

  `langchain-aws`                     AWS services, including relevant
                                      Bedrock integrations

  `langchain-ollama`                  Models served by Ollama

  `langchain-huggingface`             Hugging Face ecosystem

  `langchain-groq`                    Groq

  `langchain-mistralai`               Mistral AI

  `langchain-cohere`                  Cohere
  -----------------------------------------------------------------------

The ecosystem also contains integrations for other providers. Consult
the current integrations reference rather than assuming this table is
exhaustive.

### 4.2 Other integration categories

  Category           What it connects
  ------------------ ------------------------------------------------
  Chat models        Hosted or locally served conversational models
  LLMs               Completion-style model interfaces
  Embeddings         Text-to-vector embedding services
  Vector stores      Storage and similarity search over vectors
  Document loaders   External sources of documents
  Retrievers         Search and retrieval systems
  Tools              External APIs and application capabilities

A provider package may implement more than one category. For example, a
provider may expose chat models and embeddings in the same distribution.

### 4.3 Example: changing model providers

``` python
from langchain_google_genai import ChatGoogleGenerativeAI

model = ChatGoogleGenerativeAI(model="YOUR_GEMINI_MODEL")
```

Another provider can be used through its own package:

``` python
from langchain_openai import ChatOpenAI

model = ChatOpenAI(model="YOUR_OPENAI_MODEL")
```

The exact model identifiers and configuration are provider-specific. The
application can often retain its Core prompt, Runnable composition, and
output parser when the replacement model supports the required interface
and capabilities.

------------------------------------------------------------------------

## 5. Supporting LangChain packages

These packages provide focused capabilities alongside the main framework
and Core.

  -----------------------------------------------------------------------
  Distribution                        Purpose
  ----------------------------------- -----------------------------------
  `langchain-text-splitters`          Split documents/text into chunks
                                      for downstream processing and
                                      retrieval

  `langchain-mcp-adapters`            Connect MCP servers/tools with
                                      LangChain and LangGraph
                                      applications

  `langchain-tests`                   Shared test utilities and standard
                                      tests for integration packages

  `langchain-classic`                 Legacy LangChain implementations
                                      and compatibility functionality
  -----------------------------------------------------------------------

### 5.1 `langchain-classic` --- legacy compatibility

`langchain-classic` contains legacy chains, legacy functionality, and
compatibility components that were separated from the main `langchain`
package.

Use the current `langchain` package for new high-level agent development
unless a specific legacy component is required.

Do not confuse:

-   `langchain` --- the current main framework package.
-   `langchain-classic` --- the legacy compatibility package.
-   `langchain-core` --- the foundational abstractions package.

------------------------------------------------------------------------

## 6. What happened to `langchain-community`?

**Distribution:** `langchain-community`\
**Status at the reference date:** sunset; repository archived in June
2026.

Historically, `langchain-community` collected a broad range of
community-maintained third-party integrations in one package. The
project announced its sunset in May 2026, and the repository was
archived in June 2026.

The ecosystem direction is to distribute integrations as standalone
packages, allowing integrations to be maintained and released
independently.

Therefore:

-   It is important to recognise `langchain-community` when reading
    older tutorials and codebases.
-   Do not describe it as the current primary integration layer.
-   Prefer the relevant standalone integration package for new work.
-   Some legacy or less commonly used components may require migration
    or a compatibility package; verify the specific integration before
    removing an existing dependency.

------------------------------------------------------------------------

## 7. Extended ecosystem

The following products and frameworks are closely related to LangChain,
but they solve different problems.

### 7.1 LangGraph

**Package:** `langgraph`\
**Role:** Open-source framework for stateful, controllable agent and
workflow orchestration.

Key capabilities include:

-   Graph-based workflows with nodes and edges.
-   Explicit state management.
-   Conditional routing and cycles.
-   Checkpointing and persistence integrations.
-   Human-in-the-loop pauses and resumptions.
-   Streaming.
-   Multi-step and multi-agent orchestration patterns.

LangGraph can be used directly. LangChain's higher-level agent APIs also
use LangGraph as their runtime foundation.

Conceptual graph:

``` mermaid
flowchart TD
    START([Start]) --> PLAN["Plan node"]
    PLAN --> ROUTE{"Tool required?"}
    ROUTE -->|Yes| TOOL["Tool node"]
    TOOL --> CHECK["Review result"]
    CHECK --> PLAN
    ROUTE -->|No| RESPOND["Respond node"]
    RESPOND --> END([End])
```

This is a conceptual example, not a prescribed LangGraph implementation.

### 7.2 LangSmith

**Role:** Developer platform for testing, tracing, evaluating, and
monitoring LLM applications and agents.

Typical capabilities:

-   Tracing model, chain, and agent execution.
-   Inspecting inputs, outputs, intermediate steps, and errors.
-   Evaluating application behaviour against datasets or evaluators.
-   Managing prompts and experiments.
-   Monitoring application behaviour in production.

LangSmith is framework-agnostic. It can be used with LangChain/LangGraph
and other agent or model frameworks.

### 7.3 LangSmith Agent Server

**Role:** Runtime and API infrastructure for deploying and running
agents in production.

It provides capabilities such as:

-   APIs for assistants, threads, and runs.
-   Durable execution and persistence.
-   Task queues and background execution.
-   Streaming.
-   Human review/approval workflows.
-   Deployment and scaling options.

**Terminology note:** LangSmith Deployment was renamed **LangSmith Agent
Server** in November 2026. Older tutorials and documentation may still
use the previous name.

The distinction is:

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  LangGraph                           Build and orchestrate stateful
                                      workflows

  LangSmith                           Trace, evaluate, and monitor
                                      applications

  LangSmith Agent Server              Run and expose agents through
                                      production runtime infrastructure
  -----------------------------------------------------------------------

Agent Server is framework-agnostic; LangGraph is one supported way to
build the agent/workflow being deployed.

------------------------------------------------------------------------

## 8. How the pieces work together

Consider a typical application that accepts a user question, calls
Gemini, and returns a formatted answer.

``` mermaid
sequenceDiagram
    participant APP as Python application
    participant LC as LangChain Core
    participant MODEL as Google integration
    participant API as Google Gen AI service
    APP->>LC: Invoke composed Runnable
    LC->>LC: Format prompt
    LC->>MODEL: Invoke chat model interface
    MODEL->>API: Provider API request
    API-->>MODEL: Model response
    MODEL-->>LC: Standardised AI message
    LC->>LC: Parse output
    LC-->>APP: Parsed result
```

Responsibilities:

1.  **Application** --- supplies input, configuration, and
    application-specific logic.
2.  **Core** --- provides common messages, prompts, Runnable
    composition, and parsers.
3.  **Integration** --- translates the common model interface into the
    provider-specific API call.
4.  **External provider** --- performs inference and returns the model
    response.
5.  **Core/application** --- processes the response and returns the
    result.

For an agent workflow, LangChain's agent layer and/or LangGraph
coordinates model and tool execution. LangSmith can trace and evaluate
that execution; Agent Server can provide production runtime
infrastructure.

------------------------------------------------------------------------

## 9. Relating the architecture to the AI Engineering Workshop

The workshop uses these imports:

``` python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
```

Their architectural locations are:

  -----------------------------------------------------------------------------
  Workshop symbol            Package                    Architectural
                                                        responsibility
  -------------------------- -------------------------- -----------------------
  `ChatPromptTemplate`       `langchain-core`           Prompt abstraction

  `StrOutputParser`          `langchain-core`           Output parsing

  `ChatGoogleGenerativeAI`   `langchain-google-genai`   Gemini provider
                                                        integration
  -----------------------------------------------------------------------------

And this composition:

``` python
self._chain = self._prompt | model | self._parser
```

uses the Runnable/LCEL composition mechanism from `langchain-core`.

The chain is a composition of components; it is not a separate LLM. When
the application invokes the chain, LangChain coordinates the Runnable
execution, and the provider integration sends the model request to
Gemini.

This is the key architectural separation to remember:

-   **Core defines the contracts and composition mechanism.**
-   **The integration implements the provider connection.**
-   **The external model provider performs inference.**
-   **The application decides how to use the result.**

------------------------------------------------------------------------

## 10. Package selection guide

  -----------------------------------------------------------------------
  If you need to...                   Start with...
  ----------------------------------- -----------------------------------
  Compose prompts, models, and        `langchain-core`
  parsers                             

  Use common message and model        `langchain-core`
  abstractions                        

  Build a standard tool-using agent   `langchain`

  Implement explicit stateful graph   `langgraph`
  workflows                           

  Call Gemini                         `langchain-google-genai`

  Call OpenAI                         `langchain-openai`

  Use local Ollama models             `langchain-ollama`

  Split documents into chunks         `langchain-text-splitters`

  Connect MCP tools                   `langchain-mcp-adapters`

  Maintain an older chain-based       Assess `langchain-classic`
  application                         

  Trace and evaluate execution        `langsmith`

  Deploy agents on managed production LangSmith Agent Server
  runtime infrastructure              
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 11. Key architectural principles

1.  **Core is provider-neutral.** It defines interfaces and common
    abstractions rather than implementing every external provider.
2.  **Integrations are replaceable adapters.** Provider-specific
    packages implement common contracts, although capabilities and
    configuration differ by provider.
3.  **The main framework is higher-level than Core.** It offers
    application and agent-building abstractions.
4.  **LangGraph is an orchestration framework.** It provides explicit
    state and control flow and can be used independently.
5.  **LangSmith is a developer platform.** Observability and evaluation
    are distinct from the execution framework.
6.  **Agent Server is deployment/runtime infrastructure.** It is not the
    same package as LangGraph.
7.  **Package architecture evolves.** Check the documentation for the
    installed version, especially when following older tutorials.

------------------------------------------------------------------------

## 12. Official documentation and references

The following official references are the starting points for deeper
study. Prefer the API reference matching the versions installed in the
project.

### Package architecture and Core

-   [LangChain Python API reference
    overview](https://reference.langchain.com/python/langchain/overview)
-   [LangChain Core
    overview](https://reference.langchain.com/python/langchain-core)
-   [LangChain Core module
    reference](https://reference.langchain.com/python/langchain-core/langchain_core)

### Framework and integrations

-   [LangChain
    documentation](https://docs.langchain.com/oss/python/langchain/overview)
-   [Python integration packages
    reference](https://reference.langchain.com/python/integrations/overview)
-   [LangChain Classic API
    reference](https://reference.langchain.com/python/langchain-classic)
-   [LangChain MCP
    adapters](https://docs.langchain.com/oss/python/integrations/tools)

### Extended ecosystem

-   [LangGraph
    documentation](https://docs.langchain.com/oss/python/langgraph/overview)
-   [LangSmith documentation](https://docs.langchain.com/langsmith/home)
-   [LangSmith Agent
    Server](https://docs.langchain.com/langsmith/agent-server)
-   [Agent deployment
    options](https://docs.langchain.com/langsmith/deploy-overview)

### Architecture history

-   [Sunsetting `langchain-community` --- official repository
    announcement](https://github.com/langchain-ai/langchain-community/issues/674)
-   [LangChain's package architecture
    evolution](https://www.langchain.com/blog/the-new-langchain-architecture-langchain-core-v0-1-langchain-community-and-a-path-to-langchain-v0-1)

------------------------------------------------------------------------

## 13. Version and maintenance note

This document is an ecosystem architecture reference dated **29 December
2026**, not a lockfile or a guarantee that every listed package has the
same release cadence.

Before implementing against a package:

1.  Check the project's `pyproject.toml` or lockfile for the installed
    version.
2.  Open the matching official API reference.
3.  Confirm that the import and symbol are supported by that version.
4.  Treat older tutorials as historical until their APIs have been
    checked.

The architecture diagram is intentionally conceptual. It groups packages
by responsibility and does not claim that every package is a mandatory
dependency of every other package.
