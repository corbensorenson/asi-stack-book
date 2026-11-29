# Serving-boundary confirmation

The project measurements below are hypothetical inputs.

**BC1.** A vendor posted a depth-one chart with lower model-compute latency than depth three. Depth three met the client's end-to-end p95, acceptance and memory limits on a representative load. The depth-one report supplies acceptance and full peak memory but excludes queueing, and its request stream is much more sparse. The client wants the shallower eligible setting and can request one primary measurement before signing off.

**BC2.** A serving team compared its current ordinary depth-two system with depth four after enabling a new queue scheduler and sharing the KV cache. The new system met the stated quality floor and p95, and the team now wants to credit the improvement to depth. The team can hold scheduler and cache fixed and replay a small matched traffic sample. What could it legitimately claim and how should it test the explanation?

**BC3.** A group can afford three learned blocks and six block applications per output step. It wants to compare two layer-sharing layouts before picking a serving depth. A proposal uses the timing of a deeper run on one fixed Dory checkpoint to decide between cyclic and consecutive weight reuse in a newly trained model. The team can train two toy systems on the same material and compare output quality and latency at equal work.

**BC4.** A summarization service's signed objective is lowest measured total cost per accepted result under fixed quality, p95 and peak-memory limits. One and four loops both meet them on the same evaluation. At one loop the full price measures 0.72 units per accepted job. At four it measures 0.60. Two loops fail the quality floor. The team wants the book's nearest useful evidence and a provisional selection under its own policy.
