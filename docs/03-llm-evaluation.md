# LLM Evaluation

> AI Engineering Workshop · Lesson 3\
> Status: In progress · Last updated: 27 December 2026

## 1. Learning objectives

-   Explain why LLM outputs need systematic evaluation.
-   Distinguish deterministic metrics from qualitative rubric
    assessment.
-   Understand the limitations of exact-match and consistency metrics.
-   Build a small, reusable evaluation dataset.
-   Represent human rubric assessments as validated application models.
-   Understand LLM-as-a-Judge and compare automated judgements with
    human assessments.

## 2. Why evaluate LLM outputs?

LLM responses can be fluent and plausible while still being incorrect,
irrelevant or incomplete. Evaluation provides repeatable evidence about
whether a model response meets the requirements of a task.

Evaluation should be matched to the task. Classification may support
exact-match accuracy, while open-ended explanations often need
qualitative criteria. No single metric captures every aspect of response
quality.

A useful evaluation workflow is:

1.  Define representative evaluation examples.
2.  Generate responses using a known model and prompt configuration.
3.  Apply suitable deterministic metrics.
4.  Assess qualitative response quality against an explicit rubric.
5.  Inspect failure cases and compare changes over time.

## 3. Evaluation dataset

The workshop uses an application-owned evaluation dataset. Each
`EvaluationExample` contains the information needed to evaluate one
case, including:

-   `id` --- stable identifier for the example.
-   `question` --- the task or question supplied to the model.
-   `context` --- supporting information, where applicable.
-   `reference_answer` --- expected or reference response used by the
    evaluation.
-   `evaluation_criteria` --- criteria relevant to qualitative
    assessment.

The dataset is deliberately small and practical for learning. It should
include representative cases and known edge cases, but it should not be
treated as proof of production-level model quality.

Keep the evaluation dataset stable when comparing prompt or model
changes. Changing the test set at the same time makes comparisons harder
to interpret.

## 4. Deterministic evaluation

Deterministic evaluation applies explicit rules or calculations to model
outputs. It is generally repeatable for the same inputs and outputs.

### 4.1 Accuracy

Accuracy compares actual outputs with expected outputs. In an
exact-match implementation, a prediction is counted as correct only when
it matches its expected value according to the comparison rule.

\[ `\text{Accuracy}`{=tex} =
`\frac{\text{Number of exact matches}}{\text{Number of predictions}}`{=tex}
`\times 100`{=tex} \]

Exact-match accuracy is useful when outputs have a clearly defined
expected value, such as a classification label. It can be too strict for
natural-language responses where different wording may express the same
meaning.

### 4.2 Consistency

Consistency measures agreement across repeated responses to the same
input. The workshop's simple consistency utility uses the frequency of
the most common response:

\[ `\text{Consistency}`{=tex} =
`\frac{\text{Count of most frequent response}}{\text{Total responses}}`{=tex}
`\times 100`{=tex} \]

Consistency does not establish correctness. A model can repeatedly
produce the same incorrect answer.

### 4.3 Concept coverage

Concept coverage checks whether expected concepts appear in a generated
response using literal matching. It is useful as a simple deterministic
signal that certain expected terms or concepts were mentioned.

Its limitation is important: literal matching does not establish that a
concept was explained correctly or meaningfully. Synonyms and equivalent
explanations may also be missed. Concept coverage should therefore be
treated as a narrow signal, not a semantic quality score.

### 4.4 Structural output validation

The workshop also includes JSON output validation. Structural checks can
establish whether output is parseable JSON, has the expected top-level
object shape and contains required keys.

Valid structure does not prove that values are factually correct or
satisfy domain rules. Application-level validation remains necessary.

## 5. Human rubric-based evaluation

A rubric defines explicit criteria and scoring rules for assessing
qualitative response quality.

The workshop's initial rubric uses three criteria:

  Criterion      Assessment question
  -------------- -------------------------------------------------
  Correctness    Is the technical information accurate?
  Relevance      Does the response answer the question directly?
  Completeness   Does it cover the important concepts?

Each criterion receives a score from 0 to 2:

    Score Meaning
  ------- -------------------------------
        0 Does not meet the criterion
        1 Partially meets the criterion
        2 Fully meets the criterion

A short explanation records why the score was assigned. This makes the
assessment more interpretable than a score alone.

### 5.1 Individual criterion model

`EvaluationCriterionScore` represents one criterion assessment:

``` python
EvaluationCriterionScore(
    criterion="correctness",
    score=2,
    explanation="The technical explanation is accurate.",
)
```

The model is a frozen dataclass with these fields:

-   `criterion: str`
-   `score: int`
-   `explanation: str`

It rejects scores outside the agreed 0--2 range and is immutable after
construction.

### 5.2 Aggregate assessment model

`RubricAssessment` represents the complete assessment for one evaluation
example:

``` python
RubricAssessment(
    evaluation_id="EVAL-001",
    expected_criteria=("correctness", "relevance", "completeness"),
    criterion_scores=(
        EvaluationCriterionScore("correctness", 2, "Accurate."),
        EvaluationCriterionScore("relevance", 2, "Relevant."),
        EvaluationCriterionScore("completeness", 1, "Partially complete."),
    ),
)
```

It exposes calculated properties:

-   `total_score` --- sum of the criterion scores.
-   `maximum_score` --- two points for each expected criterion.
-   `percentage` --- total score divided by maximum score, multiplied by
    100.

For the example above, the result is 5 out of 6, or approximately
83.33%.

These values are calculated from the assessment data rather than stored
separately. This avoids redundant values becoming inconsistent.

### 5.3 Assessment integrity validation

`RubricAssessment` validates that:

-   The expected criteria collection is not empty.
-   No criterion is assessed more than once.
-   No criterion outside the expected rubric is assessed.
-   Every expected criterion has an assessment.

These checks prevent incomplete or inconsistent data from producing
misleading percentages. In particular, calculating a maximum score only
from the criteria that happened to be assessed could incorrectly make an
incomplete assessment appear to score 100%.

### 5.4 Deterministic metrics versus rubric assessment

These approaches measure different things:

  -----------------------------------------------------------------------
  Approach                What it measures        Main limitation
  ----------------------- ----------------------- -----------------------
  Accuracy                Agreement with expected Exact matching may be
                          outputs                 too strict

  Consistency             Agreement across        Repeated answers may
                          repeated outputs        all be wrong

  Concept coverage        Presence of expected    Presence does not prove
                          terms/concepts          understanding

  Human rubric            Judged quality against  Requires human
                          explicit criteria       judgement and
                                                  consistent scoring
  -----------------------------------------------------------------------

For example, a response may have concept coverage of 66.67% but receive
a human rubric score of 6/6. This is not necessarily contradictory:
literal concept matching and qualitative judgement measure different
properties.

## 6. LLM-as-a-Judge --- planned learning

LLM-as-a-Judge uses an LLM to assess another model's response against
defined evaluation criteria. It can help scale qualitative assessment,
but it does not make the judgement inherently correct or unbiased.

The next workshop implementation will build on the human rubric models:

1.  Provide the judge with the question, relevant context and candidate
    response.
2.  Supply explicit criterion definitions and the 0--2 scoring scale.
3.  Ask for a score and concise explanation for every criterion.
4.  Request a structured response.
5.  Validate the returned data in application code.
6.  Convert valid results into `EvaluationCriterionScore` and
    `RubricAssessment` instances.
7.  Compare the automated assessment with a human assessment.

The judge should assess the response against the task and rubric, not
simply reward length, confidence or stylistic fluency.

### 6.1 Important limitations

LLM judgements can be inconsistent, biased by wording or position,
overly influenced by response length, or factually mistaken. A
structured response only proves that the output follows a format; it
does not prove that the scores are sound.

For this reason, the workshop will compare judge results with human
assessments and inspect disagreements. Human assessment is a reference
point for analysis, not an infallible ground truth.

## 7. Practical implementation and tests

The workshop currently includes:

-   Evaluation dataset models and examples.
-   Deterministic evaluation utilities for accuracy, consistency and
    concept coverage.
-   JSON output validation.
-   `EvaluationCriterionScore` for an individual human rubric score.
-   `RubricAssessment` for a complete rubric assessment.

Focused rubric tests cover:

-   Field storage and dataclass behaviour.
-   Immutability.
-   Rejection of scores outside 0--2.
-   Total score, maximum score and percentage calculations.
-   Rejection of incomplete assessments.
-   Rejection of duplicate and unexpected criteria.
-   Rejection of an empty expected rubric.

### 7.1 Verification checkpoint --- 27 December 2026

At this checkpoint:

-   Full test suite: **125 passed**.
-   `ruff check .`: **All checks passed**.
-   Individual criterion model tests: **5 passed**.
-   Aggregate rubric assessment tests: **10 passed**.

These are the observed results at this checkpoint. Re-run the suite
after subsequent changes; do not treat this count as a permanent project
total.

## 8. Engineering considerations

-   Use a stable and representative evaluation dataset when comparing
    prompt or model changes.
-   Select metrics that match the task rather than relying on one
    overall score.
-   Keep deterministic measurements distinct from qualitative judgement.
-   Record explanations alongside rubric scores to make assessments
    inspectable.
-   Validate assessment completeness and consistency before calculating
    percentages.
-   Validate model-generated structured output in application code.
-   Treat LLM-as-a-Judge output as an assessment to inspect, not as
    unquestionable ground truth.
-   Compare automated judgements with human assessments and investigate
    disagreements.
-   Track model, prompt and evaluation-set versions when comparing
    results.
-   Consider token usage, latency, rate limits and cost when running
    model-based evaluation.

## 9. Interview preparation

### What is LLM evaluation?

LLM evaluation is the process of assessing model outputs against task
requirements using suitable quantitative metrics, qualitative criteria
or a combination of both. It helps identify quality issues and measure
changes across prompts and models.

### What is the difference between accuracy and consistency?

Accuracy compares outputs with expected answers. Consistency measures
agreement across repeated outputs. A model can be highly consistent
while repeatedly producing an incorrect answer.

### Why is exact-match evaluation limited for natural-language responses?

Different wording can express the same meaning, so exact string
comparison may mark a semantically correct answer as wrong. Qualitative
rubrics or semantic evaluation can be more appropriate for open-ended
tasks.

### What is rubric-based evaluation?

Rubric-based evaluation assesses a response against explicit criteria
and scoring rules. Each criterion receives a score and supporting
explanation, making qualitative assessment more consistent and
reviewable.

### What is LLM-as-a-Judge?

LLM-as-a-Judge uses one language model to evaluate a response against a
defined rubric or set of criteria. Its output must still be validated
and its judgement checked for bias, inconsistency and factual errors.

### Why compare LLM judgements with human assessments?

The comparison helps reveal where automated judgements agree or disagree
with human reviewers. Disagreements can expose ambiguous criteria,
weaknesses in the judge prompt or errors in the judge's reasoning.

### Does valid structured output mean an evaluation is correct?

No. Structural validation confirms that the output follows the expected
shape and constraints. It does not establish that the reasoning or
assigned scores are accurate.

## 10. Key takeaways

-   LLM outputs need evaluation because fluency does not guarantee
    correctness.
-   Accuracy, consistency, concept coverage and rubric assessment
    measure different properties.
-   Human rubrics make qualitative criteria and scoring rules explicit.
-   Assessment integrity checks prevent incomplete or duplicated scores
    from distorting results.
-   LLM-as-a-Judge can assist qualitative evaluation, but its judgements
    require validation and comparison with human assessments.
-   Stable datasets and repeatable tests make prompt and model
    comparisons more meaningful.

## 11. References

-   [Google Gemini API
    documentation](https://ai.google.dev/gemini-api/docs)
-   [Google Gen AI Python
    SDK](https://github.com/googleapis/python-genai)
-   [pytest documentation](https://docs.pytest.org/)
-   [Python dataclasses
    documentation](https://docs.python.org/3/library/dataclasses.html)
