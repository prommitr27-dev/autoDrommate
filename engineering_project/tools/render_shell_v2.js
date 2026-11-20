// Render shell concept scenes with three.js in headless Chromium.
// node tools/render_shell_v2.js scene.json out_dir   (needs: npm i three@0.160.0 in NODE_PATH or cwd)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const threePath = path.join(process.cwd(), 'node_modules/three/build/three.min.js');
const [scenePath, outDir] = process.argv.slice(2);
const scene = JSON.parse(fs.readFileSync(scenePath, 'utf8'));
const W = 1000, H = 760;
const views = { front: [330, 210, 380], rear: [-330, 230, -380], side: [520, 90, 0] };

(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.setContent('<html><body style="margin:0;background:#fff"></body></html>');
  await p.addScriptTag({ path: threePath });
  for (const m of scene) {
    for (const [vname, cam] of Object.entries(views)) {
      const data = await p.evaluate(({ m, cam, W, H }) => {
        document.body.innerHTML = '';
        const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
        r.setSize(W, H); r.setPixelRatio(1);
        r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
        r.outputColorSpace = THREE.SRGBColorSpace;
        document.body.appendChild(r.domElement);
        const s = new THREE.Scene();
        s.background = new THREE.Color(0xeef1f5);
        s.add(new THREE.HemisphereLight(0xffffff, 0x8a8f99, 1.6));
        const d = new THREE.DirectionalLight(0xffffff, 2.2);
        d.position.set(220, 420, 260); d.castShadow = true;
        d.shadow.mapSize.set(2048, 2048);
        Object.assign(d.shadow.camera, { left: -300, right: 300, top: 300, bottom: -300, near: 10, far: 1200 });
        s.add(d);
        const fill = new THREE.DirectionalLight(0xdfe8ff, 0.7); fill.position.set(-300, 200, -200); s.add(fill);
        const g = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.ShadowMaterial({ opacity: 0.22 }));
        g.rotation.x = -Math.PI / 2; g.receiveShadow = true; s.add(g);
        for (const part of m.parts) {
          const geo = new THREE.BufferGeometry();
          geo.setAttribute('position', new THREE.Float32BufferAttribute(part.p, 3));
          geo.computeVertexNormals();
          const c = new THREE.Color(part.c[0], part.c[1], part.c[2]);
          const lum = part.c[0] + part.c[1] + part.c[2];
          const mat = new THREE.MeshStandardMaterial({ color: c, roughness: lum > 2.4 ? 0.45 : 0.6, metalness: 0.05,
            emissive: (part.c[0] > 0.7 && part.c[2] > 0.95 && part.c[1] > 0.85) ? c : 0x000000, flatShading: true,
            side: THREE.DoubleSide });
          const mesh = new THREE.Mesh(geo, mat); mesh.castShadow = true; mesh.receiveShadow = true; s.add(mesh);
          const e = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 28),
            new THREE.LineBasicMaterial({ color: lum > 2.4 ? 0x9aa3ad : 0x050506 }));
          s.add(e);
        }
        const camera = new THREE.PerspectiveCamera(30, W / H, 10, 3000);
        camera.position.set(cam[0], cam[1], cam[2]); camera.lookAt(0, 70, 0);
        r.render(s, camera);
        return r.domElement.toDataURL('image/png');
      }, { m, cam, W, H });
      const f = path.join(outDir, `shell_${m.name}_${vname}.png`);
      fs.writeFileSync(f, Buffer.from(data.split(',')[1], 'base64'));
      console.log(f);
    }
  }
  await b.close();
})();
