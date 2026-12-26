#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
REPO=$(pwd)
BLENDER=${BLENDER:-blender}

# --out-dir DIR and --layout NAME beat ARMOURY_OUT, armoury.local.toml and the default
# (see lib/outdir.py); every build below reads them from the environment.
while [ $# -gt 0 ]; do
  case $1 in
    --out-dir) export ARMOURY_OUT=$2; shift 2 ;;
    --layout) export ARMOURY_LAYOUT=$2; shift 2 ;;
    *) break ;;
  esac
done
MASTERS=$(python3 lib/outdir.py masters) || exit 1
EQUIPMENT_DIR=$(python3 lib/outdir.py equipment) || exit 1
ARMOUR_DIR=$(python3 lib/outdir.py armour) || exit 1
OUT=$REPO/out
mkdir -p "$MASTERS" "$OUT/logs" "$EQUIPMENT_DIR" "$ARMOUR_DIR"

WEAPONS=$(cat <<'EOF'
magazines|weapons/magazines|--preview MASTERS/magazines.blend|magazines.blend|row
attachments|weapons/attachments|--preview MASTERS/attachments.blend|attachments.blend|row
colt_m4a1|weapons/rifles/m16_family|--bake --out MASTERS/m4_master.blend|m4_master.blend|weapon
ak_family|weapons/rifles/ak_family|--texture --out MASTERS/akm_master.blend|akm_master.blend|weapon
fn_fal|weapons/rifles/fn_fal|--bake|fal_master.blend|weapon
hk_g3|weapons/rifles/hk_g3|--bake --out MASTERS/g3_master.blend|g3_master.blend|weapon
hk_33|weapons/rifles/hk_33|--bake --out MASTERS/hk33_master.blend|hk33_master.blend|weapon
hk_g36|weapons/rifles/hk_g36|--bake --out MASTERS/hk_g36_master.blend|hk_g36_master.blend|weapon
famas|weapons/rifles/famas|--bake --out MASTERS/famas_master.blend|famas_master.blend|weapon
steyr_aug|weapons/rifles/steyr_aug|--bake --out MASTERS/aug_master.blend|aug_master.blend|weapon
ak_47|weapons/rifles/ak_47|--bake --out MASTERS/ak_47_master.blend|ak_47_master.blend|weapon
sig_sg552|weapons/rifles/sig_sg552|--bake --out MASTERS/sig_sg552_master.blend|sig_sg552_master.blend|weapon
imi_galil|weapons/rifles/imi_galil|--bake --out MASTERS/imi_galil_master.blend|imi_galil_master.blend|weapon
vz_58|weapons/rifles/vz_58|--bake --out MASTERS/vz_58_master.blend|vz_58_master.blend|weapon
l85a1|weapons/rifles/l85a1|--bake --out MASTERS/l85a1_master.blend|l85a1_master.blend|weapon
zastava_m70|weapons/rifles/zastava_m70|--bake --out MASTERS/zastava_m70_master.blend|zastava_m70_master.blend|weapon
ak_103|weapons/rifles/ak_103|--bake --out MASTERS/ak_103_master.blend|ak_103_master.blend|weapon
as_val|weapons/rifles/as_val|--bake --out MASTERS/as_val_master.blend|as_val_master.blend|weapon
beretta_ar70|weapons/rifles/beretta_ar70|--bake --out MASTERS/beretta_ar70_master.blend|beretta_ar70_master.blend|weapon
ots_14_groza|weapons/rifles/ots_14_groza|--bake --out MASTERS/ots_14_groza_master.blend|ots_14_groza_master.blend|weapon
glock_17|weapons/pistols/glock_17|--bake --out MASTERS/glock_master.blend|glock_master.blend|weapon
hk_usp|weapons/pistols/hk_usp|--bake --out MASTERS/usp_master.blend|usp_master.blend|weapon
makarov_pm|weapons/pistols/makarov_pm|--bake --out MASTERS/makarov_master.blend|makarov_master.blend|weapon
beretta_92fs|weapons/pistols/beretta_92fs|--bake --out MASTERS/beretta_92fs_master.blend|beretta_92fs_master.blend|weapon
sig_p226|weapons/pistols/sig_p226|--bake --out MASTERS/sig_p226_master.blend|sig_p226_master.blend|weapon
colt_m1911a1|weapons/pistols/colt_m1911a1|--bake --out MASTERS/colt_m1911a1_master.blend|colt_m1911a1_master.blend|weapon
cz_75|weapons/pistols/cz_75|--bake --out MASTERS/cz_75_master.blend|cz_75_master.blend|weapon
hk_mk23|weapons/pistols/hk_mk23|--bake --out MASTERS/hk_mk23_master.blend|hk_mk23_master.blend|weapon
browning_hp|weapons/pistols/browning_hp|--bake --out MASTERS/browning_hp_master.blend|browning_hp_master.blend|weapon
tokarev_tt33|weapons/pistols/tokarev_tt33|--bake --out MASTERS/tokarev_tt33_master.blend|tokarev_tt33_master.blend|weapon
fn_five_seven|weapons/pistols/fn_five_seven|--bake --out MASTERS/fn_five_seven_master.blend|fn_five_seven_master.blend|weapon
desert_eagle|weapons/pistols/desert_eagle|--bake --out MASTERS/desert_eagle_master.blend|desert_eagle_master.blend|weapon
colt_python|weapons/pistols/colt_python|--bake --out MASTERS/colt_python_master.blend|colt_python_master.blend|weapon
hk_mp5|weapons/smgs/hk_mp5|--bake --out MASTERS/mp5_master.blend|mp5_master.blend|weapon
hk_ump|weapons/smgs/hk_ump|--bake --out MASTERS/ump45_master.blend|ump45_master.blend|weapon
imi_uzi|weapons/smgs/imi_uzi|--texture --bake --out MASTERS/uzi_master.blend|uzi_master.blend|weapon
fn_p90|weapons/smgs/fn_p90|--bake --out MASTERS/p90_master.blend|p90_master.blend|weapon
skorpion_vz61|weapons/smgs/skorpion_vz61|--bake --out MASTERS/vz61_master.blend|vz61_master.blend|weapon
mac_10|weapons/smgs/mac_10|--bake --out MASTERS/mac_10_master.blend|mac_10_master.blend|weapon
hk_mp7|weapons/smgs/hk_mp7|--bake --out MASTERS/hk_mp7_master.blend|hk_mp7_master.blend|weapon
tec_9|weapons/smgs/tec_9|--bake --out MASTERS/tec_9_master.blend|tec_9_master.blend|weapon
steyr_tmp|weapons/smgs/steyr_tmp|--bake --out MASTERS/steyr_tmp_master.blend|steyr_tmp_master.blend|weapon
hk_psg1|weapons/marksman/hk_psg1|--bake --out MASTERS/psg1_master.blend|psg1_master.blend|weapon
dragunov_svd|weapons/marksman/dragunov_svd|--bake --out MASTERS/dragunov_svd_master.blend|dragunov_svd_master.blend|weapon
ai_aw|weapons/marksman/ai_aw|--bake --out MASTERS/ai_awp_master.blend|ai_awp_master.blend|weapon
m21|weapons/marksman/m21|--bake --out MASTERS/m21_sws_master.blend|m21_sws_master.blend|weapon
m24|weapons/marksman/m24|--bake --out MASTERS/m24_sws_master.blend|m24_sws_master.blend|weapon
vss_vintorez|weapons/marksman/vss_vintorez|--bake --out MASTERS/vss_vintorez_master.blend|vss_vintorez_master.blend|weapon
barrett_m82|weapons/marksman/barrett_m82|--bake --out MASTERS/barrett_m82_master.blend|barrett_m82_master.blend|weapon
walther_wa2000|weapons/marksman/walther_wa2000|--bake --out MASTERS/walther_wa2000_master.blend|walther_wa2000_master.blend|weapon
sr_25|weapons/marksman/sr_25|--bake --out MASTERS/sr_25_master.blend|sr_25_master.blend|weapon
remington_870|weapons/shotguns/remington_870|--bake --out MASTERS/remington_870_master.blend|remington_870_master.blend|weapon
franchi_spas12|weapons/shotguns/franchi_spas12|--bake --out MASTERS/spas12_master.blend|spas12_master.blend|weapon
benelli_m4|weapons/shotguns/benelli_m4|--bake --out MASTERS/xm1014_master.blend|xm1014_master.blend|weapon
sawn_off|weapons/shotguns/sawn_off|--bake --out MASTERS/sawn_off_master.blend|sawn_off_master.blend|weapon
saiga_12|weapons/shotguns/saiga_12|--bake --out MASTERS/saiga_12_master.blend|saiga_12_master.blend|weapon
m249_saw|weapons/lmgs/m249_saw|--bake --out MASTERS/m249_saw_master.blend|m249_saw_master.blend|weapon
pkm|weapons/lmgs/pkm|--bake --out MASTERS/pkm_master.blend|pkm_master.blend|weapon
hk21|weapons/lmgs/hk21|--bake --out MASTERS/hk21_master.blend|hk21_master.blend|weapon
rpk|weapons/lmgs/rpk|--bake --out MASTERS/rpk_master.blend|rpk_master.blend|weapon
rpg_7|weapons/launchers/rpg_7|--bake --out MASTERS/rpg_7_master.blend|rpg_7_master.blend|weapon
EOF
)
EQUIPMENT=$(cat <<'EOF'
frag_nato|weapons/grenades/frag_nato|frag_nato.glb|build.py
frag_warsaw|weapons/grenades/frag_warsaw|frag_warsaw.glb|build.py
flashbang|weapons/grenades/flashbang|flashbang.glb|build.py
smoke_nato|weapons/grenades/smoke_nato|smoke_nato.glb|build.py
binoculars|equipment/optics/binoculars|binoculars.glb|build.py
goggles|equipment/optics/goggles|goggles.glb|build.py
an_pvs7|equipment/optics/an_pvs7|an_pvs7.glb|build.py
heartbeat_sensor|equipment/devices/heartbeat_sensor|heartbeat_sensor.glb|build.py
pouch_medkit|equipment/pouches/pouch_medkit|pouch_medkit.glb|build.py
pouch_electronics|equipment/pouches/pouch_electronics|pouch_electronics.glb|build.py
pouch_smoke|equipment/pouches/pouch_smoke|pouch_smoke.glb|build.py
smoke_colours|weapons/grenades/smoke_nato|smoke_nato.glb,smoke_nato_red.glb,smoke_nato_green.glb,smoke_nato_yellow.glb,smoke_nato_white.glb|build.py|--colour red,green,yellow,white|screenshot_colours.png|kit_row
breaching_charge|equipment/devices/breaching_charge|breaching_charge.glb|build.py
door_camera|equipment/devices/door_camera|camera.glb|build.py
objective_bomb|equipment/devices/objective_bomb|objective_bomb.glb|build.py
ballistic_shield|equipment/devices/ballistic_shield|ballistic_shield.glb|build.py
battering_ram|equipment/devices/battering_ram|battering_ram.glb|build.py
flexi_cuffs|equipment/devices/flexi_cuffs|flexi_cuffs_open.glb,flexi_cuffs_closed.glb,flexi_cuffs_folded.glb|build.py||screenshot.png|kit
combat_knife|equipment/devices/combat_knife|combat_knife.glb,combat_knife_sheath.glb|build.py||screenshot.png|row
EOF
)
ARMOUR=$(cat <<'EOF'
pasgt_helmet|armour/helmets/pasgt|pasgt_helmet.glb|build.py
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
  if "$BLENDER" -b --factory-startup --python "$folder/build.py" -- ${args//MASTERS/$MASTERS} > "$log" 2>&1 \
     && "$BLENDER" -b "$MASTERS/$master" --factory-startup --python tools/screenshot.py \
          -- --out "$REPO/$folder/screenshot.png" --view "$view" >> "$log" 2>&1; then
    echo "   ok: $folder/screenshot.png"
  else
    echo "   FAILED: see $log"; failed+=("$name")
  fi
done <<< "$WEAPONS"

# build_kit DIR NAME...: the equipment and armour entries on stdin, their glbs written to DIR.
# An entry can go on to give more build options, a picture of its own and that picture's view. The picture shows
# every glb the entry names, so smoke_colours needs smoke_nato built first.
build_kit() {
  local dir=$1; shift
  while IFS='|' read -r name folder glb script args shot view; do
    selected "$name" "$@" || continue
    log=$OUT/logs/$name.log
    echo "== $name: building"
    extra=""; shot=${shot:-screenshot.png}
    grep -q 'kit_common' "$folder/$script" && extra="-- --tag repo --bake $args"
    if "$BLENDER" -b --factory-startup --python "$folder/$script" $extra > "$log" 2>&1 \
       && "$BLENDER" -b --factory-startup --python tools/screenshot.py \
            -- --glb "$dir/${glb//,/,$dir/}" --out "$REPO/$folder/$shot" --view "${view:-kit}" >> "$log" 2>&1; then
      echo "   ok: $folder/$shot"
    else
      echo "   FAILED: see $log"; failed+=("$name")
    fi
  done
}

build_kit "$EQUIPMENT_DIR" "$@" <<< "$EQUIPMENT"
build_kit "$ARMOUR_DIR" "$@" <<< "$ARMOUR"

if [ ${#failed[@]} -gt 0 ]; then
  echo "failed: ${failed[*]}"
  exit 1
fi
echo "all built"
