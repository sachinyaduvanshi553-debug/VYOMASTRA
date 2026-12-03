# VYOMASTRA — Phase 6: Attitude Synchronisation

## Quaternion Mapping & SLERP
- Backend emits scalar-first `q_body_to_eci = [qw, qx, qy, qz]`.
- Frontend computes `q_eci_to_ecef(t_s) = [cos(theta/2), 0, 0, -sin(theta/2)]` where `theta = OMEGA_EARTH_RAD_S * t_s`, then multiplies `q_body_to_ecef = q_eci_to_ecef * q_body_to_eci`.
- Intermediate frames between discrete backend samples use shortest-arc spherical linear interpolation (`slerpQuat`) for attitude and linear vector interpolation (`lerpVec3`) for ECEF position, explicitly labelled `(INTERP)` on the HUD overlay.
- Cesium receives scalar-last `new Cesium.Quaternion(q.x, q.y, q.z, q.w)`.
