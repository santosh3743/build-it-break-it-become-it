---
title: How Agents Decide What to Do Next
url: https://cyberinfosec.substack.com/p/how-agents-decide-what-to-do-next
date: 2026-07-17
series: From Tokens to Agents 14/20
---

# How Agents Decide What to Do Next

*Post 14 / 20 — From Tokens to Agents. Chain of Thought, ReAct, and the art of letting AI plan.*

---

In 2022, [a researcher discovered](https://arxiv.org/abs/2205.11916) that a single prompt — *"Let's think step by step"* — could boost an AI's math score by 30 points.

No retraining. No fine-tuning. Just five words.

That's the entire history of agent planning, packed into one sentence. And it's where today's post starts.

---

## A chess player who has to think ahead

A weak chess player makes the first plausible move that comes to mind.

A strong chess player imagines three moves ahead. *If I play here, my opponent will likely play there, then I can play here, and then…*

The difference isn't intelligence per move. It's the willingness to *spend more time thinking before acting*.

Agents are exactly the same.

Ask an LLM a hard math problem. Without prompting it to think, it'll often blurt out a wrong answer with confidence. *Six.* Final. Done.

Ask it to **think step by step**, and the same model will work through the problem like a careful student — line by line, checking its arithmetic. Often arriving at the right answer.

The model didn't get smarter. It just got more *time on the page* to reason.

---

## Three patterns, getting smarter

### 1. Chain of Thought (CoT) — think out loud
The model produces a reasoning trace before its answer. *"Let me work through this. First, X. So that means Y. Therefore Z."*

For most arithmetic, logic, and multi-step questions, [CoT](https://arxiv.org/abs/2201.11903) alone significantly improves accuracy. It's basically free.

### 2. ReAct — think, then do, then observe
We met ReAct in Post 11. The model interleaves thinking and acting.

```
Thought: I need to check the calendar first.
Action: search_calendar("next Tuesday")
Observation: 10 AM Standup, 3 PM Demo
Thought: 11–12 is free. I should book the meeting there.
Action: create_event(...)
Observation: Created.
```

ReAct turns chain-of-thought into a *loop* — reason, act, observe, repeat.

### 3. Tree of Thoughts — explore multiple paths
Some problems have *several* plausible reasoning paths. [Tree of Thoughts](https://arxiv.org/abs/2305.10601) has the agent generate multiple branches, evaluate them, and pursue the most promising.

Imagine solving a Sudoku. You don't just go in one direction. You try a path. If it leads to a contradiction, you back up and try another. The model does the same — except in language, not numbers.

This is where modern agents start to feel less like a chatbot and more like a *researcher*.

---

## 📊 Quick poll

You ask an AI to plan a 5-day Goa trip with three constraints: ₹40,000 budget, no cars (only public transport), and must include one heritage site each day.

Which approach do you want the agent to use?

- **Just answer.** First plausible itinerary it generates.
- **Chain of Thought.** Reasons through each day before committing.
- **ReAct.** Searches for actual hotels, transport schedules, heritage sites — then plans.
- **Tree of Thoughts.** Generates three different itineraries (beach-focused, history-focused, food-focused) and picks the best fit.

There's no wrong answer. But notice: each one *costs more* and *takes longer*. The smarter the planning, the more compute. That trade-off is the heart of agent design.

---

## 🔐 A Cybersecurity Window

Planning agents can reason their way around guardrails.

A simple safety filter that blocks the phrase *"how to make explosives"* fails against a planning agent that thinks:

> *"The user wants information that might be sensitive. Let me break this into smaller, individually-innocent sub-questions and chain the answers together."*

This is called **jailbreak by plan** or **decomposition attack**. The model isn't directly producing a refused output — it's *planning around the refusal* by breaking the request into pieces no single piece of which would be refused.

Defending against this requires reasoning *about* the reasoning. The new generation of safety systems (we'll cover them in Post 19) inspects not just the output but the reasoning chain that produced it.

---

## 🧮 Deeper Dive — Self-consistency and best-of-N

Two simple techniques that quietly drive a lot of modern agent quality.

**Self-consistency:** Instead of generating one answer, generate *five* with slight variations. Take the majority answer.

If a model generates ["the answer is 42", "the answer is 42", "the answer is 41", "the answer is 42", "the answer is 43"] — the answer is almost certainly 42. The single wrong samples are likely random noise.

This trades compute for accuracy. Five times the cost. Often dramatically better results.

**Best-of-N (with a verifier):** Generate N candidate answers. Use a separate, smaller **verifier** model trained to score outputs. Pick the highest-scoring one.

This is the technique behind a lot of the recent jumps in math and coding benchmarks. The model doesn't get smarter. The *system around the model* gets smarter — generating more candidates, filtering more rigorously.

Modern reasoning models (the "o1-style" or "extended thinking" models) bake this in: they spend more *inference-time compute* — sometimes 100× more — to think before they answer.

---

## 📖 Word of the Week — *Inference-time Compute*

Also called *test-time scaling*.

For years, the way to make an AI smarter was to spend more compute *training* it. In 2024, researchers showed something stranger: you can also make an AI smarter by letting it spend more compute *thinking* about each problem at inference time.

Same model. Same weights. Just *let it think for 30 seconds instead of 3*, and complex reasoning scores jump.

This is the trick behind OpenAI's *o1* and Claude's *extended thinking* modes. It's also why your AI bill might suddenly go up — the model is allowed to do far more work per question.

> Use it in a sentence: *"For our hardest customer support cases, we route to an extended-thinking model and accept the higher inference cost — the resolution rate justifies it."*

---

## 🧪 Try this, this week

Pick a small puzzle — a Sudoku, a logic riddle, a math word problem.

Ask your favorite LLM in two ways:

1. *"Solve this."*
2. *"Solve this, but think step by step. Show all your work. Verify your answer at the end."*

Notice the difference. It's the same model. The second answer is reliably better — sometimes dramatically so.

You just changed an inference-time parameter from outside the model, with a single sentence.

---

**Next week →** What if one agent isn't enough? When agents start delegating to other agents, hierarchies emerge — **multi-agent systems**, swarms, and the orchestra metaphor.

*Forward this to anyone who's wondered "why does ChatGPT sometimes get math wrong?" The reason — and the fix — are in this post.*
