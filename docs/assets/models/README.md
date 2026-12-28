# Avatar model contract

## File

`neelkant-avatar.glb` — replaceable 3D bust scaffold for Neelkant’s speaking avatar.

## Expected structure

- Root group: `NeelkantAvatar`
- Mesh `Head` with morph targets (preferred names):
  - `mouthOpen`
  - `eyeBlink`
  - `smile`
- Optional: `Neck`, `Torso`, `Glasses`

## Runtime behaviour

`docs/assets/js/avatar/avatar-scene.js`:

1. Loads this GLB when available.
2. Applies `docs/assets/images/profile/neelkant-face-texture.webp` (from the real portrait) as the Head albedo.
3. Falls back to a procedural bust + cinematic portrait card if WebGL/GLB fails.
4. Falls back to the 2D poster image when WebGL is unavailable.

## Regeneration

```bash
cd scripts/build-avatar
node build-glb.mjs   # requires FileReader polyfill in Node — see script comments
```

## Limitations

A single studio portrait cannot produce a photogrammetry-perfect rigged double. The current GLB is a **high-quality prototype scaffold** designed so a future Blender/Ready Player Me / custom-sculpted GLB can drop in without changing the controller API.
