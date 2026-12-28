---
title: What Makes Something an "Agent"?
url: https://cyberinfosec.substack.com/p/what-makes-something-an-agent
date: 2026-07-07
series: From Tokens to Agents 11/20
---

# What Makes Something an "Agent"?

*Post 11 / 20 — From Tokens to Agents. The leap from chatbot to colleague.*

---

A chatbot tells you the recipe.

An agent orders the groceries, sets the oven, texts you when dinner is ready, and adds the leftover cilantro to next week's shopping list.

The difference is the entire reason this series exists. This is the post where it stops being a metaphor and becomes a concrete idea.

---

## The intern test

Here's how I explain "agent" to friends who don't work in tech.

Imagine hiring a sharp new intern.

A **chatbot intern** sits at your desk and answers questions. *"What's the policy for expense reports over $500?"* — they look it up and read you the answer.

An **agent intern** doesn't just answer. They open the form, fill in your details, attach the receipts from your email, route it to your manager, and ping you on Slack when it's approved.

Same intern. More capable boss. Different *job*.

That's the model-vs.-agent distinction, in one paragraph.

---

## 🎯 The headline callout — Model vs. Harness

This is the single most clarifying concept in modern AI. If you take only one idea from this entire series, take this one.

**A model is the brain.** Claude, GPT-4, Gemini, Llama. These are the foundation models we covered in Post 1.

**A harness is the body.** It's everything wrapped around the brain that lets it actually *do work* — the loop that calls the model repeatedly, the tools it can reach, the memory it carries between turns, the sandbox it runs inside, the prompts that shape it.

Same model + different harness = wildly different product.

| Model | Harness | What you get |
|---|---|---|
| Claude | Anthropic's chat interface | "Claude" — the chatbot |
| Claude | Cursor's coding loop | A coding agent |
| Claude | Cowork's desktop tools | A workflow agent |
| Claude | A custom security harness | An autonomous SOC analyst |

Notice: *one model, four products.*

The model is what people argue about on Twitter. The harness is what determines whether anything useful gets done.

There's a softer synonym you'll hear: **scaffolding**. Same idea. The supporting structure of prompts, retries, parsers, and routing that turns a model into a real product.

When someone says *"we're building on Claude,"* they almost always mean *"we're building a harness around Claude."* The model is the easy part. The harness is the craft.

We'll return to this distinction in Posts 12, 13, 14, and 15.

---

## The Sense-Think-Act loop

Every agent runs the same fundamental loop. It comes from robotics, and it transfers cleanly to software agents.

1. **Sense.** Take in the current state of the world. (Read the email. Check the calendar. Look at the screenshot.)
2. **Think.** Decide what to do next. (Should I respond? Reschedule? Forward?)
3. **Act.** Do it. (Send the email. Move the meeting. Update the document.)
4. **Observe.** See what changed. Go back to step 1.

This loop runs over and over until the task is done — or the agent decides it can't finish without help.

The harness implements this loop. The model is invoked at the "Think" step. Everything else — the sensing, the acting, the looping — is the harness's job.

---

## 📊 Quick poll

Which of these is *most* an agent, and which is *least*?

- A chatbot that answers questions about your insurance policy
- A code completion tool that suggests the next line as you type
- A research assistant that reads 30 papers and writes you a summary
- A trading bot that buys and sells stocks based on real-time signals

(Hint: think about the *blast radius*. The more an action affects the world, the more it's an agent. The trading bot is the most "agent." The chatbot is the least.)

---

## 🔐 A Cybersecurity Window

An autonomous agent inside your network is fundamentally different from a Q&A bot.

The Q&A bot's worst-case failure is *saying* something wrong. The agent's worst-case failure is *doing* something wrong — granting access, deleting data, sending an email on your behalf.

In security terms, the *blast radius* of an agent failure scales with what the harness allows, not what the model is capable of.

This is why every CISO I know is now asking the same question about every AI deployment: *"What is its harness allowed to do?"*

You can use a smaller, less capable model with a tight harness and have a perfectly safe system. You can wrap the smartest model in the world in an unrestricted harness and create a disaster waiting to happen.

The model gets the headlines. The harness determines the risk.

---

## 🧮 Deeper Dive — The ReAct loop

The dominant pattern for agent loops, introduced in [a 2022 paper](https://arxiv.org/abs/2210.03629), is called **ReAct** (Reason + Act).

Pseudo-code:

```python
while not task_complete:
    thought = model.generate("Given the task and observations so far, "
                             "what should I think and do next?")
    action = parse_action(thought)
    if not action.is_tool_call:
        return thought  # final answer
    observation = execute_tool(action)
    history.append((thought, action, observation))
```

The model produces alternating *thoughts* and *actions*. The harness executes the actions and feeds the results back. The loop continues until the model emits a final answer.

Notice how the *model* is just a function call inside the loop. The *intelligence* of the agent is partly the model and partly the harness — the prompts, the tool definitions, the parsing, the safety checks.

This split is why two products built on the same model can feel completely different. They have different harnesses.

---

## 📖 Word of the Week — *Harness*

A **harness** is the runtime wrapping around a model — the loop, tools, memory, sandbox, and prompts that turn it into a workflow.

Same model + different harness = wildly different product. Claude is a model. Claude Code, Cursor, Cowork — those are harnesses around Claude.

> Use it in a sentence: *"The model is the easy part. We've spent eight months on the harness, and that's where 90% of the engineering went."*

This term will appear in every remaining post in the series. You'll know you understand it when you can casually distinguish "the model said X" from "the harness did Y" in conversation.

---

## 🧪 Try this, this week

Use any agentic AI tool — Cowork, Claude Code, Cursor, ChatGPT's Agent mode, Perplexity's deep research.

Give it a multi-step task. ("Research the top three EV charging companies in India and draft a one-page comparison.")

As it runs, watch carefully. Try to spot:

- The **model** doing reasoning (the explanations, the planning)
- The **harness** executing actions (the search, the file open, the tool call)
- The **observation** step where the harness feeds results back

You're now able to see the loop. Most users can't.

---

**Next week →** If the model is the brain and the harness is the body — what are the *hands*? **Tool use** and **function calling** are how agents touch the real world. We'll also meet **MCP**, the emerging standard that lets any tool plug into any agent.

*Forward this to the smartest non-technical person in your life. The model-vs-harness idea will change how they read every AI news story from now on.*
