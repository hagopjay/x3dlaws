# The 48 laws of USD layering

Clauses are of the AOUSD Core Specification 1.0.1.

| Law | What it says | Clause | Where it stands |
| --- | --- | --- | --- |
| empty layer | A layer that says nothing changes nothing. | 10.3.1 | `Usd.empty_layer` in Lean |
| split layer | One layer may be cut into two, the second right below the first. | 10.3.1 | `Usd.split_layer` in Lean |
| nested layers | A layer inside a layer may be listed by the outer one. | 10.3.1 | `Usd.nested_layers` in Lean |
| beaten opinion | What a weaker layer says about a value that is already set does not matter. | 10.4 | `Usd.beaten_opinion` in Lean |
| said twice | A layer may be repeated right below itself. | 10.3.1 | `Usd.said_twice` in Lean |
| other folder | Files may move to other folders when their paths follow. | 9.4 | file format |
| spare layer order | Two layers that speak about different prims may change places. | 10.3.1 | `Usd.spare_layer_order` in Lean |
| times by hand | A layer offset may be worked into the sample times. | 10.3.1.1 | `Usd.times_by_hand` in Lean |
| offset carried by a reference | The offset of a layer also moves what its references bring in. | 10.3.1.1 | `Usd.Clock.after_after` in Lean |
| offset and a reference at home | An offset on the layer that holds a reference to a prim of the same file moves that prim only by its own layer. | 10.3.1.1 | `Usd.Clock.none_after` in Lean |
| reference times by hand | The offset of a reference may be worked into the file. | 10.3.2.1.2 | `Usd.times_by_hand` in Lean |
| other clock | A file with twice the time codes per second and doubled times is the same file. | 11.3 | `Usd.times_by_hand` in Lean |
| sample on the line | A sample half way between two others, with the value half way, adds nothing. | 12.5.2 | `Usd.sample_on_the_line` in Lean |
| sample held | A whole number holds until the next sample, so it may be said again. | 12.5.1 | `Usd.sample_held` in Lean |
| before the first sample | Before the first sample its value holds, and after the last one the last. | 12.5 | `Usd.before_the_first` in Lean |
| default beside samples | At any time, samples win over the default beside them. | 12.3 | `Usd.default_beside_samples` in Lean |
| arcs in two steps | A list of references, payloads, inherits or specializes may be edited in two layers. | 6.6.3 | `Usd.prepend_in_two_steps` in Lean |
| targets in two steps | The targets of a relationship may be edited in two layers. | 6.6.3 | `Usd.append_in_two_steps` in Lean |
| added and deleted | A reference that a weaker layer adds and a stronger one deletes was never there. | 6.6.3 | `Usd.added_and_deleted` in Lean |
| nothing to delete | Deleting what is not in the list changes nothing. | 6.6.3 | `Usd.nothing_to_delete` in Lean |
| go-between file | A reference may pass through a file that only refers on. | 10.3.2.1 | `Usd.go_between_anywhere` in Lean |
| go-between prim | A reference to a child may go to a root prim that refers to that child. | 10.3.2.1 | `Usd.go_between` in Lean |
| default prim | A reference may leave out the path when the file names a default prim. | 10.3.2.1 | file format |
| empty reference | A reference to a prim that says nothing adds nothing. | 10.3.2.1 | `Usd.empty_layer` in Lean |
| unused class | A class that nobody inherits changes nothing else. | 10.3.2.3 | by definition of the model |
| new name | A prim may be renamed when every path follows. | 8 | `Usd.new_name` in Lean |
| reference pasted in | A reference is the same as writing its prim into the weakest layer. | 10.4 | `Usd.pasted_in` in Lean |
| payload pasted in | A loaded payload is the same as writing its prim into the weakest layer. | 10.4 | `Usd.pasted_in` in Lean |
| payload or reference | A payload that is loaded does what a reference does, when it is the only one. | 10.3.2.2 | `Usd.pasted_in` in Lean |
| inherit or reference | To inherit from a prim is to refer to it, when there is no other arc. | 10.4 | `Usd.pasted_in` in Lean |
| inherit or specialize | To specialize a prim is to inherit from it, when there is no other arc. | 10.4.1 | `Usd.pasted_in` in Lean |
| chain of classes | A class of a class may be named directly, after the first. | 10.4 | `Usd.chain_of_classes` in Lean |
| strength order | Inherit, variant, reference, payload and specialize give the same as five layers in that order. | 10.4 | `Usd.strength_order` in Lean |
| class reached from outside | What the outer file says about a class of a referenced file is as strong as an inherit written there. | 10.3.2.3 | `Usd.class_from_outside` in Lean |
| moved child | A relocate is the same as the other name in the referenced file. | 10.3.2.6 | not proved |
| instance | To mark a prim as an instance does not change what one sees in it. | 11.3.3 | by definition of the model |
| variant not chosen | What a variant says that is not chosen does not matter. | 10.3.2.5 | `Usd.variant_not_chosen` in Lean |
| variant renamed | A variant may have another name when every choice follows. | 10.3.2.5 | `Usd.variant_renamed` in Lean |
| empty set of variants | A variant set whose chosen variant says nothing adds nothing. | 10.3.2.5 | `Usd.empty_layer` in Lean |
| variant pasted in | The chosen variant is the same as writing it into the weakest layer. | 10.4 | `Usd.pasted_in` in Lean |
| choice from outside | The strongest choice counts, so the one in the referenced file may be anything. | 10.3.2.5.1 | `Usd.choice_from_outside` in Lean |
| dictionary in two halves | The entries of customData may come from two layers. | 12.2.5 | `Usd.split_layer` in Lean |
| nothing to block | To block a value that nobody set is the same as not to set it. | 12.3.6 | `Usd.nothing_to_block` in Lean |
| blocked is gone | Behind a block, a weaker value does not matter. | 12.3.6 | `Usd.blocked_is_gone` in Lean |
| switched off | What is below a prim that is switched off does not matter. | 11.3 | by definition of the model |
| bare over | An over that says nothing about a prim that exists adds nothing. | 7 | `Usd.empty_layer` in Lean |
| other spelling | Comments, blank lines, brackets around one item and the order of the attributes do not matter. | 16 | file format |
| binary file | A file may be written as text or as crate, the binary form. | 16 | file format |
