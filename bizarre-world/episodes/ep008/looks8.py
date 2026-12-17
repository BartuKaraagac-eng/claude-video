"""EP008 film-look presets (engine/film.py) for the new sets. haze/ray colours BGR. Night park: moonlit blue air with warm
lantern pools; day: soft summer haze; archive: dusty blue with warm desk light; kitchen at night: warm lamp."""
_NIGHT = dict(air=0.014, dust=40, grad=0.08, haze=(70, 44, 36), haze_k=0.0030, haze_max=0.20, rays=0.18, ray_col=(200, 220, 255),
              lift=(0.030, 0.016, 0.018), gain=(1.05, 0.99, 0.97), sh=(1.12, 0.99, 0.94), hi=(0.96, 1.0, 1.06), sat=1.05, con=1.10,
              hal=0.24, dof=1.0, grain=2.6)
_DAY = dict(air=0.012, dust=0, grad=0.10, haze=(245, 228, 205), haze_k=0.0032, haze_max=0.16, rays=0.32, ray_col=(190, 230, 255),
            lift=(0.022, 0.012, 0.004), gain=(0.97, 1.0, 1.03), sh=(1.06, 1.0, 0.96), hi=(0.96, 1.0, 1.04), sat=1.08, con=1.09, hal=0.14,
            dof=0.9, grain=2.25)
_DUSK = dict(air=0.016, dust=70, grad=0.16, haze=(120, 175, 245), haze_k=0.004, haze_max=0.28, rays=0.6, ray_col=(95, 175, 255),
             lift=(0.03, 0.012, 0.01), gain=(0.94, 1.0, 1.06), sh=(1.08, 0.98, 0.96), hi=(0.93, 1.0, 1.07), sat=1.1, con=1.08, hal=0.24,
             dof=1.0, grain=2.62)
LOOKS = {
    "ep8_park_v1": _NIGHT,
    "ep8_square_v1": dict(_NIGHT, rays=0.22, ray_col=(255, 200, 170)),
    "ep8_park_day_v1": _DAY,
    "ep8_villa_v1": _DAY,
    "ep8_villa_eve_v1": _DUSK,
    "ep8_limit_v2": _DUSK,
    "ep8_yard_v1": _DAY,
    "ep8_yard_eve_v1": _DUSK,
    "ep8_kitchen_v1": dict(air=0.032, dust=110, grad=0.14, haze=(205, 228, 250), haze_k=0.0030, haze_max=0.16, rays=0.42,
                           ray_col=(150, 215, 255), lift=(0.02, 0.012, 0.006), gain=(0.96, 1.0, 1.04), sh=(1.05, 1.0, 0.97),
                           hi=(0.95, 1.0, 1.05), sat=1.07, con=1.07, hal=0.16, dof=0.8, grain=2.25),
    "ep8_kitchen_n_v1": dict(air=0.030, dust=60, grad=0.16, haze=(95, 55, 28), haze_k=0.0040, haze_max=0.22, rays=0.30,
                             ray_col=(255, 215, 175), lift=(0.035, 0.018, 0.008), gain=(1.03, 1.0, 0.97), sh=(1.08, 1.0, 0.94),
                             hi=(0.95, 1.0, 1.06), sat=1.04, con=1.10, hal=0.22, dof=0.8, grain=3.0),
    "ep8_archive_v1": dict(air=0.024, dust=90, grad=0.12, haze=(70, 52, 40), haze_k=0.0035, haze_max=0.16, rays=0.14, ray_col=(255, 220, 180),
                           ray_point=0, lift=(0.026, 0.016, 0.014), gain=(1.03, 1.0, 0.98), sh=(1.10, 1.0, 0.95), hi=(0.97, 1.0, 1.04),
                           sat=1.04, con=1.10, hal=0.22, dof=0.8, grain=2.6),
}
