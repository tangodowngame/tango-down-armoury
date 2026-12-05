#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
REPO=$(pwd)
BLENDER=${BLENDER:-blender}
OUT=$REPO/out
mkdir -p "$OUT/masters" "$OUT/logs" "$OUT/equipment"

WEAPONS=$(cat <<'EOF'
magazines|weapons/magazines|--preview OUT/masters/magazines.blend|magazines.blend|row
colt_m4a1|weapons/rifles/colt_m4a1|--bake --out OUT/masters/m4_master.blend|m4_master.blend|weapon
ak_family|weapons/rifles/ak_family|--texture --out OUT/masters/akm_master.blend|akm_master.blend|weapon
fn_fal|weapons/rifles/fn_fal|--bake|fal_master.blend|weapon
glock_17|weapons/pistols/glock_17|--bake --out OUT/masters/glock_master.blend|glock_master.blend|weapon
hk_usp|weapons/pistols/hk_usp|--bake --out OUT/masters/usp_master.blend|usp_master.blend|weapon
makarov_pm|weapons/pistols/makarov_pm|--bake --out OUT/masters/makarov_master.blend|makarov_master.blend|weapon
hk_mp5|weapons/smgs/hk_mp5|--bake --out OUT/masters/mp5_master.blend|mp5_master.blend|weapon
imi_uzi|weapons/smgs/imi_uzi|--texture --bake --out OUT/masters/uzi_master.blend|uzi_master.blend|weapon
fn_p90|weapons/smgs/fn_p90|--bake --out OUT/masters/p90_master.blend|p90_master.blend|weapon
skorpion_vz61|weapons/smgs/skorpion_vz61|--bake --out OUT/masters/vz61_master.blend|vz61_master.blend|weapon
hk_psg1|weapons/marksman/hk_psg1|--bake --out OUT/masters/psg1_master.blend|psg1_master.blend|weapon
remington_870|weapons/shotguns/remington_870|--bake --out OUT/masters/remington_870_master.blend|remington_870_master.blend|weapon
EOF
)
EQUIPMENT=$(cat <<'EOF'
frag_nato|equipment/grenades/frag_nato|frag_nato.glb|build.py
frag_warsaw|equipment/grenades/frag_warsaw|frag_warsaw.glb|build.py
flashbang|equipment/grenades/flashbang|flashbang.glb|build.py
smoke_nato|equipment/grenades/smoke_nato|smoke_nato.glb|build.py
binoculars|equipment/optics/binoculars|binoculars.glb|build.py
goggles|equipment/optics/goggles|goggles.glb|build.py
heartbeat_sensor|equipment/devices/heartbeat_sensor|heartbeat_sensor.glb|build.py
pouch_medkit|equipment/pouches/pouch_medkit|pouch_medkit.glb|build.py
pouch_electronics|equipment/pouches/pouch_electronics|pouch_electronics.glb|build.py
breaching_charge|equipment/devices/breaching_charge|breaching_charge.glb|build.py
door_camera|equipment/devices/door_camera|camera.glb|build.py
EOF
)

selected() {
  local name=$1; shift
  [ $# -eq 0 ] && return 0
  for n in "$@"; do [ "$n" = "$name" ] && return 0; done
  return 1
}

failed=()
while IFS='|' read -r name folder args master view; do
  selected "$name" "$@" || continue
  log=$OUT/logs/$name.log
  echo "== $name: building"
  if "$BLENDER" -b --factory-startup --python "$folder/build.py" -- ${args//OUT/$OUT} > "$log" 2>&1 \
     && "$BLENDER" -b "$OUT/masters/$master" --factory-startup --python tools/screenshot.py \
          -- --out "$REPO/$folder/screenshot.png" --view "$view" >> "$log" 2>&1; then
    echo "   ok: $folder/screenshot.png"
  else
    echo "   FAILED: see $log"; failed+=("$name")
  fi
done <<< "$WEAPONS"

while IFS='|' read -r name folder glb script; do
  selected "$name" "$@" || continue
  log=$OUT/logs/$name.log
  echo "== $name: building"
  extra=""
  grep -q 'kit_common' "$folder/$script" && extra="-- --tag repo --bake"
  if "$BLENDER" -b --factory-startup --python "$folder/$script" $extra > "$log" 2>&1 \
     && "$BLENDER" -b --factory-startup --python tools/screenshot.py \
          -- --glb "$OUT/equipment/$glb" --out "$REPO/$folder/screenshot.png" --view kit >> "$log" 2>&1; then
    echo "   ok: $folder/screenshot.png"
  else
    echo "   FAILED: see $log"; failed+=("$name")
  fi
done <<< "$EQUIPMENT"

if [ ${#failed[@]} -gt 0 ]; then
  echo "failed: ${failed[*]}"
  exit 1
fi
echo "all built"
