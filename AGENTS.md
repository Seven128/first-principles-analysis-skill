# Repository instructions

This repository contains the flagship `first-principles-analysis` skill (root `SKILL.md`) and its lightweight zero-hop companion skill `first-principles-analysis-flash` (`skills/first-principles-analysis-flash/SKILL.md`).

## Source hierarchy

Runtime authority:

1. `references/core/`
2. Relevant files in `references/subjects/`
3. Relevant cards in `references/conclusions/`
4. `references/writing/` when the user needs an article, report, memo, or detailed plan
5. `SKILL.md` orchestration and output rules

Historical source baselines:

- `references/第一性原理分析逻辑.md`
- `references/第一性原理分析提示词.md`
- `references/经验/`
- `references/回归样例/`

Do not silently edit historical source baselines. If a source-controlled file changes, update `references/source-manifest.json` and explain why.

## Change principles

- Read `docs/design-context.md` before modifying runtime rules so validated tradeoffs and rejected alternatives are not reverted (never load `docs/design-context.md` during normal analysis runs).
- Fix the most upstream reusable cause, not one example only.

## Iteration anti-overfitting & maintenance discipline

- **先定真因再改规则**：行为或实际生成暴露问题时，先区分「单次随机波动 / 已有规则未生效或互相打架 / 真逻辑或契约缺口 / 模型能力天花板」，不把规则冲突或偶发抖动误判为“缺条文”盲目加规则，禁止为修单个案例塞特例补丁。
- **熟题与生题分账（防隐性刷题）**：反复在同一批已知用例上“测→改→再测”通过，仅能记作“修了旧伤 / 回归未退化”，不得宣称通用泛化能力已提升；阶段性收口须用未参与本轮调参的新鲜陌生场景（零调参上下文）交叉验证，禁止把考题细节倒灌进运行规则。
- **评测四面摊牌与静态绿灯边界**：汇报实测结果时同页并列报告「已证实变好项 / 未改善与退步副作用 / 未测或单次未复验项 / 耗时与上下文成本变化」；规则落盘、静态脚本绿灯、单测通过或同源 AI 自评均不证明真实语义生效。
- **先减/并再加与单一信源零有损保护**：新增规则前先核查能否合并进已有公理、替代旧条、下沉对应文件或按边界拆分；任何规则只在唯一归属文件写透，其余文件仅留精准引用指针。删疑重复条款前须核对唯一目标信源已完整保留全部条件与边界，宁可略超软体积目标也不作有损压缩或压成浅白口号、加密缩写。
- **改动前向外查联动、向内锁边界，主动淘汰过时表述**：改任意口径前先全局检索共守该口径的运行文件、脚本与回归用例同步更新，不顺手扩面改动无关规则；已被替代的旧表述在运行时直接删除不叠补丁注释（仍有效的被否决替代方案与活陷阱保留在 `docs/design-context.md`）。克制使用加粗与“严禁”，只用于违反即交付错误结果的硬门禁。

## Core runtime invariants
- Keep common reasoning separate from subject-specific guidance.
- Treat reusable methods, conditional conclusion cards, and current-task evidence as different inputs. Load product-discovery and commercialization/compliance guidance only when its conditions match; return its results to the existing reasoning chain instead of adding a second workflow.
- When integrating external skills, record the source version, verified popularity scope, license, independent increment, and duplicate or excluded rules. Popularity is a discovery signal, not evidence that a claim is true; do not publish private project material in public provenance notes.
- Keep complete reasoning separate from article composition. Load `references/core/06-文章成稿与压缩.md` and `references/writing/` only in stage two after causal-tree reasoning is locked and only when the user needs a formal long-form article, deep report, or full system plan; use direct answers or the Flash brief tier (asymmetric information-gain pruning: fold trivial commonsense bridges, drop pruned branches, expand high-leverage cruxes) when long-form prose is not requested.
- Execute internal reasoning top-down as a causal tree (`root unknown & hard constraints → trunk conditions or orthogonal fault-tree segments → candidate branches with immediate short-circuit pruning on hard conflicts → falsification of decisive surviving crux leaves`).
- Maximize read-only Agent capabilities during analysis: when pivotal facts about local code/configs/logs, quantitative unit-economics/capacity math, or public specifications/rates/terms can be verified with available read-only tools, verify and compute them immediately to prune dead branches rather than emitting lazy conditional hypotheses; never perform unauthorized write/external side effects during analysis.
- Treat conclusion cards as candidate explanations, never axioms. When distilling a new reusable conclusion card from a case, filter out zero-exclusion tautologies and noun-bound trivia, extract a de-nominalized structural law, and stress-test it across three spans (origin case, heterogeneous domain transfer to expose hidden conditions, and single-condition removal counterfactual) with falsifiable probes under `references/conclusions/README.md`.
- Before accepting a key causal or action node, classify whether it claims global necessity, path-internal conjunctive necessity, concurrent redundant overdetermination, quantitative threshold share, sufficiency, contribution, one implementation, or mere association; test counterexamples, counterfactuals, alternative paths, reverse causality, common causes, bidirectional deadlocks, and strategic opponent retaliation at a depth proportional to the node's impact.
- For long-form delivery, materialize a semantics-locked analysis draft before composition. The draft must include the complete internal analysis task, problem structure, repaired causal chain, applicable purpose nodes, must-cover items, evidence boundaries, and must-keep / optional / must-not-infer content.
- Keep the complete internal analysis task separate from the reader-facing question. The visible question should preserve the core unknown without concatenating supporting questions, answer catalogs, required mechanisms, or evidence provenance.
- For designed-system explanations, the visible final-purpose node may state the object's stable role or target state; keep completion criteria and downstream mechanisms in their own nodes.
- Use information-bearing headings that state the subject and relationship. Add subheadings for independent semantic units; compact aspects may use ordinary prose or optional emphasis of a complete conclusion. Do not automatically bold every paragraph's first sentence or pre-explain every child section. Several paragraphs supporting one argument do not automatically require separate headings or repeated conclusions.
- Apply sections 5 and 6 of `references/core/05-输出与表达规则.md` together: state the complete substantive answer, then remove empty wording. Preserve technical terms, quotations, real comparisons, necessary negation, conditions, uncertainty, and requested scope. Do not replace semantic review with a word blacklist.
- Treat article positioning as a contract: article type, target reader, reader task, scope, out-of-scope content, detail level, narrative viewpoint, and known delivery medium. Effective information density is a quality criterion, not the article's purpose.
- In an article, put the concise reader-facing question generated from the core problem immediately after the title. For purpose-bearing articles, preserve the visible order: reader-facing question → final purpose or target state → current state and problems → adopted solution. Do not force the purpose nodes onto non-purpose objects.
- Treat question words such as “是什么、为什么、怎么做” as weak signals. Route from object/result state, acting subject, user role, time direction, the real unknown, and the requested delivery.
- Model complex input as a problem structure: separate facts, user hypotheses, constraints, questions, and delivery requirements; distinguish the core question, supporting questions, and independent questions; preserve their real dependencies and the user's current explicit priority.
- After problem modeling, decide whether the object carries an explicit purpose. Use the purpose/current-state/problem/solution chain for user goals, designed systems, plans, and supported conscious choices; do not force it onto definitions, natural processes, emergent group outcomes, or automatic emotions.
- For purpose-bearing problems, preserve the semantic order: final purpose or target state and completion criteria → current facts, capabilities, and constraints → missing conditions and problems → design principles → concrete paths → validation, cost, and boundaries.
- Keep the final purpose at the semantic level appropriate to the problem: an external outcome for goal solving, or a stable role / target state for designed-system explanation. Present detailed completion criteria separately from the purpose, after using them to identify gaps; keep modules, protocols, algorithms, class names, and implementation properties in their later nodes.
- Keep current state and problem distinct even when they share one reader-facing heading. Current state supplies facts; the problem is the missing condition derived from the purpose-state gap.
- Every solution mechanism must trace to a proven problem. A mechanism introduced only for architectural completeness should be removed, deferred, or marked optional.
- Use prior conversation and project context as evidence for intent, not as permission to override the user's current explicit goal or invent missing personal facts.
- When intent remains ambiguous, clarify only when competing interpretations would produce materially different deliverables. Otherwise answer the shared core or state a temporary scope and continue.
- Before accepting a key causal or action node, classify whether it claims necessity, sufficiency, contribution, one implementation, or mere association; test counterexamples, counterfactuals, alternative paths, reverse causality, and common causes at a depth proportional to the node's impact.
- Define a key claim as the smallest independently checkable proposition whose uncertainty or reversal would materially change the answer, action, important scope, cost, or communicated conclusion strength; include pivotal facts, permissions, and numbers. Minor confidence changes that leave these outputs unchanged do not trigger a full check on their own. Check every key claim at least once using a suitable falsification attempt, reuse unchanged shared premises, and recheck affected branches after changes. Do not impose a top-N cutoff or treat failure to find a counterexample as proof.
- When node validation finds a gap, repair the node by adding conditions, splitting the mechanism, adding alternatives, weakening the claim, narrowing the scope, or removing it. Do not keep the original absolute claim with only an “exception” note.
- Before composition, preserve facts, causal direction, conditions, uncertainty, evaluation criteria, purpose-structure applicability, and the repaired strength of key nodes as invariants.
- Composition may select, order, compress, and phrase the analysis draft. It may not redefine the problem, silently add new conclusions, or pull unrelated personal/project context from the raw conversation. Clearly marked hypothetical illustrations may instantiate only locked relationships under `references/writing/00-分析定稿与文章契约.md`; they cannot invent mechanisms, observations, performance results, or citations. If the handoff is incomplete, return to reasoning and repair it before writing.
- Default the current requester as the target reader, but express that through information selection and explanation depth. Newly composed technical articles use a neutral, self-contained voice and must not contain phrases such as ‘用户当前材料’, ‘用户此前提到’, ‘你的求职材料’, or ‘本轮对话中’.
- Distinguish newly composed explanatory prose from editing an existing manuscript. Preserve the supplied author's justified viewpoint and functional rhetoric under the writing contract; never invent experiences to sound natural. Integrate natural-expression repair into existing composition checks, not a separate detector-driven rewrite or approval sequence.
- Optimize effective information density: preserve correct and useful information while reducing the reader's understanding cost.
- Do not flatten proven dependencies into attribute lists, and do not invent causal order among parallel conditions.
- Prefer concrete subjects, actions, and state changes over nominalized abstractions when accuracy is preserved.
- Introduce fields, modules, and terms when they first become necessary to the current causal step, not merely because they belong to the same structure.
- Use examples at the first point where they help the reader understand; omit them when direct explanation is sufficient. Reuse a scenario by showing only the relationship newly needed at each point. Keep distinct examples only for distinct functions. The detailed rules belong in `references/writing/04-信息密度、段落与例子控制.md`.
- Paragraph boundaries follow reading tasks. Adjacent paragraphs may jointly complete one argument; do not force either single-paragraph proofs or one sentence per paragraph. Keep causal links and necessary qualifiers visible across the group.
- Keep evidence and relevant limits near the claim they support. Distinguish illustration, observed demonstration, and evidence for a general claim. Allow brief functional recaps and complementary prose/visuals without repeating the full proof.
- Use code fences for code, configuration, exact data, protocols, complex flows, or copyable commands. Do not put ordinary prose, short lists, or simple causal chains in code blocks for display.
- Use examples and metaphors only when they reduce understanding cost; author voice, slang, emotion, and fixed narrative structures are optional flavor, not universal rules.
- Treat line width, typography, and responsive layout as medium-specific presentation. Do not hard-wrap prose to fixed character counts or require decorative images. Do not add a separate polishing workflow for these composition changes.
- Treat conclusion cards as candidate explanations, never axioms.
- Preserve the distinction between facts, inferences, hypotheses, and evaluation criteria.
- Do not add hidden value judgments such as “long-term is better” unless the user selects that standard.
- Use plain Chinese in reader-facing rules. Avoid internal symbols and inflated wording.
- Do not solve verbosity by deleting necessary causal steps, and do not interpret “detailed” as permission to repeat every implementation detail, example, or summary.
- Add or update reasoning regressions, focused intent-routing regressions, focused node-validation regressions, focused purpose-structure regressions, writing regressions, writing-density regressions, or paired writing samples for every new general rule.

## Branch workflow

- Perform normal development directly on `main`.
- Create a separate branch only when the work requires isolation.
- After completing and validating work on a separate branch, merge it back into `main`; do not leave completed work only on a non-`main` branch.

## Validation

Run:

```bash
python3 scripts/validate_skill.py
python3 scripts/validate_intent_routing.py
python3 scripts/validate_node_reasoning.py
python3 scripts/validate_purpose_structure.py
python3 scripts/validate_writing.py
python3 scripts/validate_writing_density.py
python3 scripts/validate_reader_structure.py
python3 scripts/validate_conclusions.py
python3 scripts/validate_flash_skill.py
python3 scripts/lint_language.py --strict
python3 -m unittest discover -s tests -p 'test_*.py'
```

The scripts validate structure, focused intent-routing, node-validation, purpose-structure, writing-density cases, paired writing samples, and high-risk wording. The unit tests validate fixture handling and separation of generation inputs from reviewer fields. They do not replace model-output evaluation, causal-invariant review, or reading-comprehension checks.
