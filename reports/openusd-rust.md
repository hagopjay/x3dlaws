<!-- A draft. Nobody has sent it. -->
# openusd (Rust) 0.9.0: four causes, with repairs

Commit cdc1ce8. Found by rewriting small scenes in ways that the AOUSD Core Specification 1.0.1 says change nothing. All repairs are in `usd/fixes/openusd-rust.patch`.

1. **The offset of a layer counts twice for an internal reference or payload.** `pcp/compose_site.rs`, `compose_references_in` and `collect_payloads_in`. A layer listed with `(offset = 24)` holds
   `def "Clock" ( references = </Pace> )` and `def "Pace"` with samples at 0 and 48. `/Clock` should have them at 24 and 72, and has them at 48 and 96. OpenUSD leaves the layer's offset out when the asset path is empty.
2. **The offset of the wrong layer.** Same file, the folds of `list_op.update`. When a stronger layer without an offset lists the same item as a weaker layer with one, the weaker offset was used.
3. **`def` or `class`.** `pcp/prim_resolve.rs` and `pcp/overlay.rs`. A specifier that comes through a direct inherit counts by that inherit, also for the arcs below it (`isDueToDirectInherit` in `UsdStage`).
4. **A reference in between turns the order of a specialized class.** `pcp/prim_graph.rs`, `namespace_depth_for_class_hierarchy`. This follows OpenUSD, where it is
   [issue 2971](https://github.com/PixarAnimationStudios/OpenUSD/issues/2971), so you may want to keep it until it is settled there.

Before: 4 of 48 laws broken. After: none, in 1,897 pairs. The library's own tests all pass with it (4,575, with the feature `serde`), the composition scenes of the AOUSD supplemental release among them.

Not traced: with random scenes, relationship targets that a class sends to one of its own instances differ from OpenUSD, which keeps some that this library drops.
