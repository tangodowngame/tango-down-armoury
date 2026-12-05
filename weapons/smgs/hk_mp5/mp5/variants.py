from . import k_foregrip, k_plain, k_receiver, pdw_stock, sd_handguard, sd_suppressor

K_TRIM = ("MP5_Steel", "MP5_Furniture", "MP5_Mag")

VARIANTS = {
    "pdw": {
        "collections": (k_receiver.COLLECTION, k_foregrip.COLLECTION, pdw_stock.COLLECTION),
        "drop": ("MP5_Receiver", "MP5_CockingTube", "MP5_CockingHandle", "MP5_Barrel",
                 "MP5_FrontSight", "MP5_Handguard", "MP5_TriggerHousing"),
        "stock": "pdw",
        "trim": K_TRIM,
    },
    "k": {
        "collections": (k_receiver.COLLECTION, k_foregrip.COLLECTION, k_plain.COLLECTION),
        "drop": ("MP5_Receiver", "MP5_CockingTube", "MP5_CockingHandle", "MP5_Barrel",
                 "MP5_FrontSight", "MP5_Handguard", "MP5_TriggerHousing", "MP5K_Barrel"),
        "stock": "none",
        "trim": K_TRIM,
    },
    "sd6": {
        "collections": ("Stock_Slide", sd_suppressor.COLLECTION, sd_handguard.COLLECTION),
        "drop": ("MP5_Barrel", "MP5_FrontSight", "MP5_Handguard"),
        "stock": "slide",
    },
    "sd5": {
        "collections": ("Stock_Fixed", sd_suppressor.COLLECTION, sd_handguard.COLLECTION),
        "drop": ("MP5_Barrel", "MP5_FrontSight", "MP5_Handguard"),
        "stock": "fixed",
    },
}
COLLECTIONS = (k_receiver.COLLECTION, k_foregrip.COLLECTION, pdw_stock.COLLECTION,
               k_plain.COLLECTION, sd_suppressor.COLLECTION, sd_handguard.COLLECTION)
MODULES = (k_receiver, k_foregrip, pdw_stock, k_plain, sd_suppressor, sd_handguard)
