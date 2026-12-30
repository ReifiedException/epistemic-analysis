# Epistemic Analysis — v1.0.0

Created to address a recurring practical need: assessing the credibility and reasoning behind claims encountered in everyday reading.

A portable, instruction-only Agent Skill for evaluating evidence and reasoning
without prescribing ideological, cultural or moral conclusions. Its evaluation
benchmark is intentionally separate.

## Deliverables

- `epistemic-analysis-v1.0.0.zip`: installable Agent Skill. Archive root is
  `epistemic-analysis/` with `SKILL.md`, `references/` and optional
  OpenAI UI metadata under `agents/`. No executables or dependencies.
- `epistemic-benchmark-public-v1.0.0.zip`: independent evaluation kit, containing 30 public
  synthetic prompts, grader-only key, scoring rubric and a Python 3
  standard-library CLI. Do not install it as a skill.

## Install on Claude Desktop

1. Open Claude and sign in. Use the Plugins section (or
   Customize > Skills in the older interface).
2. Choose Add > Upload plugin, or Create skill > Upload a skill in the older UI.
3. Select **epistemic-analysis-v1.0.0.zip** without unzipping it. Enable the skill.
4. Open a fresh chat. Try: "Apply Epistemic Analysis to this article. Assess
   the actual claims, evidence and limitations." Paste an article.
5. Check that the skill is being loaded, if your client provides that indicator.
   If the upload control is missing, verify account settings, code execution
   and skill availability in current official documentation. The UI and
   account eligibility may change.

Claude support:
https://support.claude.com/en/articles/12512180-use-skills-in-claude
https://support.claude.com/en/articles/12512198-how-to-create-custom-skills

## CLI installation

```sh
npx skills add ReifiedException/epistemic-analysis --skill epistemic-analysis
```

This command is for compatible coding agents. For Claude Desktop, download the [installable ZIP](epistemic-analysis-v1.0.0.zip) from this repository. The [public benchmark archive](epistemic-benchmark-public-v1.0.0.zip) is separate.

## Other Agent Skills clients

Extract the skill folder into the client-specific skills directory or use its
import UI. Preserve the folder name `epistemic-analysis` and relative reference
paths. Claude Code supports project-level `.claude/skills/epistemic-analysis/`.
Other hosts differ in discovery and installation. OpenAI-specific optional
`agents/openai.yaml` is ignored by clients that do not use it.

For a local model without native skill loading, supply SKILL.md as contextual
instructions and append only relevant reference modules. You can also use a
system-instruction template in LM Studio if the client supports it. This is
manual loading, not equivalent to native Agent Skills support. The skill
needs no network to analyze supplied material, but factual verification is
limited by the model's access to sources.

## Example prompts
- "Critically analyze this news report. Identify the actual claim and compare
  it with the underlying evidence."
- "Evaluate the causality and statistical interpretation of these trial results."
- "Compare the two political arguments under the same evidentiary standards."
- "Assess this technical benchmark for reproducibility and scope."
- "Check your earlier answer for unsupported assumptions and correct any errors."

Use the language of your choice. The skill instructions are English and ask
the model to answer in the user's language.

## Structure
- SKILL.md: activation, workflow, module routing, calibrated output.
- references/core-methodology.md: claim ledger, warrants, causation, uncertainty.
- references/scientific.md, journalistic.md, political-social.md, historical.md,
  economic.md, technical.md, philosophical.md, legal.md: domain-specific checks.
- references/invariance.md: counterfactual test, symmetric criteria, safeguards
  against false equivalence and invalid substitutions.
- references/self-audit.md: error detection, reporting, and correction.

## Verification and limits
Format checked against the published Agent Skills specification
(https://agentskills.io/specification): name and directory match, metadata
format and limits, frontmatter, main-file length, relative references and
archive structure. The OpenAI Skill Creator validator passed. The official skills-ref executable was not available in the build environment.
Informal trials on Claude for iPadOS indicated that automatic activation and Russian-language output are possible, based on observed responses and model self-report. Controlled behavioral performance has **not** been tested. The benchmark CLI was exercised using synthetic fixture responses and
grades, not model-generated answers; this validates the plumbing only.

The public benchmark contains 30 development cases; 12 additional pilot cases are withheld for independent evaluation.

This skill does not modify model weights, remove higher-priority instructions,
guarantee neutral performance, or provide independent verification through
self-audit. The independent benchmark helps measure observable behavior, but
its initial synthetic dataset is small. Use withheld realistic cases and
repeat measurements before making general conclusions. See the benchmark README
for experimental procedure and grading.

Version 1.0.0 — 2026-12-30.

## License
MIT. See LICENSE.
