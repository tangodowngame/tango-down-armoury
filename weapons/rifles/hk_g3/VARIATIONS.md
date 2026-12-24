# G3 variations: brief

The G3 build makes one rifle: the G3A3, with olive furniture, the wide handguard, a fixed stock
and an optional suppressor. The real rifle was sold as a family, and most of that family differs
by a stock, a barrel or something clamped on top. This brief covers a collapsible stock and a
scope first, then the parts that get cheap once those two exist.

## What to build

| Order | Variation | New parts | Reused |
|---|---|---|---|
| 1 | G3A4, collapsible stock | end cap, two struts, butt, release lever | everything forward of the end cap |
| 2 | Scope on a claw mount | claw mount, scope | any stock |
| 3 | CCO on the same mount | rail top for the mount | shared CCO |
| 4 | G3SG/1 | cheek riser | scope, mount, wide handguard |
| 5 | G3KA4 carbine | short barrel, short handguard and cocking tube | G3A4 stock |

Items 1 and 2 are the request. I would do 3 in the same pass, since it only adds a rail to a mount
we will already have. Items 4 and 5 can wait until somebody wants them.

The real G3SG/1 has a bipod. Leave it off: the game doesn't use them.

## 1. Collapsible stock (G3A4)

IMFDB gives 840 mm collapsed and 1025 mm extended, so the stock travels 185 mm. The receiver is
ready for it: the pressed channel down each side is 265 mm long and 10 mm high, and that is where
the struts slide. The MP5's struts are 8 mm high, so the same section fits.

- The MP5 already has this stock (`mp5/stocks.py`, `_slide`, `_slide_mount` and `_latch`). Move
  those shapes into `lib/weapon_kit/hk_rifle` with sizes and positions as arguments, then call
  them from both guns. The HK33A3 has the same stock, so it gets one for the price of a table of
  numbers.
- The fixed stock's end cap can't be reused as it stands. It flares to meet the stock, and on the
  G3A4 it closes the receiver by itself.
- Butt and struts are one object, with its origin set so that a slide of 185 mm along Y collapses
  it. The release lever is a separate object with its origin on its pivot.
- The strut ends must stay inside the channel at full extension and stop short of its front end
  when collapsed.
- The fixed stock, butt plate and stock fittings come to 3,128 triangles. The new stock should
  cost no more.

References: `imfdb-08-G3A4.jpg` (collapsed, right side) and `imfdb-09-G3A4-Slimline.jpg`
(extended, left side). Both are under 800 px wide. They settle the outline, not the detail, so
the MP5's stock is the better guide close up.

## 2. Scope and claw mount

The claw dents are already pressed into the receiver, in two pairs 70 mm apart. The MP5's claw
bridge (`dot_sight.bridge`, with its lever and clamp screw) grips the same way, and should move
into the shared package too.

One thing to plan for: the base plate of the rear sight sits over the rear pair of dents and
stands about 1.5 mm proud of the receiver. The MP5's bridge won't drop straight on. The G3's has
to step over that plate, or stop short of it with the claws reaching back.

For the scope I recommend a plain 4x24 on a straight tube, like the Hensoldt Fero Z24 the
Bundeswehr used on this rifle (that is from memory; the only source I have ties the Z24 to the
HK33). Build it in `weapons/attachments` beside the CCO, baked once, so the HK33 can take it as
well. The PSG1 has a scope of its own, but it is bigger (47 mm across the front) and its mount is
built around the PSG1's receiver.

- The eyepiece passes above the rear sight drum. Allow at least 1 mm.
- Nothing may overhang the ejection port or the path of the cocking handle.
- Lenses use the CCO's lens material, so the game needs no new shader.
- We have no picture of the scope yet. It needs a fetch before the blockout, along with the two
  G3SG/1 pictures on IMFDB that the first fetch left out (it had reached its limit of ten).

## How it fits the build

Follow the M16 family: a `VARIANTS` table naming the collections each rifle shows, and
`--variant G3A4` on the command line. The M16 and MP5 each have their own `show_variant`. A third
copy would be one too many, so put it in `lib/weapon_kit/gun.py` for the G3 to use. (Moving the
other two over is a separate job.)

The scope, CCO and suppressor stay options, so any of them can go on any variant. The G3A3 stays
the default.

New texture sets: `StockSlide` for the G3, `ScopeMount` for the G3, and `Scope4x24` shared. The
existing three sets do not change.

## Done means

- G3A4 measures 1025 mm extended and 840 mm collapsed, within 2 mm.
- All 31 G3A3 meshes and the 53 MP5 meshes hash the same before and after the shared code moves.
- Asset QA passes with UVs on the baked master, for each variant and option.
- Clearance is run with the stock at both ends of its travel, and with each sight fitted.
- Renders beside the reference photos, from both sides and three-quarter, for each variant.

## Decisions for you

1. Which scope: the 4x24 above, or the larger Zeiss 1.5-6x42 that belongs on a G3SG/1 (also from
   memory)? I would take the 4x24, because it suits the ordinary rifle and carries over to the HK33.
2. Which furniture colour for the G3A4? The photos show a mix of green and black on one rifle. I
   would keep it olive to match the G3A3.
3. Should the game be able to slide the stock in play, or only show it in or out? The mesh is the
   same either way, so this only decides whether we also ship a collapsed pose.
