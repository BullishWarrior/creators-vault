// "Ink" material: cel-shaded with 3 tone bands + screen-space cross-hatching in the shadows,
// the look of the itwastodd reference. Pair with <Toon> for black outlines.
import React, {useMemo} from 'react';
import * as THREE from 'three';

const vert = `
varying vec3 vN; varying vec3 vV; varying vec3 vObj; varying vec3 vW;
void main(){
  vObj = position; vW = (modelMatrix * vec4(position,1.0)).xyz;
  vec4 mv = modelViewMatrix * vec4(position,1.0);
  vN = normalize(normalMatrix * normal); vV = -mv.xyz;
  gl_Position = projectionMatrix * mv;
}`;
const frag = `
uniform vec3 uColor; uniform vec3 uShade; uniform vec3 uLight; uniform float uHatch; uniform float uRim; uniform float uDensity; uniform vec3 uStripe; uniform float uStripeOn; uniform vec3 uStub; uniform float uStubOn;
uniform float uMaskOn; uniform float uMaskY; uniform vec3 uHeadC; uniform vec3 uHeadR; uniform vec4 uEyes; uniform vec2 uEyeR; uniform vec3 uMaskCol;
varying vec3 vN; varying vec3 vV; varying vec3 vObj; varying vec3 vW;
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float lines(vec2 p, float ang, float w){
  float c = cos(ang), s = sin(ang);
  float v = (p.x*c + p.y*s + sin((p.x*s - p.y*c) * 0.045) * 2.2) / uDensity;
  float f = abs(fract(v) - 0.5);
  return 1.0 - smoothstep(w, w + 0.08, f);
}
void main(){
  vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n;
  float d = dot(n, normalize(uLight));
  float l = d * 0.5 + 0.5;
  // 3 flat bands
  vec3 base = uColor;
  if (uStripeOn > 0.5 && fract(vObj.y * 4.2) > 0.5) base = uStripe;
  if (uStubOn > 0.5 && vObj.y < -0.3 && vObj.z > 0.1) { float h0 = hash(floor(gl_FragCoord.xy / 3.0)); if (h0 > 0.72) base = mix(base, uStub, 0.85); else base = mix(base, uStub, 0.18); }
  if (uMaskOn > 0.5) {
    vec3 q = (vW - uHeadC) / uHeadR;
    vec2 e1 = (vW.xy - uEyes.xy) / uEyeR, e2 = (vW.xy - uEyes.zw) / uEyeR;
    bool hole = (dot(e1, e1) < 1.0 || dot(e2, e2) < 1.0) && vW.z > uHeadC.z;
    if (dot(q, q) < 1.0 && vW.y > uMaskY && !hole) {
      float rib = step(0.5, fract(vW.x * 9.0 + sin(vW.y * 20.0) * 0.15));
      base = uMaskCol * (0.85 + 0.3 * rib);
      if (vW.y - uMaskY < 0.1) base = uMaskCol * 1.9;   // rolled edge
    }
    if (hole && dot(q, q) < 1.0 && vW.y > uMaskY) { float ring = min(abs(length(e1) - 1.0), abs(length(e2) - 1.0)); if (ring < 0.1) base = uMaskCol * 1.9; }
  }
  vec3 sh = base * vec3(0.62, 0.55, 0.6);
  vec3 col = l > 0.62 ? base : (l > 0.4 ? mix(base, sh, 0.5) : sh);
  // highlight sliver
  if (l > 0.93) col = mix(col, vec3(1.0), 0.18);
  vec2 p = gl_FragCoord.xy;
  float h = 0.0;
  if (l < 0.58) h = max(h, lines(p, 0.9, 0.1) * smoothstep(0.58, 0.42, l));
  if (l < 0.38) h = max(h, lines(p, -0.7, 0.1) * smoothstep(0.38, 0.26, l));
  if (l < 0.22) h = max(h, lines(p, 0.1, 0.09) * smoothstep(0.22, 0.12, l));
  col = mix(col, sh * 0.35, h * uHatch * 0.85);
  // paper grain
  col *= 0.96 + 0.04 * hash(floor(gl_FragCoord.xy / 2.0));
  // soft rim light
  float rim = pow(1.0 - max(dot(n, normalize(vV)), 0.0), 3.0);
  col += rim * uRim * vec3(1.0, 0.95, 0.9);
  gl_FragColor = vec4(col, 1.0);
  #include <colorspace_fragment>
}`;

export const LIGHT = new THREE.Vector3(0.55, 0.75, 0.6);

const shade = (c: string, k = 0.55) => {
  const col = new THREE.Color(c); const hsl = {h: 0, s: 0, l: 0}; col.getHSL(hsl);
  // shadow: darker, slightly cooler and more saturated
  return new THREE.Color().setHSL((hsl.h + 0.98) % 1, Math.min(1, hsl.s * 1.1 + 0.05), hsl.l * k);
};

export type MaskU = {y: number; headC: [number, number, number]; headR: [number, number, number]; eyes: [number, number, number, number]; eyeR: [number, number]; col?: string};
export const Ink: React.FC<{c: string; hatch?: number; rim?: number; ds?: boolean; density?: number; stripe?: string; stub?: string; mask?: MaskU}> = ({c, hatch = 1, rim = 0.1, ds, density = 5.5, stripe, stub, mask}) => {
  const uniforms = useMemo(() => ({uMaskOn: {value: 0}, uMaskY: {value: 0}, uHeadC: {value: new THREE.Vector3()}, uHeadR: {value: new THREE.Vector3(1, 1, 1)}, uEyes: {value: new THREE.Vector4()}, uEyeR: {value: new THREE.Vector2(0.3, 0.3)}, uMaskCol: {value: new THREE.Color('#1c1c22')},uColor: {value: new THREE.Color(c)}, uShade: {value: shade(c)}, uLight: {value: LIGHT}, uHatch: {value: hatch}, uRim: {value: rim}, uDensity: {value: density}, uStripe: {value: new THREE.Color(stripe ?? '#000')}, uStripeOn: {value: stripe ? 1 : 0}, uStub: {value: new THREE.Color(stub ?? '#000')}, uStubOn: {value: stub ? 1 : 0}}), [c, hatch, rim, density, stripe, stub]);
  uniforms.uMaskOn.value = mask ? 1 : 0;
  if (mask) { uniforms.uMaskY.value = mask.y; uniforms.uHeadC.value.set(...mask.headC); uniforms.uHeadR.value.set(...mask.headR); uniforms.uEyes.value.set(...mask.eyes); uniforms.uEyeR.value.set(...mask.eyeR); if (mask.col) uniforms.uMaskCol.value.set(mask.col); }
  return <shaderMaterial vertexShader={vert} fragmentShader={frag} uniforms={uniforms} side={ds ? THREE.DoubleSide : THREE.FrontSide} />;
};
