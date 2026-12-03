"""SciPy adaptive numerical integration abstraction (RK45, DOP853)."""
from dataclasses import dataclass
from typing import Callable, List, Literal, Optional
import numpy as np
from scipy.integrate import solve_ivp


@dataclass
class IntegratorSettings:
    method: Literal["RK45", "DOP853"] = "RK45"
    rtol: float = 1e-6
    atol: float = 1e-8
    first_step: Optional[float] = None
    max_step: float = np.inf


def integrate_ode(
    rhs: Callable[[float, np.ndarray], np.ndarray],
    t_span: tuple[float, float],
    y0: np.ndarray,
    t_eval: np.ndarray,
    settings: IntegratorSettings,
    events: Optional[List[Callable[[float, np.ndarray], float]]] = None,
):
    """Execute solve_ivp with strict finiteness and success checks."""
    if not np.all(np.isfinite(y0)):
        raise ValueError("Initial state vector y0 contains non-finite values.")

    sol = solve_ivp(
        rhs,
        t_span,
        y0,
        method=settings.method,
        t_eval=t_eval,
        events=events,
        rtol=settings.rtol,
        atol=settings.atol,
        first_step=settings.first_step,
        max_step=settings.max_step,
    )

    if not sol.success:
        raise RuntimeError(f"Numerical integration ({settings.method}) failed: {sol.message}")
    if not np.all(np.isfinite(sol.y)):
        raise RuntimeError("Numerical integration produced non-finite state values.")
    return sol
