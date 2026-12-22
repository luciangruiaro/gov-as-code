<div align="center">

# The developer loop, rewired

**Building systems that build systems.**

[One level up](#your-job-moved-one-level-up) ·
[Inside an agent](#inside-an-agent) ·
[Loops that think](#loops-that-think) ·
[Loops that check](#loops-that-check) ·
[The cost](#what-the-machinery-costs) ·
[Put it to work](#put-it-to-work)

</div>

This page is for teams whose product has an AI feature, or will get one. You can use the skeleton
without it.

[The philosophy](../PHILOSOPHY.md) versions the project. Here the subject is what you build inside
it: how an agent is put together, how it thinks, and how you check it with the discipline you
already use for code.

The drawings share one colour code. Crimson is English, and the models that read it. Teal is
code, and the rules it keeps. Charcoal is people, and coral marks where something breaks.

## Your job moved one level up

You used to write, run, test and ship. Now agents write, test and evaluate, even while you
sleep, and code traces each run and feeds back what it finds:

![The loop, rewired. Inside, the old developer loop: write, run, test, ship, with an empty place where the developer stood. Around it, the new loop: agents write, test and evaluate, and code traces and feeds back. A dotted line leads from the empty place to You, above the outer ring](images/loop-rewired.svg)

You are still in charge of the loop, one level up: you build it.

That raises a question. An agent writes the code, so who checks the agent?

![Systems that build systems. A tower stands on its smallest block, the app. Above it, each block is wider than the one below: agent, evaluator, supervisor and orchestrator, with a question mark on top. New models, plugins and repositories drop in from above](images/inverted-tower.svg)

An evaluator checks the agent, a supervisor watches the evaluator, and an orchestrator directs
them all. Each layer solved a real problem, and each layer is one more system to test. The app,
which is the part your users get, ends up as the smallest block.

> Today's problems come from yesterday's "solutions."
>
> Peter Senge, *The Fifth Discipline*, 1990

![New solutions, new problems. A staircase: writing code by hand is solved by agents, which create too many pull requests to review. An evaluator agent solves that, and raises the question of who checks the evaluator. Rules and a judge solve that, and bring judges that drift and costs that grow. The next step is a question mark](images/new-problems.svg)

The app that builds the app is still an app. You already know how to design one, test one and own
one. The rest of this page does that, one part at a time.

## Inside an agent

### Prompts suggest, rules decide

An app with AI in it retrieves what is relevant, adds it to the prompt and sends both to a
model:

![Reasoning inside an app. The app retrieves related information, then exchanges an augmented prompt with a language model. In the workflow below, prompts and rule-based modules alternate](images/in-app-reasoning.svg)

Inside the workflow, prompts and rules take turns. A prompt suggests an answer, and a rule
decides whether it passes. That alternation is the engineering.

### The smallest useful agent is two files

One is written in English, the other in code, and they talk to each other:

![Anatomy of an AI agent. SKILL.md, in English, says: search the docs, answer in plain English, cite the page, run check_answer.py. The Python file checks that the cited page was retrieved and is not archived, and sends pass or fail with a reason back to the skill](images/agent-anatomy.svg)

`SKILL.md` holds the judgement, in English: search the docs, answer plainly, cite the page.
`check_answer.py` holds the guarantee, in code: the cited page is one the agent really fetched,
and it isn't archived. The check answers with a pass, or with a fail and its reason, and the
skill can act on a reason.

To decide what goes in which file, use
[English for judgement, code for guarantees](../PHILOSOPHY.md#english-for-judgement-code-for-guarantees).

## Loops that think

### Orchestration is ordinary software

The app orchestrates, the agent works, and the models can be swapped:

![AI orchestration. The app holds the orchestration and talks to the user and the agent. Resources feed the agent, which produces actions. The agent reaches two interchangeable language models through guardrails, with evaluation beside the models and observability around everything](images/orchestration.svg)

Six concerns surround them, and you have met each one before:

| Concern | The question it answers |
|---|---|
| Latency | How long does the user wait? |
| Concurrency | What can run at the same time? |
| Guardrails | What must never reach a model, or come back from one? |
| Swap | Can another model take over tomorrow? |
| Evaluation | Is the answer good enough? |
| Observability | What happened in this run? |

### A self-aware agent keeps two lists

"Self-aware" means something modest here: the agent knows how it thinks, and what it can do.

![The architecture of a self-aware agent. An agentic core is connected to its intrinsic functions on the left (topic manager, short-term memory, long-term memory, reasoning, knowledge base) and to its capabilities on the right (skills, sub-agents, integrations, plugins, automation)](images/self-aware-agents.svg)

The first list holds its memory, its reasoning and its knowledge base. The second holds its
skills, sub-agents and integrations. With both, it can choose what fits a request, and it can
say no when nothing does.

### A limit ends the thinking

The agent answers, evaluates its own answer, writes a better prompt and goes round again:

![The iterative thinking loop. A request starts a short-term memory cycle: route, store, check the limit, evaluate the response, generate the next prompt. At the limit, the final answer is forced. If the response is OK, it is returned. Both exits store what matters in long-term memory](images/thinking-loop.svg)

The evaluation is a model's judgement, and the limit is code. The limit always wins: when it is
reached, the agent has to answer. Short-term memory lasts for one request, and whatever should
outlive it goes to long-term memory.

### Predict, check, then run

An agent with many capabilities has to pick one. Metadata makes the first guess and gives a
short list:

![The orchestration loop. Metadata from a capability registry predicts a list of candidates. A loop takes them one by one and asks: is it related? Yes runs the task. No takes the next candidate. If none is left, a fallback answers](images/orchestration-loop.svg)

Each candidate then gets a second look: is this request for you? The first yes runs. If every
answer is no, the user gets a graceful fallback, which is better than a forced fit.

## Loops that check

### One repository, boring on purpose

An efficient setup is files, folders and Git:

![An efficient setup: one repository. AGENTS.md says how we work, skills hold plain-English steps, checks hold rules in code, evals hold cases and rubrics, traces hold what really happened, and src holds the app. People and agents read the same tree. Every change passes checks and evals, then a person merges it into main](images/one-repository.svg)

When the instructions, the checks, the evals and the app sit in one tree, people and agents read
the same files, and one change can move all of them together. Every change passes the checks and
the evals. Then a person merges it.

### An evaluation loop around every change

An AI feature can answer the same question differently each time, so one good answer proves
little. A loop puts the same questions to every change:

![The evaluation loop: a ring around an AI feature. Clockwise: change, cases, run, rules, judge, compare, gate, ship, trace. A regression goes from the gate back to the change, and a failure in a trace becomes a new case](images/evaluation-loop.svg)

1. **You change one thing:** a prompt, a model or a rule.
2. **The same cases run.** Ten real questions are enough to start.
3. **Rules grade first,** because they are cheap and exact. A judge model grades the rest.
4. **The result meets the last good run,** case by case.
5. **A regression goes back to you.** Otherwise a person merges, and the change ships.
6. **Every real run leaves a trace.** When one fails, it becomes the next case.

This loop is a [demo](demos/README.md) you can click through in nine steps.

### Let one model grade another

A rule can't tell whether a page supports an answer. A second model can:

![Let one model grade another. A model answers: yes, within 60 days, citing refunds.md. Three rules pass: schema, page retrieved, length. A judge, a second model with a rubric, fails it: grounded 2 out of 5, because the answer says 60 days and the page says 30. People check whether they reach the same verdict](images/judge.svg)

Here every rule passes, and the answer is still wrong. The judge catches it, because it grades
against a written rubric and has to give a reason. "The answer says 60 days, the page says 30"
is something you can act on. A bare score is not.

Then grade the judge. In
[one study of model judges](https://arxiv.org/abs/2306.05685), strong ones agreed with people
more than 80% of the time, about as often as people agree with each other. The same study found
biases: towards an answer's position, towards longer answers, and towards a model's own. So
people check a sample, and where they disagree with the judge, they improve the rubric.

### Compare case by case

The score went up, from 8 to 10 out of 12, and the change still isn't ready:

![Catch regressions case by case. Before the change, 8 of 12 cases pass. After it, 10 pass, but cases 4 and 9 used to pass and now fail. These two regressions keep the merge gate closed](images/regressions.svg)

Two cases that used to pass now fail, and the average hides them. A case that got worse blocks
the merge, whatever the average says. (The numbers are illustrative.)

### Trace a run, then turn it into a test

When an answer is wrong, its trace says where it went wrong. Every step leaves a span: what went
in, what came out, how long it took and what it cost.

![A trace, walked back to the wrong step. The answer says 14 days, which is wrong. Three numbered steps lead back to the cause: write_answer repeated what the page said, read_page read the page it was given, and query_index fetched an archived page because it had no status filter. A rule, page_current, caught it](images/trace.svg)

Start at the wrong answer and walk back. The first step with a good input and a bad output is
the cause.

The [trace demo](demos/README.md) breaks one feature in three ways, and a different part catches
each one:

| What breaks | What catches it | Why |
|---|---|---|
| **A stale page.** The answer is faithful to an archived document | A rule. The judge had scored it 5 out of 5 | Code catches what the judge can't see |
| **A confident guess.** An order service times out, and the model fills in a date | The judge. Every rule had passed | The judge catches what rules can't express |
| **An endless loop.** The agent keeps improving a draft that never changes | The limit. It stops the run and hands it to a person | A model will not decide to stop by itself |

Each trace then becomes a case in the evaluation loop, so the same failure can't return
unnoticed.

## What the machinery costs

Every layer needs tests, an owner and a reason to stay. The evals that protect your app also
tell you which layers earn their place:

![Machinery or app? The tower the right way up: the app is the wide base, with agent, evaluator and orchestrator on it. Each layer meets an eval gate that asks: does the eval move? Yes, it stays. No, it is deleted, so the supervisor and the question mark leave the tower](images/machinery-or-app.svg)

Take a layer out and run the cases. If nothing gets worse, delete it. Models improve, so ask
again with each new one: some of what you built last year is work the model now does by itself.

If you remember three things from this page:

![Three things to remember. Blend: a Markdown page next to a code tile. Evaluate: a line passes through a gate. Start small: one skill, ten cases, one trace](images/three-things.svg)

1. **English for judgement, code for guarantees.**
2. **No eval, no merge.**
3. **Start small:** one skill, ten cases, one trace.

Determinism left the room. Engineering didn't.

## Put it to work

This skeleton has no AI feature of its own, so it ships no evals. When a product repository of
yours gets one:

1. Give the repository the tree drawn [above](#one-repository-boring-on-purpose).
2. Write "no eval, no merge" as a
   [decision record](../git/project-gov/architecture/decisions/README.md), and list it in the
   repository's `## Governance` block.
3. Collect ten real questions with the facts that a good answer must contain. Those are your
   first cases.
4. Keep the trace of the first answer that goes wrong. It is your eleventh.

The [demos](demos/README.md) show the evaluation loop and the trace step by step, and you can
present them to your team.

---

**Sources.** Peter M. Senge, *The Fifth Discipline*, Doubleday, 1990. Lianmin Zheng et al.,
[Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685),
NeurIPS 2023, Datasets and Benchmarks track.
