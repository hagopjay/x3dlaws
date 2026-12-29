# Findings

20 causes in four engines, 29 December 2026. Each comes with the smallest pair that the shrinker found. The lines that all
pairs share (NavigationInfo, a black Background and a Viewpoint) are left out below, unless the law is about them.

# x3d.babylonjs 5be84c9

## A tilted scale lost its tilt

Position, turn and scale cannot hold a shear, so the engine dropped it and drew a plain, wrong scale. The matrix is kept whole now. In the source: `applyTransform`.

- Law: scaleOrientation turns the axes of the scale, so it can be written as a turn, a scale and a turn back (19775-1, 10.4.4).
- Laws that it breaks: scale axes.
- State: Fixed.
- Pair: [as written](pairs/babylon/scale_axes-a.x3d), [rewritten](pairs/babylon/scale_axes-b.x3d).

```xml
<Transform>
 <Transform rotation="0 0 1 0.7854">
  <Transform scale="1 0.5 1">
   <Transform rotation="0 0 1 -0.7854">
    <Shape>
     <Appearance>
      <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
     </Appearance>
     <Sphere/>
    </Shape>
   </Transform>
  </Transform>
 </Transform>
</Transform>
```
must look like
```xml
<Transform>
 <Transform scale="1 0.5 1" scaleOrientation="0 0 1 0.7854">
  <Shape>
   <Appearance>
    <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
   </Appearance>
   <Sphere/>
  </Shape>
 </Transform>
</Transform>
```

## LOD vanished with everything in it

The builder had no case for LOD and skipped it. Its level now follows the distance to its center. In the source: `Body.build`.

- Law: Inside the first range an LOD shows its first child (19775-1, 23.4.3).
- Laws that it breaks: near level, far level.
- State: Fixed.
- Pair: [as written](pairs/babylon/near_level-a.x3d), [rewritten](pairs/babylon/near_level-b.x3d).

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
<LOD range="1000">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
  </Appearance>
  <Sphere/>
 </Shape>
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0 1"/>
  </Appearance>
  <Sphere radius="1"/>
 </Shape>
</LOD>
```

## Strips drew nothing

TriangleStripSet was listed as supported, but had no geometry behind it. In the source: `Body.geometryData`.

- Law: Strips can be written with no index (19775-1, 11.4.13).
- Laws that it breaks: as TriangleStripSet.
- State: Fixed.
- Pair: [as written](pairs/babylon/as_TriangleStripSet-a.x3d), [rewritten](pairs/babylon/as_TriangleStripSet-b.x3d).

```xml
<Shape>
 <Appearance>
  <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
 </Appearance>
 <IndexedFaceSet coordIndex="0 1 2 -1" solid="false">
  <Coordinate point="-1 -1 0 1 -1 0 0 1 0"/>
 </IndexedFaceSet>
</Shape>
```
must look like
```xml
<Shape>
 <Appearance>
  <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
 </Appearance>
 <TriangleStripSet stripCount="3" solid="false">
  <Coordinate point="-1 -1 0 1 -1 0 0 1 0"/>
 </TriangleStripSet>
</Shape>
```

## A texture could not be moved

The shift sat in the row of the matrix that Babylon.js multiplies by zero. The factors also acted in another order than the standard gives. In the source: `Body.makeMaterial`.

- Law: Moving a texture is moving its coordinates (19775-1, 18.4.8).
- Laws that it breaks: picture moved, picture turned, picture, all at once.
- State: Fixed.
- Pair: [as written](pairs/babylon/picture_moved-a.x3d), [rewritten](pairs/babylon/picture_moved-b.x3d).

```xml
<DirectionalLight direction="0 0 -1" global="true"/>
<Shape>
 <Appearance>
  <Material diffuseColor="1 1 1" specularColor="0 0 0" ambientIntensity="0"/>
  <PixelTexture image="4 4 3 0xFFFF00 0xFF9900 0x00FF00 0x00FF00 0x3366FF 0x3366FF 0x00CCCC 0x00CCCC 0x3366FF 0xFF00FF 0x00CCCC 0xFF0000 0xFF0000 0xFFFFFF 0xFFFFFF 0xFFFFFF">
   <TextureProperties magnificationFilter="NEAREST_PIXEL" minificationFilter="NEAREST_PIXEL"/>
  </PixelTexture>
 </Appearance>
 <IndexedFaceSet coordIndex="0 1 2 3 -1" texCoordIndex="0 1 2 3 -1" solid="false">
  <Coordinate point="-1.6 -1.6 0 1.6 -1.6 0 1.6 1.6 0 -1.6 1.6 0"/>
  <TextureCoordinate point="0.5 1 1.5 1 1.5 2 0.5 2"/>
 </IndexedFaceSet>
</Shape>
```
must look like
```xml
<DirectionalLight direction="0 0 -1" global="true"/>
<Shape>
 <Appearance>
  <Material diffuseColor="1 1 1" specularColor="0 0 0" ambientIntensity="0"/>
  <PixelTexture image="4 4 3 0xFFFF00 0xFF9900 0x00FF00 0x00FF00 0x3366FF 0x3366FF 0x00CCCC 0x00CCCC 0x3366FF 0xFF00FF 0x00CCCC 0xFF0000 0xFF0000 0xFFFFFF 0xFFFFFF 0xFFFFFF">
   <TextureProperties magnificationFilter="NEAREST_PIXEL" minificationFilter="NEAREST_PIXEL"/>
  </PixelTexture>
  <TextureTransform translation="0.5 1"/>
 </Appearance>
 <IndexedFaceSet coordIndex="0 1 2 3 -1" texCoordIndex="0 1 2 3 -1" solid="false">
  <Coordinate point="-1.6 -1.6 0 1.6 -1.6 0 1.6 1.6 0 -1.6 1.6 0"/>
  <TextureCoordinate point="0 0 1 0 1 1 0 1"/>
 </IndexedFaceSet>
</Shape>
```

## Faces took the wrong colour

With one colour per face, colorIndex was ignored and the face number used in its place. Only faces whose index equals their number came out right. In the source: `x3d-extensions.js`.

- Law: colorIndex says which colour a face takes (19775-1, 13.3.6).
- Laws that it breaks: colour index.
- State: Fixed.
- Pair: [as written](pairs/babylon/colour_index-a.x3d), [rewritten](pairs/babylon/colour_index-b.x3d).

```xml
<Shape>
 <Appearance>
  <UnlitMaterial/>
 </Appearance>
 <IndexedFaceSet coordIndex="0 1 2 3 -1 0 4 1 -1 1 4 2 -1 2 4 3 -1 3 4 0 -1" colorPerVertex="false">
  <Coordinate point="-1 -1 -1 1 -1 -1 1 -1 1 -1 -1 1 0 1 0"/>
  <Color color="1 1 0 1 1 0 0 1 0 1 0.6 0 1 1 1"/>
 </IndexedFaceSet>
</Shape>
```
must look like
```xml
<Shape>
 <Appearance>
  <UnlitMaterial/>
 </Appearance>
 <IndexedFaceSet coordIndex="0 1 2 3 -1 0 4 1 -1 1 4 2 -1 2 4 3 -1 3 4 0 -1" colorPerVertex="false" colorIndex="4 3 2 1 0">
  <Coordinate point="-1 -1 -1 1 -1 -1 1 -1 1 -1 -1 1 0 1 0"/>
  <Color color="1 1 1 1 0.6 0 0 1 0 1 1 0 1 1 0"/>
 </IndexedFaceSet>
</Shape>
```

## A Cylinder could not be opened

top, bottom and side were ignored. In the source: `Body.makeMesh`.

- Law: A Cylinder without its caps and side shows nothing (19775-1, 13.3.3).
- Laws that it breaks: open cylinder.
- State: Fixed.
- Pair: [as written](pairs/babylon/open_cylinder-a.x3d), [rewritten](pairs/babylon/open_cylinder-b.x3d).

```xml

```
must look like
```xml
<Transform translation="0 0 2">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="0 1 0"/>
  </Appearance>
  <Cylinder top="false" bottom="false" side="false"/>
 </Shape>
</Transform>
```

## A lamp in an empty group lit the world

An empty list of lit meshes means all meshes to Babylon.js. A lamp with global FALSE and no shapes beside it got exactly that list. In the source: `BR.light.scope`.

- Law: A lamp with global FALSE lights only its own group (19775-1, 17.2.1).
- Laws that it breaks: lamp next door.
- State: Fixed.
- Pair: [as written](pairs/babylon/lamp_next_door-a.x3d), [rewritten](pairs/babylon/lamp_next_door-b.x3d).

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

## Degrees were read as radians

The reader reported a UNIT statement and did not apply it. Angles are converted now. Other units are still only reported. In the source: `R.parseX3D`.

- Law: With a UNIT statement angles can be written in degrees (19775-1, 7.2.5.13).
- Laws that it breaks: degrees.
- State: Fixed.
- Pair: [as written](pairs/babylon/degrees-a.x3d), [rewritten](pairs/babylon/degrees-b.x3d).

```xml
<Scene>
 <NavigationInfo type='"NONE"' headlight="false"/>
 <Background skyColor="0 0 0"/>
 <Viewpoint position="0 0 12" fieldOfView="0.7854"/>
 <Transform rotation="0 1 0 0.7854">
  <Shape>
   <Appearance>
    <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
   </Appearance>
   <Sphere/>
  </Shape>
 </Transform>
</Scene>
```
must look like
```xml
<head><unit category="angle" name="degree" conversionFactor="0.017453292519943295"/></head>
<Scene>
 <NavigationInfo type='"NONE"' headlight="false"/>
 <Background skyColor="0 0 0"/>
 <Viewpoint position="0 0 12" fieldOfView="45.0001052296"/>
 <Transform rotation="0 1 0 45.0001052296">
  <Shape>
   <Appearance>
    <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
   </Appearance>
   <Sphere/>
  </Shape>
 </Transform>
</Scene>
```

# x3d.threejs 59b880b

## Lamps shone through group walls

three.js lights every mesh with every light. Each lit material now carries one bit per lamp, and each mesh sets the bits of the lamps that reach it. In the source: `Body.buildLight`.

- Law: A lamp with global FALSE lights only its own group (19775-1, 17.2.1).
- Laws that it breaks: lamp next door, lamp with company.
- State: Fixed.
- Pair: [as written](pairs/three/lamp_next_door-a.x3d), [rewritten](pairs/three/lamp_next_door-b.x3d).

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

## side FALSE was ignored

The caps could be left out, the side could not. In the source: `Body.threeGeometry0`.

- Law: A Cylinder without its caps and side shows nothing (19775-1, 13.3.3).
- Laws that it breaks: open cylinder.
- State: Fixed.
- Pair: [as written](pairs/three/open_cylinder-a.x3d), [rewritten](pairs/three/open_cylinder-b.x3d).

```xml

```
must look like
```xml
<Transform translation="0 0 2">
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="0 1 0"/>
  </Appearance>
  <Cylinder top="false" bottom="false" side="false"/>
 </Shape>
</Transform>
```

## Degrees were read as radians

It shares its reader with x3d.babylonjs, and had the same gap and the same repair. In the source: `R.parseX3D`.

- Law: With a UNIT statement angles can be written in degrees (19775-1, 7.2.5.13).
- Laws that it breaks: degrees.
- State: Fixed.
- Pair: [as written](pairs/three/degrees-a.x3d), [rewritten](pairs/three/degrees-b.x3d).

```xml
<Scene>
 <NavigationInfo type='"NONE"' headlight="false"/>
 <Background skyColor="0 0 0"/>
 <Viewpoint position="0 0 12" fieldOfView="0.7854"/>
 <Transform rotation="0 1 0 0.7854">
  <Shape>
   <Appearance>
    <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
   </Appearance>
   <Sphere/>
  </Shape>
 </Transform>
</Scene>
```
must look like
```xml
<head><unit category="angle" name="degree" conversionFactor="0.017453292519943295"/></head>
<Scene>
 <NavigationInfo type='"NONE"' headlight="false"/>
 <Background skyColor="0 0 0"/>
 <Viewpoint position="0 0 12" fieldOfView="45.0001052296"/>
 <Transform rotation="0 1 0 45.0001052296">
  <Shape>
   <Appearance>
    <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 0.6 0"/>
   </Appearance>
   <Sphere/>
  </Shape>
 </Transform>
</Scene>
```

# x3d.wgpu fe78176

## The camera never tilted its head

An orbit camera has yaw and pitch. The roll of a Viewpoint was thrown away, so the horizon stayed level. In the source: `camera.rs`.

- Law: A camera on its side sees the world on its side (19775-1, 23.4.6).
- Laws that it breaks: camera rolled, camera and world.
- State: Fixed.
- Pair: [as written](pairs/wgpu/camera_rolled-a.x3d), [rewritten](pairs/wgpu/camera_rolled-b.x3d).

```xml
<Scene>
 <NavigationInfo type='"NONE"' headlight="false"/>
 <Background skyColor="0 0 0"/>
 <Viewpoint position="0 0 12" fieldOfView="0.7854"/>
 <Transform rotation="0 0 1 -1">
  <Shape>
   <Appearance>
    <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
   </Appearance>
   <Cone/>
  </Shape>
 </Transform>
</Scene>
```
must look like
```xml
<Scene>
 <NavigationInfo type='"NONE"' headlight="false"/>
 <Background skyColor="0 0 0"/>
 <Viewpoint position="0 0 12" fieldOfView="0.7854" orientation="0 0 1 1"/>
 <Shape>
  <Appearance>
   <Material ambientIntensity="0" diffuseColor="0 0 0" specularColor="0 0 0" emissiveColor="1 1 1"/>
  </Appearance>
  <Cone/>
 </Shape>
</Scene>
```

# X3DOM 1.8.4-dev 4b27e03

## StaticGroup stops the whole scene

It calls x3dom.bvh, which no file in the source defines any more. The error stops the drawing, so nothing in the scene shows. In the source: `nodes/Grouping/StaticGroup.js`.

- Law: Putting a node inside a StaticGroup does not change how it looks (19775-1, 10.4.3).
- Laws that it breaks: wrap in StaticGroup.
- State: Open.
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
- State: Open.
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
- State: Open.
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
- State: Open.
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
- State: Open.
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
- State: Open.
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
- State: The engine's own choice.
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
- State: A part that the engine does not have.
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

