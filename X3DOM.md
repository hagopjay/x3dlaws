# For the authors of X3DOM

Draft, not sent. All pictures come from the full build of the source at 4b27e03 (6 December 2026), with its style sheet, in
Chrome on a software renderer. Each pair of scenes means the same by ISO/IEC 19775-1, and X_ITE 16.9.3 draws each pair alike.
Every scene also has `<NavigationInfo type='"NONE"' headlight="false"/>`, a black Background and a Viewpoint.

## StaticGroup stops the whole scene

It calls x3dom.bvh, which no file in the source defines any more. The error stops the drawing, so nothing in the scene shows. In the source: `nodes/Grouping/StaticGroup.js`.

- Law: Putting a node inside a StaticGroup does not change how it looks (19775-1, 10.4.3).
- Laws that it breaks: wrap in StaticGroup.
- Kind: Open.
- Pair: [as written](pairs/x3dom/wrap_in_StaticGroup-a.x3d), [rewritten](pairs/x3dom/wrap_in_StaticGroup-b.x3d).

```xml
<Shape>
 <Appearance>
  <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
 </Appearance>
 <Cone/>
</Shape>
```
must look like
```xml
<StaticGroup>
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
  </Appearance>
  <Cone/>
 </Shape>
</StaticGroup>
```

## The second strip turns its back

The flag that swaps every other triangle is not reset at the start of a new strip. After a strip with an odd number of triangles the next one faces away and is not drawn. In the source: `nodes/Rendering/IndexedTriangleStripSet.js:243`.

- Law: A convex face is one strip, zigzag from side to side (19775-1, 11.4.8).
- Laws that it breaks: as IndexedTriangleStripSet.
- Kind: Open.
- Pair: [as written](pairs/x3dom/as_IndexedTriangleStripSet-a.x3d), [rewritten](pairs/x3dom/as_IndexedTriangleStripSet-b.x3d).

```xml
<Transform rotation="0 1 0 -0.7854">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
  </Appearance>
  <IndexedFaceSet coordIndex="0 1 2 3 -1 0 4 1 -1 1 4 2 -1 2 4 3 -1 3 4 0 -1">
   <Coordinate point="-1 -1 -1 1 -1 -1 1 -1 1 -1 -1 1 0 1 0"/>
  </IndexedFaceSet>
 </Shape>
</Transform>
```
must look like
```xml
<Transform rotation="0 1 0 -0.7854">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
  </Appearance>
  <IndexedTriangleStripSet index="0 1 3 2 -1 0 4 1 -1 1 4 2 -1 2 4 3 -1 3 4 0 -1">
   <Coordinate point="-1 -1 -1 1 -1 -1 1 -1 1 -1 -1 1 0 1 0"/>
  </IndexedTriangleStripSet>
 </Shape>
</Transform>
```

## A prototype called P is a paragraph

Each instance becomes an HTML element with the name of its prototype. P is the paragraph, whose margin pushes the canvas down by 16 pixels. With another name the law holds. In the source: `NodeNameSpaceProtos.js`.

- Law: A prototype stands for its body (19775-1, 4.4.4).
- Laws that it breaks: prototype, prototype field, two instances.
- Kind: Open.
- Pair: [as written](pairs/x3dom/prototype-a.x3d), [rewritten](pairs/x3dom/prototype-b.x3d).

```xml
<Shape>
 <Appearance>
  <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
 </Appearance>
 <Cone/>
</Shape>
```
must look like
```xml
   <Appearance>
    <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
   </Appearance>
   <Cone/>
  </Shape>
 </ProtoBody>
</ProtoDeclare>
<NavigationInfo type='"NONE"' headlight="false"/>
<Background skyColor="0 0 0"/>
<Viewpoint position="0 0 12" fieldOfView="0.7854"/>
<ProtoInstance name="P"/>
```

## Every lamp is global

The field global is read and then not used. In the source: `nodes/Lighting`.

- Law: A lamp with global FALSE lights only its own group (19775-1, 17.2.1).
- Laws that it breaks: lamp next door, lamp with company.
- Kind: Open.
- Pair: [as written](pairs/x3dom/lamp_next_door-a.x3d), [rewritten](pairs/x3dom/lamp_next_door-b.x3d).

```xml
<DirectionalLight direction="0.5 0.5 -1" intensity="0.8" global="true"/>
<Shape>
 <Appearance>
  <Material diffuseColor="1 1 1" specularColor="0 0 0" ambientIntensity="0"/>
 </Appearance>
 <Cone/>
</Shape>
```
must look like
```xml
<DirectionalLight direction="0.5 0.5 -1" intensity="0.8" global="true"/>
<Shape>
 <Appearance>
  <Material diffuseColor="1 1 1" specularColor="0 0 0" ambientIntensity="0"/>
 </Appearance>
 <Cone/>
</Shape>
<Group>
 <DirectionalLight direction="0 0 -1" color="1 0 1" global="false"/>
</Group>
```

## Interpolators speak before they are asked

Every interpolator sends its first value once at load, even in a scene without a clock. In the source: `X3DInterpolatorNode`.

- Law: An interpolator that receives nothing sends nothing (19775-1, 19.2.2).
- Laws that it breaks: no event, no answer, clock switched off, clock long over.
- Kind: Open.
- Pair: [as written](pairs/x3dom/no_event_no_answer-a.x3d), [rewritten](pairs/x3dom/no_event_no_answer-b.x3d).

```xml
<Transform translation="0 0 0">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
  </Appearance>
  <Cone/>
 </Shape>
</Transform>
```
must look like
```xml
<Transform DEF="X" translation="0 0 0">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
  </Appearance>
  <Cone/>
 </Shape>
</Transform>
<PositionInterpolator DEF="I" key="0 1" keyValue="3 3 0 3 3 0"/>
<ROUTE fromNode="I" fromField="value_changed" toNode="X" toField="translation"/>
```

## A steady value is sent only once

A fraction that does not change is not passed on again, so its target never hears of it after the first tick. In the source: `ScalarInterpolator`.

- Law: A fraction that stays the same is still sent on every tick (19775-1, 19.2.2).
- Laws that it breaks: steady value.
- Kind: Open.
- Pair: [as written](pairs/x3dom/steady_value-a.x3d), [rewritten](pairs/x3dom/steady_value-b.x3d).

```xml
<Transform translation="1 -1.5 1">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
  </Appearance>
  <Cone/>
 </Shape>
</Transform>
```
must look like
```xml
<Transform DEF="X">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
  </Appearance>
  <Cone/>
 </Shape>
</Transform>
<TimeSensor DEF="K" cycleInterval="0.3" loop="true"/>
<ScalarInterpolator DEF="F" key="0 1" keyValue="0.25 0.25"/>
<ROUTE fromNode="K" fromField="fraction_changed" toNode="F" toField="set_fraction"/>
<PositionInterpolator DEF="I" key="0 0.25 1" keyValue="-1.5 -1 -0.5 1 -1.5 1 0.5 1 0.5"/>
<ROUTE fromNode="F" fromField="value_changed" toNode="I" toField="set_fraction"/>
<ROUTE fromNode="I" fromField="value_changed" toNode="X" toField="translation"/>
```

## IntegerTrigger also answers FALSE

The source says that this is on purpose and names the proposal to change it. Version 4 of the standard ignores FALSE. In the source: `nodes/EventUtilities/IntegerTrigger.js`.

- Law: For TRUE a BooleanFilter sends nothing at its FALSE exit (19775-1, 30.4.1).
- Laws that it breaks: false gate.
- Kind: The engine's own choice.
- Pair: [as written](pairs/x3dom/false_gate-a.x3d), [rewritten](pairs/x3dom/false_gate-b.x3d).

```xml
<Switch whichChoice="1">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
  </Appearance>
  <Cone bottomRadius="0.5" height="2"/>
 </Shape>
 <Transform/>
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="0.6 0.2 1"/>
  </Appearance>
  <Cylinder radius="1" height="1.5"/>
 </Shape>
</Switch>
```
must look like
```xml
<Switch DEF="X" whichChoice="0">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
  </Appearance>
  <Cone bottomRadius="0.5" height="2"/>
 </Shape>
 <Transform/>
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="0.6 0.2 1"/>
  </Appearance>
  <Cylinder radius="1" height="1.5"/>
 </Shape>
</Switch>
<TimeSensor DEF="K" cycleInterval="0.3" loop="true"/>
<BooleanFilter DEF="B"/>
<IntegerTrigger DEF="J" integerKey="1"/>
<IntegerTrigger DEF="I" integerKey="2"/>
<ROUTE fromNode="K" fromField="isActive" toNode="B" toField="set_boolean"/>
<ROUTE fromNode="B" fromField="inputTrue" toNode="J" toField="set_boolean"/>
<ROUTE fromNode="B" fromField="inputFalse" toNode="I" toField="set_boolean"/>
<ROUTE fromNode="J" fromField="triggerValue" toNode="X" toField="whichChoice"/>
<ROUTE fromNode="I" fromField="triggerValue" toNode="X" toField="whichChoice"/>
```

## Six things that are not there

UnlitMaterial, IndexedTriangleFanSet, TriangleFanSet, TriangleStripSet, EaseInEaseOut and the UNIT statement are not built. In the source: `nodes`.

- Law: An unlit colour is a material that only glows (19775-1, 12.4.7).
- Laws that it breaks: unlit, as IndexedTriangleFanSet, as TriangleFanSet, as TriangleStripSet, no ease, degrees.
- Kind: A part that the engine does not have.
- Pair: [as written](pairs/x3dom/unlit-a.x3d), [rewritten](pairs/x3dom/unlit-b.x3d).

```xml
<Shape>
 <Appearance>
  <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
 </Appearance>
 <Sphere/>
</Shape>
```
must look like
```xml
<Shape>
 <Appearance>
  <UnlitMaterial emissiveColor="1 0.6 0"/>
 </Appearance>
 <Sphere/>
</Shape>
```
