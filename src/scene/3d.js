/**
 * lunar-power / src/scene/3d.js
 * C1: 月球南极 3D 场景 (Three.js)
 *
 * 设计纪律：
 *  - 物体尺寸从 parameters.json 读取。
 *  - 地形：Hermes 提供高程数据前用平面近似，预留 loadTerrain(data) 接口。
 *  - 单一平行光（太阳），无大气，硬阴影，黑色天空。
 *  - 仪表：欧洲精密仪器风格表盘 (DOM overlay)。
 *  - 字体：本地文件，不加载在线字体。
 *  - 场景和 B 系列仿真共用同一份状态（通过 updateFromState()）。
 */

let scene, camera, renderer, sunLight;
let terrainMesh, objects = {};
let gauges = {};

/** Initialize the Three.js scene (call once from HTML). */
export function initScene(containerId, parameters) {
  const container = document.getElementById(containerId);
  if (!container) return;

  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x000000);

  camera = new THREE.PerspectiveCamera(50, container.clientWidth / container.clientHeight, 0.1, 2000);
  camera.position.set(30, 25, 30);
  camera.lookAt(0, 0, 0);

  renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.BasicShadowMap;
  container.appendChild(renderer.domElement);

  // Single directional light (sun) — no atmosphere
  sunLight = new THREE.DirectionalLight(0xffffff, 1.0);
  sunLight.position.set(50, 30, 20);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.width = 2048;
  sunLight.shadow.mapSize.height = 2048;
  scene.add(sunLight);

  // Very dim ambient (moon has no atmosphere)
  scene.add(new THREE.AmbientLight(0x111122, 0.05));

  createTerrain(parameters);
  placeObjects(parameters);
  createGauges(container);
  setupOrbitControls(renderer, camera, container);
  animate();
}

/* ===== Terrain ===== */
function createTerrain(parameters) {
  const size = 100;
  const segments = 50;
  const geometry = new THREE.PlaneGeometry(size, size, segments, segments);
  geometry.rotateX(-Math.PI / 2);
  const material = new THREE.MeshStandardMaterial({
    color: 0x8a8a7e, roughness: 0.95, metalness: 0.0, flatShading: true,
  });
  terrainMesh = new THREE.Mesh(geometry, material);
  terrainMesh.receiveShadow = true;
  scene.add(terrainMesh);
}

/** Load elevation data from Hermes (called later when available). */
export function loadTerrain(elevationData) {
  if (!terrainMesh) return;
  const positions = terrainMesh.geometry.attributes.position;
  for (let i = 0; i < positions.count; i++) {
    const x = positions.getX(i);
    const z = positions.getZ(i);
    let height = 0;
    if (elevationData && elevationData.length > 0) {
      for (const ep of elevationData) {
        const dx = x - ep.x, dz = z - ep.z;
        if (dx * dx + dz * dz < (ep.r || 1) ** 2) {
          height = ep.h ?? ep.height ?? height;
          break;
        }
      }
    }
    positions.setY(i, height);
  }
  terrainMesh.geometry.attributes.position.needsUpdate = true;
  terrainMesh.geometry.computeVertexNormals();
}

/* ===== Helpers ===== */
function getParam(parameters, id) {
  if (!parameters || !parameters.params) return null;
  const found = parameters.params.find(p => p.id === id);
  return found ? found.typical : null;
}

/** Place all scene objects with sizes from parameters.json. */
function placeObjects(parameters) {
  const habDiam = getParam(parameters, 'habitat_diameter') || 6;
  const habH = getParam(parameters, 'habitat_height') || 3.5;
  const reactDiam = getParam(parameters, 'reactor_core_diameter') || 1.2;
  const sunAngleDeg = getParam(parameters, 'sun_angle_shackleton') || 23;

  const habMat = new THREE.MeshStandardMaterial({ color: 0xcccccc, roughness: 0.6 });
  const reactMat = new THREE.MeshStandardMaterial({ color: 0x555566, roughness: 0.5, metalness: 0.7 });
  const solarMat = new THREE.MeshStandardMaterial({ color: 0x1a237e, roughness: 0.3, metalness: 0.8 });
  const landerMat = new THREE.MeshStandardMaterial({ color: 0xddcc99, roughness: 0.7 });

  // Habitat (cylinder)
  const habGeo = new THREE.CylinderGeometry(habDiam / 2, habDiam / 2, habH, 16);
  const habitat = new THREE.Mesh(habGeo, habMat);
  habitat.position.set(-8, habH / 2, -5);
  habitat.castShadow = true;
  habitat.receiveShadow = true;
  scene.add(habitat);
  objects.habitat = habitat;

  // Reactor (cylinder) + radiators
  const reactGeo = new THREE.CylinderGeometry(reactDiam / 2, reactDiam / 2, 3, 8);
  const reactor = new THREE.Mesh(reactGeo, reactMat);
  reactor.position.set(0, 1.5, -8);
  reactor.castShadow = true;
  scene.add(reactor);
  objects.reactor = reactor;

  const radLen = getParam(parameters, 'radiator_panel_length') || 3;
  const radWid = getParam(parameters, 'radiator_panel_width') || 1.5;
  for (let i = 0; i < 2; i++) {
    const pGeo = new THREE.BoxGeometry(radLen, 0.05, radWid);
    const panelMat = new THREE.MeshStandardMaterial({ color: 0xeeeeee, roughness: 0.4, metalness: 0.9 });
    const panel = new THREE.Mesh(pGeo, panelMat);
    panel.position.set(3 + i * 2, 4, -8);
    panel.castShadow = true;
    scene.add(panel);
  }

  // Solar array panels (tilted for low sun angle)
  const pLen = getParam(parameters, 'solar_array_panel_length') || 2.5;
  const pWid = getParam(parameters, 'solar_array_panel_width') || 1.2;
  const sunAngleRad = sunAngleDeg * Math.PI / 180;
  for (let i = 0; i < 6; i++) {
    const pGeo = new THREE.BoxGeometry(pLen, 0.05, pWid);
    const panel = new THREE.Mesh(pGeo, solarMat);
    panel.position.set(8 + (i % 3) * 2.5, 0.6, -10 + Math.floor(i / 3) * 2.5);
    panel.rotation.x = -sunAngleRad - 0.1;
    panel.castShadow = true;
    scene.add(panel);
  }

  // Lander (cylinder + legs)
  const landerDiam = getParam(parameters, 'lander_diameter') || 5;
  const landerH = getParam(parameters, 'lander_height') || 8;
  const lGeo = new THREE.CylinderGeometry(landerDiam / 2, landerDiam / 2, landerH * 0.4, 16);
  const landerBody = new THREE.Mesh(lGeo, landerMat);
  landerBody.position.set(14, landerH * 0.2, -3);
  landerBody.castShadow = true;
  scene.add(landerBody);

  for (let i = 0; i < 4; i++) {
    const legGeo = new THREE.CylinderGeometry(0.05, 0.15, landerH * 0.6, 4);
    const legMat = new THREE.MeshStandardMaterial({ color: 0x888877 });
    const leg = new THREE.Mesh(legGeo, legMat);
    const a = (i / 4) * Math.PI * 2;
    leg.position.set(14 + Math.cos(a) * landerDiam / 2, -landerH * 0.3, -3 + Math.sin(a) * landerDiam / 2);
    scene.add(leg);
  }

  // Rover (box)
  const roverL = getParam(parameters, 'rover_length') || 4;
  const roverW = getParam(parameters, 'rover_width') || 2.5;
  const roverH = getParam(parameters, 'rover_height') || 2;
  const roverGeo = new THREE.BoxGeometry(roverL, roverH * 0.4, roverW);
  const roverMat = new THREE.MeshStandardMaterial({ color: 0xaa9966, roughness: 0.8 });
  const rover = new THREE.Mesh(roverGeo, roverMat);
  rover.position.set(-3, roverH * 0.2, 5);
  rover.castShadow = true;
  scene.add(rover);
  objects.rover = rover;

  // Grid helper (subtle scale reference)
  scene.add(new THREE.GridHelper(60, 30, 0x333333, 0x222222).translateY(0.01));
}

/* ===== Gauges (European precision style, DOM overlay) ===== */
function createGauges(container) {
  const gc = document.createElement('div');
  gc.style.cssText = 'position:absolute;top:12px;left:12px;display:flex;gap:16px;z-index:10;';

  for (const [key, label] of [['load','负荷'],['soc','SOC'],['supply','供电']]) {
    const g = document.createElement('div');
    g.style.cssText = `width:90px;height:90px;border-radius:50%;border:2px solid #444;background:#0a0a10;
      display:flex;align-items:center;justify-content:center;font-family:ui-monospace,monospace;
      font-size:10px;color:#aaa;text-align:center;position:relative;`;

    const tick = document.createElement('div');
    tick.style.cssText = 'position:absolute;top:-5px;left:50%;transform:translateX(-50%);width:4px;height:8px;
      background:#6ee7a8;border-radius:1px;';
    g.appendChild(tick);

    const needle = document.createElement('div');
    needle.className = 'gauge-needle';
    needle.style.cssText = 'position:absolute;width:2px;height:35px;background:#ff6b6b;top:18px;left:calc(50% - 1px);
      transform-origin:bottom center;transition:transform 0.3s ease;';
    g.appendChild(needle);

    const val = document.createElement('div');
    val.style.cssText = 'position:absolute;font-size:12px;color:#e8ecf4;margin-top:20px;font-weight:bold;';
    val.textContent = '0';
    g.appendChild(val);

    const lbl = document.createElement('div');
    lbl.style.cssText = 'font-size:9px;color:#666;text-align:center;margin-top:30px;';
    lbl.textContent = label;
    g.appendChild(lbl);

    gc.appendChild(g);
    gauges[key] = { needle, val };
  }

  container.style.position = 'relative';
  container.appendChild(gc);
}

export function updateGauges(result) {
  if (!gauges.load) return;

  const loadKW = Math.max(...(result.load || [0]));
  gauges.load.needle.style.transform = `rotate(${Math.min(loadKW / 15, 1) * -135}deg)`;
  gauges.load.val.textContent = loadKW.toFixed(1) + ' kW';

  const soc = result.batterySOC && result.batterySOC.length > 0
    ? result.batterySOC[result.batterySOC.length - 1] : (result.minSOC ?? 0);
  gauges.soc.needle.style.transform = `${soc * -135}deg`;
  gauges.soc.val.textContent = (soc * 100).toFixed(0) + '%';

  const supplyKWh = result.supply ? result.supply.reduce((a, b) => a + b, 0) : 0;
  gauges.supply.needle.style.transform = `${Math.min(supplyKWh / 500, 1) * -135}deg`;
  gauges.supply.val.textContent = supplyKWh.toFixed(0) + ' kWh';
}

export function updateSunDirection(hourOfDay, illuminationFraction) {
  const baseAngle = illuminationFraction * Math.PI;
  sunLight.position.set(Math.cos(baseAngle) * 50, Math.sin(baseAngle) * 30 + 10, Math.sin(baseAngle) * 20);
}

function setupOrbitControls(renderer, camera, container) {
  let dragging = false, px = 0, py = 0;
  let rotY = 0, rotX = 0.4;
  const radius = () => camera.position.length();

  const updateCam = () => {
    const r = radius();
    camera.position.x = r * Math.sin(rotY) * Math.cos(rotX);
    camera.position.y = r * Math.sin(rotX);
    camera.position.z = r * Math.cos(rotY) * Math.cos(rotX);
    camera.lookAt(0, 0, 0);
  };

  container.addEventListener('mousedown', e => { dragging = true; px = e.clientX; py = e.clientY; });
  container.addEventListener('mouseup', () => { dragging = false; });
  container.addEventListener('mousemove', e => {
    if (!dragging) return;
    rotY += (e.clientX - px) * 0.005;
    rotX = Math.max(-Math.PI / 3, Math.min(Math.PI / 6, rotX + (e.clientY - py) * 0.005));
    updateCam();
    px = e.clientX; py = e.clientY;
  });

  container.addEventListener('touchstart', e => { if (e.touches.length === 1) { dragging = true; px = e.touches[0].clientX; py = e.touches[0].clientY; } });
  container.addEventListener('touchend', () => { dragging = false; });
  container.addEventListener('touchmove', e => {
    if (!dragging || e.touches.length !== 1) return;
    rotY += (e.touches[0].clientX - px) * 0.005;
    rotX = Math.max(-Math.PI / 3, Math.min(Math.PI / 6, rotX + (e.touches[0].clientY - py) * 0.005));
    updateCam();
    px = e.touches[0].clientX; py = e.touches[0].clientY;
  });

  container.addEventListener('wheel', e => {
    const r = radius() + e.deltaY * -0.05;
    camera.position.set(r * Math.sin(rotY) * Math.cos(rotX), r * Math.sin(rotX), r * Math.cos(rotY) * Math.cos(rotX));
    camera.lookAt(0, 0, 0);
  });
}

function animate() { requestAnimationFrame(animate); renderer.render(scene, camera); }

export function resizeScene(containerId) {
  if (!renderer || !camera) return;
  const c = document.getElementById(containerId);
  if (!c) return;
  camera.aspect = c.clientWidth / c.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(c.clientWidth, c.clientHeight);
}
