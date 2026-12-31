<!-- A draft. Nobody has sent it. -->
# three.js r188, USDLoader: two spellings that are not read

`examples/jsm/loaders/usd/USDAParser.js`, `_extractPrimData`, knows the keys `prepend references` and `payload` only. So in text files `references = @b.usda@</B>` and `prepend payload = @b.usda@</B>`, which mean the same for a single
layer, are dropped without a warning, and the prim stays empty. A repair is to take the same path for `references`, `prepend references`, `append references`, and for the three forms of `payload`.
Also seen: a file reached by a reference is not searched for references of its own on the same prim, and there are no sublayers, inherits or specializes yet.
