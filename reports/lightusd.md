<!-- A draft. Nobody has sent it. -->
# LightUSD (commit cc06b95, 1.1 release candidate): laws of layering that do not hold yet

Read with `lusdcat -f`, then the flat file with OpenUSD 26.11. Found by rewriting small scenes in ways that the AOUSD Core Specification 1.0.1 says change nothing.

1. **The offset of a sublayer does not reach arcs and variants.** `src/composition/composition.cc`, lines 355 to 370, calls `remap_time_sample_times` on the prims of the sublayer. The offsets of its references and payloads and the
   samples inside its variants stay as they are.
   `shot.usda`: `subLayers = [ @motion.usda@ (offset = 24) ]`. `motion.usda`: `def "Clock" ( prepend payload = @pace.usda@</Pace> ) { }`. `pace.usda`: `def "Pace"` with samples at 0 and 48.
   `/Clock` should have samples at 24 and 72, and has them at 0 and 48. Laws: "times by hand", "offset carried by a reference", "offset and a reference at home".
2. **A relationship target written twice.** For some scenes the flat file has the same target two times in one list, which OpenUSD refuses to read ("Duplicate items"). Make one with `python lawwhy.py lightusd "go-between prim" 5`.
3. **A root prim that only refers on loses a specialize from above.** Law "go-between prim", 8 of 40 pairs.
4. **Text and crate give different answers** for some scenes. Law "binary file", 3 of 40 pairs.

Only the first was traced to lines. What holds: LightUSD is the only one of the three libraries that kept the order of specialized classes in all pairs of "go-between file".
