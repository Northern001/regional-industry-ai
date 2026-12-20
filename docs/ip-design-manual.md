# Farsight / Farsound original dual-character design manual

## Rights position and inspiration boundary

Farsight (远视灵感) and Farsound (远听灵感) are newly drawn geometric characters about perception, distance and cooperation. The broad ideas of seeing far and hearing far are cultural inspiration only. The designs do not reproduce a named traditional guardian prototype, ritual object, temple image or religious place, and this project claims **no exclusive right** in any traditional prototype, religious venue name or cultural heritage expression. Rights asserted for this demo are limited to the newly authored SVG geometry, script and synthetic footage.

## Character system

| Character | Original silhouette | Palette | Personality | Motion grammar |
|---|---|---|---|---|
| Farsight | Almond/eye frame, offset circular pupil, two diagonal legs | deep forest `#152c28`, lime `#d9ed9b`, amber `#e8b85c` | curious, surveying, deliberate | pupil pans first; horizon lines follow |
| Farsound | Open spiral listening shell with detached sound dot | amber field, forest spiral, lime accents | patient, receptive, rhythmic | concentric rings expand on a 24-frame cycle |

Shared emblem: eye contour meets open listening spiral without enclosing either character. Preserve clear space equal to the pupil radius. Do not add sacred attributes, ceremonial dress, named-deity references or venue branding.

## Asset and storytelling rules

`ip/assets/` contains editable original SVG assets. Keep the eye offset and open spiral as recognition anchors. New poses must be redrawing of these primitives, not copied heritage images. Scripts move through observation → listening → co-creation; neither character speaks as a religious authority. Every generated clip must carry `synthetic/demo` in its manifest and keep human content review before a final cut.

## Pipeline provenance

`scripts/generate_ip_sample.py` reads `ip/script.yaml`, emits storyboard JSON, hashes the character assets, renders original geometric animation locally, creates spoken English with ffmpeg's local `flite` filter, emits SRT subtitles, records content review and muxes the final MP4. No commercial model or network API is invoked.
