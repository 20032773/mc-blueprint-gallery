import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import {
  Compass,
  FlipHorizontal2,
  Grid3x3,
  Layers,
  Moon,
  RotateCw,
  Sun,
  Sunset,
  ZoomIn,
  ZoomOut,
  RotateCcw,
} from 'lucide-react';
import type { ParsedBlueprint } from '../lib/bg2Parser';
import {
  createBlockMaterials,
  ensureTexturesForBlockIds,
  getBlockMeta,
  type UiLang,
} from '../lib/blockRegistry';
import { getUiText } from '../lib/i18n';

type LightingMode = 'day' | 'sunset' | 'night';

interface BlueprintViewer3DProps {
  blueprint: ParsedBlueprint;
  uiLang: UiLang;
  flipZ: boolean;
  rotY: number;
  onToggleFlipZ: () => void;
  onRotateCW: () => void;
  onResetTransform: () => void;
}

interface BucketMeshEntry {
  mesh: THREE.InstancedMesh;
  yValues: number[];
  material: THREE.MeshStandardMaterial | THREE.MeshStandardMaterial[];
  baseEmissive: number;
}

export function BlueprintViewer3D({
  blueprint,
  uiLang,
  flipZ,
  rotY,
  onToggleFlipZ,
  onRotateCW,
  onResetTransform,
}: BlueprintViewer3DProps) {
  const t = getUiText(uiLang);
  const mountRef = useRef<HTMLDivElement | null>(null);
  const [maxY, setMaxY] = useState(blueprint.sy);
  const [lighting, setLighting] = useState<LightingMode>('day');
  const [showGrid, setShowGrid] = useState(true);
  const [autoRotate, setAutoRotate] = useState(false);
  const [texVersion, setTexVersion] = useState(0);

  // Lazy-load only the real textures needed for this blueprint
  useEffect(() => {
    let cancelled = false;
    ensureTexturesForBlockIds(blueprint.palette.map((p) => p.name)).then(() => {
      if (!cancelled) setTexVersion((v) => v + 1);
    });
    return () => {
      cancelled = true;
    };
  }, [blueprint]);

  const sceneRefs = useRef<{
    camera?: THREE.PerspectiveCamera;
    controls?: OrbitControls;
    renderer?: THREE.WebGLRenderer;
    scene?: THREE.Scene;
    hemi?: THREE.HemisphereLight;
    sun?: THREE.DirectionalLight;
    fill?: THREE.DirectionalLight;
    gridHelper?: THREE.GridHelper;
    buckets: BucketMeshEntry[];
  }>({ buckets: [] });

  // Reset Y slicer height when switching blueprints
  useEffect(() => {
    setMaxY(blueprint.sy);
  }, [blueprint.sy, blueprint.name]);

  // Initialize Three.js WebGL context & scene once
  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#131b29');
    scene.fog = new THREE.FogExp2('#131b29', 0.0028);

    const width = container.clientWidth || 800;
    const height = container.clientHeight || 600;
    const camera = new THREE.PerspectiveCamera(42, width / height, 0.2, 1000);

    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.07;
    controls.minDistance = 6;
    controls.maxDistance = 220;
    controls.maxPolarAngle = Math.PI * 0.495;

    const hemi = new THREE.HemisphereLight(0xdbeafe, 0x3b3024, 1.25);
    scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xfff2db, 1.5);
    sun.position.set(55, 85, 45);
    scene.add(sun);

    const fill = new THREE.DirectionalLight(0x7cb8e8, 0.5);
    fill.position.set(-45, 35, -50);
    scene.add(fill);

    const gridHelper = new THREE.GridHelper(120, 60, 0xdca846, 0x263144);
    gridHelper.position.y = -0.02;
    scene.add(gridHelper);

    sceneRefs.current.camera = camera;
    sceneRefs.current.controls = controls;
    sceneRefs.current.renderer = renderer;
    sceneRefs.current.scene = scene;
    sceneRefs.current.hemi = hemi;
    sceneRefs.current.sun = sun;
    sceneRefs.current.fill = fill;
    sceneRefs.current.gridHelper = gridHelper;

    const ro = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const w = Math.max(1, entry.contentRect.width);
        const h = Math.max(1, entry.contentRect.height);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
      }
    });
    ro.observe(container);

    let raf = 0;
    const animate = () => {
      raf = requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    };
    animate();

    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      controls.dispose();
      renderer.dispose();
      if (renderer.domElement.parentNode === container) {
        container.removeChild(renderer.domElement);
      }
    };
  }, []);

  // Build InstancedMeshes whenever blueprint geometry changes
  useEffect(() => {
    const { scene, camera, controls, gridHelper } = sceneRefs.current;
    if (!scene || !camera || !controls) return;

    // Dispose old meshes
    for (const b of sceneRefs.current.buckets) {
      scene.remove(b.mesh);
      const mats = Array.isArray(b.material) ? b.material : [b.material];
      for (const m of new Set(mats)) m.dispose();
    }
    sceneRefs.current.buckets = [];

    const { sx, sy, sz, grid, palette } = blueprint;
    const isSolid = new Uint8Array(palette.length);
    for (let i = 1; i < palette.length; i++) {
      const m = getBlockMeta(palette[i].name);
      if (!m.transparent && !m.nonFullBlock) isSolid[i] = 1;
    }

    const buckets = new Map<string, Array<{ x: number; y: number; z: number }>>();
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

          const name = palette[pIdx].name;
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
    const newEntries: BucketMeshEntry[] = [];

    for (const [name, positions] of buckets.entries()) {
      // Sort by Y ascending so layer slicing is an O(log N) mesh.count update!
      positions.sort((a, b) => a.y - b.y);
      const meta = getBlockMeta(name);
      const baseEmissive = meta.emissive ? meta.emissiveIntensity ?? 0.65 : 0;
      const material = createBlockMaterials(meta);

      const mesh = new THREE.InstancedMesh(boxGeo, material, positions.length);
      mesh.renderOrder = meta.transparent || meta.pattern === 'glass' ? 2 : 0;
      const [scX, scY, scZ] = meta.scale ?? [1, 1, 1];
      const yValues: number[] = new Array(positions.length);

      for (let i = 0; i < positions.length; i++) {
        const p = positions[i];
        yValues[i] = p.y;
        dummy.position.set(p.x - sx / 2 + 0.5, p.y + 0.5, p.z - sz / 2 + 0.5);
        dummy.scale.set(scX, scY, scZ);
        dummy.updateMatrix();
        mesh.setMatrixAt(i, dummy.matrix);
      }
      mesh.instanceMatrix.needsUpdate = true;
      scene.add(mesh);
      newEntries.push({ mesh, yValues, material, baseEmissive });
    }

    sceneRefs.current.buckets = newEntries;

    // Position camera nicely on initial load with comfortable margin
    const maxDim = Math.max(sx, sy, sz);
    camera.position.set(maxDim * 1.15, maxDim * 0.68, maxDim * 1.18);
    controls.target.set(0, sy * 0.36, 0);
    controls.update();

    if (gridHelper) {
      const gridSize = Math.ceil(Math.max(sx, sz) / 10) * 10 + 24;
      scene.remove(gridHelper);
      const nextGrid = new THREE.GridHelper(gridSize, gridSize / 2, 0xdca846, 0x263144);
      nextGrid.position.y = -0.02;
      nextGrid.visible = showGrid;
      scene.add(nextGrid);
      sceneRefs.current.gridHelper = nextGrid;
    }

    return () => {
      boxGeo.dispose();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [blueprint, texVersion]);

  // Apply Y-axis Layer Slicer instantaneously
  useEffect(() => {
    for (const b of sceneRefs.current.buckets) {
      const ys = b.yValues;
      // Binary search for first index where y >= maxY
      let lo = 0;
      let hi = ys.length;
      while (lo < hi) {
        const mid = (lo + hi) >> 1;
        if (ys[mid] < maxY) lo = mid + 1;
        else hi = mid;
      }
      b.mesh.count = lo;
    }
  }, [maxY, blueprint]);

  // Apply Lighting preset
  useEffect(() => {
    const { scene, hemi, sun, fill, buckets } = sceneRefs.current;
    if (!scene || !hemi || !sun || !fill) return;

    if (lighting === 'day') {
      scene.background = new THREE.Color('#131b29');
      scene.fog = new THREE.FogExp2('#131b29', 0.0026);
      hemi.color.set('#dbeafe');
      hemi.groundColor.set('#3b3024');
      hemi.intensity = 1.25;
      sun.color.set('#fff2db');
      sun.intensity = 1.5;
      fill.intensity = 0.5;
    } else if (lighting === 'sunset') {
      scene.background = new THREE.Color('#1c141d');
      scene.fog = new THREE.FogExp2('#1c141d', 0.003);
      hemi.color.set('#f6ad7b');
      hemi.groundColor.set('#281c2b');
      hemi.intensity = 0.95;
      sun.color.set('#ff9955');
      sun.intensity = 1.7;
      fill.intensity = 0.4;
    } else {
      scene.background = new THREE.Color('#060911');
      scene.fog = new THREE.FogExp2('#060911', 0.0035);
      hemi.color.set('#3b5580');
      hemi.groundColor.set('#0e121a');
      hemi.intensity = 0.42;
      sun.color.set('#7aa0d6');
      sun.intensity = 0.45;
      fill.intensity = 0.22;
    }

    const boost = lighting === 'night' ? 1.85 : lighting === 'sunset' ? 1.3 : 0.7;
    for (const b of buckets) {
      if (b.baseEmissive > 0) {
        const mats = Array.isArray(b.material) ? b.material : [b.material];
        for (const m of new Set(mats)) {
          m.emissiveIntensity = b.baseEmissive * boost;
        }
      }
    }
  }, [lighting, blueprint]);

  // Toggle grid & autoRotate
  useEffect(() => {
    if (sceneRefs.current.gridHelper) {
      sceneRefs.current.gridHelper.visible = showGrid;
    }
  }, [showGrid]);

  useEffect(() => {
    if (sceneRefs.current.controls) {
      sceneRefs.current.controls.autoRotate = autoRotate;
      sceneRefs.current.controls.autoRotateSpeed = 0.85;
    }
  }, [autoRotate]);

  const setCameraPreset = (preset: 'iso' | 'front' | 'side' | 'top') => {
    const { camera, controls } = sceneRefs.current;
    if (!camera || !controls) return;
    const { sx, sy, sz } = blueprint;
    const maxDim = Math.max(sx, sy, sz);
    controls.target.set(0, sy * 0.36, 0);

    if (preset === 'iso') {
      camera.position.set(maxDim * 1.15, maxDim * 0.68, maxDim * 1.18);
    } else if (preset === 'front') {
      camera.position.set(maxDim * 1.15, sy * 0.55, 0);
    } else if (preset === 'side') {
      camera.position.set(0, sy * 0.5, maxDim * 1.15);
    } else {
      camera.position.set(0.01, maxDim * 1.35, 0.01);
    }
    controls.update();
  };

  const zoomCamera = (factor: number) => {
    const { camera, controls } = sceneRefs.current;
    if (!camera || !controls) return;
    const dir = new THREE.Vector3().subVectors(camera.position, controls.target);
    dir.multiplyScalar(factor);
    if (dir.length() >= 6 && dir.length() <= 220) {
      camera.position.copy(controls.target).add(dir);
      controls.update();
    }
  };

  return (
    <div className="viewer-shell">
      <div className="viewer-canvas" ref={mountRef} />

      {/* Top Left Viewport Badge & Hints */}
      <div className="viewer-overlay top-left">
        <div className="viewer-pill">
          <span className="dot-live" />
          <span>{t.viewerHint}</span>
        </div>
        {(flipZ || rotY !== 0) && (
          <div className="viewer-pill brass">
            <span>
              {t.transformedLabel}
              {flipZ ? t.mirrored : ''}
              {rotY !== 0 ? t.rotated(rotY * 90) : ''}
            </span>
            <button type="button" className="mini-link" onClick={onResetTransform}>
              {t.reset}
            </button>
          </div>
        )}
      </div>

      {/* Top Right Lighting & Transform Bar */}
      <div className="viewer-overlay top-right">
        <div className="control-group">
          <button
            type="button"
            className={`icon-btn ${lighting === 'day' ? 'active' : ''}`}
            onClick={() => setLighting('day')}
            title={t.day}
          >
            <Sun size={15} />
            <span>{t.day}</span>
          </button>
          <button
            type="button"
            className={`icon-btn ${lighting === 'sunset' ? 'active' : ''}`}
            onClick={() => setLighting('sunset')}
            title={t.sunset}
          >
            <Sunset size={15} />
            <span>{t.sunset}</span>
          </button>
          <button
            type="button"
            className={`icon-btn ${lighting === 'night' ? 'active' : ''}`}
            onClick={() => setLighting('night')}
            title={t.night}
          >
            <Moon size={15} />
            <span>{t.night}</span>
          </button>
        </div>

        <div className="control-group">
          <button
            type="button"
            className={`icon-btn ${flipZ ? 'active' : ''}`}
            onClick={onToggleFlipZ}
            title={t.mirror}
          >
            <FlipHorizontal2 size={15} />
            <span>{t.mirror}</span>
          </button>
          <button
            type="button"
            className="icon-btn"
            onClick={onRotateCW}
            title={t.rotate90}
          >
            <RotateCw size={15} />
            <span>{t.rotate90}</span>
          </button>
        </div>
      </div>

      {/* Bottom Bar: Y-Axis Layer Slicer & Camera Controls */}
      <div className="viewer-overlay bottom-bar">
        <div className="slicer-box">
          <div className="slicer-label">
            <Layers size={15} />
            <span>{t.layerY}</span>
            <strong className="mono">
              {maxY} / {blueprint.sy}
            </strong>
          </div>
          <input
            type="range"
            min={1}
            max={blueprint.sy}
            value={maxY}
            onChange={(e) => setMaxY(Number(e.target.value))}
          />
        </div>

        <div className="control-group">
          <button type="button" className="icon-btn" onClick={() => setCameraPreset('iso')} title={t.iso}>
            <Compass size={15} />
            <span>{t.iso}</span>
          </button>
          <button type="button" className="icon-btn" onClick={() => setCameraPreset('front')}>
            {t.front}
          </button>
          <button type="button" className="icon-btn" onClick={() => setCameraPreset('side')}>
            {t.side}
          </button>
          <button type="button" className="icon-btn" onClick={() => setCameraPreset('top')}>
            {t.top}
          </button>
          <button
            type="button"
            className={`icon-btn ${showGrid ? 'active' : ''}`}
            onClick={() => setShowGrid((v) => !v)}
            title="顯示地面格線"
          >
            <Grid3x3 size={15} />
          </button>
          <button
            type="button"
            className={`icon-btn ${autoRotate ? 'active' : ''}`}
            onClick={() => setAutoRotate((v) => !v)}
            title="自動旋轉展示"
          >
            <RotateCcw size={15} />
          </button>
          <button type="button" className="icon-btn" onClick={() => zoomCamera(0.78)} title="放大">
            <ZoomIn size={15} />
          </button>
          <button type="button" className="icon-btn" onClick={() => zoomCamera(1.26)} title="縮小">
            <ZoomOut size={15} />
          </button>
        </div>
      </div>
    </div>
  );
}
