"""Where each law stands. A name: a theorem of lean/Laws/Usd.lean. D: true by the way the model is written, so the model is the claim.
F: a rule of the file format, outside the model. O: not proved."""
P = {'empty layer': 'empty_layer', 'split layer': 'split_layer', 'nested layers': 'nested_layers', 'beaten opinion': 'beaten_opinion', 'said twice': 'said_twice', 'other folder': 'F', 'spare layer order': 'spare_layer_order',
     'times by hand': 'times_by_hand', 'offset carried by a reference': 'Clock.after_after', 'offset and a reference at home': 'Clock.none_after', 'reference times by hand': 'times_by_hand', 'other clock': 'times_by_hand',
     'sample on the line': 'sample_on_the_line', 'sample held': 'sample_held', 'before the first sample': 'before_the_first', 'default beside samples': 'default_beside_samples',
     'arcs in two steps': 'prepend_in_two_steps', 'targets in two steps': 'append_in_two_steps', 'added and deleted': 'added_and_deleted', 'nothing to delete': 'nothing_to_delete',
     'go-between file': 'go_between_anywhere', 'go-between prim': 'go_between', 'default prim': 'F', 'empty reference': 'empty_layer', 'unused class': 'D', 'new name': 'new_name',
     'reference pasted in': 'pasted_in', 'payload pasted in': 'pasted_in', 'payload or reference': 'pasted_in', 'inherit or reference': 'pasted_in', 'inherit or specialize': 'pasted_in', 'chain of classes': 'chain_of_classes',
     'strength order': 'strength_order', 'class reached from outside': 'class_from_outside', 'moved child': 'O', 'instance': 'D',
     'variant not chosen': 'variant_not_chosen', 'variant renamed': 'variant_renamed', 'empty set of variants': 'empty_layer', 'variant pasted in': 'pasted_in', 'choice from outside': 'choice_from_outside',
     'dictionary in two halves': 'split_layer', 'nothing to block': 'nothing_to_block', 'blocked is gone': 'blocked_is_gone', 'switched off': 'D', 'bare over': 'empty_layer', 'other spelling': 'F', 'binary file': 'F'}
def check():
    """names that do not fit: laws without an entry, entries without a law, entries that name no theorem"""
    import re, os; from laws import LAWS
    T = set(re.findall(r'^theorem ([\w.]+)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lean', 'Laws', 'Usd.lean')).read(), re.M))
    return [l for l in LAWS if l not in P], [l for l in P if l not in LAWS], sorted({v for v in P.values() if v not in ('D', 'F', 'O') and v not in T})
if __name__ == '__main__':
    import collections; print(check(), collections.Counter('proved' if len(v) > 1 else v for v in P.values()))
