# Where did the parameters go?

**The evolution of open-weight model architectures**

Two models have 28 layers each. Every layer reads and writes a vector of 3,584 numbers. Both have 28 query heads, four key/value heads and 128 numbers per head. One model is called **7B**. The other is called **57B**.

Where could fifty billion more weights fit?

Draw one block. On the left, a token gathers information about other tokens. On the right, it transforms what it has learned through a feed-forward network. You can keep the entire left side and the width of the connecting wire, then put a bank of specialists on the right. A router picks a few for each token. This is close to what happened between [Qwen2-7B][ref-Qwen2-7B:config] and [Qwen2-57B-A14B][ref-Qwen2-57B-A14B:config]. The authors even describe building the larger model from the smaller one in [the Qwen2 report, Table 1 and section 2][ref-2407.10671].

There is a second puzzle hiding in that first one. For an ordinary text prompt of equal length, at the same cache precision, the two networks can require **the same amount of key/value cache**, even while their weight storage differs by tens of billions of parameters. Someone choosing a machine to serve them needs both answers.

> **Try this first.** Pick a pair from the examples in this chapter. Predict which model stores more weights, which reads more past tokens directly and which applies more blocks to produce one token. Each question can have a different winner. An honest answer can also be “these fields cannot tell us.”

<figure class="block"><div>Token state<br>3,584 values</div><b>→</b><div>Read context<br>28 Q · 4 KV</div><b>→</b><div>Transform one token<br>Dense or shared + routed</div><b>→</b><div>Next state<br>3,584 values</div></figure>

Both operations can add their update to the incoming state. The drawing omits normalization and these bypasses so you can trace the unchanged width. Predict what happens when only the middle of the transformation gets wider.

<!--EXPLORER-->

## 1. Reconstruct the missing fifty billion

A parameter is a learned number. A block is a sequence of operations. Width is the length of the representation passed between blocks. The intermediate width is how far the feed-forward network expands that representation internally. In a common gated feed-forward design, two matrices expand from width *d* to *f*, then one projects back. Count their entries and you get **3df** weights.

The two Qwen2 models give us an unusually clean comparison. The dense network has one intermediate width of 18,944. Its sibling has 64 routed experts of width 2,560 and an always-used shared path of width 20,480. Eight experts are selected per token. The report describes the shared path as eight expert equivalents. The config gives the combined width. Counting both would double-charge the same weights. [Dense config][ref-Qwen2-7B:config] · [MoE config][ref-Qwen2-57B-A14B:config] · [Report][ref-2407.10671]

| What we count across 28 blocks | Width entering the formula | Feed-forward matrix weights |
|---|---:|---:|
| Dense, stored and used | 18,944 | <!--fact:Qwen2-7B.stored-->5.703B |
| Mixture of experts, stored | 64 × 2,560 + 20,480 | <!--fact:Qwen2-57B-A14B.stored-->55.491B |
| Mixture of experts, selected for one token, including shared | 8 × 2,560 + 20,480 | <!--fact:Qwen2-57B-A14B.selected-->12.331B |

Multiply the middle column by `28 × 3 × 3,584`. The stored difference is 49,787,437,056 weights, or **49.787B** rounded. Almost the entire jump in the model names fits in the feed-forward matrices. For a given token the change in those matrices is about **2.16×**. This calculation excludes attention, embeddings, output projection, router, biases and normalization. It explains the gap without claiming an exact model total or a speedup.

Here is how the other dimensions enter the bill.

- **Depth.** With separate weights at each block and unchanged dimensions, doubling block count doubles the block weights. It need not double the vocabulary tables.
- **Width.** If both *d* and *f* double, the gated feed-forward term quadruples. Conventional attention projections also scale roughly quadratically when their widths grow together. A few unusually wide blocks can store more than a long, narrow stack.
- **Heads.** For ordinary attention with equal key and value dimensions *h*, the query, key, value and output matrices together cost about `2d × h × (Q + KV)` per block. The two Qwen2 models each spend about 0.822B on these matrices across all 28 blocks. Subdividing a fixed projection into more heads alone need not add weights.
- **Sharing and routing.** Reusing a trained matrix adds applications without another stored copy. Adding idle experts increases storage. Choosing more experts increases work per token even with the same stored model.
- **Lookups.** A table can contain billions of learned numbers while an individual token reads only a handful of rows. Vocabulary size, tied input/output weights and additional lookup banks matter.

**A useful check.** At batch size one, the router selects 8 of 64 experts per block. With a sufficiently varied batch, different tokens might collectively visit all 64. Which experts must be available? Which are actually read from memory? Which are fetched over a network? The architecture constrains these answers. The implementation, token distribution and placement finish them.

### From a matrix count to a machine

In a Qwen2 block each query needs a projection from 3,584 coordinates to 28 × 128. Keys and values each need only 4 × 128. The output maps the query-width result back. That gives two large and two small matrices. For an embedding vocabulary of 152,064, even one table adds `152,064 × 3,584 = 544,997,376` entries. Read [tie_word_embeddings][ref-Qwen2-7B:config] before counting the output table again. A vocabulary projection may touch far more rows than a token lookup.

During training, count gradients and optimizer state for parameters that can change. Sparse selection can leave some experts with few examples. Check token loads, dropped assignments and all-to-all traffic between devices. At inference, the bottleneck can shift from moving weights at low batch size to dispatch and synchronization at high batch size. Run a load-skew control before buying more specialists. Equal numbers of active parameters can hide very different bytes on the slowest link.

<!--CHART-->

## 2. How Qwen changed, from Qwen-7B to Qwen4

Begin with a similar-size series. The machine has two kinds of memory pressure. One comes from the weights. The other comes from a growing record of the conversation. In standard autoregressive attention, each new token brings a query. Earlier tokens leave keys to search and values to read. Saving them avoids recomputing the past.

| Generation | Model | Blocks | Width | Query / KV heads | Plain BF16 KV for 4,096 tokens |
|---|---|---:|---:|---:|---:|
| 2023 | [Qwen-7B][ref-Qwen-7B:config] | 32 | 4,096 | 32 / 32 | 2,048 MiB |
| 2024 | [Qwen1.5-7B][ref-Qwen1.5-7B:config] | 32 | 4,096 | 32 / 32 | 2,048 MiB |
| 2024 | [Qwen2-7B][ref-Qwen2-7B:config] | 28 | 3,584 | 28 / 4 | 224 MiB |
| 2024 | [Qwen2.5-7B][ref-Qwen2.5-7B:config] | 28 | 3,584 | 28 / 4 | 224 MiB |
| 2025 | [Qwen3-8B][ref-Qwen3-8B:config] | 36 | 4,096 | 32 / 8 | 576 MiB |

> **Reproduce the estimate.** Multiply two arrays (keys and values) × blocks × KV heads × 128 elements × 4,096 tokens × two bytes. Divide by 1,048,576 for MiB. Use one sequence, full retention at every layer, no prefix sharing, no allocator overhead and no quantization. These are ideal cache payloads, excluding weights and workspace. [Original architecture][ref-2309.16609] · [Qwen2][ref-2407.10671] · [Qwen3][ref-2505.09388]

In multi-head attention each query head has its own key/value head. Grouped-query attention lets several queries share one. Qwen2-7B cut the payload by about **9.14×** versus the original 7B through fewer layers and many fewer KV heads. Qwen3-8B subsequently spent some of that saving. “The latest version always has the smallest cache” fails even in this short series.

The family also branched. The original [7B][ref-Qwen-7B:config], [14B][ref-Qwen-14B:config] and [72B][ref-Qwen-72B:config] models grew from 32 to 40 to 80 blocks while their widths rose from 4,096 to 5,120 to 8,192. In 2024, [Qwen1.5-MoE][ref-Qwen1.5-MoE-A2.7B:card] reported 14.3B parameters with 2.7B active. By [Qwen3][ref-2505.09388] it was possible to compare two similar storage scales with quite different interiors. The [32B dense model][ref-Qwen3-32B:card] has 64 blocks at width 5,120. The [30B-A3B model][ref-Qwen3-30B-A3B:card] has 48 at width 2,048, with eight of 128 routed experts selected. Its card reports 30.5B stored and 3.3B activated.

### The fourth block is the clue

In [Qwen3-Next][ref-Qwen3-Next-80B-A3B-Instruct:card], a group of three Gated DeltaNet blocks followed by a gated global attention block occurs twelve times. A DeltaNet block updates a running state as the sequence advances. A global attention block can directly revisit past tokens. The model can use both a compact summary and periodic access to detail.

| Checkpoint | Main blocks | Running-state blocks | Other blocks | Routed selection per MoE block |
|---|---:|---:|---|---|
| [Qwen3-Next-80B-A3B][ref-Qwen3-Next-80B-A3B-Instruct:card] | 48 | 36 | 12 gated global | 10 of 512 + shared |
| [Qwen3.5-35B-A3B][ref-Qwen3.5-35B-A3B:card] | 40 | 30 | 10 gated global | 8 of 256 + shared |
| [Qwen3.6-35B-A3B][ref-Qwen3.6-35B-A3B:card] | 40 | 30 | 10 gated global | 8 of 256 + shared |
| [Qwen3.8-27B][ref-Qwen3.8-27B:card] | 64 | 48 | 16 gated global | dense |
| [Qwen3.8-2.4T-A95B][ref-Qwen3.8-2.4T-A95B:card] | 92 | 69 | 23 gated global | 10 of 512 + shared |
| [Qwen3.8-Flash-Next][ref-Qwen3.8-Flash-Next:card] | 48 | 36 | 12 sparse | 10 of 512 + shared |
| [Qwen4-35B-A3B][ref-Qwen4-35B-A3B:card] | 40 | 30 | 10 sparse | 8 of 256 + shared |

In this sample, the new sparse mechanism appears in a Qwen3.8 branch before Qwen4. Compare the 35B models. Depth, width, number of experts, active experts and even the **raw layer-type strings** can agree while the way a token finds evidence changes. Qwen Sparse Attention uses an index to select groups of positions for more detailed attention. The [Qwen4 config][ref-Qwen4-35B-A3B:config] calls those slots `full_attention`. The [publisher’s description][ref-Qwen4-35B-A3B:card] and [engineering account][ref-HF4] explain what actually runs there. A program that counts that string alone would report ten full attention layers. The config also specifies four residual streams. They carry representations in parallel through the stack. They do not multiply the depth by four.

### What exactly is a 35B model?

[Qwen’s card][ref-Qwen4-35B-A3B:card] gives a <!--fact:Qwen4-35B-A3B.headline_b-->35B main model with <!--fact:Qwen4-35B-A3B.active_b-->3B active per token, plus <!--fact:Qwen4-35B-A3B.extra_lookup_b-->20B of n-gram embeddings and <!--fact:Qwen4-35B-A3B.extra_mtp_b-->2B for multi-token prediction (MTP). A short sequence of recent tokens can address a small part of a very large lookup table. The prediction module can assist generation. Both change what a deployment might store. Neither turns 40 backbone blocks into 42.

There is a real accounting discrepancy. The [Hugging Face engineering account][ref-HF4] uses roughly 3.8B active, 20.5B of embeddings and roughly 56B overall. I use the publisher’s labels in the comparison and keep the alternative here. Adding rounded labels cannot establish a precise checkpoint size. Resolving this requires a tensor inventory, a convention for tied and auxiliary weights, and a definition of which operations count as activated.

One independent check is possible with the [config][ref-Qwen4-35B-A3B:config]. Assuming three projections per gated expert, `40 × 256 × 3 × 2,048 × 512` gives **32.21B routed weights**. Selecting eight experts per token touches about **1.01B** of those weights across all 40 blocks. The shared expert adds about **0.126B**. The ratio 8/256 describes the routed pool alone. It cannot price the other paths, the lookup traffic or the work of finding relevant context.


## 3. Gemma spends depth differently

Imagine a document thousands of tokens long. Can a token near the end read a footnote near the beginning in a single step? In a local attention block it can read only a nearby window. Information from farther away can still reach it through intervening blocks, especially if one has global access. **Direct reach at one layer and the whole network’s receptive field are different quantities.**

The original [Gemma report][ref-2403.08295] already shows why a family name is a poor specification. The 2B model used 18 blocks and one KV head for eight query heads. Its 7B sibling used 28 blocks and 16 KV heads for 16 queries. The 7B model’s head size is 256. Multiplying 16 × 256 gives 4,096 although the residual width is 3,072. An extractor that computes every head size by dividing width by head count would fail here.

| Selected model | Width | Unique blocks | Local | Global | Local window |
|---|---:|---:|---:|---:|---:|
| [Gemma 2 9B][ref-2408.00118] | 3,584 | 42 | 21 | 21 | 4,096 |
| [Gemma 2 27B][ref-_gemma.py] | 4,608 | 46 | 23 | 23 | 4,096 |
| [Gemma 3 12B][ref-2503.19786] | 3,840 | 48 | 40 | 8 | 1,024 |
| [Gemma 3 27B][ref-_gemma.py] | 5,376 | 62 | 52 | 10 | 1,024 |
| [Gemma 3n E4B][ref-gemma3n/_gemma3n.py] | 2,048 | 35 | 28 | 7 | 512 |
| [Gemma 4 E2B][ref-gemma-4-E2B:config] | 1,536 | 35 | 28 | 7 | 512 |
| [Gemma 4 E4B][ref-gemma-4-E4B:config] | 2,560 | 42 | 35 | 7 | 512 |
| [Gemma 4 26B-A4B][ref-gemma-4-26B-A4B-it:config] | 2,816 | 30 | 25 | 5 | 1,024 |
| [Gemma 4 31B][ref-gemma-4-31B-it:config] | 5,376 | 60 | 50 | 10 | 1,024 |
| [Gemma 4 12B][ref-gemma-4-12B-it:config] | 3,840 | 48 | 40 | 8 | 1,024 |

At the same nominal 27B scale, Gemma 3 adds 16 blocks while removing 13 direct global reads per pass. Its reference code repeats five local blocks followed by one global block. For 62 blocks, [Google’s schedule builder][ref-_config.py] repeats the six-block sequence ten times and takes two more local blocks. The exact tail matters. Rounding a ratio can silently create a global layer.

**Try a long document.** Suppose the runtime evicts old local KV as soon as it can and keeps all global KV. For 8,192 tokens, Gemma 2 27B retains `23 × 8,192 + 23 × 4,096 = 282,624` token positions summed over layers. Gemma 3 27B retains `10 × 8,192 + 52 × 1,024 = 135,168`. Both have 16 KV heads of width 128. At two bytes per element, the idealized totals are **2,208 MiB and 1,056 MiB**. If the runtime keeps the full sequence in every layer instead, the comparison reverses to **2,944 MiB and 3,968 MiB**. A claim of lower memory use therefore has a testable implementation condition. [Gemma 2 report][ref-2408.00118] · [Gemma 3 report][ref-2503.19786] · [Reference dimensions][ref-_gemma.py]

<!--MEMORY-->

### Can the same diagram use a different cache?

A release reviewer has room for **600 MiB** of saved keys and values. She wants to carry an 8,192-token document from [Gemma 3 12B][ref-_gemma.py] to [Gemma 4 12B][ref-gemma-4-12B-it:config]. Both stacks have width 3,840 and 16 query heads. Trace five local reads and one global read, repeated eight times. You pass 40 local blocks and eight global ones in exactly the same order. Predict whether either model fits before opening the global branch.

<details class="branches" id="branches"><summary>Open the branch where the estimates separate</summary>

<!--BRANCHES-->

For both stacks, a local key carries 8 × 256 coordinates. The global key shrinks from 2,048 to 512 even though each head gets **wider**. [Google’s reference class][ref-_gemma.py] sets one head geometry for both paths. The newer text config overrides both dimensions on the global path. Its configured position limit rises from 131,072 to 262,144. A longer position range promises neither successful retrieval nor a particular allocation.

Count **one** sequence, BF16 (two bytes per element), no shared prefix, separate K and V arrays and immediate eviction beyond 1,024 local tokens. The local bill is the same, `40 × 1,024 × 8 × 256 × 2` elements, or 320 MiB. The eight global reads keep the full document. They add 512 MiB for Gemma 3 and 128 MiB for Gemma 4. That gives **832 versus 448 MiB**. Only the newer candidate fits this paper budget.

If a backend could keep one global array and reconstruct both uses, its 128 MiB term would fall to 64. Do not assume it does. Gemma 4 ties the global projection, while the [reference code][ref-gemma4-modeling] rotates the key and treats the value separately. A shared input is different from identical final vectors. With full local retention the local term alone grows eightfold. Neither fits. To choose a backend inspect actual cache shapes, aliasing and eviction, then measure peak allocation under load. The ordinary calculator abstains on mixed head dimensions.

This compares a pretraining reference with an instruction checkpoint. To test quality, hide an amendment early in the document and check the returned revision and quotation. A geometry calculation cannot tell you which model will find it.

</details>

**One more customer.** Go back to the 27B decision. Two independent Gemma 3 conversations cost 2 × 1,056 = **2,112 MiB** before overhead. With no prefix reuse and 1,280 MiB shared, the second full conversation breaks the budget. If they have equal length above 1,024, each gets 640 MiB. Subtract 416 MiB for local windows. Ten global layers at 8,192 bytes per token per layer leave room for 2,867 tokens each. The next token per sequence tips the decision.

### Three more ways to change what fits

1. **Reuse stored context across layers.** [Gemma 3n E4B][ref-gemma3n/_gemma3n.py] has 35 blocks with 20 initially unshared KV layers. The remaining 15 share KV. The [Gemma 4 E4B config][ref-gemma-4-E4B:config] specifies 18 sharing layers out of 42. Each layer can still have its own transformations. Sharing a cache does not turn the stack into a loop.
2. **Move rarely used parameters.** [Google’s Gemma 3n guide][ref-3n] describes an approximately 8B model that can operate with an effective footprint near 4B through selective loading and offloading. [Gemma 4 E4B][ref-gemma-4-E4B:card] lists 8B including embeddings and 4.5B effective. An “E” value describes a footprint convention. A routed model’s “A” value answers a different question.
3. **Specialize both halves of the block.** [Gemma 4 26B-A4B][ref-gemma-4-26B-A4B-it:config] selects eight of 128 routed experts and also has a shared feed-forward path. Its local attention uses eight KV heads of width 256. Global attention uses two of width 512 and the config enables key/value tying for global attention. Even one network can defeat a one-line KV formula.

The [26B card][ref-gemma-4-26B-A4B-it:card] reports <!--fact:gemma-4-26B-A4B-it.headline_b-->25.2B and <!--fact:gemma-4-26B-A4B-it.active_b-->3.8B active. [Table 1 of the report][ref-2607.02770] separately tabulates a 550M vision encoder, a 740M embedder and 24.5B in the language model’s matrix operations, with 2.8B active in that last category. Preserve the scope of each count. For Gemma 4 layer schedules the table above follows the released configurations. The report’s four-local-to-one-global exception applies to the smaller E2B model. For the earlier gated checkpoints, this study uses public reports and Google’s reference code. Check the actual runtime if it changes the final layer or window policy.

### Which Gemma 4 would you qualify?

Start with the [E2B card][ref-gemma-4-E2B:card]. The <!--fact:gemma-4-E2B.effective_b-->2.3B effective label sits beside 5.1B including embeddings. The text stack has a separate 256-wide token input per layer. At 262,144 rows and 35 layers that is 2,348,810,240 possible table entries. This shape calculation alone cannot tell us the resident bytes. E2B has 20 KV-sharing layers. E4B uses 18, despite the longer stack. Both use local head dimension 256 and global dimension 512. Measure host lookup time and the memory actually retained across a long turn. Treat the two E labels as footprint descriptions even when comparing to a routed model with a similar number on its box.

The [12B][ref-gemma-4-12B-it:config] and [31B][ref-gemma-4-31B-it:config] are dense. In the **text stack**, 12B uses <!--fact:gemma-4-12B-it.kv_heads-->8 local KV heads and 31B uses <!--fact:gemma-4-31B-it.kv_heads-->16. At 256 coordinates per head that gives 2,048 and 4,096 key coordinates per local position. The global branches use 1 and 4 heads respectively. The 12B [launch description][ref-gemma12-launch] explains how it handles additional input modalities. Comparing text stacks alone omits that work. For the 26B mixture, count a shared intermediate width of 2,112 alongside eight selected widths of 704. That gives 7,744 selected intermediate coordinates against 92,224 stored per block. Even perfect expert sparsity would not remove the shared path.

<!--GEMMA4-->

**Read the text branch.** In each linked config start at `text_config`. Read `num_hidden_layers` and count `layer_types`. Pair `num_key_value_heads` with `head_dim`, then `num_global_key_value_heads` with `global_head_dim`. E2B and E4B inherit their ordinary count under the [layer override rule][ref-gemma4-configuration]. Check `num_kv_shared_layers`, `hidden_size_per_layer_input` and `intermediate_size` separately. Switching to a vision or audio section changes the question.

On the three larger variants `attention_k_eq_v` lets the global branch start with one projection. The [reference implementation][ref-gemma4-modeling] applies different transformations to keys and values, including position rotation for keys. One projection can still leave two arrays to retain. Inspect the cache before claiming a saving.

There is another branch. [DiffusionGemma][ref-diffusiongemma-26B-A4B-it:card] uses the 26B mixture as a starting point. A causal encoder processes the prompt. A decoder can inspect the whole proposed block of text and refine it over several steps. Compare completed, verified answers at the same latency budget. A single forward pass no longer names the same unit of progress. This branch is discussed separately from the single-stack plots.

## 4. DeepSeek changes what survives from the past

The original [DeepSeek LLM][ref-2401.02954] series included a [7B model][ref-deepseek-llm-7b-base:config] with 30 blocks at width 4,096 and a [67B model][ref-deepseek-llm-67b-base:config] with 95 blocks at width 8,192. A useful challenge to the idea that models grow by stacking more layers is the much larger [DeepSeek-V3][ref-DeepSeek-V3:card]. It has only 61 main blocks.

| Model | Main blocks | Width | MoE blocks | Routed experts used / available per MoE block | Reported B / active B |
|---|---:|---:|---:|---:|---|
| [DeepSeekMoE 16B][ref-2401.06066] | 28 | 2,048 | 27 | 6 / 64 | 16.4 / 2.8 |
| [V2-Lite][ref-DeepSeek-V2-Lite:card] | 27 | 2,048 | 26 | 6 / 64 | 16 / 2.4 |
| [V2][ref-DeepSeek-V2:card] | 60 | 5,120 | 59 | 6 / 160 | 236 / 21 |
| [V3][ref-DeepSeek-V3:card] | 61 | 7,168 | 58 | 8 / 256 | 671 / 37 |
| [R1][ref-DeepSeek-R1:card] | 61 | 7,168 | 58 | 8 / 256 | 671 / 37 |
| [V4-Flash][ref-DeepSeek-V4-Flash:card] | 43 | 4,096 | 43 | 6 / 256 | 284 / 13 |
| [V4-Pro][ref-DeepSeek-V4-Pro:card] | 61 | 7,168 | 61 | 6 / 384 | 1,600 / 49 |
| [V4.1-Flash][ref-DeepSeek-V4.1-Flash:card] | 40 | 5,120 | 40 | 6 / 384 | 552 backbone / 8 prefill, 16 decode |

Shared experts run in addition to the routed selection. The early models in the table through V2 have two shared experts per MoE block, the later ones shown have one. Routing can itself vary by layer. For example, the [V4-Pro config][ref-DeepSeek-V4-Pro:config] specifies three initial hash-routed layers. V3’s publisher separately lists 14B of prediction weights. V4.1-Flash separately lists 196B of Engram memory. Comparing only the first number in the last column would hide those differences.

[V2.5][ref-DeepSeek-V2.5:config] retains the selected V2 dimensions. The [V3.2 configuration][ref-DeepSeek-V3.2:config] retains a 61-block stack and 58 routed blocks while changing selection. Both rows deliberately leave the parameter label blank. Matching the shape of a parent does not settle what the publisher counted for the derivative.

### Four questions about memory

**What representation should be saved?** With multi-head latent attention (MLA), a low-dimensional latent representation lets the network reconstruct information for many heads. The [V2 report][ref-2405.04434] and [config][ref-DeepSeek-V2:config] give a KV compression rank of 512 with a separate positional component. The 128 attention heads do not imply a conventional 128-head full KV cache. A compressed implementation and a runtime that expands everything can incur different memory costs.

**Which saved positions deserve a closer look?** [V3][ref-DeepSeek-V3:config] and the original [R1][ref-DeepSeek-R1:config] agree on the dimensions in this study. Changes in training can matter even where a diagram is unchanged. [V3.2][ref-2512.02556] adds DeepSeek Sparse Attention. An indexer chooses promising positions for the more expensive attention step. Compressing a record and choosing which records to inspect solve different problems.

**At what resolution should the past be stored?** In [V4-Flash][ref-DeepSeek-V4-Flash:config] the first two blocks use a sliding window alone. Twenty-one combine a local path with compressed sparse attention (CSA, compression factor 4) and twenty use heavily compressed attention (HCA, factor 128) alongside local access. [V4-Pro][ref-DeepSeek-V4-Pro:config] has 30 CSA and 31 HCA blocks. An easy parsing error is to count the extra entry at the end of the compression array. It belongs outside the main stack. [Publisher overview][ref-DeepSeek-V4-Pro:card] · [Attention implementation][ref-impl45]

**Must reading the prompt cost the same as writing the reply?** In [V4.1-Flash][ref-v41], the first 20 layers form a causal encoder. The next 20 form a decoder whose global cache can be produced from the final encoder representation. During prompt processing, most tokens can skip the decoder stack. A short suffix still runs through it to rebuild local attention state. Generation uses both halves. The authors report 8B active parameters per prompt token and 16B per generated token. Cutting the reported activation count in half does not promise half the elapsed time.

The [released config][ref-DeepSeek-V4.1-Flash:config] has two local-only blocks, 18 CSA2 blocks with compression factor two and 20 with factor one. Among the 38 CSA2 blocks, four create global KV and select indices, four recompute the selection using shared KV, and 30 reuse both. “Full” here names a cache and selection mode inside sparse attention. It does not mean dense access to the entire sequence. The [December 14 revision][ref-DeepSeek-V4.1-Flash-1214:config] has the same text configuration in this snapshot. Count it once when studying architectural novelty.

The [V4.1 report, section 2.4.3][ref-v41] puts three blocks in a separate DSpark drafter. They propose five draft positions in parallel. The field `num_nextn_predict_layers` is three. Adding it to forty would misdescribe the main model. In the text config, the global KV source indices are 2, 8, 14 and 20, counting from zero. Additional index sources are 24, 28, 32 and 36. A cache trace should distinguish four fresh stores from eight selections.

**A builder’s implication.** A research agent may ingest thousands of tool-output tokens before generating a few lines. A long reasoning trace can reverse that ratio. Time prompt processing, first-token latency and generation separately. A single tokens-per-second figure averaged across those workloads can obscure precisely the architectural choice you want to evaluate.


## 5. When is a layer actually looped?

Give each trained block a letter. A pattern of local, local, global can run twice using blocks `A B C D E F`. The six blocks can have six independent sets of weights. A loop runs `A B C A B C` with the same three sets. At the second visit, A receives a changed representation.

| Observation | What repeats | Does it establish weight reuse across depth? |
|---|---|---|
| Qwen4 groups of four | Types of operations | No |
| DeltaNet state update | A transition across successive sequence positions | No |
| Gemma 3n cache sharing | Stored context across layers | No |
| DeepSeek CSA2 Reuse | Context and chosen positions | No |
| MTP or a model producing more reasoning tokens | Prediction work or sequence steps | No |
| Ouro or Huginn running a shared block again on the same token representation | Learned transformations across computational depth | Yes |

[Ouro-2.6B’s model card][ref-Ouro-2.6B:card] gives 24 layers. Its [config][ref-Ouro-2.6B:config] specifies 48 and four recurrent steps. [Table 2 and the training description][ref-2510.25741] give 48 for 2.6B and describe expanding the initial 24-layer model. This guide follows the latter two sources. At four complete passes the model applies **48 × 4 = <!--fact:Ouro-2.6B.applications-->192 blocks**. Copying a layer to initialize another during training is distinct from tying their parameters during execution.

[Huginn-0125][ref-huginn-0125:config] has two prelude blocks, a four-block recurrent core and two coda blocks. Eight distinct blocks can therefore produce **2 + 4 × 32 + 2 = <!--fact:huginn-0125.applications-->132 expected applications** at the configured mean. At eight iterations the same weights give 36 applications. A variable stopping policy turns execution depth into a distribution. [Huginn paper][ref-2502.05171]

One more question matters for an agent deciding how much to think. **Can it recognize when another pass will be useful?** On held-out problems, record the answer at each allowed stopping point. Count both wrong-to-right and right-to-wrong transitions. Compare a learned stopping rule to fixed iteration counts at the same mean cost, also reporting tail latency. A rule that spends extra computation after the answer was already correct can look good on accuracy and still lose the deployment decision.

<!--LOOP-->

### Can we remove attention entirely?

[Mixtral][ref-Mixtral-8x7B-v0.1:config] provides a clean early control. It selects two of eight wide experts while retaining a conventional attention path. [Mamba][ref-mamba-2.8b-hf:config] takes a different route. Its 64 blocks update selective state. There is no ordinary conversation-length KV array to price with the earlier formula. Fixed state can make exact recovery of two nearly identical remote identifiers an important test.

[Nemotron Nano 9B v2][ref-NVIDIA-Nemotron-Nano-9B-v2:card] combines Mamba-2, MLP and four attention slots. Its config counts those operations separately. Do not compare 56 such slots to 56 full Transformer blocks as though they represented identical work. Try placing a revision near the start and a superseded one at the end. Compare retrieval accuracy, time to first token, decode time and resident bytes against a conventional grouped-query baseline. This experiment separates useful access to detail from merely processing a long input.

A selection rule matters here. Llama, Mistral, OLMo, Falcon and Phi offer further dense or head-sharing controls. MiniMax, GLM and Kimi offer additional hybrid or routing comparisons. Add a profile when its schedule, control or cost convention changes the question. Family coverage alone would overweight popular architectures in these plots.

## 6. A design exercise for people and agents

You need to process long tool transcripts and produce short answers with verifiable citations. You have room for **1,280 MiB of KV payload per sequence** after reserving space for everything else. Inputs are text only. Compare the two nominal 27B Gemmas at 8,192 tokens and BF16 KV. Predict what happens if the runtime cannot discard stale local entries.

1. From the selected release evidence, write down the block schedule, local window, KV heads and head size. State the runtime assumption before computing.
2. Make a decision under the cap. Then change one implementation condition and recompute. Keep both answers.
3. Design a retrieval check with a decisive fact early in the transcript, a later contradiction from a less authoritative record and a final request for the source. Vary distance and distractors. Include cases where the correct answer is to abstain.
4. Report peak allocated memory, prompt throughput, first-token latency, decode rate, exact citation accuracy and failures under a fixed hardware and precision policy. Hold prompts constant and report actual token counts for each tokenizer. Separate cold from warm runs.
5. Send the other reader the checkpoint IDs, source revisions, formula, inputs, predicted bytes, observed bytes if available and an example that changed the verdict. An agent should be able to recompute the prediction without downloading any weights.

**Answer to the arithmetic.** With bounded local caches only Gemma 3 fits the payload allowance, with 224 MiB to spare. With full retention neither fits. The memory ranking flips. Nothing here establishes whether either can reliably cite the decisive fact, whether the entire deployment fits, or which version is faster.

**A sharper experiment.** Comparisons across model releases mix architecture, data, training budget, objectives and tokenization. To test a causal claim, train small matched controls, changing just the schedule while holding the rest of the recipe fixed. Run multiple seeds. Report both equal-token and equal-compute comparisons, including the cost of selection or recurrence. If distant evidence degrades, the cheaper schedule has purchased efficiency by giving something up.

## 7. Three forecasts that could be wrong

These are editorial predictions made on 21 December 2026. Score them through **31 December 2028** against new general-purpose open-weight text or multimodal language checkpoints from Qwen, Gemma and DeepSeek. Require a public config plus a report or executable architecture description. Count each publisher once per proposition. Exclude quantizations, adaptations and duplicate releases. Report unavailable evidence separately. Two qualifying publishers meet a threshold of two even if the third releases nothing. If fewer publishers release inspectable models than a threshold requires, mark that test inconclusive.

| Forecast | Why it seems plausible | What would change my mind |
|---|---|---|
| **Likely.** At least two publishers will release a new model with two or more distinct kinds of context access within its backbone. | Local access, recurrent state and sparse retrieval can save different resources. All three families already have relevant examples. | At most one qualifies despite enough inspectable releases. Faster dense kernels or accuracy losses could erode the advantage. |
| **Plausible.** At least two publishers will disclose a new checkpoint with separate backbone and auxiliary lookup banks, where the auxiliary bank is at least 20% of backbone parameters. | Qwen’s n-grams and DeepSeek’s Engram show that capacity can move into selectively read memory. | Fewer than two qualify. Host bandwidth, lookup collisions or poor transfer may make a larger expert pool more attractive. Exclude ordinary vocabulary and MTP weights. |
| **Speculative.** At least one publisher will ship a checkpoint of at least 7B unique main parameters with a documented, user-controllable count of shared-weight depth iterations. | Ouro and Huginn show what it would mean to purchase additional depth after training. | No qualifying release. Serial latency, batching and unstable stopping may favor other forms of extra compute. Repeated layer patterns, extra output tokens and cache reuse do not count. |

The first forecast is deliberately conservative. A meaningful baseline is to predict that each family will keep its current design. The second tests whether a recently visible choice persists at material scale. The third asks whether a research design crosses into these three product families. None estimates a date for ASI. An architecture history can identify testable engineering bets. It cannot infer general intelligence from a parameter count.

### What would reverse a design bet?

Treat sparse routing, cross-layer sharing, prompt shortcuts and adaptive stopping as competing ways to spend a fixed budget. An index and a lookup table both fetch information, but one can select past context while the other can return learned values. A memory lookup cannot by itself establish a correct inference. Compare each addition to a dense kernel optimized for the actual accelerator. At short context the index can cost more than the scan. At long context a compressed record can lose the only relevant line. On highly parallel hardware an extra serial pass can lose to generating several independent candidates. These are constraints on the three forecasts above, not a timeline for intelligence.

## Reading and reusing the evidence

This is a selected historical comparison through **21 December 2026**. It covers 53 checkpoints from several branches, including two research controls. Year labels group release generations. Rows are neither an exhaustive inventory nor independent trials. “Open-weight” covers models with varying licenses and access conditions. It says nothing here about availability of their training data or permission to redistribute weights.

The diagrams count distinct main text blocks in execution order. A block can mix several mechanisms. The strip labels the primary sequence operation, with local paths included in the compressed-attention labels. The main counts exclude image and audio encoders, projection bridges and extra prediction modules. Counts of active parameters are publisher conventions, never automatically substituted for FLOPs, bytes moved or quality. A blank is an unassigned value. Model-card numbers are reported claims. Sums, schedules and memory estimates are derived. No model inference or performance measurement was performed for this study.

The offline comparison embeds its dataset. The companion [CSV](layers.csv), [JSON](layers.json), [source ledger](sources.json) and [offline checker](compare.py) preserve the fields and disagreements. For a new release, inspect the checkpoint-specific config, read the matching report, then check whether the implementation gives a familiar field a new meaning. **A reliable guide should be able to tell you when it cannot read a new model yet.**

Save the JSON and Python files together. The checker uses Python 3.12 with the standard library. No checkpoint code is needed. Inspect downloaded code before choosing to run it.

```sh
python3 -ISB compare.py Qwen/Qwen4-35B-A3B --field pattern
python3 -ISB compare.py --verify comparison.json
python3 -ISB compare.py google/gemma-2-27b google/gemma-3-27b-pt --tokens 8192 --retention full --save return.json
python3 -ISB compare.py --performance
```

Select **Looped depth**, set Huginn to eight passes and verify the export. Expect 36 selected applications beside 132 at the reported mean. Repeat with `python3 -ISB compare.py ByteDance/Ouro-2.6B tomg-group-umd/huginn-0125 --passes 8 --tokens 4097`. The mean does not specify how often a model stops early. Older version 1 files check only the original fields. They cannot recover an unsaved slider choice.

Select **Gemma 27B**, export the comparison, verify it and open the return file above. Only the retention rule has changed. Record the same inputs before comparing a different pair. Exact IDs and revisions identify the training artifacts, not an endorsement of their downstream use. The licensing of original book materials follows the [book rights record](https://github.com/corbensorenson/asi-stack-book/blob/main/LICENSE.md). Publisher files retain their own terms.

Dates describe a release or its announcement, with the event type and link recorded per profile. For example, the [Qwen release log][ref-Qwen1.5-7B:release] dates Qwen1.5 to February 5 and Qwen2 to June 6. Their [first](https://qwenlm.github.io/blog/qwen1.5/) and [second][ref-qwen2] announcements differ by a day. We use the release log. DeepSeek’s [service changes][ref-DeepSeek-V2.5:release] date the service introduction. None of these dates establishes when the particular weight revision was uploaded. Where the day remains uncertain, use only the generation year.

**Where to take your prediction.** Trace the [routing decision](../chapters/routing-heads-and-specialist-cores.html), redraw the [compute graph](../chapters/learning-compute-topology-and-adaptive-process-architecture.html) or design a [scaling control](../chapters/learning-theory-generalization-and-scaling-science.html). To budget the next token, distinguish [generation](../chapters/fast-generation-architectures.html), [additional deliberation](../chapters/governed-deliberation-and-test-time-scaling.html) and [recurrence](../chapters/coil-attention-cyclic-memory-and-recurrence-contracts.html).

<!--CATALOG-->
