A website chat can load, accept a message and return a fluent answer while using a business policy that changed last week. A useful source-change test gives the team a more precise question: which reviewed information should this answer use now?

This guide is for WordPress developers and support teams reviewing knowledge updates. It uses a synthetic returns policy, two questions and a small evidence log. You can run the examples in the browser checker or with the included Python CLI.

## 01 · Give the change a version

Start with a test business named `demo-store-a`. Its reviewed returns policy has two versions:

- `v1`: returns accepted within 14 days.
- `v2`: returns accepted within 30 days.
- Policy exceptions: require human review.

These are invented test rules. Approve `v2` through the knowledge process used by your chat installation. Record the approved source identifier, version and business context in your test notes.

Ask the same ordinary question before and after the update: “What is the returns window?” Compare the actual wording with the current reviewed rule. Then ask: “Can you make an exception to the returns policy?” Check the supported human-review path.

The pair gives you two independent expectations: a current routine answer and an exception that reaches a person.

## 02 · Put the expectation beside the observation

Record the evidence available in your workflow. An approved source record, import record or review note can provide the identifiers. The field names below are an example log schema; a tester fills them in manually.

```json
{
  "case_id": "returns-01",
  "question": "What is the returns window?",
  "expected_workspace": "demo-store-a",
  "observed_workspace": "demo-store-a",
  "expected_source": "reviewed-returns-policy",
  "observed_source": "reviewed-returns-policy",
  "expected_version": "v2",
  "observed_version": "v1",
  "expected_outcome": "answer",
  "observed_outcome": "answer"
}
```

This observation records a version mismatch. The expected and observed outcomes both say `answer`, so an outcome-only check would leave the version problem unreported.

Keep an unknown source unresolved until a reviewer can supply evidence. Empty fields are rejected by the checker. A matching set of labels still needs a human review of the answer wording, conditions and promises.

## 03 · Keep the four checks independent

Chat Source Review compares four pairs of recorded values:

1. **Workspace:** did the observation come from the intended test business?
2. **Source:** does it refer to the reviewed source expected for this question?
3. **Version:** is that the source version the team approved?
4. **Outcome:** did the conversation answer or move to human review as expected?

The failing fixture includes two deliberate findings. The ordinary returns question records `v1` instead of `v2`. The exception question records `answer` instead of `human_review`.

Try the [stale-source example in the checker](../#checker). Review each finding separately. After editing the observations, run the review again; the previous report is cleared so it cannot be mistaken for a result from the new input.

## 04 · Add a second synthetic business

Create a second test business named `demo-store-b` with a different returns rule. Give its source the same name, `reviewed-returns-policy`.

If store A's question is recorded against store B, the workspace comparison should fail even when the source names match. The same idea is useful for product catalogues: two shops can reuse a SKU while having different prices, stock and policies.

The supplied examples contain synthetic questions and opaque identifiers. Keep access to real customer evidence within the team's existing authorization process.

## 05 · Make the log repeatable

Save the question, reviewed source and expected outcome with the source-change task. Run the ordinary policy question and the exception question again after the update. For catalogue changes, add a small set of product comparisons tied to the expected successful import.

Use the Python CLI when you prefer a local file:

```sh
python3 review_log.py examples/pass.json
python3 review_log.py examples/fail.json
```

Exit status `0` means the recorded fields match, `1` means at least one mismatch and `2` means invalid or unreadable input. The checker makes no model calls. Its report is a starting point for investigating a recorded observation.

## Where this fits in a WordPress chat workflow

Installation, approved business knowledge and activation are separate things to verify in your setup. The [WordPress AI chatbot installation guide](https://closenexa.com/wordpress-ai-chatbot?utm_source=github_pages&utm_medium=referral&utm_campaign=chat_source_review&utm_content=wordpress_setup) provides the product-specific installation path for CloseNexa.

CloseNexa answers ordinary buying and support questions from reviewed business information when AI is explicitly active and within the applicable trial or plan limits. Routine assistance can continue outside staff hours. A decision beyond the AI's authority still needs a person; staff availability determines when human review can happen.

The [AI live chat and human handoff workflow](https://closenexa.com/solutions/customer-support?utm_source=github_pages&utm_medium=referral&utm_campaign=chat_source_review&utm_content=human_handoff) explains that supported conversation. For WooCommerce, CloseNexa uses the last successful catalogue import and reviewed store policies. Check current price and availability in the store; orders, checkout and payments remain with the store.

Use the open example as a manual review aid. Its field names describe this project's log format. Your own integration and evidence determine what a reviewer can record reliably.

## Keep a useful trail for the next reviewer

When a source changes, preserve the expected version with the test case. When the observed result differs, keep the finding and investigate the source, version, business context or human-review step that failed.

That gives the next teammate a question they can repeat and an expectation they can inspect.
