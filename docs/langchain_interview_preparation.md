# LangChain Topic 9 — Technical Interview Preparation

**Project:** Technical Interview Answer Coach  
**Workshop:** AI Engineering Workshop  
**Scope:** LangChain Topic 9 only  
**Status:** Interview-preparation reference  
**Question set:** 15 questions

---

## How to use this document

These questions are designed for practical Senior/Principal Software Engineer interviews involving Python, LLM application engineering and LangChain.

The answers are grounded in the Technical Interview Answer Coach mini-project and the implementation details established during the workshop. They are model answers, not scripts to memorise. Be prepared to explain the reasoning in your own words and to discuss the actual code.

The mini-project has two main capabilities:

1. **Interview answer generation** — generate a model answer to a technical interview question.
2. **Candidate answer evaluation** — evaluate a candidate's answer against explicit criteria using rubric-based scores and explanations.

The implementation uses LangChain components, an injected chat model, prompt templates, an LCEL pipeline, structured/Pydantic data models and focused tests.

> **Scope boundary:** This document covers the existing Topic 9 implementation and the concepts needed to explain it. It does not assume that the project implements retries, fallback models, provider-side constrained decoding, streaming, persistence, observability or production deployment unless those capabilities are separately added.

---

## 1. Explain the architecture of your Technical Interview Answer Coach

**Interviewer:**  
“Tell me about the Technical Interview Answer Coach you built. What does it do, and how did you structure it?”

**Model answer:**

The Technical Interview Answer Coach is a small LangChain application with two responsibilities: generating model answers to technical interview questions and evaluating candidate answers against defined criteria.

I separated those responsibilities into distinct components. The answer generator builds a prompt, invokes an injected chat model and returns the generated answer. The candidate answer evaluator builds an evaluation prompt, invokes the model, parses the result and converts it into the application's evaluation model.

The design separates prompt construction, model invocation, output handling and domain-level data. The chat model is supplied through dependency injection rather than being created inside the business component. This makes the components easier to configure and test with a substitute model.

The goal was not to build a complete interview platform. It was to demonstrate a clear, testable LLM application using LangChain abstractions and structured evaluation.

**What the interviewer is assessing:**

- Whether you can explain the problem and the application's boundaries.
- Whether you understand the responsibilities of each component.
- Whether you can explain why separation and dependency injection matter.

---

## 2. What is LangChain responsible for in this application?

**Interviewer:**  
“Your application uses LangChain. What exactly does LangChain do here, and what is still the responsibility of the LLM?”

**Model answer:**

LangChain provides the application-side abstractions and composition mechanism. We use it to define prompt templates, work with a chat-model interface, compose the prompt, model and parser into a chain, and handle structured output processing.

The LLM is the component that performs the language-generation task. It interprets the prompt and generates the content or evaluation response.

LangChain does not itself make the model intelligent, and it does not guarantee that the generated content is correct. It orchestrates the interaction between the application and the model and provides reusable interfaces around that interaction.

In our project, the chain describes how the prompt is passed to the model and how the model response is processed. The actual language generation happens when the chain is invoked and the model is called.

**What the interviewer is assessing:**

- Understanding of framework versus model responsibilities.
- Whether you can distinguish orchestration from inference.
- Whether you avoid attributing model capabilities to LangChain.

---

## 3. Explain the LCEL pipeline in your answer generator

**Interviewer:**  
“I can see this in your code:”

```python
self._chain = self._prompt | model | self._parser
```

“What does the pipe operator mean, and what happens when the chain executes?”

**Model answer:**

This is LangChain Expression Language, or LCEL. The pipe operator composes runnable components into a sequence.

In this chain, the prompt template first receives the input variables and formats them into a prompt value. That prompt is passed to the chat model. The model generates a response, which is then passed to the output parser.

The chain is composed during initialisation, but the actual processing happens when the chain is invoked, for example through its `invoke` method. At invocation time, data flows through the components in sequence.

This composition keeps the workflow declarative. Instead of manually calling each component and passing intermediate values around, the chain describes the processing pipeline.

**What the interviewer is assessing:**

- Understanding of LCEL composition.
- Difference between constructing a chain and executing it.
- Awareness of the input and output flowing between runnables.

---

## 4. Why use a prompt template instead of constructing a prompt string manually?

**Interviewer:**  
“Why did you use a LangChain prompt template? Couldn't you just build a string and send it to the model?”

**Model answer:**

A manually constructed string could work for a very simple prompt. A prompt template is more useful when a prompt contains reusable instructions and variable input.

It makes the expected input variables explicit, separates prompt structure from runtime data, and makes the prompt easier to maintain and test. It also reduces ad hoc string concatenation and makes it clearer which information is supplied for each invocation.

In the Interview Answer Coach, the prompt contains the instructions for generating or evaluating an answer, while the actual interview question and candidate response are supplied as input.

A prompt template does not guarantee a good prompt or a good model response. It provides a structured and reusable way to construct the prompt.

**What the interviewer is assessing:**

- Maintainability and reuse.
- Separation of instructions from runtime data.
- Understanding that prompt templates do not validate semantic correctness.

---

## 5. Why inject the chat model instead of creating it inside the component?

**Interviewer:**  
“Why does your generator accept a model in its constructor? Why not instantiate the Gemini model inside `InterviewAnswerGenerator`?”

**Model answer:**

Injecting the model separates the component's responsibility from the choice and configuration of the model provider.

The generator depends on a chat-model abstraction rather than being tightly coupled to a particular provider. The application composition layer can decide which model implementation and configuration to supply.

It also improves testability. Unit tests can supply a controlled fake or test chat model, avoiding real network calls, API credentials, latency and unpredictable model responses.

This makes it easier to change the provider or model configuration without changing the generator's core logic. Dependency injection also makes the component's dependency explicit.

**What the interviewer is assessing:**

- Dependency inversion and loose coupling.
- Testability.
- Separation between application composition and component behaviour.

---

## 6. What is an Output Parser, and what does it guarantee?

**Interviewer:**  
“What does the output parser do in your LangChain chain? Does it guarantee that the generated answer is correct?”

**Model answer:**

An output parser converts the model's response into the representation expected by the application. Depending on the parser, that may mean converting a response into a string, a structured object or another application-consumable format.

In our generator, the string output parser extracts a string representation of the model response. In the evaluation flow, structured parsing is used to turn the model's response into data that can be validated and converted into the application's evaluation models.

A parser can help enforce an output format, but it cannot establish that the content is factually correct, relevant or technically sound. Those qualities require separate evaluation. Parsing and schema validation address the shape and constraints of the data, not the truth of the model's claims.

**What the interviewer is assessing:**

- Parser responsibility.
- Difference between syntactic/schema validity and semantic correctness.
- Awareness of the limitations of LLM output processing.

---

## 7. What is the difference between structured output and an Output Parser in LangChain?

**Interviewer:**  
“Are structured output and an Output Parser the same thing? Explain the difference.”

**Model answer:**

They are related, but they are not the same concept.

Structured output describes the goal: obtaining model output in a predictable structure, such as a Pydantic object, rather than relying on free-form text.

An output parser is one mechanism that can help achieve that goal. It processes the model's response and converts it into the required representation. Depending on the approach, LangChain can also use model/provider structured-output capabilities to request data conforming to a schema.

The distinction is between the desired result and a mechanism used to obtain or process it. A parser may interpret and validate a response after generation, whereas provider-supported structured output can constrain the response format as part of the model request. The exact behaviour depends on the model integration and the approach used.

In either case, schema conformity does not prove that the content is correct.

**What the interviewer is assessing:**

- Conceptual distinction between outcome and implementation mechanism.
- Awareness that structured output can be supported in different ways.
- Avoiding the claim that every structured-output approach is simply an output parser.

---

## 8. What happens if the model returns malformed structured output?

**Interviewer:**  
“Suppose the model returns content that does not match the expected schema. What happens, and how should the application deal with it?”

**Model answer:**

The result depends on the parsing and validation mechanism. If the response cannot be parsed or fails schema validation, the parsing or validation step raises an exception rather than returning a valid structured object.

In our chain, the parser is responsible for processing the model response. Pydantic validates data against the declared model fields and constraints when a Pydantic model is constructed or validated.

The application should not treat malformed output as a successful evaluation. It should allow the failure to be surfaced and handled at an appropriate application boundary, with a clear error outcome. The caller can then decide whether to report the failure, request a new attempt or apply another explicitly designed recovery strategy.

Our current implementation and tests verify that relevant parsing and model invocation failures propagate. We should not claim that automatic retries or fallback behaviour are implemented unless we add and test them.

**What the interviewer is assessing:**

- Understanding of the failure path.
- Clear separation between parsing, validation and application-level recovery.
- Honesty about what the implementation currently supports.

---

## 9. What is Pydantic doing in your application?

**Interviewer:**  
“Why did you introduce Pydantic models? Why not just pass dictionaries around?”

**Model answer:**

Pydantic gives us explicit data contracts. We can declare the expected fields and types and add validation rules, rather than relying on loosely structured dictionaries throughout the application.

When data is validated against a Pydantic model, the application gets a predictable object with named attributes. Invalid data can be rejected at the boundary where the model is constructed or validated.

In the evaluation flow, Pydantic models represent the structured evaluation response and its criterion scores. The domain-level rubric assessment then represents the result used by the application.

This improves readability, makes invalid states harder to pass downstream and gives tests clear contracts to verify. However, Pydantic validates data structure and declared constraints; it does not independently verify whether an LLM's technical judgement is correct.

**What the interviewer is assessing:**

- Data contracts and validation boundaries.
- Difference between data validation and business/semantic correctness.
- Practical reasons for typed models.

---

## 10. Why separate answer generation from candidate answer evaluation?

**Interviewer:**  
“Why didn't you put generation and evaluation into one large class?”

**Model answer:**

Generation and evaluation are different application responsibilities.

The generator takes an interview question and produces a model answer. The evaluator takes the question, a candidate's answer and evaluation criteria, then assesses the candidate's response.

They have different prompts, input requirements and output expectations. Keeping them separate makes each component easier to understand, test and evolve independently.

For example, we could adjust the evaluation rubric without changing the answer-generation component. We could also test generation and evaluation independently using controlled model responses.

This is a straightforward application of separation of concerns. It avoids a component with multiple unrelated responsibilities and keeps the code aligned with the application's use cases.

**What the interviewer is assessing:**

- Cohesion and separation of concerns.
- Testability and change isolation.
- Ability to justify a simple design without overengineering.

---

## 11. Explain the rubric used to evaluate a candidate answer

**Interviewer:**  
“How does your evaluator decide whether a candidate's answer is good?”

**Model answer:**

The evaluator uses explicit evaluation criteria rather than asking the model for an unrestricted overall opinion.

In this mini-project, the rubric assesses correctness, relevance and completeness. Each criterion receives a score from zero to two, with an explanation. The maximum total is six.

The rubric makes the evaluation more structured and gives the candidate feedback about different dimensions of the answer. Correctness considers whether the technical content is accurate. Relevance considers whether the response addresses the question. Completeness considers whether the important expected aspects have been covered.

The score provides a consistent structure, but it is still an LLM-based assessment. It can be affected by prompt quality, model limitations and ambiguity in the criteria. The rubric improves transparency and consistency; it does not make the judgement infallible.

**What the interviewer is assessing:**

- Understanding of rubric-based evaluation.
- Ability to explain each criterion.
- Awareness of subjective judgement and model limitations.

---

## 12. Why validate evaluation criteria, including missing, duplicate and unexpected criteria?

**Interviewer:**  
“Your evaluator checks for missing, duplicate and unexpected criteria. Why is that necessary?”

**Model answer:**

The evaluator expects an assessment for a defined set of criteria. If the model omits a criterion, returns one more than once or invents an unexpected criterion, the response does not satisfy the application's evaluation contract.

Checking for missing criteria ensures that every required dimension has been assessed. Checking for duplicates prevents one criterion from being counted more than once. Rejecting unexpected criteria prevents the model from silently changing the rubric.

Without these checks, the application could produce incomplete or misleading totals, or accept a response that is not comparable with other evaluations.

These checks validate the completeness and consistency of the returned evaluation structure. They do not prove that the scores themselves are fair or correct.

**What the interviewer is assessing:**

- Defensive validation.
- Protection of domain invariants.
- Understanding of why structured data must also be checked for business-rule consistency.

---

## 13. How did you test the LangChain components without relying on a live LLM for every test?

**Interviewer:**  
“LLM calls can be slow, costly and non-deterministic. How did you test your components reliably?”

**Model answer:**

We use controlled test doubles or fake chat-model implementations so that tests can exercise the application components without depending on a live provider call.

This lets us control the model response and verify how the component builds and invokes its chain, processes valid output and behaves when the model or parser fails.

The tests cover expected behaviour and important validation and failure cases. For example, the evaluator tests include valid evaluation behaviour and invalid criteria scenarios. We also verify that malformed model output and model invocation failures propagate as expected.

This gives us fast, repeatable unit tests. It does not replace integration testing against a real model provider, which is still useful for checking provider configuration, prompt behaviour and real response characteristics.

**What the interviewer is assessing:**

- Test isolation and determinism.
- Difference between unit and integration testing.
- Awareness of the limitations of mocks and fakes.

---

## 14. What are the main reliability limitations of this application, and what would you improve before production?

**Interviewer:**  
“Would you consider this application production-ready? What are the main risks?”

**Model answer:**

I would describe it as a focused workshop mini-project rather than a production-ready service.

The main risks come from the probabilistic nature of LLM responses. The model can generate incorrect technical content, misunderstand a question or return output that fails parsing or validation. Even a structurally valid evaluation can contain an inaccurate or inconsistent judgement.

Before production, I would define explicit reliability requirements and add capabilities based on those requirements. Areas to consider include bounded retries for transient failures, timeouts, provider error handling, monitoring, prompt and model version tracking, evaluation against a representative test dataset, and human review for high-impact decisions.

I would also measure the evaluator's consistency and agreement with human assessments rather than assuming that a valid score is a reliable score.

I would introduce these capabilities incrementally and test each one. They are potential improvements, not claims about what the current mini-project already implements.

**What the interviewer is assessing:**

- Production engineering judgement.
- Ability to identify LLM-specific failure modes.
- Prioritisation based on requirements rather than adding technology for its own sake.

---

## 15. If you had to evolve this application, how would you keep it maintainable as requirements grow?

**Interviewer:**  
“Suppose the application needs additional models, evaluation criteria and different interview types. How would you evolve the design without making it unnecessarily complex?”

**Model answer:**

I would preserve the current separation of responsibilities and evolve the design around concrete requirements.

The model should continue to be supplied through an abstraction so that provider selection and configuration remain outside the core generator and evaluator logic. Prompt instructions and evaluation criteria should be managed in a way that makes changes explicit and testable.

If different interview types require different evaluation criteria, I would represent those differences through clear configuration or dedicated rubric definitions rather than adding many conditional branches to one large evaluator.

I would extend the Pydantic contracts when the application genuinely needs new structured data, and add focused tests for each new behaviour. I would also retain tests that protect existing behaviour.

I would avoid introducing a more elaborate orchestration framework, persistence layer or abstraction until a real requirement justifies it. The aim is to keep the design cohesive, testable and easy to change.

**What the interviewer is assessing:**

- Extensibility without premature abstraction.
- Ability to preserve existing contracts.
- Pragmatic architecture and incremental evolution.

---

## Final revision checklist

Before using this project as an interview example, make sure you can explain these points without reading the answers:

- [ ] The two main capabilities: answer generation and candidate answer evaluation.
- [ ] The responsibilities of LangChain, the chat model and the application.
- [ ] How LCEL composes the prompt, model and parser.
- [ ] The difference between constructing a chain and invoking it.
- [ ] Why prompt templates are useful.
- [ ] Why the chat model is injected.
- [ ] The difference between structured output and an output parser.
- [ ] What parsing and Pydantic validation do—and do not—guarantee.
- [ ] How malformed output and model invocation failures are handled.
- [ ] Why generation and evaluation are separate components.
- [ ] How the correctness, relevance and completeness rubric works.
- [ ] Why missing, duplicate and unexpected criteria are rejected.
- [ ] How controlled model responses make tests deterministic.
- [ ] What is not yet implemented and what would be needed for production.
- [ ] How you would evolve the design without overengineering it.

## Important interview guidance

When discussing this project:

1. **Be precise about implementation.** Distinguish what the code currently does from what you would add in a production system.
2. **Explain trade-offs.** For example, a parser provides a useful boundary, but it cannot guarantee semantic correctness.
3. **Use evidence.** Refer to the tests and the component boundaries when explaining why you trust the implementation.
4. **Do not oversell the project.** A small, well-engineered application is a stronger interview example when you can explain its limitations honestly.
5. **Connect decisions to engineering outcomes.** Explain how dependency injection, separation of concerns and validation improve testability and maintainability.

---

**End of Topic 9 interview preparation — 15 questions.**
