"""Generate the seed dataset at src/eyecandy_mcp/data/techniques.json.

Technique names and slugs match the technique index on https://eyecannndy.com/.
Categories, descriptions and tags are original summaries written for this project,
not copied from the site. Edit the JSON (or use the eyecandy_save_technique tool)
to refine them and add examples.

Run: uv run python scripts/build_seed.py
"""

import json
from pathlib import Path

CATEGORIES = {
    "camera-movement": "Camera Movement",
    "angle-framing": "Angle & Framing",
    "lens-optics": "Lens & Optics",
    "editing-transitions": "Editing & Transitions",
    "time-speed": "Time & Speed",
    "vfx-compositing": "VFX & Compositing",
    "light-color": "Light & Color",
    "animation-craft": "Animation & Craft",
    "style-aesthetic": "Style & Aesthetic",
    "format-subject": "Format & Subject",
}

# (slug, name, category, description, tags)
T = [
    ("aerial", "Aerial", "camera-movement", "Shots taken from high above, usually by drone or helicopter, revealing scale and geography.", ["drone", "establishing", "scale"]),
    ("trip", "Altered state", "style-aesthetic", "Visuals that mimic intoxication, dreams or hallucination through warping, color and time distortion.", ["psychedelic", "hallucination", "surreal"]),
    ("traditional", "Animation", "animation-craft", "Hand-drawn or frame-by-frame animation, used alone or inside live action.", ["2d", "hand-drawn", "cel"]),
    ("anthropomorphism", "Anthropo", "style-aesthetic", "Objects, animals or products given human faces, traits or behaviour.", ["character", "personification"]),
    ("arc-movement", "Arc", "camera-movement", "The camera travels on a curved path around the subject while keeping it framed.", ["orbit", "circular", "dolly"]),
    ("architexture", "Architexture", "style-aesthetic", "Buildings and built surfaces framed as graphic texture and pattern.", ["architecture", "pattern", "geometry"]),
    ("bolt-cam", "Bolt Cam", "camera-movement", "Very fast, precise robotic-arm camera moves, often paired with high-speed footage in product and food spots.", ["robotic", "motion control", "high speed", "product"]),
    ("boomerang", "Boomerang", "time-speed", "A short clip that plays forward, then backward, in a loop.", ["loop", "reverse"]),
    ("breakdown", "BTS", "format-subject", "Behind-the-scenes footage that shows how a shot or effect was made.", ["behind the scenes", "making of"]),
    ("bullet-time", "Bullet Time", "time-speed", "Time freezes or crawls while the viewpoint appears to move around the subject, often shot with a camera array.", ["camera array", "frozen time", "slow motion"]),
    ("camera-roll", "Camera Roll", "camera-movement", "The camera rotates around its lens axis, spinning the horizon.", ["rotation", "barrel roll", "disorienting"]),
    ("central-framing", "Central Framing", "angle-framing", "The subject sits dead center in a symmetrical composition.", ["symmetry", "composition"]),
    ("choreo", "Choreo", "format-subject", "Dance and choreographed movement staged for the camera.", ["dance", "movement", "performance"]),
    ("cinemagraph", "Cinemagraph", "vfx-compositing", "A still image where one small element moves in a seamless loop.", ["loop", "still", "living photo"]),
    ("close-up", "Close-Up", "angle-framing", "A tight shot of a face or detail that fills the frame.", ["shot size", "detail", "emotion"]),
    ("collage", "Collage", "animation-craft", "Cut-out photos, textures and graphics layered into a collage, often animated.", ["cut-out", "paper", "layers"]),
    ("color-shift", "Color Shift", "light-color", "Sudden or gradual changes in a scene's palette or grade.", ["grade", "palette", "hue"]),
    ("conveyor", "Conveyor", "style-aesthetic", "Subjects or objects move through frame in a continuous line, as if on a conveyor belt.", ["procession", "loop", "lateral"]),
    ("crash-transition", "Crash cut", "editing-transitions", "An abrupt cut to a jarringly different scene, often from loud to silent.", ["smash cut", "contrast", "shock"]),
    ("cut-ins", "Cut-ins", "editing-transitions", "Brief inserted shots of details within a scene to stress an action.", ["insert", "detail"]),
    ("datamosh", "Datamosh", "vfx-compositing", "Corrupted video compression lets motion from one shot smear the pixels of another.", ["glitch", "compression", "i-frame"]),
    ("model", "Diorama", "animation-craft", "Miniature sets or models filmed so they read as a small world.", ["miniature", "model", "practical"]),
    ("distortions", "Distortions", "vfx-compositing", "Warping, stretching or bending the image through lenses, glass or digital effects.", ["warp", "refraction"]),
    ("dolly-shot", "Dolly", "camera-movement", "The camera moves toward or away from the subject on a dolly or track.", ["push in", "pull out", "track"]),
    ("dolly-zoom", "Dolly Zoom", "lens-optics", "The camera dollies while the lens zooms the opposite way, so the subject keeps its size while the background stretches or squeezes.", ["vertigo", "zoom", "dolly", "perspective"]),
    ("double-dolly", "Double Dolly", "camera-movement", "Actor and camera both ride dollies, so the subject glides through the scene without walking.", ["glide", "dolly", "dreamlike"]),
    ("double-exposure", "Double Exposure", "vfx-compositing", "Two images superimposed in the same frame.", ["superimpose", "overlay", "blend"]),
    ("dreamcore", "Dreamcore", "style-aesthetic", "Nostalgic, uncanny, dreamlike imagery with soft colors and liminal spaces.", ["liminal", "nostalgia", "uncanny"]),
    ("duplication", "Duplication", "vfx-compositing", "The same subject appears several times in one frame.", ["clone", "multiplication"]),
    ("dutch-angle", "Dutch Angle", "angle-framing", "The camera is tilted so the horizon slants, suggesting unease.", ["canted", "tilt", "tension"]),
    ("dystopian", "Dystopian", "style-aesthetic", "Bleak, oppressive futuristic worlds and imagery.", ["sci-fi", "bleak", "future"]),
    ("echo-printing", "Echo print", "time-speed", "Copies of earlier frames are blended over the current one, leaving ghostly trails of motion.", ["trails", "ghosting", "frame blending"]),
    ("epiphany-shot", "Epiphany", "angle-framing", "A shot that marks a character's moment of realization, often a push-in on the face.", ["realization", "push in", "emotion"]),
    ("falling", "Falling", "format-subject", "Subjects, objects or the camera itself falling through space.", ["gravity", "drop"]),
    ("undercranking", "Fast Motion", "time-speed", "Footage shot at a low frame rate and played at normal speed, so action looks sped up.", ["undercrank", "speed up", "timelapse"]),
    ("glitch", "Feedback", "vfx-compositing", "Video feedback loops and glitch artifacts that repeat and smear the image.", ["glitch", "loop", "analog"]),
    ("first-person-pov", "First-Person", "angle-framing", "The camera sees through a character's eyes.", ["pov", "subjective"]),
    ("fisheye", "Fisheye", "lens-optics", "An ultra-wide lens with strong barrel distortion.", ["wide", "distortion", "skate"]),
    ("fixed-camera", "Fixed Cam", "camera-movement", "A camera locked in one position for the whole shot while the action plays out inside the frame.", ["static", "locked off", "tripod"]),
    ("flash-cut", "Flash Cut", "editing-transitions", "Shots only a few frames long, flashed between longer shots.", ["subliminal", "rapid"]),
    ("digital-overlay", "Floating UI", "vfx-compositing", "Interfaces, text or HUD graphics composited as if floating in the scene.", ["hud", "interface", "screen"]),
    ("focal-shift", "Focal shift", "lens-optics", "Focus racks from one subject to another during the shot.", ["rack focus", "pull focus"]),
    ("fourth-wall", "Fourth Wall", "format-subject", "A character acknowledges the audience, often looking or speaking into the lens.", ["direct address", "meta"]),
    ("fpv-drone", "FPV Drone", "camera-movement", "Fast, agile first-person-view drone flights through spaces.", ["drone", "fpv", "fly-through"]),
    ("freeze-frame", "Freeze Frame", "time-speed", "The picture stops on a single frame while the sequence continues.", ["still", "pause"]),
    ("generative", "Generative", "animation-craft", "Visuals made by code, algorithms or AI systems.", ["code", "ai", "procedural"]),
    ("digital-gesture", "Gesture", "vfx-compositing", "Hand gestures that seem to trigger or shape digital effects.", ["hands", "interaction", "magic"]),
    ("ground-shot", "Ground Level", "angle-framing", "The camera sits on or just above the ground.", ["low", "floor"]),
    ("halation", "Halation", "light-color", "A red-orange glow bleeding around bright highlights, typical of film stock.", ["film", "glow", "highlights"]),
    ("shaky-cam", "Handheld", "camera-movement", "Handheld camera work with visible shake for immediacy.", ["handheld", "documentary", "verite"]),
    ("hard-light", "Hard Light", "light-color", "Direct, undiffused light that casts crisp shadows.", ["shadows", "contrast", "sun"]),
    ("haze", "Haze", "light-color", "Atmospheric haze or smoke that shows light beams and softens depth.", ["atmosphere", "smoke", "god rays"]),
    ("high-angle", "High Angle", "angle-framing", "The camera looks down on the subject.", ["vulnerable", "looking down"]),
    ("infinite", "Infinite Loop", "editing-transitions", "A clip whose end matches its start, so it loops seamlessly.", ["loop", "seamless"]),
    ("interview", "Interview", "format-subject", "Talking-head interview setups and how they are framed.", ["documentary", "talking head"]),
    ("jump-cut", "Jump cut", "editing-transitions", "A cut between two similar shots that makes time jump forward.", ["ellipsis", "time skip"]),
    ("kaleidoscope", "Kaleidoscope", "vfx-compositing", "Mirrored, symmetrical repetitions of the image.", ["mirror", "symmetry", "pattern"]),
    ("lazy-susan", "Lazy Susan", "camera-movement", "The subject turns on a turntable, or the set spins, while the camera holds its position.", ["turntable", "rotation"]),
    ("floating", "Levitation", "vfx-compositing", "People or objects appear to float.", ["float", "zero gravity"]),
    ("light-flash", "Light Flash", "light-color", "Bursts or flashes of light used as accents or transitions.", ["strobe", "flash", "transition"]),
    ("locked-on", "Locked-On", "camera-movement", "The camera is rigged to a subject or object, so it stays fixed in frame while the world moves around it.", ["rig", "mounted", "stabilized"]),
    ("low-angle", "Low Angle", "angle-framing", "The camera looks up at the subject, adding power or scale.", ["hero", "looking up"]),
    ("surrealism", "Magical realism", "style-aesthetic", "Impossible or surreal elements shown matter-of-factly in an otherwise real world.", ["surreal", "impossible"]),
    ("magnification", "Magnification", "lens-optics", "Macro or magnified views of tiny details.", ["macro", "microscope", "detail"]),
    ("masking", "Masking", "vfx-compositing", "Shapes or objects in the frame reveal or hide another image.", ["matte", "reveal", "wipe"]),
    ("match-cut", "Match Cut", "editing-transitions", "A cut between two shots linked by matching shape, motion or composition.", ["graphic match", "continuity"]),
    ("match-motion", "Match motion", "editing-transitions", "A cut hidden inside a movement that carries from one shot into the next.", ["hidden cut", "seamless", "whip"]),
    ("match-split", "Match Split", "vfx-compositing", "The frame splits into sections that line up shapes or movement from different shots.", ["split", "alignment"]),
    ("maximalism", "Maximalism", "style-aesthetic", "Dense frames packed with color, pattern and detail.", ["busy", "color", "excess"]),
    ("mixed-media", "Mixed Media", "animation-craft", "Live action combined with animation, illustration or other media.", ["hybrid", "illustration"]),
    ("morphing", "Morphing", "vfx-compositing", "One shape or face transforms smoothly into another.", ["morph", "transform"]),
    ("motion-blur", "Motion Blur", "time-speed", "Streaks of blur from movement, often from long shutter times.", ["shutter", "streak", "speed"]),
    ("night-vision", "Night Vision", "light-color", "The green, grainy look of night-vision imaging.", ["infrared", "surveillance"]),
    ("object-portal", "Object Portal", "editing-transitions", "A transition through an object, such as a hole, door or lens, into another scene.", ["portal", "transition"]),
    ("as-object", "Object POV", "angle-framing", "The camera takes the viewpoint of an object, such as the inside of a fridge or mailbox.", ["pov", "inanimate"]),
    ("omnidirectional", "Omnidirectional", "lens-optics", "360-degree footage reframed into unusual perspectives.", ["360", "tiny planet", "reframe"]),
    ("overhead", "Overhead", "angle-framing", "A top-down shot looking straight down.", ["top down", "bird's eye", "flat lay"]),
    ("over-the-shoulder", "Over the Shoulder", "angle-framing", "The shot looks past one character's shoulder at another subject.", ["ots", "dialogue"]),
    ("pan", "Pan", "camera-movement", "The camera pivots horizontally from a fixed point.", ["horizontal", "pivot"]),
    ("parallax", "Parallax", "camera-movement", "Foreground and background move at different speeds, stressing depth; also used for 2.5D photo animation.", ["depth", "2.5d", "layers"]),
    ("pass-through", "Pass Through", "camera-movement", "The camera passes through windows, walls or tight gaps.", ["fly-through", "impossible move"]),
    ("pedestal", "Pedestal", "camera-movement", "The camera moves straight up or down without tilting.", ["vertical", "boom", "crane"]),
    ("photogrammetry", "Photogrammetry", "vfx-compositing", "3D scans built from photographs, often shown as point clouds or textured models.", ["3d scan", "point cloud", "gaussian splat"]),
    ("photography", "Photography", "format-subject", "Still photography and photo sequences used in motion work.", ["stills", "photo"]),
    ("pixel-art", "Pixel Art", "animation-craft", "Low-resolution, blocky pixel graphics.", ["8-bit", "retro", "game"]),
    ("probe-lens", "Probe", "lens-optics", "A long, thin probe lens that gets the camera very close to, or inside, tiny spaces.", ["macro", "laowa", "insect eye"]),
    ("product", "Product", "format-subject", "Cinematography built around showing off a product.", ["packshot", "commercial"]),
    ("profile-shot", "Profile", "angle-framing", "The subject is filmed from the side.", ["side view"]),
    ("projections", "Projections", "light-color", "Images projected onto people, objects or surfaces.", ["projector", "projection mapping"]),
    ("quick-cuts", "Quick Cuts", "editing-transitions", "Fast-paced editing with many short shots.", ["montage", "rapid", "rhythm"]),
    ("aspect-ratio-switch", "Ratio Switch", "format-subject", "The frame's aspect ratio changes partway through.", ["aspect ratio", "letterbox"]),
    ("reflections", "Reflections", "angle-framing", "Shots composed around mirrors, water or glass reflections.", ["mirror", "glass", "water"]),
    ("scale-shift", "Scale Shift", "vfx-compositing", "A subject's size relative to its world changes, making it giant or tiny.", ["scale", "giant", "miniature"]),
    ("screen-in-screen", "Screen in Screen", "vfx-compositing", "Screens inside the frame show other footage.", ["screens", "nested", "monitor"]),
    ("set-transition", "Set Transition", "editing-transitions", "The set changes around the subject in camera, moving from one scene to the next in a single shot.", ["in-camera", "oner", "practical"]),
    ("shadow-box", "Shadow Box", "light-color", "Shadow-play staging where silhouettes and cast shadows become the image.", ["shadow play", "silhouette"]),
    ("focal-focus", "Shallow Focus", "lens-optics", "A narrow depth of field that isolates the subject against a blurred background.", ["bokeh", "depth of field"]),
    ("silhouette", "Silhouette", "light-color", "Subjects backlit so they read as dark shapes.", ["backlight", "shape"]),
    ("slit-scan", "Slit-scan", "vfx-compositing", "Images built from thin slices captured over time, producing warped, stretched motion.", ["time slice", "warp"]),
    ("slow-motion", "Slow Motion", "time-speed", "Footage shot at a high frame rate and played back slower than real time.", ["overcrank", "high speed"]),
    ("snorricam", "Snorricam", "camera-movement", "A camera rigged to the actor's body faces them, so they stay fixed while the world moves.", ["body mount", "rig", "disorienting"]),
    ("speed-ramping", "Speed Ramp", "time-speed", "Playback speed changes within one shot, for example from real time to slow motion.", ["ramp", "time remap"]),
    ("split-diopter", "Split Diopter", "lens-optics", "A half-lens that keeps a near and a far subject in focus at once.", ["deep focus", "diopter"]),
    ("split-screen", "Split Screen", "editing-transitions", "The frame is divided to show two or more shots at once.", ["multi-panel", "simultaneous"]),
    ("spotlight", "Spotlight", "light-color", "A tight pool of light picks out the subject against darkness.", ["pool of light", "theatrical"]),
    ("step-printing", "Step-print", "time-speed", "Frames are repeated or dropped to give a stuttering, smeared motion.", ["frame repeat", "stutter", "wong kar-wai"]),
    ("stop-motion", "Stop Motion", "animation-craft", "Physical objects moved a little between single frames to create motion.", ["claymation", "frame by frame"]),
    ("stutter", "Stutter", "editing-transitions", "Short repeated frames or micro-cuts that make motion stutter.", ["repeat", "glitch"]),
    ("stylistic-suck", "Stylistic Suck", "style-aesthetic", "Deliberately crude, lo-fi or 'bad' aesthetics used as a style.", ["lo-fi", "ugly", "diy"]),
    ("tableau-shots", "Tableau", "angle-framing", "A wide, static, staged composition, like a living painting.", ["static", "staged", "symmetry"]),
    ("thermal", "Thermal", "light-color", "Heat-map imagery from thermal cameras.", ["infrared", "heat map"]),
    ("tilt", "Tilt", "camera-movement", "The camera pivots vertically from a fixed point.", ["vertical", "pivot"]),
    ("tilt-shift", "Tilt Shift", "lens-optics", "Selective focus that makes real scenes look like miniatures.", ["miniature", "selective focus"]),
    ("tracking", "Tracking", "camera-movement", "The camera follows a moving subject.", ["follow", "steadicam"]),
    ("transformation", "Transformation", "vfx-compositing", "A subject or setting turns into something else.", ["change", "morph"]),
    ("transition", "Transitions", "editing-transitions", "Inventive ways to move from one shot or scene to the next.", ["transition", "cut"]),
    ("trucking", "Trucking", "camera-movement", "The camera moves sideways, parallel to the subject.", ["lateral", "crab"]),
    ("two-shot", "Two Shot", "angle-framing", "Two subjects share the frame.", ["pair", "dialogue"]),
    ("typography", "Typography", "vfx-compositing", "Text and type as the main visual element.", ["kinetic type", "titles", "text"]),
    ("ultra-wide-zero-d", "Ultra Wide", "lens-optics", "Extremely wide lenses that show huge fields of view with little distortion.", ["wide angle", "rectilinear"]),
    ("underwater", "Underwater", "format-subject", "Footage shot beneath the water's surface.", ["water", "submerged"]),
    ("video-game", "Video Game", "style-aesthetic", "Visual language borrowed from video games.", ["game", "hud", "3d"]),
    ("video-portraits", "Video Portraits", "format-subject", "Moving portraits where subjects hold still for the camera.", ["portrait", "still subject"]),
    ("vignette", "Vignette", "light-color", "Darkened or blurred edges that draw the eye to the center.", ["edges", "falloff"]),
    ("vhs", "Vintage", "style-aesthetic", "Retro looks such as VHS, film grain and old broadcast formats.", ["vhs", "retro", "film grain"]),
    ("void", "Void", "style-aesthetic", "Subjects placed in an empty, featureless space.", ["infinite white", "empty", "minimal"]),
    ("voyeur", "Voyeur", "angle-framing", "Shots framed as if secretly watching, through gaps or windows or from afar.", ["surveillance", "hidden"]),
    ("wandering", "Wandering", "camera-movement", "A drifting camera that roams the space without a fixed subject.", ["drift", "floating"]),
    ("wierdcore", "Weirdcore", "style-aesthetic", "Unsettling, low-fi internet imagery mixing odd text, clip art and liminal spaces.", ["internet", "uncanny", "liminal"]),
    ("whip-pan", "Whip Pan", "camera-movement", "A pan so fast the image blurs, often used to hide a cut.", ["swish pan", "transition"]),
    ("wide-shot", "Wide shot", "angle-framing", "A shot showing the full subject within its surroundings.", ["establishing", "shot size"]),
    ("wigglegram", "Wigglegram", "vfx-compositing", "Frames from slightly different viewpoints alternate quickly, creating a jittery 3D effect.", ["stereo", "3d", "jitter"]),
    ("worms-eye", "Worms-Eye", "angle-framing", "An extreme low angle looking straight up from the ground.", ["extreme low", "looking up"]),
    ("x-ray", "X-Ray", "vfx-compositing", "See-through imagery that reveals what is inside people or objects.", ["see-through", "inside"]),
    ("zoetrope", "Zoetrope", "animation-craft", "Sequential figures on a spinning drum or platter that animate when strobed or filmed.", ["3d zoetrope", "strobe", "loop"]),
    ("zoom-in", "Zoom", "lens-optics", "Changing focal length to move closer or farther, including crash zooms and infinite zooms.", ["crash zoom", "infinite zoom", "focal length"]),
]

# A few related links to seed the graph.
RELATED = {
    "dolly-zoom": ["dolly-shot", "zoom-in"],
    "dolly-shot": ["dolly-zoom", "trucking", "tracking"],
    "snorricam": ["locked-on", "camera-roll"],
    "locked-on": ["snorricam", "fixed-camera"],
    "slow-motion": ["speed-ramping", "bullet-time", "undercranking"],
    "speed-ramping": ["slow-motion", "undercranking"],
    "match-cut": ["match-motion", "transition"],
    "match-motion": ["match-cut", "whip-pan"],
    "whip-pan": ["pan", "match-motion"],
    "datamosh": ["glitch", "stutter"],
    "low-angle": ["worms-eye", "high-angle"],
    "worms-eye": ["low-angle", "ground-shot"],
    "tilt-shift": ["model", "focal-focus"],
    "step-printing": ["echo-printing", "stutter"],
    "dreamcore": ["wierdcore", "surrealism"],
}


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "src" / "eyecandy_mcp" / "data" / "techniques.json"
    slugs = [t[0] for t in T]
    assert len(slugs) == len(set(slugs)), "duplicate slug"
    for slug, rel in RELATED.items():
        assert slug in slugs and all(r in slugs for r in rel), slug
    techniques = [
        {
            "slug": slug,
            "name": name,
            "category": cat,
            "description": desc,
            "tags": tags,
            "aliases": [],
            "related": RELATED.get(slug, []),
            "examples": [],
            "url": f"https://eyecannndy.com/technique/{slug}",
        }
        for slug, name, cat, desc, tags in T
    ]
    data = {"version": 1, "categories": CATEGORIES, "techniques": techniques}
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {len(techniques)} techniques to {out}")


if __name__ == "__main__":
    main()
