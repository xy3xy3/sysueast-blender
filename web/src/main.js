import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Sky } from 'three/addons/objects/Sky.js';
import { MeshoptDecoder } from 'meshoptimizer';

// ---------- Lighting moods matching src/shading.py ----------
const MOODS = {
  day: {
    azimuthDeg: -34,
    elevationDeg: 40,
    sunColor: 0xfff3de,
    sunIntensity: 3.1,
    hemiSky: 0xbad9f7,
    hemiGround: 0x625a4c,
    hemiIntensity: 1.05,
    fogColor: 0xbcd4eb,
    fogDensity: 0.00016,
    exposure: 1.05,
    turbidity: 3.2,
    rayleigh: 1.5,
  },
  spring: {
    azimuthDeg: 27,
    elevationDeg: 32,
    sunColor: 0xffe4bd,
    sunIntensity: 3.2,
    hemiSky: 0xc9def5,
    hemiGround: 0x6b5c49,
    hemiIntensity: 0.95,
    fogColor: 0xc8d8e6,
    fogDensity: 0.00018,
    exposure: 1.04,
    turbidity: 4.5,
    rayleigh: 1.8,
  },
  gold: {
    azimuthDeg: 167,
    elevationDeg: 14,
    sunColor: 0xffa65c,
    sunIntensity: 3.4,
    hemiSky: 0x9eb2cc,
    hemiGround: 0x5c4334,
    hemiIntensity: 0.72,
    fogColor: 0xd9a782,
    fogDensity: 0.00022,
    exposure: 0.98,
    turbidity: 8.5,
    rayleigh: 2.6,
  },
};

// ---------- Renderer & Scene ----------
const canvas = document.getElementById('viewport');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  logarithmicDepthBuffer: true,
  powerPreference: 'high-performance',
});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = MOODS.day.exposure;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.8, 22000);
camera.position.set(220, 145, -360);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 4;
controls.maxDistance = 4200;
controls.target.set(0, 15, 0);
controls.update();

// ---------- Sky, Lights & Environment ----------
const sky = new Sky();
sky.scale.setScalar(22000);
scene.add(sky);

const sunLight = new THREE.DirectionalLight(0xffffff, 3.0);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.near = 50;
sunLight.shadow.camera.far = 3600;
const d = 820;
sunLight.shadow.camera.left = -d;
sunLight.shadow.camera.right = d;
sunLight.shadow.camera.top = d;
sunLight.shadow.camera.bottom = -d;
sunLight.shadow.bias = -0.0012;
sunLight.shadow.normalBias = 0.65;
scene.add(sunLight);
scene.add(sunLight.target);

const hemiLight = new THREE.HemisphereLight(0xbad9f7, 0x625a4c, 1.0);
scene.add(hemiLight);

const pmrem = new THREE.PMREMGenerator(renderer);
let envRT = null;
let fogEnabled = true;
let currentMood = 'day';

function applyMood(key) {
  const m = MOODS[key] || MOODS.day;
  currentMood = key;

  const az = THREE.MathUtils.degToRad(m.azimuthDeg);
  const el = THREE.MathUtils.degToRad(m.elevationDeg);
  // Blender azimuth/elevation converted to Three.js Y-up
  const sunDir = new THREE.Vector3(
    Math.cos(az) * Math.cos(el),
    Math.sin(el),
    -Math.sin(az) * Math.cos(el),
  ).normalize();

  const uniforms = sky.material.uniforms;
  uniforms['turbidity'].value = m.turbidity;
  uniforms['rayleigh'].value = m.rayleigh;
  uniforms['mieCoefficient'].value = 0.005;
  uniforms['mieDirectionalG'].value = 0.82;
  uniforms['sunPosition'].value.copy(sunDir);

  sunLight.position.copy(sunDir).multiplyScalar(1500);
  sunLight.color.setHex(m.sunColor);
  sunLight.intensity = m.sunIntensity;

  hemiLight.color.setHex(m.hemiSky);
  hemiLight.groundColor.setHex(m.hemiGround);
  hemiLight.intensity = m.hemiIntensity;

  renderer.toneMappingExposure = m.exposure;
  scene.fog = fogEnabled ? new THREE.FogExp2(m.fogColor, m.fogDensity) : null;

  // Bake procedural sky into PMREM environment map for glass & water reflections
  const envScene = new THREE.Scene();
  const envSky = new Sky();
  envSky.scale.setScalar(100);
  envSky.material.uniforms['turbidity'].value = m.turbidity;
  envSky.material.uniforms['rayleigh'].value = m.rayleigh;
  envSky.material.uniforms['mieCoefficient'].value = 0.005;
  envSky.material.uniforms['mieDirectionalG'].value = 0.82;
  envSky.material.uniforms['sunPosition'].value.copy(sunDir);
  envScene.add(envSky);

  if (envRT) envRT.dispose();
  envRT = pmrem.fromScene(envScene, 0.04);
  scene.environment = envRT.texture;
  scene.environmentIntensity = 0.7;
  envSky.geometry.dispose();
  envSky.material.dispose();
}

applyMood('day');

// ---------- Scene Layer Groups ----------
const layers = {
  core: new THREE.Group(),
  outer: new THREE.Group(),
  roadside_trees: new THREE.Group(),
  woodland_trees: new THREE.Group(),
  garden: new THREE.Group(),
  vehicles: new THREE.Group(),
  details: new THREE.Group(),
};
for (const [k, g] of Object.entries(layers)) {
  g.name = `layer_${k}`;
  scene.add(g);
}

const CAT_TO_LAYER = {
  roadside_trees: 'roadside_trees',
  woodland_trees: 'woodland_trees',
  garden: 'garden',
  traffic: 'vehicles',
  bikes: 'vehicles',
  lights: 'details',
  people: 'details',
  other: 'details',
};

// ---------- Loading Helpers ----------
const loadingBar = document.getElementById('loading-bar');
const loadingText = document.getElementById('loading-text');
const loadingFill = document.getElementById('loading-fill');

function setProgress(pct, text) {
  loadingFill.style.width = `${Math.max(4, Math.min(100, pct))}%`;
  if (text) loadingText.textContent = text;
  if (pct >= 100) {
    setTimeout(() => loadingBar.classList.add('done'), 500);
  }
}

const gltfLoader = new GLTFLoader();

function configureStaticGroup(root, castShadows = true) {
  root.traverse((obj) => {
    if (!obj.isMesh) return;
    obj.castShadow = castShadows;
    obj.receiveShadow = true;
    const mat = obj.material;
    if (mat && mat.isMeshStandardMaterial) {
      // Enhance water & glass slightly for crisp reflections
      if (mat.name.includes('river') || mat.name.includes('pond')) {
        mat.roughness = Math.min(mat.roughness, 0.16);
        mat.metalness = Math.max(mat.metalness, 0.35);
      }
      if (mat.name.includes('glass')) {
        mat.roughness = Math.min(mat.roughness, 0.18);
        mat.metalness = Math.max(mat.metalness, 0.45);
      }
    }
  });
}

// ---------- Camera Presets & Smooth Fly-To ----------
let allShots = [];
let activeShotId = null;
let flyAnim = null;
let tourActive = false;
let tourIndex = 0;
let tourTimer = 0;

function flyToShot(shot, durationSec = 1.4, useEnd = false) {
  const s = useEnd ? shot.end : shot.mid;
  activeShotId = shot.id;
  document.querySelectorAll('.shot-btn').forEach((b) => {
    b.classList.toggle('active', b.dataset.id === shot.id);
  });

  flyAnim = {
    t: 0,
    dur: Math.max(0.25, durationSec),
    fromPos: camera.position.clone(),
    toPos: new THREE.Vector3(...s.pos),
    fromTgt: controls.target.clone(),
    toTgt: new THREE.Vector3(...s.target),
    fromFov: camera.fov,
    toFov: s.fov || 40,
  };
}

function jumpToShot(shot) {
  const s = shot.mid;
  activeShotId = shot.id;
  camera.position.set(...s.pos);
  controls.target.set(...s.target);
  camera.fov = s.fov || 40;
  camera.updateProjectionMatrix();
  controls.update();
  document.querySelectorAll('.shot-btn').forEach((b) => {
    b.classList.toggle('active', b.dataset.id === shot.id);
  });
}

function buildShotUI(shots) {
  const overviewEl = document.getElementById('shots-overview');
  const filmEl = document.getElementById('shots-film');
  overviewEl.innerHTML = '';
  filmEl.innerHTML = '';

  for (const shot of shots) {
    const btn = document.createElement('button');
    btn.className = 'shot-btn';
    btn.dataset.id = shot.id;
    if (shot.group === 'overview') {
      btn.innerHTML = `<span class="shot-name">${shot.name}</span>`;
      overviewEl.appendChild(btn);
    } else {
      btn.innerHTML = `<span class="shot-num">${String(shot.index).padStart(2, '0')}</span><span class="shot-name">${shot.name}</span>`;
      filmEl.appendChild(btn);
    }
    btn.addEventListener('click', () => {
      stopTour();
      flyToShot(shot, 1.35);
    });
  }
}

function stopTour() {
  tourActive = false;
  document.getElementById('btn-tour').classList.remove('active');
}

function startTour() {
  const filmShots = allShots.filter((s) => s.group === 'film');
  if (!filmShots.length) return;
  tourActive = true;
  document.getElementById('btn-tour').classList.add('active');
  const curIdx = filmShots.findIndex((s) => s.id === activeShotId);
  tourIndex = curIdx >= 0 ? curIdx : 0;
  tourTimer = 0;
  flyToShot(filmShots[tourIndex], 1.8);
}

// ---------- Progressive Asset Loading ----------
async function loadCampus() {
  try {
    await MeshoptDecoder.ready;
    gltfLoader.setMeshoptDecoder(MeshoptDecoder);

    setProgress(10, '加载镜头配置…');
    const camRes = await fetch('./models/cameras.json');
    const camData = await camRes.json();
    allShots = camData.shots || [];
    buildShotUI(allShots);

    // Start at Shot 07 (图书馆) or overview for an immediate iconic view
    const initial =
      allShots.find((s) => s.id === 'shot_07') ||
      allShots.find((s) => s.group === 'overview') ||
      allShots[0];
    if (initial) jumpToShot(initial);

    // 1. Load core campus first so user can explore immediately
    setProgress(25, '加载核心校区建筑与中轴线…');
    const coreGltf = await gltfLoader.loadAsync('./models/campus_core.glb');
    configureStaticGroup(coreGltf.scene, true);
    layers.core.add(coreGltf.scene);
    setProgress(58, '加载宿舍区、珠江与 4 万棵植被…');

    // 2. Load outer campus & instanced props in parallel
    const [outerGltf, protoGltf, instManifest, instBinBuf] = await Promise.all([
      gltfLoader.loadAsync('./models/campus_outer.glb'),
      gltfLoader.loadAsync('./models/props_prototypes.glb'),
      fetch('./models/instances.json').then((r) => r.json()),
      fetch('./models/instances.bin').then((r) => r.arrayBuffer()),
    ]);

    configureStaticGroup(outerGltf.scene, false);
    layers.outer.add(outerGltf.scene);
    setProgress(86, '装配 40,957 个植被与校园实例…');

    // Index prototypes by node name (p_000 .. p_098)
    protoGltf.scene.updateMatrixWorld(true);
    const protoNodes = new Map();
    protoGltf.scene.children.forEach((child) => {
      protoNodes.set(child.name, child);
    });

    const floats = new Float32Array(instBinBuf);
    const mat4 = new THREE.Matrix4();

    for (const grp of instManifest.groups) {
      const protoNode = protoNodes.get(grp.protoId);
      if (!protoNode) continue;

      const targetLayerName = CAT_TO_LAYER[grp.category] || 'details';
      const targetLayer = layers[targetLayerName];
      const castShadow = grp.category === 'roadside_trees' || grp.category === 'traffic';

      // Collect all mesh primitives inside this prototype
      const meshPrims = [];
      if (protoNode.isMesh) {
        meshPrims.push(protoNode);
      } else {
        protoNode.traverse((c) => {
          if (c.isMesh) meshPrims.push(c);
        });
      }

      for (const prim of meshPrims) {
        const im = new THREE.InstancedMesh(prim.geometry, prim.material, grp.count);
        im.name = grp.protoName;
        im.castShadow = castShadow;
        im.receiveShadow = true;
        im.frustumCulled = false;

        const primLocal = prim.matrixWorld;
        let off = grp.floatOffset;
        for (let i = 0; i < grp.count; i++, off += 12) {
          mat4.set(
            floats[off], floats[off + 1], floats[off + 2], floats[off + 3],
            floats[off + 4], floats[off + 5], floats[off + 6], floats[off + 7],
            floats[off + 8], floats[off + 9], floats[off + 10], floats[off + 11],
            0, 0, 0, 1,
          );
          mat4.multiply(primLocal);
          im.setMatrixAt(i, mat4);
        }
        im.instanceMatrix.needsUpdate = true;
        targetLayer.add(im);
      }
    }

    setProgress(100, '加载完成');
  } catch (err) {
    console.error('[CampusViewer] Load error:', err);
    loadingText.textContent = `加载出错：${err.message}`;
  }
}

// ---------- Building Click Picker ----------
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
let downPos = { x: 0, y: 0 };
const pickedInfo = document.getElementById('picked-info');

canvas.addEventListener('pointerdown', (e) => {
  downPos = { x: e.clientX, y: e.clientY };
  if (flyAnim) flyAnim = null;
  if (tourActive) stopTour();
});

canvas.addEventListener('pointerup', (e) => {
  const dx = e.clientX - downPos.x;
  const dy = e.clientY - downPos.y;
  if (dx * dx + dy * dy > 25) return; // dragged, not clicked

  pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
  pointer.y = -(e.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);

  const hits = raycaster.intersectObjects([layers.core, layers.outer], true);
  if (hits.length > 0) {
    let node = hits[0].object;
    let label = node.name;
    while ((!label || label.startsWith('mesh_') || label.includes('_primitive')) && node.parent) {
      node = node.parent;
      if (node.name && !node.name.startsWith('layer_') && node.name !== 'Scene') {
        label = node.name;
      }
    }
    if (label) {
      pickedInfo.textContent = label.replace(/_\d+$/, '');
      pickedInfo.classList.remove('hidden');
    }
  } else {
    pickedInfo.classList.add('hidden');
  }
});

// ---------- WASD Keyboard Fly Controls ----------
const keys = new Set();
window.addEventListener('keydown', (e) => {
  if (['INPUT', 'TEXTAREA'].includes(document.activeElement?.tagName)) return;
  keys.add(e.code);
  if (['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyQ', 'KeyE'].includes(e.code)) {
    flyAnim = null;
    stopTour();
  }
});
window.addEventListener('keyup', (e) => keys.delete(e.code));

const moveFwd = new THREE.Vector3();
const moveRight = new THREE.Vector3();
const moveDelta = new THREE.Vector3();

function updateKeyboardMove(dt) {
  if (!keys.size) return;
  const speed = (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 160 : 55) * dt;
  camera.getWorldDirection(moveFwd);
  moveRight.crossVectors(moveFwd, camera.up).normalize();
  moveDelta.set(0, 0, 0);

  if (keys.has('KeyW') || keys.has('ArrowUp')) moveDelta.addScaledVector(moveFwd, speed);
  if (keys.has('KeyS') || keys.has('ArrowDown')) moveDelta.addScaledVector(moveFwd, -speed);
  if (keys.has('KeyD') || keys.has('ArrowRight')) moveDelta.addScaledVector(moveRight, speed);
  if (keys.has('KeyA') || keys.has('ArrowLeft')) moveDelta.addScaledVector(moveRight, -speed);
  if (keys.has('KeyE')) moveDelta.y += speed;
  if (keys.has('KeyQ')) moveDelta.y -= speed;

  if (moveDelta.lengthSq() > 0) {
    camera.position.add(moveDelta);
    controls.target.add(moveDelta);
  }
}

// ---------- UI Wiring ----------
document.getElementById('btn-toggle-panel').addEventListener('click', () => {
  document.getElementById('panel').classList.toggle('collapsed');
});

document.getElementById('btn-tour').addEventListener('click', () => {
  if (tourActive) stopTour();
  else startTour();
});

document.querySelectorAll('.tab-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach((c) => c.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
  });
});

document.querySelectorAll('.mood-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.mood-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    applyMood(btn.dataset.mood);
  });
});

document.getElementById('opt-shadows').addEventListener('change', (e) => {
  renderer.shadowMap.enabled = e.target.checked;
  sunLight.castShadow = e.target.checked;
});

document.getElementById('opt-fog').addEventListener('change', (e) => {
  fogEnabled = e.target.checked;
  const m = MOODS[currentMood];
  scene.fog = fogEnabled ? new THREE.FogExp2(m.fogColor, m.fogDensity) : null;
});

document.getElementById('opt-hidpi').addEventListener('change', (e) => {
  renderer.setPixelRatio(e.target.checked ? Math.min(window.devicePixelRatio, 2) : 1);
});

document.querySelectorAll('#layer-toggles input[data-layer]').forEach((cb) => {
  cb.addEventListener('change', (e) => {
    const g = layers[e.target.dataset.layer];
    if (g) g.visible = e.target.checked;
  });
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- Render Loop & Stats ----------
const statFps = document.getElementById('stat-fps');
const statTris = document.getElementById('stat-tris');
const statCalls = document.getElementById('stat-calls');

let lastTime = performance.now();
let frames = 0;
let fpsAccum = 0;

function animate(now) {
  requestAnimationFrame(animate);
  const dt = Math.min(0.05, (now - lastTime) / 1000);
  lastTime = now;

  if (flyAnim) {
    flyAnim.t += dt;
    const u = Math.min(1, flyAnim.t / flyAnim.dur);
    // Smooth cubic ease-in-out
    const k = u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
    camera.position.lerpVectors(flyAnim.fromPos, flyAnim.toPos, k);
    controls.target.lerpVectors(flyAnim.fromTgt, flyAnim.toTgt, k);
    camera.fov = THREE.MathUtils.lerp(flyAnim.fromFov, flyAnim.toFov, k);
    camera.updateProjectionMatrix();
    if (u >= 1) flyAnim = null;
  } else if (tourActive) {
    tourTimer += dt;
    const filmShots = allShots.filter((s) => s.group === 'film');
    if (filmShots.length && tourTimer >= 4.2) {
      tourTimer = 0;
      tourIndex = (tourIndex + 1) % filmShots.length;
      flyToShot(filmShots[tourIndex], 1.8);
    }
  }

  updateKeyboardMove(dt);
  controls.update();
  renderer.render(scene, camera);

  frames++;
  fpsAccum += dt;
  if (fpsAccum >= 0.5) {
    const fps = Math.round(frames / fpsAccum);
    statFps.textContent = `${fps} FPS`;
    statTris.textContent = `${(renderer.info.render.triangles / 1e6).toFixed(2)} M tris`;
    statCalls.textContent = `${renderer.info.render.calls} calls`;
    frames = 0;
    fpsAccum = 0;
  }
}

requestAnimationFrame(animate);
loadCampus();
