/**
 * Builds a replaceable GLB avatar scaffold with morph targets.
 * Face albedo is overridden at runtime with Neelkant's portrait texture.
 */
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

// Minimal FileReader polyfill for Node
globalThis.FileReader = class FileReader {
  constructor() { this.result = null; this.onloadend = null; this.onerror = null; }
  readAsArrayBuffer(blob) {
    Promise.resolve(blob.arrayBuffer()).then((buf) => {
      this.result = buf;
      this.onloadend && this.onloadend();
    }).catch((e) => this.onerror && this.onerror(e));
  }
};

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const outPath = path.resolve(__dirname, '../../docs/assets/models/neelkant-avatar.glb');

function makeHeadGeometry() {
  const geo = new THREE.SphereGeometry(1, 48, 32);
  geo.scale(0.92, 1.05, 0.85);
  const pos = geo.attributes.position;
  const count = pos.count;
  const mouthOpen = new Float32Array(count * 3);
  const eyeBlink = new Float32Array(count * 3);
  const smile = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const mouthMask = Math.exp(-((x * x) / 0.18 + ((y + 0.18) * (y + 0.18)) / 0.08)) * Math.max(0, z);
    mouthOpen[i * 3 + 1] = -0.22 * mouthMask;
    mouthOpen[i * 3 + 2] = 0.08 * mouthMask;
    const eyeY = 0.22;
    const eyeMaskL = Math.exp(-(((x + 0.28) ** 2) / 0.05 + ((y - eyeY) ** 2) / 0.03)) * Math.max(0, z);
    const eyeMaskR = Math.exp(-(((x - 0.28) ** 2) / 0.05 + ((y - eyeY) ** 2) / 0.03)) * Math.max(0, z);
    eyeBlink[i * 3 + 1] = -0.12 * (eyeMaskL + eyeMaskR);
    const smileMask =
      Math.exp(-((Math.abs(x) - 0.28) ** 2) / 0.04 - ((y + 0.12) ** 2) / 0.05) * Math.max(0, z);
    smile[i * 3] = 0.05 * Math.sign(x || 1) * smileMask;
    smile[i * 3 + 1] = 0.04 * smileMask;
  }
  geo.morphAttributes.position = [
    new THREE.Float32BufferAttribute(mouthOpen, 3),
    new THREE.Float32BufferAttribute(eyeBlink, 3),
    new THREE.Float32BufferAttribute(smile, 3),
  ];
  return geo;
}

const scene = new THREE.Scene();
const root = new THREE.Group();
root.name = 'NeelkantAvatar';

const headMat = new THREE.MeshStandardMaterial({
  color: 0xb8b8b8,
  roughness: 0.55,
  metalness: 0.05,
});
const head = new THREE.Mesh(makeHeadGeometry(), headMat);
head.name = 'Head';
head.position.y = 1.55;
head.morphTargetInfluences = [0, 0, 0];
head.morphTargetDictionary = { mouthOpen: 0, eyeBlink: 1, smile: 2 };
root.add(head);

const neck = new THREE.Mesh(
  new THREE.CylinderGeometry(0.22, 0.28, 0.35, 24),
  new THREE.MeshStandardMaterial({ color: 0x2a2a2a, roughness: 0.8 })
);
neck.name = 'Neck';
neck.position.y = 1.05;
root.add(neck);

const torso = new THREE.Mesh(
  new THREE.CapsuleGeometry(0.55, 0.7, 8, 16),
  new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.9 })
);
torso.name = 'Torso';
torso.position.y = 0.35;
root.add(torso);

const glassMat = new THREE.MeshStandardMaterial({ color: 0x0a0a0a, metalness: 0.4, roughness: 0.35 });
const leftRim = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.012, 8, 24), glassMat);
leftRim.position.set(-0.22, 1.62, 0.72);
leftRim.scale.set(1.1, 0.9, 1);
const rightRim = leftRim.clone();
rightRim.position.x = 0.22;
const bridge = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.015, 0.015), glassMat);
bridge.position.set(0, 1.62, 0.74);
const glasses = new THREE.Group();
glasses.name = 'Glasses';
glasses.add(leftRim, rightRim, bridge);
root.add(glasses);

scene.add(root);

const exporter = new GLTFExporter();
const result = await exporter.parseAsync(scene, { binary: true, animations: [] });
fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, Buffer.from(result));
console.log('Wrote', outPath, fs.statSync(outPath).size, 'bytes');
