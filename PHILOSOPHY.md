<div align="center">

# The philosophy

**What if we could program the project itself?**

[The old loop](#ai-joined-the-loop-we-already-had) ·
[Attention](#execution-got-cheap-attention-did-not) ·
[md or code](#english-for-judgement-code-for-guarantees) ·
[Two layers](#a-workspace-in-two-layers) ·
[The map](#people-agents-and-bots-on-one-map) ·
[Decisions](#how-a-decision-becomes-a-rule) ·
[Skills](#skills-how-we-work-written-down) ·
[Start small](#start-small)

</div>

We version the code that defines our software. The requirements, the decisions and the
workflows that shape it usually live somewhere else: in a chat, on a slide, in one person's
memory. When one of them changes, there is no diff to read and no reason on record.

**Governance as code** versions the project too. What the team knows becomes files that
people and coding agents share. What the team agrees goes into Git, where every change has a
date, a reason and a diff.

| Idea | In brief | In this repository |
|---|---|---|
| Version the project, not only the code | Requirements, decisions and rules get a history, a review and a way back | [`git/project-gov/`](git/project-gov/README.md) |
| Spend attention where it counts | Machinery decides where it can, and asks where it must | [`tools/`](git/project-gov/tools/README.md), the tests, the skills |
| English for judgement, code for guarantees | Write a rule in English until it has to hold every time | [`AGENTS.md`](git/project-gov/AGENTS.md) beside [`tests/`](git/project-gov/tests/) |
| Two layers, one workspace | A synced drive for what changes by the hour, Git for what is agreed | [`shared/`](shared/README.md) and [`git/`](git/README.md) |
| A decision becomes a rule | A person approves it once, then agents build inside it and reviews check against it | [`architecture/decisions/`](git/project-gov/architecture/decisions/README.md) |
| A person makes every merge | Agents draft, build and test, and a person answers for the result | The [responsibilities matrix](shared/Team/Responsibilities%20matrix.md) |

## AI joined the loop we already had

In 2025, AI joined the life cycle that teams already had. Documentation defined the backlog,
the backlog was implemented as code, and the code produced more documentation. Agents sat in
the middle and helped every role. Understanding got faster, and so did delivery. The process
itself stayed the same.

![The AI-native software life cycle in 2025. Documentation defines the backlog, the backlog is implemented as code, and code produces documentation, with AI agents in the centre. Two cards list what got faster: understanding (research, specs, summaries, search) and delivery (backlog, estimates, code, tests)](docs/images/ai-native-sdlc.svg)

Then three kinds of problem came up:

| Challenge | What it looked like |
|---|---|
| Trust | A confident answer that was wrong, and a different one the next time |
| Context | An agent that had never seen the decision, or had forgotten the conversation |
| Control | No clear line around what an agent may read, change or send |

Each problem got its own fix: a search tool here, a memory store there, a layer of guardrails
on top. Every fix helped. Every fix was also one more AI app with a context of its own, and
the project's knowledge ended up scattered across them.

## Execution got cheap. Attention did not.

> A wealth of information creates a poverty of attention.
>
> Herbert A. Simon, 1971

Agents write, test and fix, even while we sleep. So we start another one, and another. Soon
twenty agents wait for one person, each with a question or a pull request, and that person has
become the bottleneck.

![You became the bottleneck. Twenty agents circle one person and send requests inwards, and a queue of questions, pull requests and decisions grows beside them. A counter reads: 20 agents, 1 you](docs/images/bottleneck.svg)

A faster agent makes that queue longer. What shortens it is machinery that decides where it can,
and asks where it must. In the drawing below, twenty requests come in. Rules settle fourteen,
because a check can answer yes or no. Agents settle three more by drafting an answer. Only the last
three need a person.

![Execution got cheap, attention did not. A funnel takes in 20 requests. Rules decide 14 of them, agents draft an answer for 3 more, and the last 3 reach the person](docs/images/attention.svg)

The numbers in both drawings are illustrative. This repository has the same shape. Tests and
`--check` commands settle what can be computed, and skills draft and review. A person still
answers, ratifies every decision and merges every change, but each of those arrives with the
routine part done.

## English for judgement, code for guarantees

"The hottest new programming language is English," Andrej Karpathy wrote in January 2023. Since
then, plain English has come to drive real work: rules, skills and prompts that a machine
follows. Code stays where a result has to be exact. Both are files, so both can be versioned,
reviewed and tested.

![md or code? A slider runs from md, English, to code, rules, with a person as its knob. Near md: plan the steps, tone, summarise. In between: route a request, grade an answer. Near code: schemas, merge gate, permissions, spending limits. An arrow labelled promote leads from md to code for anything that was ignored twice](docs/images/md-or-code.svg)

| Ask | Then |
|---|---|
| Does it need judgement? | Write it in Markdown |
| Must it hold every time? | Write it in code |
| Has an agent ignored it twice? | Promote it from Markdown to code |

Start in Markdown, because it's quick. An instruction that has been ignored twice has earned a
check.

One rule here exists in both forms. [`AGENTS.md`](git/project-gov/AGENTS.md) says in English
never to edit the PRD's mirror by hand. `prd/sync/sync.py --check` says it in code: it converts
the Word document again, and fails when the mirror no longer matches it.

## A workspace in two layers

The answer to scattered context is one shared place, for people and agents alike. It has two
layers, because the work has two speeds.

![Two layers. On top, the live layer: a shared folder with ideas, feedback, transcripts, proposals and PRDs, synced to everyone. A mirror copies the PRD into the versioned layer, Git, where a governance timeline logs every difference. A version map ties a decision and its commit to the code that follows it: decision 7 at commit 3f2a1c9 to code v2.0](docs/images/two-layers.svg)

- **The live layer** is a folder on a synced drive that reaches everyone in near real time. It
  holds what changes by the hour: the client's documents, calls, ideas and feedback.
- **The versioned layer** is Git. It holds what is agreed, with a history that says who changed
  what, when and why. Protect the main branch, and nobody can rewrite it.

Some material needs both. The PRD stays in Word, where the client works, and a tool mirrors it
into Git, so each new version shows up as a diff.

Decisions and code move at different speeds too, so a version map ties them together. Here it
is one short block in each product repository's agent file. It names the decisions the
repository keeps, and the commit of the governance repository it follows.

## Everything the project knows, in one place

The code, the backlog, users' feedback, meetings and the team's own knowledge all arrive in the
workspace as files. A ticket becomes a page of Markdown, a call becomes a transcript, and a
comment from inside the app becomes a page with its screenshot. They are snapshots: cheap to
make, ready to compare, and readable by any agent.

In this repository, a tool brings in the requirements, and people save the calls and the ideas
themselves. The mirrors of the backlog and of the feedback are stubs, with their contracts written
down: each project connects them to its own systems.

![Everything the project knows, in one place. Five sources flow into the workspace: code repositories, the backlog as Markdown, user feedback, meetings as transcripts, and team knowledge. Three users draw from it: AI agents with full context, a daily bot that writes before stand-up, and dashboards](docs/images/everything-in.svg)

One rule of thumb keeps the workspace complete: **if it matters to the project, it's a file in
the workspace.** What has to stay outside, such as private chats and the client's own systems,
is [listed by name](git/project-gov/WORKSPACE.md#8-off-system-sources), so nobody assumes it is
covered.

## People, agents and bots on one map

With everything in one place, the whole project fits on one map:

![The governance map. Seven stages from Discover to Learn run across the top, each with the role that leads it. Below is the workspace: the shared drive, the governance repository and the product repositories. Documents, calls, the backlog, feedback and code hosting come in on the left. The team chat, a dashboard, the environments and the product are on the right. Coding agents work underneath, and a person makes every merge](docs/images/governance-map.svg)

- **People** know what is expected of them, and what they can expect from the others. The
  [responsibilities matrix](shared/Team/Responsibilities%20matrix.md) says it role by role.
- **Agents** work inside the plan, the decisions and the skills. They own nothing and decide
  nothing: a person answers for what they make.
- **A daily bot** briefs the team before stand-up. A script gathers what moved in the code, the
  decisions, the backlog, the feedback and the calls, an agent writes it up, and a person approves
  the message first.

One boundary is there on purpose: **a person makes every merge.**

The map is also a [demo](docs/demos/README.md). Click a part to read about it, or follow one
fictional change from a user's comment to the release.

## How a decision becomes a rule

In 2025, documents went round the circle. Here, decisions do, in six steps:

![How a decision becomes a rule. Six steps circle a versioned rulebook of decisions, rules and skills: idea, proposal, decision, build, check, learn. A person approves between proposal and decision, and a person merges after the check. What the team learns starts the next idea](docs/images/decision-loop.svg)

| Step | What happens | Where |
|---|---|---|
| Idea | Someone writes it down, raw | [Ideas](shared/Team/Ideas/README.md) |
| Proposal | Pros, cons and one recommendation | [Proposals](shared/Team/Proposals/README.md) |
| Decision | A person approves it, and it becomes a decision record (ADR) | [Decisions](git/project-gov/architecture/decisions/README.md) |
| Build | Engineers and agents work inside it | The [product repositories](git/README.md) |
| Check | A review compares the code with the decision. An exception is written down, with the condition that ends it | [Deviations](git/project-gov/architecture/deviations/README.md) |
| Learn | The daily digest, the feedback and the exceptions start the next idea | The team chat, [Feedback](shared/Feedback/README.md) |

A change from the client takes the same road. The PRD changes in Word, and the diff names the
requirements that moved. A script lists every decision that cites one of them, a person answers,
and the decision changes with its reason on record. You can
[try it on the sample](git/project-gov/prd/sync/SYNC.md#try-it-on-the-sample).

One limit, stated plainly: this repository ships no pipeline. People and their agents run the
checks, so a check holds only when someone runs it. Moving the checks into each product's pipeline,
one at a time, is the work ahead.

## Skills: how we work, written down

A decision says what we build. A skill says how we work: a procedure in plain English that
people and agents run the same way.

![The skills flow in six stages. Explore leaves a direction you chose, Plan leaves phases, Build leaves commits on a branch, Verify leaves findings with evidence, Document leaves pages that match the code, and Deliver leaves a request that a person merges. Findings go from Verify back to Build](docs/images/skills-flow.svg)

Each skill stops at its output: a plan, a report, a set of commits. A person reads it and picks
the next step. The skills aren't part of this repository: your agent installs the latest from
[their sources](git/project-gov/resources/skills/README.md). The flow is a
[demo](docs/demos/README.md) too.

## An answer is only as good as the machinery behind it

You ask a colleague a question, and you get their agent's answer. We have all done it:

![The human proxy. You ask two colleagues the same question: can I get a refund after 20 days? Both forward it to an agent, and both agents run the same model. One has only a chat window and answers: probably 14 days, no source. The other reads a versioned governance repository and answers: yes, within 30 days, citing refunds.md and decision 7](docs/images/human-proxy.svg)

Their agent runs the same model as yours, so why ask? Because it has a different context. An
agent with nothing but a chat window guesses. An agent with a versioned repository answers with
the page and the decision that say so.

That is the everyday case for governance as code. When everyone's agent reads the same
workspace, the answers agree, and each one names its source.

## Start small

Three things to remember:

1. **Version the project, not only the code.**
2. **English for judgement, code for guarantees.**
3. **Start small.** Every layer of machinery needs tests, an owner and a reason to stay, so add
   the next one when the last one has earned its place.

| Start with | How |
|---|---|
| One decision record | Copy the [template](git/project-gov/architecture/decisions/_template.md), and write down a decision your team has already made |
| One skill | [Scaffold the skills](git/project-gov/resources/skills/README.md), or [name a source of your own](git/project-gov/resources/skills/README.md#add-a-source), and ask your agent to work through one |
| One daily digest | From `git/project-gov`, run `py -3.12 tools/reporting/digest.py --hours 24` to collect a day's evidence |

[The walkthrough](docs/walkthrough.md) follows one small product round the whole loop, from a
requirement to a running page, and round again when the requirement changes. To start a project,
see the [README](README.md).

If your product has an AI feature, or gets one, [the developer loop, rewired](docs/developer-loop.md)
is the other half of the story: how to build, evaluate and trace it with the same discipline.

---

**Sources.** Herbert A. Simon, "Designing Organizations for an Information-Rich World", in
Martin Greenberger (ed.), *Computers, Communications, and the Public Interest*, Johns Hopkins
Press, 1971, pp. 37–52. Andrej Karpathy,
[post on X](https://x.com/karpathy/status/1617979122625712128), 24 January 2023.
