"""Where each law stands. A name: a theorem of lean/Laws. D: true by the way the model is written, so the model is the claim.
F: a rule of the file format or of the browser, outside the model. O: not proved yet."""
P={'identity':'identity','seven factors':'seven_factors','scale axes':'scale_axes','center':'center','opposite axis':'opposite_axis','full turn':'full_turn','even scale':'even_scale','half turn':'half_turn_z','nested moves':'nested_moves',
'camera and world':'camera_and_world','camera carried':'camera_and_world','move the points':'move_the_points','camera turned':'camera_turned','camera rolled':'camera_turned','mirror':'mirror',
**{'wrap in '+x:'wrap' for x in('Group','StaticGroup','Collision','Anchor','CADLayer','CADAssembly','CADPart')},
'chosen child':'chosen_child','no choice':'no_choice','order of siblings':'order_of_siblings','hidden':'hidden','hidden shape':'hidden','near level':'near_level','far level':'far_level','prototype field':'prototype_field',
'used twice':'D','shared material':'D','prototype':'D','two instances':'D','clip switched off':'D','clip nothing':'clip_nothing','clip all':'clip_all',
'defaults written out':'F','commas':'F','notes':'F','second camera':'F','second sky':'F','degrees':'F','open end':'F',
'first corner':'first_corner','other side':'other_side','two-sided':'backwards','front by ccw':'other_side','back of a face':'back_of_a_face','spare points':'D','own points':'D','dented face':'D','as IndexedTriangleSet':'fan','as TriangleSet':'fan','as IndexedTriangleFanSet':'fan','as TriangleFanSet':'fan',
'as IndexedTriangleStripSet':'strip','as TriangleStripSet':'strip','as IndexedQuadSet':'D','box by hand':'D','grid by hand':'D','flat rectangle':'D','coloured faces':'D','colour index':'D','open cylinder':'D','cone from below':'back_of_a_face','extruded prism':'D','extrusion scale':'D','one colour per corner':'one_colour',
'two half lamps':'lamps_add','lamp off':'lamp_off','lamp next door':'lamp_next_door','lamp with company':'lamp_next_door','lamp at home':'lamp_at_home','long ray':'long_ray','lamp turned':'lamp_turned','unlit':'D','clear glass':'D','no fog':'D',
'picture moved':'picture_moved','picture scaled':'picture_scaled','picture turned':'picture_turned','picture, all at once':'picture_at_once',
'between keys':'between','on a key':'on_a_key','before the first key':'before_first','after the last key':'after_last','one key more':'one_key_more','repeated key':'repeated_key','no ease':'no_ease','driven switch':'driven_switch','clock switched off':'clock_off','clock long over':'clock_over',
'growing':'between','moving points':'between','colour on a key':'on_a_key','turning':'O','short way round':'O','long names':'F','trigger':'D','true gate':'D','false gate':'D','time to number':'D','one source, two targets':'D','no event, no answer':'D','steady value':'D'}
if __name__=='__main__':
    import os,re,glob,collections; from laws import LAWS
    T=set(re.findall(r'^theorem (\w+)',''.join(open(f).read() for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lean','Laws','*.lean'))),re.M)); print('no entry',[l for l in LAWS if l not in P],'no law',[l for l in P if l not in LAWS],'no theorem',{v for v in P.values() if v not in T and v not in('D','F','O')})
    print(collections.Counter('proved' if v not in 'DFO' else v for v in P.values()))
