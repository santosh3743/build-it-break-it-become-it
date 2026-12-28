---
title: Counting Words, Predicting Sentences
url: https://cyberinfosec.substack.com/p/counting-words-predicting-sentences
date: 2026-06-12
series: From Tokens to Agents 4/20
---

# Counting Words, Predicting Sentences

*Post 04 / 20 — From Tokens to Agents. The statistical revolution — how a math idea from 1906 quietly made AI possible.*

---

Open your phone. Start typing a message.

Notice the three suggested words above the keyboard?

That's the same math your grandmother's grandfather could have learned. It's just been waiting, patiently, for a hundred years to become useful.

---

## A weather forecast for words

A weather forecaster doesn't know what tomorrow's weather will be. She knows what *usually* happens after today's weather. Cloudy days are often followed by rain. Hot, humid afternoons often end in thunderstorms.

Statistical NLP applied the same logic to language.

Don't try to *understand* the sentence. Just predict what word usually comes next, given the words that just came before.

*"I love ___"*

In a giant pile of English text:

- "I love you" — appears very often
- "I love pizza" — appears often
- "I love quantum" — appears almost never

A statistical model just learned which guesses are more likely. That's it. No grammar. No meaning. Just counting.

---

## The Markov assumption

In 1906, a Russian mathematician named Andrey Markov published the math behind sequences where *"the future depends mostly on the recent past."* A few years later, in 1913, he put the idea to work on Pushkin's *Eugene Onegin* — counting 20,000 letters one by one to see if vowels and consonants followed the pattern he had predicted. They did.

If you knew the previous letter, you could predict the next letter better than chance.

If you knew the previous *two* letters, even better.

You didn't need to understand Pushkin's themes. You just needed local context.

That insight became the **Markov assumption**. Every modern auto-complete uses some descendant of it.

---

## 📊 Quick poll (a real experiment)

Open your phone. Type these four words exactly:

> "My favorite thing is"

Now tap the middle auto-complete suggestion ten times in a row.

Do you get poetry? Nonsense? Something oddly philosophical?

Whatever you get is *statistical NLP, exposed*. Share your result in the comments — the funniest one wins a shoutout next week.

---

## 🔐 A Cybersecurity Window

The same math powers anomaly detection.

Your login pattern is a sequence: location, time, device, action, action, action. Statistical models learn what's *normal* for you — what usually comes next.

When something unusual appears in the sequence — login from Lagos at 3 AM, followed by a bulk file download — the model raises a flag.

It doesn't know *why* it's suspicious. It just knows it's rare.

That's good enough to catch a lot of attackers. It's also why you sometimes get locked out when traveling.

---

## 🧮 Deeper Dive — N-grams in plain math

The formal statement of the Markov assumption looks like this:

$$P(w_n \mid w_1, w_2, \ldots, w_{n-1}) \approx P(w_n \mid w_{n-1})$$

In plain English: *the probability of the next word, given everything before, is approximately the probability of the next word given only the previous word.*

That's a **bigram** model. A **trigram** uses the previous two words. A **5-gram** uses four.

A toy example. In a corpus of children's books:

- After "the cat," the next word is "sat" 12% of the time.
- After "the cat," the next word is "ran" 9% of the time.
- After "the cat," the next word is "and" 28% of the time.

So given "the cat," the model's best guess is "and." Just by counting.

**What breaks this?** Long-range dependencies. *"The cat that the dog chased was ___."* To know "was" should be followed by "scared" (and not "scared the dog"), you need to remember "cat" — five words back. Bigrams can't.

That's why we needed neural networks. Next week.

---

## 📖 Word of the Week — *Logits / Logprobs*

**Logits** are the raw scores a model produces for each possible next token, *before* they're turned into probabilities. **Logprobs** are the logarithms of those probabilities. Reading them is how engineers measure how *confident* a model is in its answer.

> Use it in a sentence: *"When we checked the logprobs, the model gave 'yes' a probability of 0.51 and 'no' a probability of 0.49 — basically a coin flip. We need a better prompt."*

---

## 🧪 Try this, this week

Open the keyboard auto-suggestion on your phone. Type the first five words of a story, then tap the auto-complete word every time until you've added twenty more words.

Read the result aloud.

You just generated text with a Markov model. Not as smooth as ChatGPT. But the family resemblance is real — you're standing one generation upstream from the river that fills today's chatbots.

---

**Next week →** Neural networks. Where everything you've read so far becomes a stepping stone for the modern era — and where the math finally gets to remember more than two words back.

*Forward this to one person who's ever wondered "how does my phone know what I want to say?" — they'll never look at their keyboard the same way.*
