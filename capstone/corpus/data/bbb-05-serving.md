---
title: Serving at Production Grade: Latency, Throughput, and the KV Cache
url: https://cyberinfosec.substack.com/p/serving-at-production-grade-latency
date: 2026-11-03
series: Build It, Break It, Become It 5/18
---

# Serving at Production Grade: Latency, Throughput, and the KV Cache

**Subtitle (Substack field):** Build It, Break It, Become It — Post 5 of 18. A model that answers correctly in 40 seconds is a model nobody ships. We open up the serving engine: prefill, decode, the KV cache, batching, and the one client who can starve everyone else.

---

> **⛭ LAB INCLUDED** · `labs/05-serving` · Difficulty ⚙⚙⚙ · CPU-only simulator, runs in about 2 s · optional GPU path with vLLM · ~50 min to read + play
> github.com/santosh3743/build-it-break-it-become-it

---

Raise a serving engine's maximum batch size from 1 to 128 and throughput climbs from 127 to 3,454 tokens per second. Every user's P99 time per token gets 2.5 times worse. Then let one client ask for 4,000-token answers, and every other user waits 194 seconds for a first token, while the accelerator has compute to spare.

Last week we built an eval harness that blocks a quiet jailbreak. This week the model leaves the lab and meets traffic. Serving is where a correct model becomes a usable product, or doesn't, and almost every decision in it is a trade between two kinds of latency, throughput and memory. We build a small, deterministic simulator of a GPU inference engine and watch each trade happen.

---

## What a serving engine actually does

Every few milliseconds a serving engine makes one decision: which requests go into the next forward pass. Then it pays for that pass. Everything in this post is a consequence of what that pass costs.

**1. Two phases with opposite bottlenecks.** A request has two phases. **Prefill** processes the whole prompt in one forward pass and produces the first output token. Hundreds of prompt tokens share one read of the weights, so prefill is **compute-bound**. **Decode** then produces one token per forward pass, and each pass has to stream every weight through the chip to produce it. For a Llama-2-7B-shaped model in fp16 that's 12.55 GiB per step, 6.7 ms at 2 TB/s of memory bandwidth, with the arithmetic units mostly idle. Decode is **memory-bound**.

**2. Three numbers, not one.** Those two phases give you two latencies that users feel differently. **Time to first token (TTFT)** is queueing plus prefill: how long before anything appears. **Time per output token (TPOT)** is the decode step: how fast the stream reads once it starts. **Throughput** is tokens per second across the whole system: what the operator pays for. You track all three at P50 and P99, because the tail is where the complaints come from.

**3. The KV cache.** Attention needs the keys and values of every earlier token. Recomputing them on every step would make decode quadratic, so the engine stores them: the **KV cache**. It grows with every token of every running sequence, and for this model it costs 0.5 MiB per token. On the lab's illustrative 48 GiB device, after weights and a working reserve, that leaves a budget of 68,496 tokens. That number, not the batch-size setting, ends up deciding how many users you can serve at once.

The engine can't know how long an answer will be, so the simple policy is to reserve cache for the worst case at admission: prompt plus the maximum allowed output. That wastes memory, because most answers stop early. **PagedAttention** (Kwon et al., 2023, the vLLM paper) allocates the cache in small pages as tokens are generated instead, and recovers much of what worst-case reservation strands. The lab uses worst-case reservation on purpose so you can see the waste. Exercise 3 asks you to implement paging.

**4. Batching amortises the weight read.** Put 32 sequences in one decode step and you still read the weights once, but get 32 tokens out of it. That's why throughput rises almost linearly while batches are small. The step isn't free, though: every running sequence also reads its own KV cache, so bigger batches make every step longer, and every user's stream slows. In the lab, per-user speed falls from 128 to 55 tokens per second as the batch cap goes from 1 to 128.

**5. Static versus continuous batching.** A static batch takes up to 16 waiting requests and decodes until the *longest* answer is finished. Output lengths in real traffic are skewed, most short and a few long, and the lab draws them from a log-normal distribution to match. The short ones finish and sit in their slots as padding while new requests wait outside. In the lab only 36% of slot-steps do useful work.

**Continuous batching** (iteration-level scheduling, introduced by Orca, Yu et al., 2022) re-plans after every forward pass: finished sequences leave and waiting ones join immediately. At 12 requests per second with a batch cap of 16, static batching saturates at 554 tokens per second with a P99 TTFT of 55.7 s. Continuous batching serves 1,492 tokens per second with a P99 TTFT of 3.8 s, on the same requests and the same hardware. It has a cost: when a new request joins, its prefill runs in the same pass as everyone else's decode, and that step is longer. Production engines soften this with **chunked prefill**, which splits long prompts across several steps (Exercise 4).

**6. Quantization is a memory lever first.** Storing weights in int8 halves the bytes each decode step has to stream, so median TPOT drops from 18.3 to 15.9 ms in the lab. Prefill barely changes, because it was compute-bound already. Quantizing the KV cache to int8 doubles the budget, from 81,352 to 162,704 tokens, so twice as many sequences fit. That's where most of the extra throughput comes from. Methods such as GPTQ, AWQ and SmoothQuant decide how much quality you lose. The lab's quality column is illustrative, not measured. A small average drop can hide a large drop on the one task you care about, which is exactly what last week's harness exists to catch.

**7. Speculative decoding spends idle compute.** Leviathan et al. (2023) use a small draft model to propose several tokens, which the large model verifies in one forward pass. Accepted tokens are close to free output from a pass you were paying for anyway. It pays off when decode is memory-bound with spare compute, as at small batch sizes, and the gain shrinks as batches grow and the verify pass gets closer to compute-bound. The lab doesn't implement it; Exercise 6 has you model it.

**8. The hockey stick.** Hold the batch cap at 32 and raise the load. Up to 12 requests per second, throughput tracks load and P99 TTFT stays under 50 ms. At 16 it's 595 ms. At 24 it's 4.4 s, while throughput only creeps from 2,190 to 2,383 tokens per second. Latency is flat until utilisation nears 100%, then it goes vertical. You size a fleet for the knee of this curve, not its top.

---

## Deeper dive: the KV-cache maths and the roofline

### How big is the cache?

$$ \text{KV bytes} = 2 \times L \times h_{kv} \times d_{head} \times T \times B \times b $$

Two tensors (K and V), times layers $L$, KV heads $h_{kv}$, head dimension $d_{head}$, sequence length $T$, batch $B$ and bytes per element $b$. Hand check for Llama 2 7B in fp16 (32 layers, 32 KV heads, head dimension 128):

$$ 2 \times 32 \times 32 \times 128 \times 2 = 524{,}288 \text{ bytes} = 0.5 \text{ MiB per token} $$

A full 4,096-token context is 2 GiB for *one* sequence. Parameter count isn't in the formula: the cache depends on attention shape, context length and concurrency. **Grouped-query attention** (Ainslie et al., 2023) stores K and V for fewer heads than it queries. Llama 3 8B has the same 32×32×128 query shape but 8 KV heads, so its cache is 128 KiB per token, a quarter of Llama 2 7B's. Long-context serving is a memory problem before it's a compute problem.

### The roofline

The simulator prices each forward pass with the roofline model (Williams, Waterman and Patterson, 2009):

$$ t_{step} = t_{overhead} + \max\left(\frac{\text{bytes moved}}{\text{bandwidth}},\ \frac{\text{FLOPs}}{\text{peak FLOP/s}}\right) $$

The illustrative device does 300 TFLOP/s against 2 TB/s, a ridge point of 150 FLOPs per byte. Decode does about 2 FLOPs per parameter per token but reads 2 bytes per parameter, so at batch 1 it sits far on the memory side. Batching adds FLOPs without adding weight reads, and that's the whole case for batching. Exercise 2 has you solve for the crossover batch size, and then shows why per-sequence KV reads push it out of reach.

### Why batching hurts P99, and where it doesn't

The textbook trade is "throughput up, P99 up", and the lab shows it in **TPOT**: from batch 1 to 128, P99 time per token rises from 7.9 to 20.0 ms. The KV reads grow with the batch, so each step gets longer for everyone.

P99 **TTFT** goes the other way, from 347.4 s to 1.5 s. At 40 requests per second every configuration is overloaded, so TTFT is mostly queueing time, and a bigger batch drains the queue faster. Under overload, batching is how you cut time to first token. Under light load it only costs you per-token latency.

---

## Defender's note: the client chooses your cost

OWASP's Top 10 for LLM Applications 2025 lists **LLM10: Unbounded Consumption**: letting users drive excessive, uncontrolled inference, which costs money and denies service to everyone else. In most APIs the client picks how much work a request causes.

The KV budget is what makes it bite. Without a server-side cap, the engine reserves cache for the *client's* `max_tokens`. In the lab, a fictional client asks for 4,000-token answers, so each request reserves about 4,064 tokens. Sixteen of them fill the entire 68,496-token budget. Legitimate users can't even be admitted, though compute is free. Their P99 TTFT goes to 194.2 s.

Each control alone fails as the attack grows. A `max_tokens` cap bounds the cost per request but not how many arrive. A per-client rate limiter bounds how many arrive but not what each costs. Together they give a bound you can write down: one client can force at most $(\text{burst} + \text{refill} \times T) \times \text{cap}$ output tokens in $T$ seconds. For a 3-second burst that's $8 \times 512 = 4{,}096$, and the measured number hits it exactly. **Rate limits and output caps aren't billing features. They're security controls.**

Two things the lab doesn't cover. Per-client limits assume you can tell clients apart, so many keys need a global admission limit and load shedding on top. And timing leaks: an engine that shares a prefix cache across tenants answers faster when someone else recently sent the same prefix. Post 6 adds the budgets, tracing and kill-switches that catch this traffic in production.

---

## The lab: what you'll run

```bash
git clone https://github.com/santosh3743/build-it-break-it-become-it
cd build-it-break-it-become-it/labs/05-serving
python run_demo.py              # all five experiments + a before/after table, ~2 s
python kv_cache_math.py         # the Deeper Dive table on its own
python tests/test_serving.py    # 23 tests, no pytest needed
```

No GPU, no network, standard library only. There's no neural network in it: each forward pass is priced by the roofline model for a Llama-2-7B-shaped model on an illustrative accelerator, and a seeded Poisson process supplies 300 requests per run. The batching trade-off, from a fresh run (seed 7):

```
  max batch |   throughput | TPOT p50 | TPOT p99 | per-user speed | TTFT p99 | avg running
          1 |      127 t/s |   7.8 ms |   7.9 ms |      128 tok/s |  347.4 s |         1.0
          2 |      248 t/s |   8.0 ms |   8.2 ms |      126 tok/s |  172.8 s |         2.0
          4 |      476 t/s |   8.2 ms |   8.8 ms |      121 tok/s |   85.6 s |         4.0
          8 |      879 t/s |   8.8 ms |   9.4 ms |      113 tok/s |   42.0 s |         7.8
         16 |    1,533 t/s |   9.9 ms |  10.9 ms |      101 tok/s |   20.2 s |        15.2
         32 |    2,425 t/s |  12.1 ms |  13.4 ms |       83 tok/s |    9.1 s |        28.6
         64 |    3,259 t/s |  16.2 ms |  17.5 ms |       62 tok/s |    3.4 s |        46.8
        128 |    3,454 t/s |  18.3 ms |  20.0 ms |       55 tok/s |    1.5 s |        52.2
```

The abuse experiment, 60 attacker requests:

```
  controls             | legit TTFT p50 | legit TTFT p99 | attacker accepted | attacker tokens
  no controls          |        183.2 s |        194.2 s |      60 / 60      |         240,000
  max_tokens cap only  |          21 ms |          1.3 s |      60 / 60      |          30,720
  rate limit only      |          22 ms |          37 ms |       8 / 60      |          32,000
  cap + rate limit     |          18 ms |          32 ms |       8 / 60      |           4,096
  analytic worst case for one client with both controls: 4,096 tokens
```

And the summary:

```
                                                     before        after
  Max batch 1 -> 128: throughput                    127 t/s    3,454 t/s
  Max batch 1 -> 128: P99 time per token             7.9 ms      20.0 ms
  Static -> continuous (12 req/s): TTFT p99          55.7 s        3.8 s
  Static -> continuous (12 req/s): throughput       554 t/s    1,492 t/s
  No controls -> cap + rate limit: legit p99        194.2 s        32 ms
```

What to notice:

- **The "avg running" column stalls at 52.2** with a cap of 128. The budget fits only about 85 requests reserved at a full prompt-plus-512-token allowance, so concurrency stops at KV memory, not at the setting. A batch cap bigger than your memory can hold does nothing.
- **Quadruple the attack to 240 requests** and each single control collapses: legit P99 is 11.5 s with the cap alone and 47.5 s with the rate limit alone. Both together hold at 32 ms.
- **Throughput tracks load until it doesn't.** The load sweep in section 1b is the hockey stick from above, printed.

What the lab simplifies: it's a model of a server, not a server. The cost model ignores attention FLOPs, kernel efficiency, dequantization overhead, tensor parallelism and networking, and the hardware numbers don't describe any real product. The quantization quality column is illustrative. What transfers is the structure: memory-bound decode, amortised weight reads, KV-limited concurrency, wasted static slots, and a server that lets a client choose its own cost. If you have a CUDA GPU, the README describes an optional vLLM path; the absolute numbers will differ, the shapes shouldn't.

---

## What surprised me building this lab

P99 TTFT *fell* as batch size rose, from 347 s to 1.5 s. At saturating load TTFT is mostly queueing, so the "throughput up, P99 up" trade shows up in time per output token instead, 7.9 to 20.0 ms.

A batch cap of 128 behaves like about 52, because the KV budget runs out first. And that same budget is what makes the abuse attack bite: sixteen 4,064-token reservations fill all 68,496 tokens.

Drawing inter-arrival gaps as unit exponentials and then dividing by the rate means every load level replays the same requests, which made the sweep clean. Even so, the load-sweep P99 curve was monotonic for 11 of 12 seeds; seed 4 dipped by 0.6 ms. The tests pin seed 7.

---

## Word of the week

**Continuous batching:** scheduling at the level of each forward pass instead of each batch. Finished sequences leave and waiting requests join after every step, so no slot sits idle as padding while someone waits outside. In this lab it cuts P99 time to first token from 55.7 s to 3.8 s at the same load and hardware. It's the reason modern serving engines can share one accelerator across many users.

---

## Try this

Do Exercise 3 in `exercises.md`. The simulator reserves `prompt + max_tokens` of cache at admission and holds it until the request finishes. Change it to allocate in 16-token pages as tokens are actually generated, and preempt the most recently admitted sequence when the budget runs out. Before you run it, write down what you expect "avg running" to become at a batch cap of 128. Then check P99, not just P50: preemption makes some requests slower, and the tail is where that shows.

**Next post:** the difference between a demo and a product is everything that happens after the model returns a token. We add tracing, cost budgets, PII-safe logs and a guardrail layer, and watch each one catch something.

---

*This is Post 5 of Build It, Break It, Become It, a hands-on series where every idea ships as code you can run. The labs are open source at github.com/santosh3743/build-it-break-it-become-it. If one teaches you something, a star on the repo is how the series finds its next reader.*
