# Prompt Engineering

> AI Engineering Workshop · Lesson 2\
> Status: Completed · Last updated: 21 December 2026

## 1. Learning objectives

-   Explain prompt engineering and why it matters when using an LLM.
-   Identify the main elements of a well-structured prompt.
-   Separate instructions, context, constraints and output requirements.
-   Apply zero-shot, one-shot and few-shot prompting.
-   Build reusable prompt templates in Python.
-   Use role-based, instruction-focused, context-rich and
    structured-output patterns.
-   Refine prompts iteratively and assess response quality.
-   Implement basic prompt-evaluation utilities for consistency,
    accuracy and JSON output validation.

## 2. What is prompt engineering?

Prompt engineering is the practice of designing and refining the input
provided to an LLM so that it produces outputs that better meet a task's
requirements.

It is not the same as training or fine-tuning a model. Prompt
engineering works with the model at inference time by shaping the
instructions, context, examples and output requirements supplied to it.

A prompt cannot guarantee correctness. It can reduce ambiguity and guide
model behaviour, but outputs still need evaluation and, where
appropriate, validation.

### Why it matters

A vague prompt leaves more room for the model to interpret the task. A
clear prompt communicates the intended task, relevant information,
boundaries and expected response format.

Good prompts can improve relevance, consistency and usability. They can
also make application behaviour easier to test because expected output
characteristics are more explicit.

## 3. Anatomy of a prompt

A useful prompt may contain the following elements:

1.  **Role:** the perspective or expertise the model should adopt.
2.  **Task/instruction:** what the model must do.
3.  **Context:** information needed to perform the task.
4.  **Constraints:** rules, boundaries and things to avoid.
5.  **Output format:** the structure and format expected in the
    response.
6.  **Examples:** demonstrations of the expected input/output
    relationship, when useful.

Not every prompt needs every element. Include the information that helps
the model complete the specific task.

### Example

``` text
Role:
You are a support-ticket classification assistant.

Task:
Classify the supplied ticket into one category.

Context:
The ticket was submitted by a customer of an online retailer.

Constraints:
Use only the supplied ticket. Do not invent missing details.

Output:
Return a JSON object with a category and a short reason.

Ticket:
"My parcel has not arrived, although tracking says delivered."
```

This prompt makes the task, context, constraints and output expectation
explicit.

## 4. Instructions, context and constraints

These elements serve different purposes:

-   **Instructions** tell the model what action to perform.
-   **Context** supplies information the model needs to perform the
    action.
-   **Constraints** define boundaries or conditions that the response
    must respect.

For example, "summarise this report" is an instruction; the report is
context; "use no more than five bullet points and do not add facts"
supplies constraints.

### Conflicting instructions

Prompts can contain contradictory or ambiguous requirements. For
example, asking for "exactly three bullet points" and "include five
separate bullet points" creates a conflict.

Avoid conflicting requirements. State priorities explicitly where
requirements genuinely have different levels of importance. Do not
assume that the model will resolve every conflict in the intended way.

## 5. Zero-shot, one-shot and few-shot prompting

These approaches describe how many examples are included in the prompt.

### 5.1 Zero-shot prompting

The model receives instructions but no task examples.

``` text
Classify the sentiment of this review as positive, negative or neutral:
"The delivery was late and the packaging was damaged."
```

Zero-shot prompting is a useful starting point when the task can be
explained clearly.

### 5.2 One-shot prompting

The prompt includes one example to demonstrate the expected behaviour.

``` text
Review: "Excellent service and quick delivery."
Sentiment: Positive

Review: "The delivery was late and the packaging was damaged."
Sentiment:
```

### 5.3 Few-shot prompting

The prompt includes multiple examples to demonstrate the desired
input/output pattern.

``` text
Review: "Excellent service and quick delivery."
Sentiment: Positive

Review: "The product stopped working after one day."
Sentiment: Negative

Review: "The product arrived yesterday."
Sentiment: Neutral

Review: "The delivery was late and the packaging was damaged."
Sentiment:
```

Examples can help communicate labels, formatting and edge-case
expectations. They consume context tokens, so choose representative
examples rather than adding examples without purpose.

We compared prompting approaches through practical Gemini experiments
and considered the effect of examples on prompt token usage.

## 6. Reusable prompt templates

A prompt template separates a reusable instruction structure from values
supplied at runtime.

``` python
template = """
Classify the sentiment of the following review.

Review:
{review}

Return one label: positive, negative or neutral.
"""

prompt = template.format(
    review="The delivery was late and the packaging was damaged."
)
```

Benefits include:

-   Reuse across multiple inputs.
-   Separation of static instructions from dynamic data.
-   Easier testing and maintenance.
-   A clearer migration path to framework-based prompt templates, such
    as those provided by LangChain.

### Template validation

Validate dynamic inputs where necessary. Consider missing values, empty
strings, unexpected types and untrusted content. Keep data separate from
instructions and make it clear which supplied text is input to be
analysed rather than an instruction to follow.

Python string formatting is sufficient for simple examples. A framework
template becomes useful when prompt composition, variables, message
roles or integration with a model pipeline become more complex.

## 7. Common prompt patterns

### 7.1 Role-based prompting

Give the model a role or perspective relevant to the task.

``` text
Act as an experienced Python code reviewer.
Review the supplied function for correctness and readability.
```

A role helps frame the response but does not give the model real-world
credentials or guarantee expert-level accuracy.

### 7.2 Instruction-focused prompting

State the task directly and precisely.

``` text
Extract the dates mentioned in the supplied text.
Return only the dates in ISO 8601 format.
```

### 7.3 Context-rich prompting

Supply the background information needed to interpret the task.

``` text
You are analysing customer feedback for an online retailer.
Use the following product and order context when classifying the complaint:
...
```

Only provide relevant context. Unnecessary context increases token usage
and can distract from the task.

### 7.4 Structured-output prompting

Specify the expected response structure, such as JSON with named fields.

``` text
Return a JSON object with:
- sentiment: positive, negative or neutral
- reason: a short explanation

Do not include Markdown fences or additional commentary.
```

A prompt requesting JSON does not guarantee valid JSON. Parse the result
and validate its structure and values in application code. For
production workflows, use provider-supported structured output or
schema-constrained generation where available, and still handle
failures.

### 7.5 Iterative refinement

Prompt engineering is often an iterative process:

1.  Define the task and expected output.
2.  Write an initial prompt.
3.  Run representative examples.
4.  Inspect incorrect, incomplete or inconsistent responses.
5.  Identify ambiguity or missing constraints.
6.  Refine the prompt.
7.  Re-run the same evaluation examples.
8.  Compare results and retain changes that improve the outcome.

Change one meaningful aspect at a time where practical. This makes it
easier to understand why results changed.

### 7.6 Combining patterns

Patterns can be combined. For example, a role-based prompt can include
context, explicit instructions, constraints and a JSON output contract.
The goal is clarity, not maximum prompt length.

## 8. Prompt evaluation

A prompt should be evaluated against the task it is intended to perform.
A response that sounds convincing is not necessarily correct.

Our workshop introduced and implemented basic evaluation utilities.

### 8.1 Accuracy

Accuracy compares model outputs with expected outputs.

For exact-match evaluation:

\[ `\text{Accuracy}`{=tex} =
`\frac{\text{Number of correct predictions}}`{=tex}
{`\text{Total predictions}`{=tex}} `\times 100`{=tex} \]

Example: if 8 of 10 classifications match the expected labels, accuracy
is 80%.

Exact-match accuracy is useful for tasks with clearly defined expected
labels. It may be too strict for open-ended natural-language answers,
where semantic or rubric-based evaluation may be more appropriate.

### 8.2 Consistency

Consistency measures how often repeated responses agree under the
evaluation method.

In our workshop utility, consistency is based on the frequency of the
most common response:

\[ `\text{Consistency}`{=tex} =
`\frac{\text{Count of most frequent response}}`{=tex}
{`\text{Total responses}`{=tex}} `\times 100`{=tex} \]

For example, if four of five repeated responses are identical, the
consistency score is 80%.

This is a simple measure, not a complete measure of quality. A model can
consistently produce the same incorrect answer. Consistency and accuracy
therefore measure different properties.

### 8.3 JSON output validation

The workshop also implemented JSON output validation. The utility checks
whether the response:

-   Can be parsed as valid JSON.
-   Is a JSON object rather than another JSON type.
-   Contains the required keys.

This is structural validation, not proof that the values are
semantically correct. Real applications should also validate field
types, allowed values, required business rules and schema-specific
constraints.

### 8.4 Evaluation limitations

-   Small test sets may not represent real usage.
-   Exact string comparisons can treat semantically equivalent answers
    as different.
-   Repeated identical outputs do not prove correctness.
-   Model or prompt changes can alter behaviour.
-   Evaluation examples should cover normal cases, edge cases and known
    failure modes.

Keep a stable evaluation set when comparing prompt versions so that
improvements and regressions can be observed.

## 9. Practical implementation and tests

The workshop's evaluation package contains focused utilities:

-   `calculate_accuracy` -- compares expected and actual outputs and
    calculates an exact-match percentage.
-   `calculate_consistency` -- calculates the percentage represented by
    the most frequent response.
-   `validate_json_output` -- checks JSON parsing, object shape and
    required keys.

Unit tests cover:

-   All-identical, partially consistent and fully different responses.
-   Accuracy at different match rates.
-   Mismatched expected and actual list lengths.
-   Valid JSON with required keys.
-   Missing required keys.
-   Invalid JSON.
-   JSON values that are not objects.

The Gemini integration also allowed us to experiment with prompts and
observe generated responses and token usage.

At the Git checkpoint on 21 December 2026, the complete workshop suite
had **43 passing tests**, and Ruff lint and formatting checks passed.

## 10. Engineering considerations

-   Treat prompts as versioned application artefacts when behaviour
    depends on them.
-   Keep dynamic user data separate from trusted instructions.
-   Do not place secrets in prompts.
-   Validate model output before using it in downstream operations.
-   Use representative evaluation datasets.
-   Monitor token usage, latency and failure rates.
-   Test prompt changes for regressions.
-   Avoid assuming that a role description or instruction guarantees
    model behaviour.
-   Consider prompt injection when untrusted text is included in the
    context.

Prompt engineering is one part of reliable LLM application design; it
does not replace application-level validation, access control or
security controls.

## 11. Interview preparation

### What is prompt engineering?

Prompt engineering is the design and refinement of instructions,
context, examples, constraints and output requirements supplied to an
LLM at inference time to improve how well its response meets a task.

### What is the difference between prompt engineering and fine-tuning?

Prompt engineering changes the input supplied to an existing model.
Fine-tuning updates model parameters using additional training data and
a training process. They address different needs and have different cost
and operational implications.

### Explain zero-shot, one-shot and few-shot prompting.

Zero-shot provides instructions without examples; one-shot provides one
example; few-shot provides multiple examples to demonstrate the expected
behaviour.

### Why use prompt templates?

Templates separate reusable instructions from runtime values. They
improve reuse and maintainability and make it easier to test prompt
construction and integrate prompts into model pipelines.

### Does asking for JSON guarantee valid JSON?

No. The model may still return malformed JSON or an unexpected
structure. Parse and validate the response in application code, and use
schema-constrained features where appropriate.

### What is the difference between accuracy and consistency?

Accuracy compares outputs with expected answers. Consistency measures
agreement across repeated outputs. A model can be consistent but
consistently wrong, so both measures provide different information.

### How would you evaluate a prompt change?

Use a stable, representative test set, compare outputs against expected
results or an evaluation rubric, measure relevant quality metrics,
inspect failure cases and check for regressions. Also monitor
operational measures such as token usage and latency.

## 12. Key takeaways

-   Prompt engineering guides model behaviour through better-designed
    input; it does not retrain the model.
-   Clear tasks, relevant context, explicit constraints and output
    requirements reduce ambiguity.
-   Zero-shot, one-shot and few-shot prompting offer different ways to
    guide a model.
-   Templates make prompts reusable and easier to test.
-   Structured output must be validated by the application.
-   Accuracy and consistency are complementary, not interchangeable.
-   Iterative refinement should be driven by repeatable evaluation
    rather than intuition alone.

## 13. References

-   [Google Gemini API
    documentation](https://ai.google.dev/gemini-api/docs)
-   [Google Gen AI Python
    SDK](https://github.com/googleapis/python-genai)
-   [LangChain
    documentation](https://python.langchain.com/docs/introduction/)
-   [Python string
    formatting](https://docs.python.org/3/library/string.html)
-   [Python JSON
    documentation](https://docs.python.org/3/library/json.html)
