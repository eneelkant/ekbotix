/**
 * Ekbotix 3D speaking avatar — Three.js scene.
 * Prefers docs/assets/models/neelkant-avatar.glb; falls back to procedural bust.
 * Face identity comes from Neelkant's portrait texture (never a stock substitute).
 */
(function (global) {
  'use strict';

  const REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function resolveAsset(rel) {
    const script = document.currentScript;
    // Prefer data-base on mount
    const mount = document.getElementById('avatar-mount');
    const base = (mount && mount.dataset.assetBase) || '';
    return base + rel;
  }

  class AvatarScene {
    constructor(mount, options = {}) {
      this.mount = mount;
      this.options = options;
      this.ready = false;
      this.speaking = false;
      this.mouthOpen = 0;
      this.blink = 0;
      this.smile = 0;
      this._raf = 0;
      this._visible = true;
      this._clock = null;
      this._fallback = false;
      this.api = {
        setSpeaking: (v) => { this.speaking = !!v; },
        setMouth: (v) => { this.mouthOpen = Math.max(0, Math.min(1, v)); },
        setSmile: (v) => { this.smile = Math.max(0, Math.min(1, v)); },
        dispose: () => this.dispose(),
        isReady: () => this.ready,
        isFallback: () => this._fallback,
      };
    }

    async init() {
      const poster = this.mount.querySelector('[data-avatar-poster]');
      try {
        // Prefer import-map bare specifier; fall back to absolute unpkg URL.
        let THREE;
        try {
          THREE = await import('three');
        } catch (_) {
          THREE = await import('https://unpkg.com/three@0.170.0/build/three.module.js');
        }
        this.THREE = THREE;
        await this._buildScene(THREE);
        this.ready = true;
        this.mount.classList.add('is-ready');
        if (poster) poster.setAttribute('hidden', '');
        this._observe();
        this._loop();
        return this.api;
      } catch (err) {
        console.warn('[avatar] WebGL/Three failed — using 2D fallback', err);
        this._enableFallback(poster);
        return this.api;
      }
    }

    _enableFallback(poster) {
      this._fallback = true;
      this.ready = true;
      this.mount.classList.add('is-fallback', 'is-ready');
      if (poster) poster.removeAttribute('hidden');
      // CSS-driven mouth pulse while speaking
      this._fallbackTimer = setInterval(() => {
        if (!this.speaking) {
          this.mount.style.setProperty('--mouth', '0');
          return;
        }
        this.mount.style.setProperty('--mouth', String(0.25 + Math.random() * 0.7));
      }, 90);
    }

    async _buildScene(THREE) {
      const w = this.mount.clientWidth || 420;
      const h = this.mount.clientHeight || 520;
      this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
      this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      this.renderer.setSize(w, h, false);
      this.renderer.outputColorSpace = THREE.SRGBColorSpace;
      this.mount.appendChild(this.renderer.domElement);
      this.renderer.domElement.setAttribute('aria-hidden', 'true');

      this.scene = new THREE.Scene();
      this.camera = new THREE.PerspectiveCamera(30, w / h, 0.1, 50);
      this.camera.position.set(0.2, 1.35, 3.15);

      // Chiaroscuro lighting matching the portrait
      const key = new THREE.DirectionalLight(0xffffff, 2.1);
      key.position.set(1.4, 3.2, 2.2);
      const fill = new THREE.DirectionalLight(0xa0a8b0, 0.35);
      fill.position.set(-2, 0.5, 1);
      const rim = new THREE.DirectionalLight(0xffffff, 0.55);
      rim.position.set(-1, 2, -2);
      this.scene.add(new THREE.AmbientLight(0x606870, 0.35), key, fill, rim);

      this.root = new THREE.Group();
      this.scene.add(this.root);

      const base = this.mount.dataset.assetBase || '';
      const texLoader = new THREE.TextureLoader();
      const faceUrl = base + 'assets/images/profile/neelkant-face-texture.webp';
      const portraitUrl = base + 'assets/images/profile/neelkant-portrait.webp';

      let faceTex = null;
      try {
        faceTex = await texLoader.loadAsync(faceUrl);
        faceTex.colorSpace = THREE.SRGBColorSpace;
      } catch (_) {
        faceTex = await texLoader.loadAsync(portraitUrl);
        faceTex.colorSpace = THREE.SRGBColorSpace;
      }

      // Primary identity: full studio portrait (exact likeness — face, glasses, moustache, hand)
      let portraitTex = faceTex;
      try {
        portraitTex = await texLoader.loadAsync(portraitUrl);
        portraitTex.colorSpace = THREE.SRGBColorSpace;
      } catch (_) {
        portraitTex = faceTex;
      }
      this._addPortraitCard(THREE, portraitTex);

      // Optional GLB bust scaffold behind/beside the card
      let usedGlb = false;
      try {
        let GLTFLoader;
        try {
          ({ GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'));
        } catch (_) {
          ({ GLTFLoader } = await import('https://unpkg.com/three@0.170.0/examples/jsm/loaders/GLTFLoader.js'));
        }
        const loader = new GLTFLoader();
        const glb = await loader.loadAsync(base + 'assets/models/neelkant-avatar.glb');
        this.avatar = glb.scene;
        this.avatar.position.set(-0.55, -0.05, -0.35);
        this.avatar.scale.setScalar(0.72);
        this.avatar.traverse((obj) => {
          if (obj.isMesh) {
            if (obj.name === 'Head' || (obj.morphTargetInfluences && obj.morphTargetInfluences.length)) {
              this.head = obj;
              const mat = obj.material.clone();
              // Soft grey head — portrait card carries identity; avoid warped sphere UVs
              mat.map = null;
              mat.color = new THREE.Color(0x9a9a9a);
              mat.roughness = 0.7;
              mat.metalness = 0.02;
              mat.needsUpdate = true;
              obj.material = mat;
              if (!obj.morphTargetDictionary) {
                obj.morphTargetDictionary = { mouthOpen: 0, eyeBlink: 1, smile: 2 };
              }
            }
          }
        });
        if (!this.head) {
          this.avatar.traverse((obj) => { if (obj.isMesh && !this.head) this.head = obj; });
        }
        this.root.add(this.avatar);
        usedGlb = true;
      } catch (e) {
        console.info('[avatar] GLB unavailable, building procedural bust', e.message || e);
      }

      if (!usedGlb) {
        this._buildProcedural(THREE, faceTex);
      }

      this._onResize = () => {
        const nw = this.mount.clientWidth || 420;
        const nh = this.mount.clientHeight || 520;
        this.camera.aspect = nw / nh;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(nw, nh, false);
      };
      window.addEventListener('resize', this._onResize);
      this._clock = new THREE.Clock();
    }

    _buildProcedural(THREE, faceTex) {
      // Supporting bust silhouette — portrait card remains the identity surface
      this.avatar = new THREE.Group();
      this.avatar.position.set(-0.55, -0.05, -0.35);
      this.avatar.scale.setScalar(0.72);
      const headGeo = new THREE.SphereGeometry(0.55, 48, 32);
      headGeo.scale(0.92, 1.08, 0.88);
      const headMat = new THREE.MeshStandardMaterial({
        color: 0x9a9a9a,
        roughness: 0.7,
        metalness: 0.02,
      });
      this.head = new THREE.Mesh(headGeo, headMat);
      this.head.position.y = 1.55;
      this.avatar.add(this.head);

      const neck = new THREE.Mesh(
        new THREE.CylinderGeometry(0.14, 0.18, 0.28, 20),
        new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.85 })
      );
      neck.position.y = 1.08;
      this.avatar.add(neck);

      const torso = new THREE.Mesh(
        new THREE.CapsuleGeometry(0.42, 0.55, 8, 16),
        new THREE.MeshStandardMaterial({ color: 0x0d0d0d, roughness: 0.92 })
      );
      torso.position.y = 0.4;
      this.avatar.add(torso);

      this.root.add(this.avatar);
    }

    _addPortraitCard(THREE, faceTex) {
      // Cinematic identity card — exact photograph as the memorable centrepiece
      const cardGeo = new THREE.PlaneGeometry(1.35, 1.35, 1, 1);
      const cardMat = new THREE.MeshStandardMaterial({
        map: faceTex,
        roughness: 0.78,
        metalness: 0.0,
      });
      this.portraitCard = new THREE.Mesh(cardGeo, cardMat);
      this.portraitCard.position.set(0.15, 1.4, 0.55);
      this.portraitCard.rotation.y = -0.12;
      this.portraitCard.scale.setScalar(1.05);

      const frame = new THREE.Mesh(
        new THREE.PlaneGeometry(1.42, 1.42),
        new THREE.MeshStandardMaterial({ color: 0x050505, roughness: 1 })
      );
      frame.position.z = -0.025;
      this.portraitCard.add(frame);

      // Soft depth slab behind portrait
      const slab = new THREE.Mesh(
        new THREE.BoxGeometry(1.42, 1.42, 0.08),
        new THREE.MeshStandardMaterial({ color: 0x111113, roughness: 0.95 })
      );
      slab.position.z = -0.06;
      this.portraitCard.add(slab);

      // Lip-sync aperture: full portrait mouth sits slightly above image center
      const aperture = new THREE.Mesh(
        new THREE.CircleGeometry(0.05, 24),
        new THREE.MeshBasicMaterial({ color: 0x050505, transparent: true, opacity: 0 })
      );
      aperture.position.set(0.02, 0.08, 0.04);
      aperture.scale.set(1.25, 0.4, 1);
      this.cardMouth = aperture;
      this.portraitCard.add(aperture);

      this.root.add(this.portraitCard);
    }

    _observe() {
      if (!('IntersectionObserver' in window)) return;
      this._io = new IntersectionObserver((entries) => {
        this._visible = entries.some((e) => e.isIntersecting);
      }, { threshold: 0.05 });
      this._io.observe(this.mount);
    }

    _loop() {
      const tick = () => {
        this._raf = requestAnimationFrame(tick);
        if (!this.ready || this._fallback) return;
        if (!this._visible) return;
        const t = this._clock.getElapsedTime();
        this._animate(t);
        this.renderer.render(this.scene, this.camera);
      };
      this._raf = requestAnimationFrame(tick);
    }

    _animate(t) {
      if (REDUCED) {
        this.renderer.render(this.scene, this.camera);
        return;
      }
      // Idle head sway
      const sway = Math.sin(t * 0.7) * 0.03;
      const nod = Math.sin(t * 0.45) * 0.015;
      if (this.avatar) {
        this.avatar.rotation.y = sway + (this.speaking ? Math.sin(t * 2.2) * 0.02 : 0);
        this.avatar.rotation.x = nod;
      }
      if (this.portraitCard) {
        this.portraitCard.rotation.y = -0.35 + sway * 0.4;
        this.portraitCard.position.y = 1.45 + Math.sin(t * 0.8) * 0.015;
      }

      // Blink every ~4s
      const blinkCycle = (t % 4.2);
      const blinkVal = blinkCycle > 4.0 ? 1 - Math.abs(blinkCycle - 4.1) * 10 : 0;
      this.blink = Math.max(0, Math.min(1, blinkVal));

      // While speaking, approximate lip-sync with jittered mouth
      let mouth = this.mouthOpen;
      if (this.speaking) {
        mouth = Math.max(mouth, 0.15 + Math.abs(Math.sin(t * 14)) * 0.55 + Math.abs(Math.sin(t * 23)) * 0.25);
      } else {
        mouth *= 0.85; // ease closed via controller primarily
      }

      if (this.head && this.head.morphTargetInfluences) {
        const dict = this.head.morphTargetDictionary || {};
        const set = (name, value) => {
          const idx = dict[name];
          if (idx !== undefined) this.head.morphTargetInfluences[idx] = value;
          else if (name === 'mouthOpen' && this.head.morphTargetInfluences[0] !== undefined) {
            this.head.morphTargetInfluences[0] = value;
          } else if (name === 'eyeBlink' && this.head.morphTargetInfluences[1] !== undefined) {
            this.head.morphTargetInfluences[1] = value;
          } else if (name === 'smile' && this.head.morphTargetInfluences[2] !== undefined) {
            this.head.morphTargetInfluences[2] = value;
          }
        };
        set('mouthOpen', mouth);
        set('eyeBlink', this.blink);
        set('smile', this.speaking ? 0.25 + this.smile * 0.5 : this.smile);
      }

      if (this.mouthMesh) {
        this.mouthMesh.scale.set(1.6, 0.25 + mouth * 1.4, 0.6 + mouth * 0.4);
        this.mouthMesh.material.opacity = 0.35 + mouth * 0.5;
        this.mouthMesh.material.transparent = true;
      }
      if (this.cardMouth) {
        this.cardMouth.material.opacity = mouth * 0.85;
        this.cardMouth.scale.set(1.5 + mouth * 0.4, 0.4 + mouth * 1.1, 1);
      }
    }

    dispose() {
      cancelAnimationFrame(this._raf);
      if (this._fallbackTimer) clearInterval(this._fallbackTimer);
      if (this._io) this._io.disconnect();
      if (this._onResize) window.removeEventListener('resize', this._onResize);
      if (this.renderer) {
        this.renderer.dispose();
        if (this.renderer.domElement && this.renderer.domElement.parentNode) {
          this.renderer.domElement.parentNode.removeChild(this.renderer.domElement);
        }
      }
    }
  }

  global.EkbotixAvatarScene = AvatarScene;
})(window);
