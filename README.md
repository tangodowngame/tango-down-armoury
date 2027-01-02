# Tango Down Armoury

Tooling, skills and blueprints to generate 3D models of combat gear in Blender: guns, equipment,
armour and the rest of what an operative carries.

This project is used by the game Tango Down for generating its guns and gear, but it is open sourced and easily adaptable for other games.

![M4 Carbine render](weapons/rifles/m16_family/screenshot.png)
![AKM Screenshot render](weapons/rifles/ak_family/screenshot.png)
![Grenade render](weapons/grenades/frag_nato/screenshot.png)

## Quick info

- Works with Blender version 5.3, not tested on anything less
- Recommend you install the [Blender MCP plugin](https://www.blender.org/lab/mcp-server/) as well.
- Weapon models are on average 6-7mb and are medium to high detail.
- Weapons and components are expressed as Python code, no actual models (.glbs, .fbx are committed in this repo)
- No animations for the models exist in this repo, I haven't figured that part out yet 🏃💃🦾

## Easy setup prompt 🤖

> This is a repo that contains skills, blueprints and other tools for making guns, equipment, armour and other combat gear in Blender.  
> Clone the repository here https://github.com/tangodowngame/tango-down-armoury  
> Install the skills for your harness so I can use them  
> Setup and generate the weapons using the tooling provided in the repo  
> Show me the AKM generated model in a Blender live preview

## Structure

If you wish to add more guns or gear to this repo please follow the structure. 

If what you are adding doesn't fit a subcategory, then add a new category: e.g. "lmg" under `weapons/`, or
"vests" under `armour/`.

Each folder should have a `build.py` and any references modules it uses for components.  
Textures should live inside that folder and ideally a screenshot of a recent render should be added.

```
lib/
  weapon_kit/          shared by every gun: master frame, primitives, scene, finishes,
                       UV packing, baking, review renders (shotgun/ and pistol/ hold the
                       shapes the shotguns and the newer pistols share, belt_fed/ the linked
                       belt and the feed tray of a belt-fed gun)
  weapon_kit/ak/       AK shapes (sights, gas system, cover, controls, wood) with their sizes as arguments
  weapon_kit/revolver/ a revolver's cylinder, chambers, ejector and the crane it swings out on, with their sizes as arguments
  weapon_kit/val/      what the AS Val and VSS Vintorez share: receiver, controls, handguard, suppressor and sights
  kit_common.py        shared by the equipment: primitives, materials, high-to-low bake, glb export
  gadget_primitives.py the plain gadgets (no bake)
weapons/
  magazines/           the shared magazines (STANAG, C-Mag, G3, HK33, P90, FAL, AK 7.62 and 5.45 and options, AUG, FAMAS, UMP45, G36, SVD, the M249's 200-round box, the PKM's 100-round box)
                       the SG 550's clear 30-round magazine (sg550_30)
                       the Galil's 35-round steel magazine (galil_35)
                       the M14's 20-round steel magazine (m14_20)
                       the vz. 58's 30-round light alloy magazine (vz58_30)
                       the RPK's 40-round magazine and 75-round drum (ak762_rpk)
                       the AK-103's 30-round black plastic magazine (ak762_plastic)
                       the Saiga-12's 8-round black plastic box magazine (saiga12_8)
                       the MAC-10's 30-round .45 magazine (mac10_30)
                       the HK21E's 100-round box with its belt, and a loose 25-round belt (hk21_100)
                       the MP7's smoky 40 and 20-round magazines (mp7_46x30)
                       the TEC-9's 32-round 9 mm magazine (tec9_32)
                       the Steyr TMP's 30-round 9 mm magazine (tmp_30)
                       the AS Val's 20-round plastic magazine, which takes other lengths as arguments (vss_9x39)
                       the VSS Vintorez's 10-round one, in blacker plastic (vss_9x39)
                       the Barrett M82's 10-round steel magazine (m82_10) and its .50 BMG round (round50)
                       the Walther WA 2000's six-round 7.62 mm steel magazine (wa2000_6)
                       the SR-25's 20-round 7.62 steel magazine (sr25_20)
                       the OTs-14 Groza's 20-round 9x39 steel magazine (groza_20)
  attachments/         the shared attachments (CCO red dot, rifle suppressor, pistol suppressor, vertical foregrip, 4x24 scope, PSO-1 scope, 56 mm day scope)
                       the 3-9x hunting scope with a one inch tube (scope_3x9)
                       the fixed 10x scope with a 30 mm tube and its rings (scope_10x)
                       the M203 grenade launcher with its leaf sight and two barrels (m203)
                       the 40x46 mm grenade it fires (round40x46)
  pistols/, smgs/, rifles/, marksman/, shotguns/, lmgs/, launchers/
                       one folder a gun or family of guns: see the list under Guns, below
  grenades/            frag_nato, frag_warsaw, flashbang, smoke_nato
                       smoke_nato_red, _green, _yellow and _white (smoke_nato's build with --colour)
equipment/
  optics/              binoculars, goggles
                       an_pvs7 (AN/PVS-7B pattern night vision goggles on a mount for the PASGT helmet)
  devices/             heartbeat_sensor, breaching_charge, door_camera
                       objective_bomb (a film-prop time bomb in an open carry case, for the team to defuse)
                       ballistic_shield (police entry shield with a laminated window; a white POLICE panel as an option)
                       battering_ram (a one-man steel door ram with a swinging front handle)
                       flexi_cuffs (disposable double-loop restraints: open, closed on the wrists, and folded for the vest)
                       combat_knife (a fixed-blade fighting and utility knife with a leather grip, and its sheath)
  pouches/             pouch_medkit, pouch_electronics, pouch_smoke
armour/
  helmets/             pasgt
tools/
  build_all.sh         builds everything into out/ and renders every screenshot
  screenshot.py        the product still of one built model
  proof.py             review pictures of a built model from every side, with its options and moving parts
  modelstudy.py        measures a reference model (sections, parts, views) and compares a build with it
  live_preview.py      shows a build in the Blender you have open (Blender MCP add-on)
tests/                 checks for the build tools
```

## Guns

Every gun the builds make, with what can be fitted to it. A version made from another gun's folder has a row
of its own, or is named with the option that makes it. Names in code are collections in the master, shown by hand
or, on most guns, with `--options`; the gun's `pictures_<id>.json` says what each one replaces.
[Weapons](#weapons) says how the moving parts work.

### Pistols

| Gun | Folder | Options |
|---|---|---|
| Glock 17 | [glock_17](weapons/pistols/glock_17) | `Suppressor` |
| HK USP in .40 S&W, 13-round magazine | [hk_usp](weapons/pistols/hk_usp) | `Suppressor` |
| Makarov PM | [makarov_pm](weapons/pistols/makarov_pm) | None |
| Beretta 92FS | [beretta_92fs](weapons/pistols/beretta_92fs) | None |
| SIG P226 | [sig_p226](weapons/pistols/sig_p226) | `Suppressor` |
| Colt M1911A1 | [colt_m1911a1](weapons/pistols/colt_m1911a1) | None |
| CZ 75B | [cz_75](weapons/pistols/cz_75) | None |
| HK Mark 23 | [hk_mk23](weapons/pistols/hk_mk23) | `Suppressor` |
| Browning Hi-Power Mk III | [browning_hp](weapons/pistols/browning_hp) | None |
| Tokarev TT-33, as made after 1947 | [tokarev_tt33](weapons/pistols/tokarev_tt33) | None |
| FN Five-seveN, first model of the late 1990s | [fn_five_seven](weapons/pistols/fn_five_seven) | None |
| IMI Desert Eagle Mark XIX in .50 AE, six inch barrel | [desert_eagle](weapons/pistols/desert_eagle) | None |
| Colt Python .357 Magnum revolver, four inch barrel, royal blue with walnut grips | [colt_python](weapons/pistols/colt_python) | None |

### Submachine guns

| Gun | Folder | Options |
|---|---|---|
| HK MP5A4 | [hk_mp5](weapons/smgs/hk_mp5) | MP5A5 (`Stock_Slide`), torch handguard (`Handguard_Light`), red dots (`Sight_Dot`, `Sight_M68`), `Suppressor`, windowed magazine (`Mag_Window`), C-Mag drum (`Mag_CMag`), olive drab furniture |
| HK MP5SD5 | [hk_mp5](weapons/smgs/hk_mp5) | MP5SD6 (`Stock_Slide`), red dot (`Sight_M68`); its suppressor is part of the gun |
| HK MP5K | [hk_mp5](weapons/smgs/hk_mp5) | MP5K-PDW (`Stock_PDW`), red dot (`Sight_M68`) |
| HK UMP45 | [hk_ump](weapons/smgs/hk_ump) | Rails and foregrip (`Rails`, `Foregrip`), red dot (`Sight_M68`), `Suppressor` |
| IMI Uzi, stock folded | [imi_uzi](weapons/smgs/imi_uzi) | Stock out (`Stock_Extended`) |
| FN P90 | [fn_p90](weapons/smgs/fn_p90) | None |
| Skorpion vz. 61 | [skorpion_vz61](weapons/smgs/skorpion_vz61) | None |
| Ingram MAC-10 in .45 with its sliding wire stock | [mac_10](weapons/smgs/mac_10) | `Suppressor` (its own) |
| HK MP7, the first of 2001, before the A1; 40-round magazine | [hk_mp7](weapons/smgs/hk_mp7) | 20-round magazine (`Mag_20`), red dot (`Sight_M68`), `Suppressor` |
| Intratec TEC-9, as made after 1987, with its pierced barrel shroud | [tec_9](weapons/smgs/tec_9) | None |
| Steyr TMP with its front grip | [steyr_tmp](weapons/smgs/steyr_tmp) | Long barrel sleeve (`Barrel_Sleeve`) or `Suppressor` |

### Rifles

| Gun | Folder | Options |
|---|---|---|
| Colt M4A1 | [m16_family](weapons/rifles/m16_family) | Red dot (`Sight_M68`), suppressor (`Muzzle_KAC_QD`), torch (`Torch_Clamp`), windowed magazine (`Mag_STANAG_Window`), C-Mag drum (`Mag_CMag`), M203 (`Launcher_M203`) |
| Colt M16A4 (`--variant M16A4`) | [m16_family](weapons/rifles/m16_family) | As the M4A1, less the torch |
| Colt M16A2 (`--variant M16A2`) | [m16_family](weapons/rifles/m16_family) | As the M4A1, less the torch and the red dot |
| Colt Model 733 (`--variant M733`) | [m16_family](weapons/rifles/m16_family) | As the M16A2, less the M203 |
| AKM | [ak_family](weapons/rifles/ak_family) | Magazines: bakelite (`Mag_AK762_AG4`), slab-sided (`Mag_AK762_Slab`), aluminium waffle (`Mag_AK762_Waffle`) |
| AK-74 (`--variant AK74`) | [ak_family](weapons/rifles/ak_family) | Magazines: bakelite (`Mag_AK545_Bakelite`), black (`Mag_AK545_Black`) |
| AKS-74U (`--variant AKS74U`) | [ak_family](weapons/rifles/ak_family) | None |
| AK-47, Type 3 | [ak_47](weapons/rifles/ak_47) | Slab-sided magazine (`Mag_AK762_Slab`) |
| AK-103 with its side-folding plastic stock | [ak_103](weapons/rifles/ak_103) | None |
| Zastava M70AB2 with its underfolding stock and grenade sight | [zastava_m70](weapons/rifles/zastava_m70) | None |
| FN FAL | [fn_fal](weapons/rifles/fn_fal) | Carrying handle (`Handle_Carry`), folding stock (`Stock_Folder`) |
| HK G3A3 | [hk_g3](weapons/rifles/hk_g3) | G3A4 (`Stock_Slide`), 4x24 scope (`Scope_4x24`), `Suppressor` |
| HK HK33A2 | [hk_33](weapons/rifles/hk_33) | `Suppressor` |
| HK G36K | [hk_g36](weapons/rifles/hk_g36) | `Suppressor` |
| HK G36C (`--options Front_C,Handle_C,Stock_C`) | [hk_g36](weapons/rifles/hk_g36) | `Suppressor_C` |
| FAMAS F1 | [famas](weapons/rifles/famas) | G2 handguard (`Guard_G2`), red dot (`Sight_M68`), `Suppressor` |
| Steyr AUG A1 | [steyr_aug](weapons/rifles/steyr_aug) | `Suppressor` |
| SIG SG 552 Commando | [sig_sg552](weapons/rifles/sig_sg552) | `Suppressor` |
| SIG SG 551 (`--options Front_551`) | [sig_sg552](weapons/rifles/sig_sg552) | `Suppressor_551` |
| IMI Galil SAR | [imi_galil](weapons/rifles/imi_galil) | `Suppressor` |
| IMI Galil ARM front end (`--options Front_ARM`) | [imi_galil](weapons/rifles/imi_galil) | `Suppressor_ARM` |
| Sa vz. 58 P | [vz_58](weapons/rifles/vz_58) | vz. 58 V's side-folding stock (`Stock_Folding`), `Suppressor` |
| L85A1, as first issued, with its iron sights | [l85a1](weapons/rifles/l85a1) | SUSAT sight (`Sight_SUSAT`) |
| AS Val; its suppressor is part of the gun | [as_val](weapons/rifles/as_val) | PSO-1 scope (`Scope_PSO1`) |
| Beretta AR70/90 | [beretta_ar70](weapons/rifles/beretta_ar70) | SC70/90's folding skeleton stock (`Stock_Skeleton`) |
| OTs-14-4A-01 Groza in 9x39 with its foregrip | [ots_14_groza](weapons/rifles/ots_14_groza) | Suppressor in place of the foregrip (`Muzzle_Suppressor`) |

### Marksman rifles

| Gun | Folder | Options |
|---|---|---|
| HK PSG1 | [hk_psg1](weapons/marksman/hk_psg1) | None |
| Dragunov SVD with its PSO-1 | [dragunov_svd](weapons/marksman/dragunov_svd) | Iron sights, with the scope hidden |
| Accuracy International Arctic Warfare | [ai_aw](weapons/marksman/ai_aw) | None |
| M21 with its 3-9x scope | [m21](weapons/marksman/m21) | Plain M14, with the scope hidden; `Suppressor`; olive drab or snow finish (`--finish od`, `--finish snow`) |
| M24 SWS | [m24](weapons/marksman/m24) | None |
| VSS Vintorez with its PSO-1; its suppressor is part of the gun | [vss_vintorez](weapons/marksman/vss_vintorez) | Iron sights, with the scope hidden |
| Barrett M82A1, 29 inch barrel | [barrett_m82](weapons/marksman/barrett_m82) | Folding iron sights, with the scope hidden |
| Walther WA 2000, first series | [walther_wa2000](weapons/marksman/walther_wa2000) | None |
| SR-25 as the Mk 11 Mod 0 | [sr_25](weapons/marksman/sr_25) | Folding iron sights, with the scope hidden; `Suppressor` |

### Shotguns

| Gun | Folder | Options |
|---|---|---|
| Remington 870 | [remington_870](weapons/shotguns/remington_870) | None |
| Franchi SPAS-12 with its folding stock | [franchi_spas12](weapons/shotguns/franchi_spas12) | Fixed stock (`Stock_Fixed`) |
| Benelli M4 (XM1014) with its collapsible stock | [benelli_m4](weapons/shotguns/benelli_m4) | Fixed stock (`Stock_Fixed`), red dot (`Sight_M68`) |
| Baikal IZh-43 side-by-side, barrels and stock cut short | [sawn_off](weapons/shotguns/sawn_off) | None |
| Saiga-12K with its side-folding stock and 8-round box magazine | [saiga_12](weapons/shotguns/saiga_12) | None |

### Machine guns and launchers

| Gun | Folder | Options |
|---|---|---|
| M249 SAW, 200-round box | [m249_saw](weapons/lmgs/m249_saw) | None |
| PKM, 100-round box | [pkm](weapons/lmgs/pkm) | None |
| HK HK21E, 100-round box | [hk21](weapons/lmgs/hk21) | Loose 25-round belt (`Belt_Loose`) |
| RPK, 40-round magazine | [rpk](weapons/lmgs/rpk) | 75-round drum (`Mag_AK762_Drum`) |
| RPG-7V with its PG-7V rocket | [rpg_7](weapons/launchers/rpg_7) | PGO-7 sight (`Sight_PGO7`) |

## Setup

As mentioned before make sure you have:

- Blender 5.3 + installed
- Git LFS configured

## Running

```bash
git clone https://github.com/tangodowngame/tango-down-armoury/
cd tango-down-armoury/
```

```bash
tools/build_all.sh                   # everything (an hour or so: most of it is baking)
tools/build_all.sh hk_mp5 flashbang  # just these

blender -b --factory-startup --python weapons/smgs/hk_mp5/build.py -- --bake --out out/masters/mp5_master.blend
blender -b --factory-startup --python weapons/grenades/frag_nato/build.py -- --tag v1 --bake
```

Each `build.py` reads its options on its `main()` function.

Build output goes under `out/` (git-ignored): weapon masters in `out/masters/`, equipment `.blend` and `.glb`
files in `out/equipment/`, armour in `out/armour/`, logs in `out/logs/`.

To send masters, equipment and baked textures somewhere else (a game's asset repository, say), set the
output root in one of three ways, strongest first: `--out-dir DIR` on `tools/build_all.sh` (or after the `--` of
a Blender command), the environment variable `ARMOURY_OUT`, or a git-ignored `armoury.local.toml` in the repository
root. With none of them, builds go to `out/` as before. `layout = "tango-down-assets"` (or `ARMOURY_LAYOUT`,
`--layout`) writes masters to `<root>/weapons/`, equipment to `<root>/equipment/kit/`, armour to
`<root>/equipment/armour/` and textures to
`<root>/weapons/textures/<weapon>/`. Logs and review renders stay in `out/`. `armoury.example.toml` shows the keys:

```toml
out = "/path/to/your/output/root"
layout = "tango-down-assets"
```

## Weapons

A weapon's master frame is metres, muzzle along -Y, top +Z, the left side +X, the origin on
the trigger hand's grip point. Each option (stock, sight, suppressor, magazine) has its own
collection, hidden on the master; moving parts are their own objects with their origins on
their pivots.

Textures are 2K sets per weapon (`<set>_bc.png` base colour, `_orm.png` occlusion, roughness
and metallic, `_n.png` normal). `--bake` bakes them again from the procedural finishes and
writes them into the weapon's `textures/`; a build without it loads what is there. Only a
baking build should write a master, since UV packing can differ from run to run.

The shared magazines are models of their own: only `weapons/magazines/build.py` bakes their
sets (and saves each one's UV layout beside it), and a gun loads them without baking. Name the
sets to bake after the `--`; `--all` bakes every one.

The shared attachments work the same way (`weapons/attachments/build.py`), and every gun that
takes one has it in an option collection, hidden on the master:

| Attachment | Fits | Collection |
|---|---|---|
| CCO (M68) | M4, MP5 (claw mount and rail; the A, K and SD receivers alike), FAMAS (saddle on the carry handle), UMP45, XM1014 (on its top rail) | `Sight_M68` |
| CCO (M68) | MP7 (on its top rail, between the folded iron sights) | `Sight_M68` |
| Rifle suppressor | Steyr AUG, HK G3, HK33, FAMAS, G36K, G36C (`Suppressor_C`) | `Suppressor` |
| Rifle suppressor | SG 552, SG 551 (`Suppressor_551`) | `Suppressor` |
| Rifle suppressor | Galil SAR, its ARM front end (`Suppressor_ARM`) | `Suppressor` |
| Rifle suppressor | vz. 58 (it slips over the muzzle nut) | `Suppressor` |
| Rifle suppressor | MP7 (it slips over the flash hider) | `Suppressor` |
| Pistol suppressor | HK USP, Glock 17 (parented to the barrel, so it tilts with it), SIG P226, HK Mark 23 (parented to the barrel), UMP45 | `Suppressor` |
| Vertical foregrip | UMP45 (under-handguard rail) | `Foregrip` |
| 4x24 scope | HK G3 (claw mount; the iron sights stay in view beneath it) | `Scope_4x24` |
| PSO-1 scope | SVD (clamped to its side rail and shown on the master; the iron sights stay in view beneath it) | `Scope_PSO1` |
| PSO-1 scope | AS Val (clamped to its side rail; the iron sights stay, and the stock does not fold past it) | `Scope_PSO1` |
| PSO-1 scope | VSS Vintorez (clamped to its side rail and shown on the master; the iron sights stay beneath it) | `Scope_PSO1` |
| 56 mm day scope | Arctic Warfare (in rings on its top rail and shown on the master) | `Scope_Day56` |
| 3-9x hunting scope | M21 (on the rifle's own side mount and shown on the master; the iron sights stay in view beneath it) | `Scope_M21` |
| 3-9x hunting scope | Walther WA 2000 (on two risers clamped to its rail and shown on the master) | `Scope_3x9` |
| Fixed 10x scope | M24 (in rings on its two bases and shown on the master) | `Scope_10x` |
| Fixed 10x scope | Barrett M82A1 (in rings on its raised rail and shown on the master; the iron sights lie folded beneath it) | `Scope_10x` |
| Fixed 10x scope | SR-25 (in its own two rings on the top rail and shown on the master; the iron sights lie folded beneath it) | `Scope_10x` |
| Sionics silencer | M21 (made for this rifle; it takes the place of the flash hider and front sight, so hide `M21_FlashHider`, `M21_HiderNut` and `M21_FrontSight`) | `Suppressor` |
| M203 grenade launcher | M4A1 (9 in barrel), M16A2 and M16A4 (12 in barrel); not the Model 733, whose barrel is too short for its clamp | `Launcher_M203` with `Launcher_M203_M4` or `Launcher_M203_M16` |
| MAC-10 suppressor | MAC-10 (made for this gun; it screws over the barrel's coarse thread) | `Suppressor` |
| Mk 11 suppressor | SR-25 (made for this rifle; it slides over the front of the barrel and locks behind the muzzle) | `Suppressor` |
| Groza suppressor | OTs-14 Groza (made for this gun; it takes the place of the sleeve and foregrip, so hide `Front_Foregrip`) | `Muzzle_Suppressor` |

To fit the rifle suppressor to another gun: `RifleCan.place(collection, prefix, muzzle, seat)`,
where `seat` is how far behind the muzzle its rear face stands (up to 84 mm; it slips over a
flash hider up to 23.5 mm across), and `attachments.fit("RifleCan", prefix)` in the gun's
`texsets.py`. `--options` on a gun's build shows its options in the saved file; name some
(`--options Suppressor,Guard_G2`) to show only those.

The M16 family's build makes the M4A1 unless told otherwise. For the M16A2, run it with
`--variant M16A2 --out out/masters/m16a2_master.blend`; without `--out` it is saved over the M4A1's master.
It takes the suppressor (`Muzzle_KAC_QD`, in place of `M16_FlashHider`), and the C-Mag (`Mag_CMag`) or the
windowed magazine (`Mag_STANAG_Window`) in place of `Mag_STANAG`. Its carry handle is part of the receiver, so
the red dot and the detachable handle do not fit; nor does the torch clamp, made for the carbine's fatter
handguard.

The Colt Model 733 is the family's short carbine: `--variant M733 --out out/masters/colt_733_master.blend`. It takes
the same suppressor (in place of `M733_FlashHider`) and magazines as the M16A2, and leaves out the same parts. To push
the stock in, move `M733_StockSlide` 82 mm towards the muzzle. To open the port cover, turn `M733_PortCover` -155
degrees about its Y axis.

The M203 is hidden on the master. On the M4A1, show `Launcher_M203` and `Launcher_M203_M4` and hide
`M4_HandguardBottom` and `M4_HandguardCap`. On the M16A2 and M16A4, show `Launcher_M203` and `Launcher_M203_M16` and
hide `M16_HandguardTop`, `M16_HandguardBottom` and the rifle's handguard cap. The torch clamp does not fit with it. To
reload, slide `M4_M203Grip` 120 mm towards the muzzle; the barrel and the round (`M4_Round40x46`) go with it. The
guard (`M4_M203Guard`) swings open -100 degrees about X, though not with the C-Mag fitted, which is in its way; the
trigger pulls 14 degrees, and the leaf of the sight (`M4_M203Leaf`) stands up at -95.

`attachments/round40x46.py` places the grenade alone, for any launcher that takes it.

The G3A4 is the G3 with its sliding stock: `--options Stock_Slide,Scope_4x24` shows it with the
scope. To collapse the stock, move `G3A3_SlideStock` 185 mm towards the muzzle.

The G36C is the G36K with its front end, carry handle and stock replaced:
`--options Front_C,Handle_C,Stock_C` shows it. To fold either stock, turn `G36_Stock` or
`G36_StockC` 180 degrees about Z; its origin is on the hinge.

The SG 551 is the SG 552 with its front end replaced: `--options Front_551` shows it, and
`--options Front_551,Suppressor_551` adds its suppressor. To fold the stock, turn `SG552_Stock` 180
degrees about Z; its origin is on the hinge. To work the bolt, move `SG552_BoltCarrier` 100 mm to the
rear. The magazine is curved, so it leaves the well along its own curve, not straight down.

The Galil is the short SAR. `--options Front_ARM` shows it with the ARM's long barrel and wooden guard
in place of its own front end, and `--options Front_ARM,Suppressor_ARM` adds the suppressor. To fold the
stock, turn `GALIL_Stock` 180 degrees about Z; its origin is on the hinge. To work the bolt, turn
`GALIL_Selector` 18 degrees about X, so that it uncovers the handle's slot, then move
`GALIL_BoltCarrier` 86 mm to the rear.

The vz. 58 is the P with its fixed stock. `--options Stock_Folding` shows it with the V's metal one
instead. To fold that, turn `VZ58_FoldingStock` 180 degrees about the hinge pin, which leans a little to
the rear: the axis is (0, 0.0706, 0.9975). To work the bolt, move `VZ58_BoltCarrier` 96 mm to the rear.
The selector is set to automatic, as in the picture it was built from; turn `VZ58_Selector` 90 degrees
about X for safe. To take the magazine out, first turn `VZ58_MagCatch` -14 degrees about X.

The AS Val's suppressor is part of the gun. `--options Scope_PSO1` shows it with the PSO-1. To fold the
stock to the left, turn `ASVAL_Stock` -180 degrees about Z, and turn `ASVAL_SlingLoop` -80 degrees about
X so that the loop hangs. With the scope on, leave the stock out: they meet. To work the bolt, turn
`ASVAL_Safety` 14 degrees about X, so that it uncovers the handle's slot, then move `ASVAL_BoltCarrier`
85 mm to the rear. To take the magazine out, turn `ASVAL_MagCatch` 8 degrees about X, then draw the
magazine down along its own line, 11 degrees forward of straight down.

The L85A1 has its carry handle and front sight; `--options Sight_SUSAT` shows it with the SUSAT in place
of both. To work the bolt, turn `L85A1_DustCover` -150 degrees about Y, so that it hangs clear of the
cocking handle, then move `L85A1_BoltCarrier` 85 mm to the rear. To open the handguard's top cover, turn
`L85A1_TopCover` 110 degrees about Y.

The M70AB2 has its stock extended. To fold it, turn `M70_StockArms` -176 degrees about X, then
`M70_ButtPlate`, its child, 74 degrees about X. It lies clear of the magazine once folded, but the butt
plate passes through the magazine on the way, so an animation has to take the magazine out first. Leave
the selector up while the stock is folded, as it meets the right arm when it is down. To raise the grenade
sight, turn `M70_GrenadeSight` 87 degrees about X. To work the bolt, turn `M70_Selector` 20.7 degrees about
X, then move `M70_BoltCarrier` 86 mm to the rear.

The AK-103 has its stock extended. To fold it to the left, turn `AK103_Stock` -180 degrees about its hinge
pin, which leans back at the top: the axis is (0, 0.0819, 0.9966). It clears the rest of the gun all the
way round, and the trigger and magazine can be used with it folded. To work the bolt, turn `AK103_Selector`
20.7 degrees about X, then move `AK103_BoltCarrier` 86 mm to the rear. Its magazine hangs from the same
point as the steel one, and fits the RPK too.

The AR70/90 has its fixed stock and carry handle; `--options Stock_Skeleton` shows it with the SC70/90's
skeleton stock instead. To fold that, turn `AR70_SkeletonStock` 180 degrees about Z, round to the gun's
right side. To work the bolt, move `AR70_BoltCarrier` 72 mm to the rear; the cocking handle goes with it.
The bolt can be worked with the stock folded or out.

The OTs-14 Groza wears its sleeve and upright foregrip by default. `--options Muzzle_Suppressor` shows it with the
suppressor instead; to swap them by hand, hide `Front_Foregrip` and show `Muzzle_Suppressor`. `GROZA_Selector` stands
at safe, where it closes the handle's slot, and turns 11 degrees about X for automatic and 18 for single shots. With it
down, `GROZA_BoltCarrier` slides 82 mm to the rear. `GROZA_Trigger` turns 9 degrees about X, and `GROZA_RearSight`
turns 90 degrees about Y from one hole to the next. To take the magazine out, turn `GROZA_MagCatch` -7 degrees about X
and draw the magazine along (0, -0.087, -0.996).

The SVD wears its PSO-1 by default; hide `Scope_PSO1` for the plain rifle. The scope's origin is
the middle of the side rail's outer face, and `pso1.rail(bm, side, y0, y1, z)` builds a rail that
fits it on another gun's left side.

The VSS Vintorez wears its PSO-1 by default; hide `Scope_PSO1` for the rifle with its iron sights and
side rail. Its suppressor is part of the gun and its stock is fixed. To work the bolt, turn `VSS_Safety`
14 degrees about X, so that it uncovers the handle's slot, then move `VSS_BoltCarrier` 85 mm to the rear.
To take the magazine out, turn `VSS_MagCatch` 8 degrees about X, then draw the magazine down along its
own line, 11 degrees forward of straight down.

The Arctic Warfare wears its day scope by default; hide `Scope_Day56` for the bare rail (the rifle has no
iron sights). To work the bolt, turn `AW_Bolt` 60 degrees about Y, then move `AW_BoltShroud`, its
parent, 100 mm to the rear. To fit the scope to another gun, call `DAY56.place(collection, prefix, at)` with
`at` on top of the rail, midway between the rings, and `attachments.texture.fit("DayScope56", prefix)`.
`DayScope` in `attachments/day_scope.py` takes the tube, bells, length and ring spacing for a scope of another
size, which is a texture set of its own.

The M21 wears its scope by default; hide `Scope_M21`, which also holds the side mount, for a plain M14 with
iron sights. To work the bolt, move `M21_OperatingRod` 80 mm to the rear; the bolt is its child. The scope
is a size of `DayScope` with rings for a flat bar up to 19.2 mm wide: `SCOPE.place(collection, prefix, at)` in
`attachments/scope_3x9.py` takes the top of the bar, midway between the rings. The butt plate's shoulder rest
turns 90 degrees about X on its hinge.

The M21 comes in three finishes on the same meshes and UVs: walnut, an olive drab stock (`--finish od`) and white
snow paint sprayed over the green stock and the metal (`--finish snow`). Every master holds the materials for all
three, so a game can swap them: `M21_StockOD`, or `M21_StockSnow` with `M21_MetalSnow` and `M21_SuppressorSnow`. The
scope and magazine stay black, as they are shared with other guns. `--options Suppressor` fits the silencer.

The M24 wears its fixed 10x scope by default; hide `Scope_10x` for the plain rifle, which keeps its two bases
and has no iron sights. To work the bolt, turn `M24_Bolt` 80 degrees about Y, then move `M24_BoltShroud`, its
parent, 108 mm to the rear. To open the magazine, turn `M24_Floorplate` -90 degrees about X; its spring goes
with it. The butt pad stands nearly closed: to lengthen the stock, slide `M24_ButtPad` up to 57 mm along
(0, 0.9935, -0.1140), and its rods follow.

The Barrett M82A1 wears its fixed 10x scope by default; hide `Scope_10x` for the rifle with its iron sights. To
stand those up, turn `M82_RearSight` -90 degrees and `M82_FrontSight` 90 degrees about X; with the scope on, leave
the rear one down. In recoil `M82_Barrel` slides 25 mm to the rear with its muzzle brake, and `M82_BoltCarrier`
goes with it, then runs on to 175 mm; the charging handle is its child. To lift the carrying handle, turn
`M82_CarryHandle` -160 degrees about Y. `M82_Trigger` turns -8 degrees about X and `M82_Safety` 90 degrees to safe.
The magazine leaves downwards along (0, -0.0332, -0.9994). There is no bipod, and its place is plain.

The Walther WA 2000 has no iron sights, so it wears the 3-9x hunting scope by default; hide `Scope_3x9` for the bare
rail. `WA2000_Bolt` and `WA2000_CockingHandle` slide 77 mm to the rear together. `WA2000_Safety` stands at safe and
slides 5.5 mm forward to fire. `WA2000_Trigger` turns 8 degrees about X. `WA2000_ButtPlate` draws back up to 20 mm
with its rods and pad, and `WA2000_ButtPad` slides down up to 25 mm on it. The magazine drops straight down;
`WA2000_MagCatch` turns 8 degrees about X. There is no bipod, and the top rail runs through plain.

The SR-25 wears its fixed 10x scope by default; hide `Scope_10x` for the rifle with its iron sights. To stand those
up, turn `SR25_FrontSight` and `SR25_RearSight` 90 degrees about X; with the scope on, leave the rear one down. To
work the action, turn `SR25_PortCover` -125 degrees about Y and move `SR25_BoltCarrier` 88 mm to the rear;
`SR25_ChargingHandle` moves as far when it is pulled by hand. `SR25_Trigger` turns 8 degrees about X, and
`SR25_Selector` -90 degrees from safe to fire. The magazine drops straight down.

The M249 is belt-fed. Its box is a shared magazine whose belt is an object of its own in
`Belt_M249`, so the box can stay while the belt is hidden. To open the feed cover, turn
`M249_FeedCover` 80 degrees about X; to fold the carry handle, turn `M249_CarryHandle` -105 degrees
about Y. The heat shield, front sight and carry handle are children of `M249_Barrel` and come away
with it. Another belt-fed gun lays its own belt with `weapon_kit.belt_fed`: give `belt.build` a path,
a round and a `Link`.

The PKM is fed from its right side by a belt that does not come apart, laid with `belt_fed.pocket`.
Its box is a shared magazine and its belt is in `Belt_PKM`. To open the feed cover, first turn
`PKM_CarryHandle` 70 degrees about Y, out of the way, then `PKM_FeedCover` 75 degrees about X. The
flash hider, front sight, gas block and carry handle are children of `PKM_Barrel` and come away with
it. `weapon_kit.laminate` is the glued veneer of its stock and grip, for other guns to use.

The HK21E is fed from its left side. Its box is a shared magazine and its belt is in `Belt_HK21`;
`--options Belt_Loose` hangs a loose belt of 25 rounds from the feed and leaves the box off. To cock
it, turn `HK21_CockingHandle` 88 degrees about Z, then slide it, `HK21_CockingPiece` and
`HK21_BoltCarrier` 80 mm to the rear. To take the barrel out, slide `HK21_Barrel` 50 mm forward, turn
it 8 degrees about Z round the ring it bears in, so that its rear end swings out to the right, then draw
it back along its own line. The flash hider and the change handle are its children. To open the feed
cover, hide the box and belt and turn `HK21_FeedCover` 90 degrees about Y.

The RPK wears its 40-round magazine by default; `--options Mag_AK762_Drum` shows it with the 75-round
drum instead. Both are shared magazines with the 30-round magazine's top end and origin, so
`ak762_rpk.place` and `place_drum` take the same matrix as `ak762.place` on another 7.62x39 gun. To work
the bolt, turn `RPK_Selector` 20.7 degrees about X, then move `RPK_BoltCarrier` 86 mm to the rear. It has
no bipod; the barrel is left plain behind the front sight, where one would clamp.

The MAC-10 has its wire stock pushed in and folded over the receiver. To open it, turn `MAC10_StockButt`
-14 degrees about X so that it passes the rear sight, move `MAC10_StockSlide` 148.8 mm to the rear (the
butt and its pin follow), then turn the butt on to -115.6 degrees. To draw the bolt, move `MAC10_Bolt`
54 mm to the rear; the cocking knob follows, and the top round shows through the port. `MAC10_Trigger` turns 12 degrees about X, `MAC10_Selector` 180 degrees about X from full to
semi-automatic, and `MAC10_MagCatch` 5 degrees about X. `MAC10_Safety` moves 6.2 mm to the rear for safe.
The magazine leaves straight down. `--options Suppressor` fits the suppressor, with the stock in or out.

The MP7 has its stock in, its front grip down and its sights folded. To open the stock, move `MP7_Stock`
223 mm to the rear. `MP7_FrontGrip` turns 90 degrees about X to fold under the barrel. To raise the sights,
turn `MP7_FrontSightLeaf` 84.2 degrees and `MP7_RearSightLeaf` -86.8 degrees about X; `MP7_RearSightDrum`
turns about X. To work the action, draw `MP7_CockingHandle` 60 mm and `MP7_Bolt` 64 mm to the rear. Both
selectors turn -17 degrees about X for single shots and -34 for automatic, `MP7_Trigger` -8 degrees,
`MP7_MagCatch` 3 and `MP7_BoltCatch` 4. The magazine leaves straight down. For the short magazine, hide the
collection `Mag_40` and show `Mag_20`; the red dot is `Sight_M68` and the suppressor `Suppressor`.

To work the TEC-9's action, move `TEC9_Bolt` 66 mm to the rear; the cocking handle follows along its slot, and
the top round shows through the port. `TEC9_Trigger` turns 10 degrees about X and `TEC9_MagCatch` 6. The
magazine leaves straight down. It has no options.

To work the Steyr TMP's action, move `TMP_Bolt` and `TMP_CockingHandle` 38 mm to the rear together.
`TMP_Trigger` turns 8 degrees about X. `TMP_Selector` slides 3 mm to either side, `TMP_MagCatch` 1.2 mm to
the right, `TMP_BoltCatch` 3 mm up and `TMP_TakedownLatch` 3 mm down. The magazine leaves straight down. The
collection `Barrel_Sleeve` holds the long sleeve and `Suppressor` the suppressor; both screw onto the same
thread, so show one at a time.

The sawn-off shotgun is an IZh-43 cut to 305 mm of barrel. To open it, turn `SawnOff_TopLever` 30 degrees
about Z, to the right, and `SawnOff_Barrels` 36 degrees about X; the fore-end, extractor and both shells
are its children and follow. The extractor and shells then lift 6 mm along the bores, and
`SawnOff_ShellLeft` and `SawnOff_ShellRight` draw straight out. `SawnOff_TriggerFront` (right barrel) and
`SawnOff_TriggerRear` (left) each turn 11 degrees about X. `SawnOff_Safety` slides 5 mm forward along the
tang.

The Saiga-12K's stock folds to the gun's left: turn `SAIGA12_Stock` -180 degrees about
(0, 0.0541, 0.9985), through its own origin; its lid, butt plate and sling loop follow. To work the bolt,
turn `SAIGA12_Selector` 20.7 degrees about X, then move `SAIGA12_BoltCarrier` 86 mm to the rear; the flap
that closes the port is its child. With the selector up, its thumb piece stops the handle. `SAIGA12_Trigger`
turns up to -14 degrees about X and `SAIGA12_MagCatch` 12 degrees. The magazine leaves straight down. The
stock and grip are shared with the AK-103, in `weapon_kit.ak.folding_stock` and `weapon_kit.ak.black_grip`.

The M1911A1's moving parts sit on their own pivots and move along or about X, Y and Z. To lock the
slide open, move `M1911A1_Slide` 48.2 mm back (its sights, bushing and spring plug follow), turn
`M1911A1_Hammer` -58 degrees and `M1911A1_SlideStop` -4.6 degrees about X. The magazine leaves along
the handle: 37 mm back for every 120 mm down. A gun whose unwrapped surface folds over itself can pass
`apart=True` to `weapon_kit.build.texture`, as this one does.

The CZ 75B is posed in the same way. To lock its slide open, move `CZ75_Slide` 46 mm back (its sights
and pins follow), turn `CZ75_Hammer` -58 degrees and `CZ75_SlideStop` -3 degrees about X, and move
`CZ75_Barrel` 3 mm back and 0.15 mm down and turn it -0.85 degrees about X. The magazine leaves along
the handle: 35.5 mm back for every 120 mm down.

The Mark 23 is posed in the same way. To lock its slide open, move `MK23_Slide` 53.2 mm back (its
sights follow), turn `MK23_Hammer` -49 degrees and `MK23_SlideStop` 4.5 degrees about X, and move
`MK23_Barrel` 3 mm back and turn it -0.8 degrees about X (the suppressor follows it). `MK23_Safety`
turns -25 degrees to safe and `MK23_Decocker` 18 degrees to drop the hammer. The magazine leaves along
the handle: 38.1 mm back for every 120 mm down.

The Browning Hi-Power is posed in the same way. To lock its slide open, move `HP35_Slide` 45 mm back
(its rear sight and extractor follow), turn `HP35_Hammer` -54 degrees and `HP35_SlideStop` 3 degrees
about X, and move `HP35_Barrel` 2.5 mm back and turn it -0.72 degrees about X. With the slide shut the
hammer cocks at -45 degrees, and `HP35_SafetyLeft` and `HP35_SafetyRight` turn -12 degrees to safe. The
magazine leaves along the handle: 26.8 mm back for every 120 mm down.

The Tokarev TT-33 is posed in the same way. To lock its slide open, move `TT33_Slide` 46 mm back (its
sights, extractor and bushing follow), turn `TT33_Hammer` -78 degrees and `TT33_SlideStop` 2.5 degrees
about X, and move `TT33_Barrel` 3.5 mm back and 1.55 mm up and turn it -2 degrees about X. With the
slide shut the hammer cocks at -55 degrees. `TT33_Trigger` slides 3.5 mm straight back. The magazine
leaves along the handle: 24.4 mm back for every 120 mm down.

The FN Five-seveN is posed in the same way. To lock its slide open, move `FN57_Slide` 52 mm back (its
breech, sights and grip pads follow) and turn `FN57_SlideStop` 3 degrees about X. The barrel stays where
it is and the hammer is hidden inside, so it is not built. `FN57_Trigger` turns 9 degrees about X. To
release the magazine, press `FN57_MagazineCatch` 1.5 mm towards the right side. The magazine leaves
along the handle: 33.3 mm back for every 120 mm down.

The IMI Desert Eagle is posed in the same way. To lock its slide open, move `DEagle_Slide` 75 mm back
(its bolt, rear sight, safety and gas piston follow), turn `DEagle_Hammer` -62 degrees and
`DEagle_SlideStop` 2.2 degrees about X. The barrel stays where it is. The gun has no ejection port: the
bolt's head and the chamber show only in the gap that opens as the slide goes back. With the slide shut
the hammer cocks at -50 degrees, `DEagle_Trigger` turns 8 degrees and `DEagle_Safety` 10 degrees to safe,
both levers together. The magazine leaves along the handle: 19.4 mm back for every 120 mm down.

The Colt Python is a revolver, so it has no magazine. To open it, slide `Python_ThumbLatch` 3 mm back and
turn `Python_Crane` 88 degrees about Y, which swings the cylinder out to the left. `Python_Cylinder` is its
child and turns on its own axis, also about Y: a chamber lies in line with the bore at every 60 degrees.
`Python_Ejector` and `Python_Round_1` to `Python_Round_6` are the cylinder's children. With the cylinder out,
move `Python_Ejector` 19 mm back to push the cases out; hide the rounds, or move them back with it.
`Python_Hammer` turns -42 degrees about X to cock and `Python_Trigger` 15 degrees about X.

## Equipment

Built in the game's axes through `kit_common.game()` (up +Y, forward -Z; Blender is Z up). A
high-detail source is baked onto a mid-poly mesh at 1024 (2048 for the heartbeat sensor's
legends); `--bake` bakes, exports the `.glb` and writes the baked images to the item's
`textures/`. Sockets (`socket.hand`, `socket.pin`, `socket.spoon`, `socket.attach`,
`socket.face`, `socket.eye`, `socket.head`) are empties exported as glTF nodes. Grenades keep
their spoon and pin as child meshes pivoted where they turn.

The breaching charge and the door camera, and the first flashbang and frag
(`build_primitive.py`), are plain primitives with flat materials: no textures.

The objective bomb is stage scenery for the defuse mission, about 5,800 triangles, with its front to +X
and its origin on the floor at `socket.floor`. Everything hangs from `Bomb_Case`. These are the parts the
game drives, with axes in Blender's terms (its Y runs across the case and is -Z in the game):

- `Bomb_Lid` stands open. Turn it 105 degrees about Y to shut it, and `Bomb_Latch_Left` and
  `Bomb_Latch_Right` -160 degrees about Y to fasten them.
- `Bomb_TimerFace` is one flat rectangle, 140 x 40 mm, with its picture across the whole of it (896 x 256,
  showing 05:00). The picture is the material's emission alone, so swap that one texture to change the figures.
  `socket.screen` sits on its centre with +Z out of it.
- `Bomb_Lamp_Red`, `Bomb_Lamp_Amber` and `Bomb_Lamp_Green` each have a material of the same name; its emission
  strength is the lamp. Red is lit by default, at 0.5.
- `Bomb_Wire_Red`, `_Blue`, `_Yellow`, `_Green` and `_Black` each have a cut version, `Bomb_Wire_Red_Cut` and so
  on, with the same origin. In the `.blend` they are in the hidden collection `Wires_Cut`. A glb cannot hide a
  part, so they are in a file of their own, `objective_bomb_wires_cut.glb`: load both at the same place, then
  show one and hide the other.
- `Bomb_Key` turns about the line out of the sloping panel, (0.759, 0, 0.651).

The case and its contents share one 2048 set; the wires, whole and cut, share a 512 one, which keeps the
second file small.

The battering ram is a one-man door ram, 580 mm long, about 2,900 triangles on one 2048 set. It strikes
along -Z (Blender's +Y) and its origin is in the strong hand, at `socket.hand`. Everything hangs from
`Ram_Body`:

- `Ram_Handle_Rear` is the fixed hoop. Its `socket.hand` has -Z along the grip towards the plate, which
  is 5 degrees up from level, and +Y away from the tube.
- `Ram_Handle_Front` is drawn upright and turns about X on its hinge: 45 degrees back to its rear stops,
  where it lies when nobody holds it, and -20 degrees to its front ones. `socket.hand_front` is its child
  and swings with it, with -Z towards the plate and +Y up while the handle is upright.
- `socket.strike` is in the middle of the striking face with +Z out of it, along the blow.

The flexi-cuffs are two nylon straps, each 9 mm wide, 1.6 mm thick and 356 mm long, through one 30 x 25 x 12.6 mm
locking block. A glb cannot hide a part, so each form has a file of its own; all three share one 1024 set. In the
`.blend` they are in the collections `Open`, `Closed` and `Folded`, and only `Open` shows.

- `flexi_cuffs_open.glb` (`FlexiCuffs_Open`, 1,156 triangles) has both loops 104 mm across. `socket.hand` and the
  origin are in the middle of the block, with -Z ahead towards the wrists and +Y up. The tails point back to the hand.
- `flexi_cuffs_closed.glb` (`FlexiCuffs_Closed`, 1,076 triangles) is drawn in round wrists of 48 x 60 mm and lies the
  same way about the same origin, so it can replace the open pair on the spot. `socket.wrist_left` is 42 mm along -X and
  `socket.wrist_right` 42 mm along +X, 84 mm apart. Each has +Y down the forearm to the hand and +Z out of the palm,
  away from the other wrist. The forearms run along the file's Y, and the tails stick out behind the wearer along +Z.
- `flexi_cuffs_folded.glb` (`FlexiCuffs_Folded`, 1,292 triangles) hangs with the block at the bottom, 47 x 111 mm.
  `socket.attach` and the origin are on its flat back at the height of the rubber band, with +Z out of the vest and
  +Y up.

`--out FILE.blend` makes the meshes again with the tracked textures.

The combat knife is 302 mm long with a 178 mm clip-point blade. The knife and its sheath have a file each, on one 1024 set,
and both files have the middle of the grip as their origin: load them at the same place and the knife is in its sheath. For
the knife or the sheath alone, load that file alone. The blade lies along -Z with its spine up.

- `combat_knife.glb` (`knife`, 1,980 triangles) has `socket.hand` at the origin, with -Z along the blade and +Y up to the
  spine, and `socket.tip` at the point, with +Z out of it and +Y up to the spine.
- `combat_knife_sheath.glb` (`sheath`, 1,762 triangles with its strap) has `socket.knife` where the knife's origin goes, with
  the axes of `socket.hand`. `socket.attach` is on the back of the belt loop, 26.6 mm along -X, with +Z out of the wearer
  and +Y up, towards the pommel, so the knife hangs point down.
- The strap is in two halves, `sheath.strap_cap` over `sheath.strap_stud`, each with its origin on the edge it opens about.
  To undo it, turn the cap's half +105 degrees about the file's Z (-105 about Blender's Y) and the stud's half the other
  way. The knife then draws along +Z without touching the sheath or the strap; the build checks this every 2 mm. With the
  strap done up the guard does not pass.

`--out FILE.blend` works here too.

The baked kit builds run the asset QA in `skills/qa/blender-asset-qa/scripts`; set
`BLENDER_ASSET_QA` to another folder holding `qa_check.py` to use that one instead.

The ballistic shield is carried on the left arm, which leaves the right hand for a pistol. It is 510 mm wide, 910 mm tall
and 25 mm thick at the edge, and its window's middle is 275 mm above the hand and 195 mm below the top. The glass
(`ballistic_shield.glass`), strap and handle are children of the shield, each with its origin in its middle; the strap's is
midway between the bars it hangs from. The glb's origin is the middle of the grip. `socket.hand` is there and
`socket.forearm` is inside the strap, both with X along the grip, Y up the forearm towards the hand and Z out of the back
towards the bearer. The build bakes one 2K set and writes two glbs: `ballistic_shield.glb`, which is plain, and
`ballistic_shield_police.glb` with the `ballistic_shield.police` panel, which stays hidden in the collection
`Panel_Police` of the `.blend` and of the copy in `out/masters/`. `--out FILE.blend` makes the plain meshes again with the
tracked textures.

The night vision goggles (`equipment/optics/an_pvs7`) come with their helmet mount: a bracket that clamps under the
front rim of the PASGT helmet, a strap over the crown to a hook on the back rim, and an arm that swings at the brow. The
goggles are 150 mm long, 155 mm wide over the battery cap and 101 mm tall over the latch; with the mount they come to
about 6,500 triangles on one 2K set, and the glass has a 256 picture of its own. The bracket is the root, the arm hangs
from it and the goggles from the arm, each with its origin on its pivot or in its middle:

- `an_pvs7.arm` is down at rest. Turn it 115 degrees about its own +X (the same axis in Blender and in the game) to stow
  the goggles above the brow. Past 120 degrees the shoe meets the bracket.
- `an_pvs7.focus_ring` and `an_pvs7.battery_cap` turn on their own middles. `an_pvs7.switch` points at OFF; turn it 35
  degrees about the game's +Z for ON and 70 for IR. `an_pvs7.eyecup_left` and `an_pvs7.eyecup_right` are named for the
  wearer's eyes.
- `an_pvs7.glass_front` (objective and infra-red lamp) and `an_pvs7.glass_rear` (both eyepieces) have a material of their
  own. For a faint green glow, load `an_pvs7_glow.glb`, hang its one part, `an_pvs7.glass_rear_on`, from
  `an_pvs7.glass_rear` with no offset, and hide the latter. Off is the default. The glow alone is the picture
  `textures/an_pvs7_glow.png`, laid out like `an_pvs7_glass.png`, for the material's emission.

The glb's origin and axes are the helmet's: load both at the same place and it fits. `socket.mount` meets the helmet's
`socket.goggles`, as the other goggles' does; it is at (0, 12.5, 1.6) mm and pitched back 28.6 degrees, so mate the two
sockets and do not lay the glb's origin on `socket.goggles`. `socket.head`, on the goggles, is the wearer's own when they are
down. The eyepieces are 20.5 mm in front of the eyes, which are 87.2 mm in front of the wearer's `socket.head`, 64 mm apart,
with the helmet seated 22 mm above and 6 mm behind that point and pitched 6 degrees front down. `--helmet FILE.glb` adds
the helmet to the copy in `out/masters/`, hidden, for pictures; it is never in the glbs.

## Armour

Helmets, vests and plates are built like the equipment, on `lib/kit_common.py` in the game's axes, but
call `kc.category("armour")` first so their `.blend`, `.glb` and stills go to the armour folders.
`socket.head` on a helmet is the wearer's head point, -Z forward. Where a model is rebuilt from a
licensed reference model (the PASGT helmet is from a CC0 model by miloko73), `tools/modelstudy.py`
measures the reference and compares each build with it; see `skills/armour/model-study`.

The helmet comes in seven covers, each its own glb from one shared normal and roughness set:
`od` (`pasgt_helmet.glb`), `woodland`, `desert`, `chocolate_chip`, `urban`, `dpm` and `snow`
(`pasgt_helmet_<finish>.glb`). The camouflage is the game's own library, sampled by position. It
has `socket.head` and `socket.goggles`, where the goggles' `socket.mount` goes. Worn with goggles on
the face, the helmet sits 26 mm higher on the head than without.

Every glb written by `kc.export_glb` embeds its images as JPEG at quality 95.

## Skills

How to research, build and check a model is written up as skills: start at
[`skills/README.md`](skills/README.md).

## License 

Code is MIT

Trademarks are their own respective owners.


