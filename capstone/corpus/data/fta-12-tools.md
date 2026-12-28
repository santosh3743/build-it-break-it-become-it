---
title: Tools and Hands: How Agents Touch the Real World
url: https://cyberinfosec.substack.com/p/tools-and-hands-how-agents-touch
date: 2026-07-10
series: From Tokens to Agents 12/20
---

# Tools and Hands: How Agents Touch the Real World

*Post 12 / 20 — From Tokens to Agents. Function calling, MCPs, and the moment AI gained limbs.*

---

For sixty years, AI could only talk.

In 2023, we gave it hands.

The world hasn't been the same since — and most people haven't quite realized why.

---

## A chef in a smart kitchen

Picture a brilliant chef. World-class palate. Encyclopedic knowledge of cuisines.

But the chef is locked in a room with nothing in it. They can describe how to make biryani in perfect detail. They cannot make biryani.

That was an LLM in 2022.

Now picture the same chef, in a smart kitchen. Knife. Stove. Spices. Refrigerator. Timer. The chef walks to the spice rack, picks the right one, turns on the burner, sets the timer.

The chef's *brain* didn't get smarter. The *room* got useful.

That's what tool use did to AI.

---

## What "tool use" actually means

A **tool** is anything the model can call to interact with the world outside itself.

Common tools an agent might have:

- A **web search** tool. *Look something up.*
- A **calendar** tool. *Check or schedule a meeting.*
- An **email** tool. *Send a message.*
- A **database** tool. *Query for customer information.*
- A **code interpreter**. *Run a Python script.*
- A **file system** tool. *Read or write a document.*

The harness (Post 11) hands the model a list of available tools, each described in a structured format. The model decides — at every step — *"do I need to call a tool? Which one? With what arguments?"*

If yes, the harness executes the call, returns the result, and the loop continues.

That's it. That's the magic.

---

## How a tool is described to the model

When you wire up a tool, you don't write a tutorial. You write a *spec* — a JSON description the model can read.

```json
{
  "name": "send_email",
  "description": "Send an email to a recipient.",
  "parameters": {
    "type": "object",
    "properties": {
      "to":      { "type": "string", "description": "Recipient email" },
      "subject": { "type": "string" },
      "body":    { "type": "string" }
    },
    "required": ["to", "subject", "body"]
  }
}
```

Simple. Boring. Crucially important.

A model reading this spec can decide: *"the user wants me to email their boss. I should call `send_email` with these arguments."* The harness then makes the actual SMTP call.

The skill of writing good tool descriptions is now its own discipline. The clearer the spec, the less the model fumbles.

---

## 📊 Quick poll

Which of these tasks needs *tools* to complete, and which doesn't?

- *"Explain the Pythagorean theorem to a 10-year-old."*
- *"Book me a table for two at Indian Accent for this Friday at 8 PM."*
- *"Summarize this PDF I'm sharing."*
- *"What's my bank balance?"*

Try to draw a line in your head. Which ones can a pure model answer? Which ones absolutely need to reach out into the world?

(The first one is pure model. The other three need tools. The middle two also need *permission* — which is the start of the cybersecurity conversation below.)

---

## 🔐 A Cybersecurity Window

Every tool is a potential attack surface.

When you give an agent access to your calendar, your email, your filesystem, your database — you are granting *machine-speed, machine-scale* access to those things. A misbehaving agent can do in five seconds what a confused employee couldn't do in five hours.

The defensive principle is the same one we've used in security for forty years: **least privilege**. Give the agent only the tools it needs for *this specific task*, with the narrowest permissions, for the shortest time.

Concretely:
- A meeting-scheduling agent should not have access to your `send-money` tool.
- A research agent should have read-only access to your files, not write.
- A code-review agent should not be able to push to production branches.

If your AI vendor can't tell you the *exact tool list and permission scope* of their agent, that's information. Probably bad information.

---

## 🧮 Deeper Dive — A real function-call request

Here's what an actual model-to-tool exchange looks like over an API. (Simplified.)

**Step 1 — Model produces:**
```json
{
  "role": "assistant",
  "tool_calls": [{
    "name": "search_calendar",
    "arguments": { "date": "2026-06-15" }
  }]
}
```

**Step 2 — Harness executes the call** and returns:
```json
{
  "role": "tool",
  "name": "search_calendar",
  "content": [
    { "10:00": "Standup" },
    { "14:00": "1:1 with Priya" }
  ]
}
```

**Step 3 — Model resumes with the new information:**
```
"You have a standup at 10 AM and a 1:1 with Priya at 2 PM. The 11 AM slot is free — should I book the meeting then?"
```

Notice the model never directly touched the calendar. The harness did. The model decided *what* to ask for; the harness decided *whether and how* to execute.

That separation is what makes safe agents possible.

---

## 📖 Word of the Week — *MCP (Model Context Protocol)*

**MCP** is the emerging open standard for plugging tools and data sources into AI models. [Anthropic published the protocol in late 2024](https://www.anthropic.com/news/model-context-protocol); by 2026 every major lab supports it.

Think of it as **USB-C for AI**. Before USB-C, every device had its own charger. Now they all share a port. Before MCP, every AI product had to write custom integrations for every tool. Now any MCP-compatible tool can plug into any MCP-compatible agent.

> Use it in a sentence: *"We expose our customer database as an MCP server. Any agent — Claude, ChatGPT, Cursor — can read from it as long as the user authenticates."*

This is a quietly huge shift. The plumbing of the agent ecosystem is becoming standardized.

---

## 🧪 Try this, this week

Pick any AI assistant that supports tools — Claude Desktop, ChatGPT with plugins, Cowork, Perplexity Pro.

Connect *one* tool. (Your calendar is the easiest place to start.)

Then ask a question that *requires* the tool. Not *"how do I schedule a meeting"* — but *"what's on my schedule next Tuesday?"*

Watch the moment the agent stops talking and starts reaching. That's the moment that took sixty years to engineer.

---

**Next week →** A model thinks in flashes. An agent has to remember across hours, days, sessions. **Memory** — context windows, RAG, vector databases — explained gently.

*Forward this to anyone who's confused about why "agents" are different from "chatbots." The chef-in-a-room metaphor will stick.*
