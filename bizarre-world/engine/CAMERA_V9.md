# Adaptive Cinematic Camera V9
Integrated in shots.py after the V8 arm and V7 camera wrappers. Run the existing episode pipeline unchanged. To revert, remove adaptive_camera.install(_s).

Single-subject tracking aims for 70% height and 15 degrees off the actor's forward axis when compatible with the original screen direction. Group shots aim for 66% combined height. Actual posed mesh bounds include hair and hands; conservative margins and lens widening take precedence over target size. Three temporal samples smooth tracking without frame-order dependence. Emotional shots preserve authored close-ups and protect head framing. Original hook, object reveal, roof tilt and vehicle shots remain authored (LOCK). No new automatic orbit or whip-pan is imposed. No geometric environment occlusion test is implemented; dolly limits reduce but do not eliminate wall/prop risks. UI margins are approximate. Visual review is required before publication.

Test: all 39 registered shots, start/middle/end, finite camera position and matrix (117 samples). No full render performed. V8 animation files unchanged.
