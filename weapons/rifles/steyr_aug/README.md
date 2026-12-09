# Steyr AUG A1

The receiver with its scope arms and scope body, the scope's turret caps and lenses, the
housing moulding with its butt plate and strip, the folding foregrip, the cocking handle and
the three housing pins come from the owner's CC0 model of the AUG A1. The rest of the gun,
its magazine (`weapons/magazines/magazines/aug30.py`) and every texture are built by code.

## Credit

- Model: `Steyr Aug_A1.fbx` (7 meshes, 673,063 triangles, 689.5 mm long as supplied),
  supplied by the owner as `steyr-aug-a1.zip` on 3 December 2026. Author and page not
  recorded.
- Licence: CC0, on the owner's word of 4 December 2026; no licence file came with it.
- SHA-256 of the FBX: `1befacde5bae478bb1be301456bfc3241c29a4a45a0f779b450fc8ec7427916f`
  (the zip: `78db3aedd85cb44ad8402dca4e8dfaeca5d49451112194d875be0d04e19f3e83`).

The model is not in this repository and the build never reads it: the pieces taken, fitted
into the master frame and reduced to the triangle budget, are stored in
`aug/fitted_parts.py`.

## Regenerating `aug/fitted_parts.py`

Only needed if the fit or the reduction in `aug/fit_cc0.py` changes. Keep the FBX under
the git-ignored `refs/`, then run:

```bash
blender -b --factory-startup --python weapons/rifles/steyr_aug/aug/fit_cc0.py -- "refs/steyr-aug/Steyr Aug_A1.fbx"
```

It overwrites `aug/fitted_parts.py`. Rebuild the master with `--bake` afterwards, since the
UVs change.
