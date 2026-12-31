<!-- A draft. Nobody has sent it. -->
# OpenUSD 26.11: three finds from scenes written in two ways

Found by rewriting small scenes in ways that the AOUSD Core Specification 1.0.1 says change nothing, and reading both with the same library
(`usd-core` 26.11 from PyPI, Linux). No other library is needed to see them.

## 1. A reference in between turns the order of a specialized class (known: issue 2971)

The symptom is [issue 2971](https://github.com/PixarAnimationStudios/OpenUSD/issues/2971) of February 2024, filed there as USD-9362. New here: three small files, the line, and a repair.

`asset.usda`
```
#usda 1.0
def "Lamp" ( specializes = </Look> ) { }
class "Look" {
    string color = "asset"
}
```
`between.usda`
```
#usda 1.0
def "Pass" ( references = @asset.usda@</Lamp> ) { }
```
`shot.usda`
```
#usda 1.0
def "Desk" {
    def "Top" ( references = @between.usda@</Pass> ) { }
}
class "Look" {
    string color = "shot"
}
```
`/Desk/Top.color` is `"asset"`. With `@asset.usda@</Lamp>` in `shot.usda` it is `"shot"`, as example 6 of clause 10.4.1 says. It is also `"shot"` when the prim is a root prim. All 18 cases
of reference or payload, depth of the prim and depth of the class arc were tried: the order turns when the prim that holds the arc is not a root prim.

In the source: `pxr/usd/pcp/strengthOrdering.cpp`, `PcpCompareSiblingNodeStrength`, where `_GetNamespaceDepthForClassHierarchy` of two origins is compared. `GetNamespaceDepth()` counts
in the namespace of the node's parent. For the arc in the shot that is `/Desk/Top`, depth 2; for the arc in between it is `/Pass`, depth 1. The two numbers do not measure the same thing.

A repair that was tried on the Rust port of this function (`usd/fixes/openusd-rust.patch`): count the depth in the namespace of the root, as the root's own depth minus the number of levels
since the arc was introduced, and never less than for an arc above it. The laws hold after that, and the composition cases of the AOUSD supplemental release still give the recorded results. It was not built in C++.

## 2. Two valid files that never finish opening

Please treat this one as a possible denial of service. The files are in `usd/hang/`, and are not shown anywhere public.
`Usd.Stage.Open('a.usda')` does not come back, with or without payloads, and memory grows by some hundred megabytes a second. The same with 23.11, 24.11, 25.5, 25.11 and 26.11. The stack is in
`PcpPrimIndex_Graph::_InsertChildInStrengthOrder`. The comparison of siblings above gives an order that is not consistent for these nodes; why the graph keeps growing was not proved.

## 3. "Failed verification: arcNum < srcInfo.size()"

A reference to a child, `</M0/x>`, where a variant of `M0` in a second sublayer holds a reference, fails at `primIndex.cpp:2777`, and the stage does not open. Make it again with
`python lawwhy.py pixar "empty reference" 28`.
