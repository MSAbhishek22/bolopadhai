/* BoloPadhai first-load hero: a Three.js sound-wave over an open book.
   Guarded no-op: if Three.js fails to load, WebGL is unavailable, or the
   canvas is missing, the static hero copy stays and nothing breaks.
   Reduced-motion renders one still frame; animation pauses off-screen. */
(function () {
  "use strict";
  function init() {
    var canvas = document.getElementById("waveCanvas");
    if (!canvas || typeof window.THREE === "undefined") return;
    var renderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true });
    } catch (e) { canvas.style.display = "none"; return; }
    if (!renderer || !renderer.getContext()) { canvas.style.display = "none"; return; }

    var scene = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(45, 2, 0.1, 100);
    camera.position.set(0, 1.6, 7);

    scene.add(new THREE.AmbientLight(0xffffff, 0.7));
    var key = new THREE.DirectionalLight(0xfbbf24, 1.2);
    key.position.set(3, 5, 4);
    scene.add(key);

    /* Open book: two pages leaning away from a centre spine. */
    var book = new THREE.Group();
    var pageMat = new THREE.MeshStandardMaterial({ color: 0xfde68a, roughness: 0.85, side: THREE.DoubleSide });
    var geo = new THREE.PlaneGeometry(2.2, 1.5, 1, 1);
    var left = new THREE.Mesh(geo, pageMat);
    left.position.x = -1.05; left.rotation.y = 0.5; left.rotation.x = -0.9;
    var right = new THREE.Mesh(geo, pageMat);
    right.position.x = 1.05; right.rotation.y = -0.5; right.rotation.x = -0.9;
    book.add(left); book.add(right);
    book.position.y = -1.15;
    scene.add(book);

    /* Sound-wave bars rising from the book. */
    var bars = new THREE.Group();
    var barMat = new THREE.MeshStandardMaterial({ color: 0x22c55e, roughness: 0.4 });
    var barGeo = new THREE.BoxGeometry(0.16, 1, 0.16);
    var N = 36, meshes = [];
    for (var i = 0; i < N; i++) {
      var m = new THREE.Mesh(barGeo, barMat);
      m.position.x = (i - (N - 1) / 2) * 0.22;
      m.position.y = 0.1;
      bars.add(m); meshes.push(m);
    }
    scene.add(bars);

    function resize() {
      var w = canvas.clientWidth || 640, h = canvas.clientHeight || 260;
      renderer.setSize(w, h, false);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      camera.aspect = w / h; camera.updateProjectionMatrix();
    }
    resize();
    window.addEventListener("resize", resize);

    var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var visible = true, raf = 0;
    function frame(t) {
      var time = (t || 0) * 0.001;
      for (var i = 0; i < N; i++) {
        var s = 0.35 + Math.abs(Math.sin(time * 2 + i * 0.45)) * 1.5;
        meshes[i].scale.y = s;
        meshes[i].position.y = 0.1 + s / 2;
      }
      book.rotation.y = Math.sin(time * 0.4) * 0.12;
      renderer.render(scene, camera);
      if (!reduced && visible && !document.hidden) raf = requestAnimationFrame(frame);
    }
    frame(0);
    if (!reduced && "IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        var was = visible;
        visible = entries[0].isIntersecting;
        if (visible && !was) raf = requestAnimationFrame(frame);
        else if (!visible && raf) cancelAnimationFrame(raf);
      }).observe(canvas);
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
