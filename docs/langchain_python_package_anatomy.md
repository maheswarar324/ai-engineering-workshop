# LangChain Python Package Anatomy --- Common Modules and Classes

**Reference date:** 29 December 2026\
**Purpose:** A quick-reference map of commonly used LangChain Python
packages, modules, classes, and functions.

This is a curated map of commonly encountered public APIs, not an
exhaustive inventory of every symbol. Each important class or function
has a short purpose description beside it.

## How to read the hierarchy

``` text
Distribution package     # What you install
└── Python namespace     # What you import from
    └── Module           # Area of functionality
        └── Class/API    # What you use
```

For example:

``` text
langchain-core           # Installed distribution
└── langchain_core       # Python import namespace
    └── messages         # Module
        └── HumanMessage # Class representing human/user input
```

The distribution name uses a hyphen; the import namespace usually uses
an underscore.

## 1. Overall package map

``` mermaid
flowchart TB
    APP["Your Python application"]
    subgraph MAIN["Main LangChain packages"]
      LC["langchain<br/>High-level application and agent APIs"]
      CORE["langchain-core<br/>Shared abstractions and Runnables"]
      CLASSIC["langchain-classic<br/>Legacy components"]
      SPLIT["langchain-text-splitters<br/>Text splitting"]
      MCP["langchain-mcp-adapters<br/>MCP interoperability"]
      TESTS["langchain-tests<br/>Integration test utilities"]
    end
    subgraph PROVIDERS["Provider integrations"]
      GOOGLE["langchain-google-genai"]
      OPENAI["langchain-openai"]
      ANTHROPIC["langchain-anthropic"]
      AWS["langchain-aws"]
      OLLAMA["langchain-ollama"]
      OTHER["Other provider packages"]
    end
    APP --> LC
    APP --> CORE
    APP --> GOOGLE
    LC --> CORE
    CLASSIC --> CORE
    SPLIT --> CORE
    MCP --> CORE
    TESTS --> CORE
    GOOGLE --> CORE
    OPENAI --> CORE
    ANTHROPIC --> CORE
    AWS --> CORE
    OLLAMA --> CORE
    OTHER --> CORE
```

  ---------------------------------------------------------------------------------
  Distribution                 Import namespace             Responsibility
  ---------------------------- ---------------------------- -----------------------
  `langchain-core`             `langchain_core`             Common abstractions,
                                                            messages, prompts,
                                                            parsers, Runnables

  `langchain`                  `langchain`                  Higher-level
                                                            application and agent
                                                            APIs

  `langchain-google-genai`     `langchain_google_genai`     Google Gemini
                                                            integration

  `langchain-openai`           `langchain_openai`           OpenAI integration

  `langchain-anthropic`        `langchain_anthropic`        Anthropic integration

  `langchain-aws`              `langchain_aws`              AWS integrations

  `langchain-ollama`           `langchain_ollama`           Ollama integration

  `langchain-text-splitters`   `langchain_text_splitters`   Text/document splitting

  `langchain-mcp-adapters`     `langchain_mcp_adapters`     MCP adapters

  `langchain-classic`          `langchain_classic`          Legacy functionality

  `langchain-tests`            `langchain_tests`            Integration testing
                                                            utilities
  ---------------------------------------------------------------------------------

The integrations shown are examples, not an exhaustive list.

------------------------------------------------------------------------

# Part A --- `langchain-core`

**Distribution:** `langchain-core`\
**Import namespace:** `langchain_core`

## 2. Core module anatomy

``` text
langchain_core
│
├── messages
│   ├── BaseMessage              # Common base class for conversation messages
│   ├── HumanMessage             # Represents input from a human/user
│   ├── SystemMessage            # Represents system instructions or context
│   ├── AIMessage                # Represents a response from the AI model
│   ├── ToolMessage              # Represents the result returned by a tool
│   └── AIMessageChunk           # Represents a partial AI response while streaming
│
├── language_models
│   ├── BaseLanguageModel        # Common base abstraction for language models
│   ├── BaseChatModel            # Interface/base class for chat-model integrations
│   └── BaseLLM                  # Interface/base class for completion-style LLMs
│
├── prompts
│   ├── PromptTemplate           # Creates reusable text prompts
│   ├── ChatPromptTemplate       # Creates structured prompts made of chat messages
│   ├── MessagesPlaceholder      # Inserts a list of messages into a chat prompt
│   ├── FewShotPromptTemplate    # Builds a text prompt using examples
│   └── FewShotChatMessagePromptTemplate # Inserts examples as chat messages
│
├── output_parsers
│   ├── BaseOutputParser         # Common base abstraction for output parsers
│   ├── StrOutputParser          # Extracts plain text from a model response
│   ├── JsonOutputParser         # Parses model output into JSON-compatible data
│   ├── PydanticOutputParser     # Parses and validates output using a Pydantic model
│   └── CommaSeparatedListOutputParser # Parses comma-separated output into a list
│
├── runnables
│   ├── Runnable                 # Common interface for executable components
│   ├── RunnableSequence         # Executes Runnables one after another
│   ├── RunnableParallel         # Runs multiple Runnable branches with the same input
│   ├── RunnableLambda           # Wraps a Python function as a Runnable
│   ├── RunnablePassthrough      # Passes input through, optionally adding fields
│   ├── RunnableBranch           # Chooses a Runnable branch based on a condition
│   └── RunnableConfig           # Carries execution configuration such as tags and callbacks
│
├── tools
│   ├── BaseTool                 # Base abstraction for a tool
│   ├── StructuredTool           # Tool with a structured input schema
│   └── tool                     # Decorator that converts a Python function into a tool
│
├── documents
│   └── Document                 # Represents text content together with metadata
│
├── document_loaders
│   └── BaseLoader               # Common abstraction for loading documents from a source
│
├── retrievers
│   └── BaseRetriever            # Interface for retrieving relevant documents
│
├── vectorstores
│   └── VectorStore              # Interface for storing and searching vector embeddings
│
├── embeddings
│   └── Embeddings               # Interface for converting text into numerical vectors
│
├── callbacks
│   ├── BaseCallbackHandler      # Receives model, chain, and tool lifecycle events
│   └── BaseCallbackManager      # Manages callback handlers
│
├── outputs
│   ├── Generation               # Represents a generated text completion
│   ├── ChatGeneration           # Represents a generated chat message
│   └── LLMResult                # Holds results from an LLM call
│
└── exceptions
    └── OutputParserException    # Indicates that output parsing failed
```

## 3. Messages --- what each message class is for

  -----------------------------------------------------------------------
  Class                               Used for
  ----------------------------------- -----------------------------------
  `HumanMessage`                      Carry a user's message to the model

  `SystemMessage`                     Supply instructions or context from
                                      the application

  `AIMessage`                         Represent the model's response,
                                      including possible tool calls

  `ToolMessage`                       Return a tool's result to the
                                      conversation

  `AIMessageChunk`                    Represent part of a streamed model
                                      response
  -----------------------------------------------------------------------

Example:

``` python
from langchain_core.messages import HumanMessage, SystemMessage

messages = [
    SystemMessage(content="You are a helpful Python tutor."),
    HumanMessage(content="Explain dependency injection."),
]

response = model.invoke(messages)
```

A message is not the model. It is a structured unit of conversation
input or output. A list of messages supplies conversation context.

## 4. Prompts

  ------------------------------------------------------------------------
  Class                                Used for
  ------------------------------------ -----------------------------------
  `PromptTemplate`                     Build a reusable text prompt

  `ChatPromptTemplate`                 Build a reusable prompt consisting
                                       of chat messages

  `MessagesPlaceholder`                Insert conversation history or
                                       another list of messages

  `FewShotPromptTemplate`              Add examples to a text prompt

  `FewShotChatMessagePromptTemplate`   Add examples as chat messages
  ------------------------------------------------------------------------

Example:

``` python
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a concise Python tutor."),
        MessagesPlaceholder("history", optional=True),
        ("human", "{question}"),
    ]
)
```

## 5. Output parsers

  -----------------------------------------------------------------------
  Class                               Used for
  ----------------------------------- -----------------------------------
  `StrOutputParser`                   Extract text from an AI message

  `JsonOutputParser`                  Parse model output into
                                      JSON-compatible Python data

  `PydanticOutputParser`              Parse output into a Pydantic model
                                      and validate it

  `CommaSeparatedListOutputParser`    Parse comma-separated output into a
                                      list
  -----------------------------------------------------------------------

A parser transforms the model response; it does not itself call the
model.

## 6. Runnables and LCEL

  Class                   Used for
  ----------------------- -----------------------------------------------
  `Runnable`              Defines the common execution interface
  `RunnableSequence`      Runs components sequentially
  `RunnableParallel`      Runs multiple branches using the same input
  `RunnableLambda`        Makes a Python callable usable as a Runnable
  `RunnablePassthrough`   Passes input through, optionally adding data
  `RunnableBranch`        Routes input to a branch based on a condition

Example:

``` python
chain = prompt | model | parser
result = chain.invoke({"question": "What is dependency injection?"})
```

The `|` operator composes Runnable-compatible components. The composed
sequence is itself a Runnable.

  Method        Used for
  ------------- --------------------------------------------
  `invoke()`    Execute one input
  `ainvoke()`   Execute one input asynchronously
  `batch()`     Execute multiple inputs
  `abatch()`    Execute multiple inputs asynchronously
  `stream()`    Receive output chunks as they are produced
  `astream()`   Receive output chunks asynchronously

## 7. Tools

  -----------------------------------------------------------------------
  Class/function                      Used for
  ----------------------------------- -----------------------------------
  `BaseTool`                          Base abstraction for tool
                                      implementations

  `StructuredTool`                    Define a tool with structured
                                      arguments

  `@tool`                             Convert a Python function into a
                                      tool with a schema derived from its
                                      signature/docstring
  -----------------------------------------------------------------------

Example:

``` python
from langchain_core.tools import tool


@tool
def get_weather(city: str) -> str:
    """Get weather information for a city."""
    return f"Weather information for {city}"
```

## 8. Documents and retrieval

  -----------------------------------------------------------------------
  Module                  Class/interface         Used for
  ----------------------- ----------------------- -----------------------
  `documents`             `Document`              Holds text content and
                                                  metadata

  `document_loaders`      `BaseLoader`            Defines a common
                                                  document-loading
                                                  interface

  `retrievers`            `BaseRetriever`         Retrieves relevant
                                                  documents for a query

  `vectorstores`          `VectorStore`           Stores vectors and
                                                  performs similarity
                                                  search

  `embeddings`            `Embeddings`            Converts text into
                                                  numerical vectors
  -----------------------------------------------------------------------

Typical retrieval flow:

``` mermaid
flowchart TD
    SOURCE["Source documents"] --> LOADER["Document loader"]
    LOADER --> SPLIT["Text splitter"]
    SPLIT --> EMBED["Embedding model"]
    EMBED --> STORE["Vector store"]
    QUESTION["User question"] --> QEMBED["Query embedding"]
    QEMBED --> STORE
    STORE --> RETRIEVE["Relevant documents"]
    RETRIEVE --> PROMPT["Prompt with context"]
    PROMPT --> MODEL["Chat model"]
    MODEL --> ANSWER["Answer"]
```

A `Document` is not the same thing as a chat message. A document is
typically used as source content in loading, indexing, and retrieval
workflows.

## 9. Callbacks and result types

  -------------------------------------------------------------------------
  Module                  Class/type                Used for
  ----------------------- ------------------------- -----------------------
  `callbacks`             `BaseCallbackHandler`     Receives lifecycle
                                                    events from model,
                                                    chain, or tool
                                                    execution

  `callbacks`             `BaseCallbackManager`     Manages callback
                                                    handlers

  `outputs`               `Generation`              Represents a generated
                                                    text completion

  `outputs`               `ChatGeneration`          Represents a generated
                                                    chat message

  `outputs`               `LLMResult`               Holds lower-level LLM
                                                    call results

  `exceptions`            `OutputParserException`   Indicates that output
                                                    parsing failed
  -------------------------------------------------------------------------

------------------------------------------------------------------------

# Part B --- `langchain`

**Distribution:** `langchain`\
**Import namespace:** `langchain`

## 10. Main framework module anatomy

``` text
langchain
│
├── agents
│   ├── create_agent()           # Creates an agent that can use tools
│   ├── AgentState               # Represents the state used by an agent
│   ├── AgentMiddleware          # Base abstraction for agent middleware
│   ├── ToolStrategy             # Uses tool calling to obtain structured output
│   └── ProviderStrategy         # Uses provider-native structured output when supported
│
├── chat_models
│   └── init_chat_model()        # Initialises a chat model using a provider/model identifier
│
├── messages
│   ├── HumanMessage             # Convenient import for human/user input
│   ├── SystemMessage            # Convenient import for system instructions
│   ├── AIMessage                # Convenient import for AI output
│   └── ToolMessage              # Convenient import for tool results
│
├── tools
│   └── ToolRuntime              # Provides runtime context to tools in supported agent APIs
│
└── rate_limiters
    └── InMemoryRateLimiter      # Applies an in-memory request rate limit
```

The exact public surface and availability of individual symbols can vary
by LangChain version. Verify imports against the installed version.

## 11. Agents

  -----------------------------------------------------------------------
  API                                 Used for
  ----------------------------------- -----------------------------------
  `create_agent()`                    Create an agent that coordinates a
                                      model and tools

  `AgentState`                        Define or inspect the agent's state
                                      structure

  `AgentMiddleware`                   Add behaviour around
                                      agent/model/tool execution

  `ToolStrategy`                      Request structured output using
                                      tool calling

  `ProviderStrategy`                  Request structured output using
                                      provider-native capabilities
  -----------------------------------------------------------------------

Example:

``` python
from langchain.agents import create_agent

agent = create_agent(
    model=model,
    tools=[get_weather],
    system_prompt="You are a helpful assistant.",
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is the weather in London?"}]}
)
```

## 12. Model initialisation

  -----------------------------------------------------------------------
  API                                 Used for
  ----------------------------------- -----------------------------------
  `init_chat_model()`                 Create a chat model using a
                                      provider/model identifier and
                                      configuration

  -----------------------------------------------------------------------

Example:

``` python
from langchain.chat_models import init_chat_model

model = init_chat_model(
    "YOUR_MODEL_NAME",
    model_provider="google_genai",
)
```

Provider packages still supply the actual integration implementation.

------------------------------------------------------------------------

# Part C --- Provider integrations

## 13. Google Gemini

**Distribution:** `langchain-google-genai`\
**Import namespace:** `langchain_google_genai`

``` text
langchain_google_genai
└── ChatGoogleGenerativeAI     # Connects LangChain chat-model calls to Google's Gemini service
```

Example:

``` python
from langchain_google_genai import ChatGoogleGenerativeAI

model = ChatGoogleGenerativeAI(
    model="YOUR_GEMINI_MODEL",
    temperature=0,
)
```

The provider integration handles provider-specific request/response
mapping. Google's service performs the inference.

## 14. Other commonly encountered provider packages

``` text
langchain_openai
└── ChatOpenAI                 # Connects LangChain to OpenAI chat models

langchain_anthropic
└── ChatAnthropic              # Connects LangChain to Anthropic Claude models

langchain_aws
├── ChatBedrock                # Chat-model integration for supported Amazon Bedrock models
└── BedrockEmbeddings          # Embedding integration for supported Bedrock embedding models

langchain_ollama
└── ChatOllama                 # Connects LangChain to chat models served by Ollama

langchain_huggingface
└── ChatHuggingFace            # Chat-model integration for supported Hugging Face models
```

Class names and capabilities vary by integration release. Treat this
list as a navigation aid and verify exact imports in the relevant
package documentation.

------------------------------------------------------------------------

# Part D --- Supporting packages

## 15. `langchain-text-splitters`

**Import namespace:** `langchain_text_splitters`

``` text
langchain_text_splitters
├── TextSplitter                       # Base abstraction for splitting text
├── RecursiveCharacterTextSplitter     # Splits text recursively using separators
├── CharacterTextSplitter              # Splits text using a chosen separator
└── TokenTextSplitter                  # Splits text according to token length
```

## 16. `langchain-mcp-adapters`

**Import namespace:** `langchain_mcp_adapters`

``` text
langchain_mcp_adapters
├── MultiServerMCPClient       # Connects to multiple MCP servers
└── load_mcp_tools             # Loads MCP server tools for an agent application
```

Check the current adapter documentation for supported connection and
session lifecycle APIs.

## 17. `langchain-classic` and `langchain-tests`

-   `langchain-classic` --- contains legacy functionality separated from
    the current main package; mainly relevant to existing applications
    and migrations.
-   `langchain-tests` --- provides shared testing utilities and standard
    tests for developers maintaining LangChain integration packages.

------------------------------------------------------------------------

# Part E --- Quick reference

## 18. If you see this class, think of this purpose

  -----------------------------------------------------------------------
  Class/API                           Purpose
  ----------------------------------- -----------------------------------
  `HumanMessage`                      User's conversation input

  `SystemMessage`                     Application instructions for the
                                      model

  `AIMessage`                         Model response

  `ToolMessage`                       Tool execution result

  `ChatPromptTemplate`                Builds structured chat input

  `PromptTemplate`                    Builds text prompt input

  `PydanticOutputParser`              Converts output into a validated
                                      Pydantic object

  `StrOutputParser`                   Extracts response text

  `RunnableSequence`                  Sequential execution pipeline

  `RunnableParallel`                  Parallel execution branches

  `RunnableLambda`                    Python function wrapped as a
                                      Runnable

  `BaseChatModel`                     Common chat-model abstraction

  `ChatGoogleGenerativeAI`            Gemini-specific chat integration

  `BaseTool`                          Tool abstraction

  `Document`                          Content plus metadata

  `BaseRetriever`                     Document retrieval abstraction

  `VectorStore`                       Vector storage and
                                      similarity-search abstraction

  `Embeddings`                        Text-to-vector abstraction

  `create_agent()`                    Creates a tool-using agent
  -----------------------------------------------------------------------

## 19. How common components fit together

``` mermaid
flowchart TD
    USER["User question"] --> HUMAN["HumanMessage"]
    HUMAN --> PROMPT["ChatPromptTemplate"]
    PROMPT --> MODEL["Provider chat model<br/>e.g. ChatGoogleGenerativeAI"]
    MODEL --> AIMSG["AIMessage"]
    AIMSG --> PARSER["Output parser"]
    PARSER --> RESULT["Application result"]
    MODEL -. "May request a tool" .-> TOOL["Tool"]
    TOOL --> TOOLMSG["ToolMessage"]
    TOOLMSG --> MODEL
```

For an LCEL chain, the prompt, model, and parser are composed as
Runnables. For an agent, the agent runtime coordinates model and tool
execution.

------------------------------------------------------------------------

# 20. Official API references

Use documentation matching the versions installed in your project.

-   [LangChain Python API
    overview](https://reference.langchain.com/python/langchain/overview)
-   [LangChain Core
    API](https://reference.langchain.com/python/langchain-core)
-   [Core
    messages](https://reference.langchain.com/python/langchain-core/messages)
-   [Core language
    models](https://reference.langchain.com/python/langchain-core/language_models)
-   [Core
    prompts](https://reference.langchain.com/python/langchain-core/prompts)
-   [Core output
    parsers](https://reference.langchain.com/python/langchain-core/output_parsers)
-   [Core
    Runnables](https://reference.langchain.com/python/langchain-core/runnables)
-   [Core
    tools](https://reference.langchain.com/python/langchain-core/tools)
-   [Core
    documents](https://reference.langchain.com/python/langchain-core/documents)
-   [LangChain
    agents](https://reference.langchain.com/python/langchain/agents)
-   [Python integrations
    catalogue](https://reference.langchain.com/python/integrations/overview)
-   [Google GenAI
    integration](https://reference.langchain.com/python/integrations/langchain_google_genai)
-   [Text
    splitters](https://reference.langchain.com/python/langchain-text-splitters)

## Maintenance note

This is a curated map of commonly used APIs, not an exhaustive class
inventory. Public APIs, import paths, and package contents can change.
For the AI Engineering Workshop, use `pyproject.toml` and the lockfile
to establish installed versions, then verify exact symbols and
signatures against those versions' API references.
