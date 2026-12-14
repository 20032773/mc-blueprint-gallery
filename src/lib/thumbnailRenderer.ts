import * as THREE from 'three';
import type { ParsedBlueprint } from './bg2Parser';
import { getBlockMeta, getBlockTexture } from './blockRegistry';

const thumbCache = new Map<string, string>();

let sharedRenderer: THREE.WebGLRenderer | null = null;
function getRenderer(): THREE.WebGLRenderer {
  if (!sharedRenderer) {
    sharedRenderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      preserveDrawingBuffer: true,
    });
    sharedRenderer.setSize(480, 300, false);
    sharedRenderer.outputColorSpace = THREE.SRGBColorSpace;
  }
  return sharedRenderer;
}

export function renderBlueprintThumbnail(id: string, bp: ParsedBlueprint): string {
  const hit = thumbCache.get(id);
  if (hit) return hit;

  const renderer = getRenderer();
  const scene = new THREE.Scene();

  // Warm afternoon lighting
  const hemi = new THREE.HemisphereLight(0xdbeafe, 0x3b3024, 1.35);
  scene.add(hemi);
  const dir = new THREE.DirectionalLight(0xfff1d6, 1.55);
  dir.position.set(bp.sx * 1.4, bp.sy * 2.1, bp.sz * 1.2);
  scene.add(dir);
  const fill = new THREE.DirectionalLight(0x88b8d8, 0.55);
  fill.position.set(-bp.sx, bp.sy * 0.8, -bp.sz);
  scene.add(fill);

  // Pre-build solid lookup for fast interior occlusion culling
  const isSolid = new Uint8Array(bp.palette.length);
  for (let i = 1; i < bp.palette.length; i++) {
    const m = getBlockMeta(bp.palette[i].name);
    if (!m.transparent && !m.nonFullBlock) isSolid[i] = 1;
  }

  const buckets = new Map<string, Array<{ x: number; y: number; z: number }>>();
  const { sx, sy, sz, grid } = bp;
  const strideY = sx;
  const strideZ = sx * sy;

  for (let z = 0; z < sz; z++) {
    for (let y = 0; y < sy; y++) {
      for (let x = 0; x < sx; x++) {
        const idx = x + y * strideY + z * strideZ;
        const pIdx = grid[idx];
        if (pIdx === 0) continue;

        if (isSolid[pIdx]) {
          const occluded =
            x > 0 &&
            x < sx - 1 &&
            y > 0 &&
            y < sy - 1 &&
            z > 0 &&
            z < sz - 1 &&
            isSolid[grid[idx - 1]] &&
            isSolid[grid[idx + 1]] &&
            isSolid[grid[idx - strideY]] &&
            isSolid[grid[idx + strideY]] &&
            isSolid[grid[idx - strideZ]] &&
            isSolid[grid[idx + strideZ]];
          if (occluded) continue;
        }

        const name = bp.palette[pIdx].name;
        let arr = buckets.get(name);
        if (!arr) {
          arr = [];
          buckets.set(name, arr);
        }
        arr.push({ x, y, z });
      }
    }
  }

  const boxGeo = new THREE.BoxGeometry(1, 1, 1);
  const dummy = new THREE.Object3D();
  const createdGeos: THREE.BufferGeometry[] = [boxGeo];
  const createdMats: THREE.Material[] = [];

  for (const [name, positions] of buckets.entries()) {
    const meta = getBlockMeta(name);
    const tex = getBlockTexture(meta);
    const mat = new THREE.MeshStandardMaterial({
      map: tex,
      transparent: Boolean(meta.transparent),
      opacity: meta.opacity ?? 1,
      roughness: 0.78,
      metalness: name.includes('brass') || name.includes('girder') || name.includes('copper') ? 0.25 : 0.06,
      emissive: meta.emissive ? new THREE.Color(meta.color) : new THREE.Color(0x000000),
      emissiveIntensity: meta.emissive ? 0.45 : 0,
      depthWrite: !meta.transparent,
    });
    createdMats.push(mat);

    const mesh = new THREE.InstancedMesh(boxGeo, mat, positions.length);
    const [scX, scY, scZ] = meta.scale ?? [1, 1, 1];
    for (let i = 0; i < positions.length; i++) {
      const p = positions[i];
      dummy.position.set(p.x - sx / 2 + 0.5, p.y - sy / 2 + 0.5, p.z - sz / 2 + 0.5);
      dummy.scale.set(scX, scY, scZ);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    }
    mesh.instanceMatrix.needsUpdate = true;
    scene.add(mesh);
  }

  const maxDim = Math.max(sx, sy, sz);
  const camera = new THREE.PerspectiveCamera(34, 480 / 300, 0.5, 500);
  camera.position.set(maxDim * 0.92, maxDim * 0.62, maxDim * 0.96);
  camera.lookAt(0, -sy * 0.06, 0);

  renderer.render(scene, camera);
  const dataUrl = renderer.domElement.toDataURL('image/png');

  for (const g of createdGeos) g.dispose();
  for (const m of createdMats) m.dispose();

  thumbCache.set(id, dataUrl);
  return dataUrl;
}
