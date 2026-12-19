import React, {useLayoutEffect, useRef} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const cache = new Map<string, THREE.BufferGeometry>();
const hullGeo = (g: THREE.BufferGeometry) => {
  let h = cache.get(g.uuid);
  if (!h) { h = toCreasedNormals(g, Math.PI); cache.set(g.uuid, h); }
  return h;
};

/** Inverted-hull black outlines on every ordinary mesh under this group (constant screen width). */
export const Toon: React.FC<{thick?: number; children: React.ReactNode}> = ({thick = 0.0042, children}) => {
  const scene = useThree((st) => st.scene);
  const size = useThree((s) => s.size);
  const mat = useRef<THREE.ShaderMaterial>(null as unknown as THREE.ShaderMaterial);
  if (!mat.current) {
    mat.current = new THREE.ShaderMaterial({
      side: THREE.BackSide,
      uniforms: {uThick: {value: thick}, uRes: {value: new THREE.Vector2(size.width, size.height)}},
      vertexShader: `uniform float uThick; uniform vec2 uRes;
        void main(){
          vec4 clip = projectionMatrix * modelViewMatrix * vec4(position,1.0);
          vec3 n = normalize(normalMatrix * normal);
          vec2 d = (projectionMatrix * vec4(n,0.0)).xy;
          d = length(d) > 1e-5 ? normalize(d) : vec2(0.0);
          clip.xy += d * uThick * clip.w * vec2(uRes.y / uRes.x, 1.0);
          gl_Position = clip;
        }`,
      fragmentShader: `void main(){ gl_FragColor = vec4(0.02,0.02,0.03,1.0); }`,
    });
  }
  mat.current.uniforms.uRes.value.set(size.width, size.height);
  mat.current.uniforms.uThick.value = thick;
  useLayoutEffect(() => {
    scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh || (m as unknown as {isInstancedMesh?: boolean}).isInstancedMesh || m.userData.hull || m.userData.isHull) return;
      const gt = m.geometry.type;
      if (gt === 'PlaneGeometry' || gt === 'CircleGeometry' || !m.geometry.attributes.normal) return;
      const mm = m.material as THREE.Material;
      if (mm.transparent && mm.opacity < 1) return;
      if (mm.type === 'MeshBasicMaterial' && (mm as THREE.MeshBasicMaterial).transparent) return;
      const hull = new THREE.Mesh(hullGeo(m.geometry), mat.current);
      hull.userData.isHull = true; hull.frustumCulled = false; hull.raycast = () => {};
      m.userData.hull = true; m.add(hull);
    });
  });
  return <>{children}</>;
};
