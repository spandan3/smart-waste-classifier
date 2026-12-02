"""Disposal guidance for each class the model predicts.

Rules vary by municipality, so the advice is general and the UI tells people to
check their local guidelines.
"""

GUIDANCE: dict[str, dict] = {
    "cardboard": {
        "label": "Cardboard",
        "bin": "recycling",
        "bin_label": "Recycling (paper & cardboard)",
        "tips": [
            "Flatten boxes so they take up less space.",
            "Remove plastic tape, packing foam and labels where you can.",
            "Keep it dry: wet or greasy cardboard (like pizza boxes) usually goes in compost or trash.",
        ],
        "fact": "Cardboard can be recycled 5–7 times before the fibres get too short to reuse.",
    },
    "glass": {
        "label": "Glass",
        "bin": "recycling",
        "bin_label": "Recycling (glass)",
        "tips": [
            "Rinse bottles and jars and remove metal lids (recycle those with metal).",
            "Broken glass, mirrors, window glass and drinking glasses are not accepted. Wrap and put in trash.",
            "Some areas collect glass separately or have bottle-deposit returns.",
        ],
        "fact": "Glass can be recycled endlessly without losing quality.",
    },
    "metal": {
        "label": "Metal",
        "bin": "recycling",
        "bin_label": "Recycling (cans & metal)",
        "tips": [
            "Empty and rinse cans; labels can stay on.",
            "Clean aluminium foil and trays are usually accepted, so scrunch foil into a ball.",
            "Batteries, propane tanks and aerosols that aren't empty need special drop-off.",
        ],
        "fact": "Recycling aluminium uses about 95% less energy than making it from raw ore.",
    },
    "paper": {
        "label": "Paper",
        "bin": "recycling",
        "bin_label": "Recycling (paper & cardboard)",
        "tips": [
            "Newspaper, office paper, envelopes and magazines are all fine.",
            "Shredded paper may need to be bagged. Check local rules.",
            "Tissues, paper towels and soiled paper go in compost or trash, not recycling.",
        ],
        "fact": "Recycling one tonne of paper saves roughly 17 trees and 26,000 litres of water.",
    },
    "plastic": {
        "label": "Plastic",
        "bin": "recycling",
        "bin_label": "Recycling (containers)",
        "tips": [
            "Rinse bottles and containers and put the caps back on.",
            "Check the resin number: #1 (PET) and #2 (HDPE) are the most widely accepted.",
            "Plastic bags and film jam sorting machines, so return them to store drop-offs instead.",
        ],
        "fact": "Only about 9% of all plastic ever made has been recycled, so reducing and reusing matter most.",
    },
    "trash": {
        "label": "Trash",
        "bin": "landfill",
        "bin_label": "Garbage (landfill)",
        "tips": [
            "This item doesn't look recyclable. Check if it can be reused or repaired first.",
            "Food scraps and soiled paper can often go in a green/compost bin instead.",
            "Electronics, batteries and hazardous items need special drop-off, never the garbage.",
        ],
        "fact": "Contamination from non-recyclables is one of the main reasons recycling loads get rejected.",
    },
}
