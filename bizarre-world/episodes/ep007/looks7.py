"""EP007 film-look presets (engine/film.py) for the new sets. haze/ray colours BGR. ray_point = index into Light.points
(the shafts come from that light: the portal outside, a tank in the vault)."""
LOOKS = {
    "ep7_vault_v1": dict(air=0.020, dust=90, grad=0.10, haze=(60, 24, 44), haze_k=0.0030, haze_max=0.12, rays=0.07, ray_col=(255, 120, 230),
                         ray_point=0, lift=(0.030, 0.012, 0.030), gain=(1.04, 0.98, 1.02), sh=(1.10, 0.96, 1.04), hi=(0.98, 1.00, 1.03),
                         sat=1.06, con=1.10, hal=0.22, dof=0.7, grain=2.6),
    "ep7_square_night_v1": dict(air=0.014, dust=40, grad=0.08, haze=(70, 40, 34), haze_k=0.0030, haze_max=0.22, rays=0.22,
                                ray_col=(255, 180, 230), lift=(0.030, 0.014, 0.020), gain=(1.06, 0.98, 0.98), sh=(1.12, 0.98, 0.94),
                                hi=(0.96, 1.00, 1.06), sat=1.05, con=1.10, hal=0.24, dof=1.0, grain=2.6),
    "ep7_ctrl_v1": dict(air=0.022, dust=50, grad=0.14, haze=(55, 70, 30), haze_k=0.0045, haze_max=0.26, rays=0.18, ray_col=(200, 255, 170),
                        lift=(0.028, 0.030, 0.010), gain=(1.02, 1.02, 0.95), sh=(1.08, 1.04, 0.92), hi=(0.98, 1.02, 1.00),
                        sat=1.02, con=1.10, hal=0.22, dof=0.8, grain=2.6),
}
