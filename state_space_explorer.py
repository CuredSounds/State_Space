"""
state_space_explorer.py
========================
An interactive visualizer for state-space and control concepts.

Four modes, switchable via the radio buttons on the left:

  1. "2nd-Order System"   sliders: zeta, omega_n
        -> pole map + step response + phase portrait, all live.
  2. "RLC Circuit"        sliders: R, L, C  (series RLC, output across C)
        -> same three plots, driven by real component values.
  3. "Integration"        sliders: zeta, omega_n, dt
        -> Euler vs RK4 vs exact; watch Euler drift/blow up as dt grows.
  4. "PID Control"        sliders: Kp, Ki, Kd
        -> closed-loop step response + closed-loop pole map.

The whole point: dragging a slider moves the eigenvalues/poles AND the time
response AND the phase portrait at the same time, so you can *see* that they
are one fact viewed three ways.

Run:    python state_space_explorer.py
Needs:  numpy, scipy, matplotlib   (pip install numpy scipy matplotlib)

The compute and plot functions are importable and side-effect free, so the
file can be tested headlessly. Only __main__ opens the interactive window.
"""

import numpy as np
from scipy import signal


# ----------------------------------------------------------------------------
#  MODEL BUILDERS
# ----------------------------------------------------------------------------
def second_order(zeta, wn):
    """Standard 2nd-order system  y'' + 2*zeta*wn*y' + wn^2*y = wn^2*u.

    State x = [y, y']. Returns A, B, C, D (DC gain = 1).
    """
    A = np.array([[0.0, 1.0],
                  [-wn**2, -2.0 * zeta * wn]])
    B = np.array([[0.0], [wn**2]])
    C = np.array([[1.0, 0.0]])
    D = np.array([[0.0]])
    return A, B, C, D


def rlc_to_zeta_wn(R, L, C):
    """Series RLC, output taken across the capacitor.

    wn = 1/sqrt(L*C),   zeta = (R/2)*sqrt(C/L)
    """
    wn = 1.0 / np.sqrt(L * C)
    zeta = (R / 2.0) * np.sqrt(C / L)
    return zeta, wn


def pid_closed_loop(zeta, wn, Kp, Ki, Kd):
    """Closed loop of the 2nd-order plant with a PID controller on the output.

    States [y, y', integral_of_error]. Reference enters as the input.
    Returns A_cl, B_cl, C_cl, D_cl.
    """
    A = np.array([
        [0.0,                       1.0,                              0.0],
        [-wn**2 * (1.0 + Kp),       -(2.0 * zeta * wn + wn**2 * Kd),  wn**2 * Ki],
        [-1.0,                      0.0,                              0.0],
    ])
    B = np.array([[0.0], [wn**2 * Kp], [1.0]])
    C = np.array([[1.0, 0.0, 0.0]])
    D = np.array([[0.0]])
    return A, B, C, D


# ----------------------------------------------------------------------------
#  SIMULATION HELPERS
# ----------------------------------------------------------------------------
def time_grid(wn, zeta, n=800, span=None):
    """Pick a sensible simulation window from the system speed."""
    if span is None:
        decay = max(zeta * wn, 0.05)
        span = float(np.clip(8.0 / decay, 4.0, 40.0))
    return np.linspace(0.0, span, n)


def step_response(A, B, C, D, t):
    sys = signal.StateSpace(A, B, C, D)
    tout, y = signal.step(sys, T=t)
    return tout, np.asarray(y).ravel()


def homogeneous_trajectory(A, x0, t):
    """Unforced (u=0) state trajectory from initial condition x0."""
    n = A.shape[0]
    sys = signal.StateSpace(A, np.zeros((n, 1)), np.eye(n), np.zeros((n, 1)))
    u = np.zeros_like(t)
    tout, _, x = signal.lsim(sys, U=u, T=t, X0=np.asarray(x0, float))
    return x  # shape (len(t), n)


def step_metrics(t, y):
    """Overshoot %, settling time (2% band), peak time -- read from data."""
    yss = y[-1]
    if abs(yss) < 1e-9:
        return dict(yss=yss, overshoot=0.0, settle=np.nan, tp=np.nan)
    overshoot = max(0.0, (y.max() - yss) / abs(yss) * 100.0)
    tp = t[int(np.argmax(y))]
    band = 0.02 * abs(yss)
    outside = np.where(np.abs(y - yss) > band)[0]
    settle = t[outside[-1]] if len(outside) else 0.0
    return dict(yss=yss, overshoot=overshoot, settle=settle, tp=tp)


def euler_integrate(A, B, dt, t_end, u=1.0):
    n = A.shape[0]
    steps = int(np.ceil(t_end / dt))
    t = np.arange(steps + 1) * dt
    x = np.zeros((steps + 1, n))
    for k in range(steps):
        xk = x[k]
        x[k + 1] = xk + dt * (A @ xk + (B.ravel() * u))
    return t, x


def rk4_integrate(A, B, dt, t_end, u=1.0):
    n = A.shape[0]
    steps = int(np.ceil(t_end / dt))
    t = np.arange(steps + 1) * dt
    x = np.zeros((steps + 1, n))
    f = lambda xx: A @ xx + B.ravel() * u
    for k in range(steps):
        xk = x[k]
        k1 = f(xk)
        k2 = f(xk + 0.5 * dt * k1)
        k3 = f(xk + 0.5 * dt * k2)
        k4 = f(xk + dt * k3)
        x[k + 1] = xk + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
    return t, x


# ----------------------------------------------------------------------------
#  PLOTTERS  (each draws onto axes it is given; no global state)
# ----------------------------------------------------------------------------
def draw_pole_map(ax, A, title="Poles / Eigenvalues"):
    ax.cla()
    ev = np.linalg.eigvals(A)
    # shade the stable (left-half) region
    ax.axvspan(-1e6, 0, color="#2e7d32", alpha=0.06)
    ax.axhline(0, color="#888", lw=0.8)
    ax.axvline(0, color="#888", lw=0.8)
    ax.plot(ev.real, ev.imag, "x", color="#c62828", ms=12, mew=2.5)
    stable = np.all(ev.real < 0)
    lim = max(1.0, np.abs(ev).max() * 1.3)
    ax.set_xlim(-lim, lim * 0.4)
    ax.set_ylim(-lim, lim)
    ax.set_xlabel("Real  (decay rate)")
    ax.set_ylabel("Imag  (oscillation)")
    tag = "STABLE" if stable else "UNSTABLE"
    col = "#2e7d32" if stable else "#c62828"
    ax.set_title(f"{title}   [{tag}]", color=col, fontsize=10)
    ax.grid(True, alpha=0.25)


def draw_step(ax, t, y, title="Step Response", annotate=True):
    ax.cla()
    ax.plot(t, y, color="#1565c0", lw=2)
    if annotate:
        m = step_metrics(t, y)
        ax.axhline(m["yss"], color="#999", ls="--", lw=0.8)
        txt = f"overshoot {m['overshoot']:.0f}%"
        if np.isfinite(m["settle"]):
            txt += f"\nsettle {m['settle']:.2f}s"
        ax.text(0.97, 0.05, txt, transform=ax.transAxes, ha="right",
                va="bottom", fontsize=8.5,
                bbox=dict(boxstyle="round", fc="white", ec="#ccc", alpha=0.9))
    ax.set_xlabel("time (s)")
    ax.set_ylabel("output  y")
    ax.set_title(title, fontsize=10)
    ax.grid(True, alpha=0.25)


def draw_phase(ax, A, title="Phase Portrait (unforced)"):
    ax.cla()
    ev = np.linalg.eigvals(A)
    R = max(1.0, 1.2)
    # vector field of x' = A x
    g = np.linspace(-R, R, 17)
    X1, X2 = np.meshgrid(g, g)
    U = A[0, 0] * X1 + A[0, 1] * X2
    V = A[1, 0] * X1 + A[1, 1] * X2
    mag = np.hypot(U, V)
    mag[mag == 0] = 1.0
    ax.quiver(X1, X2, U / mag, V / mag, mag, cmap="Blues",
              alpha=0.6, scale=32, width=0.004)
    # a decaying/growing trajectory from a corner
    t = np.linspace(0, 30, 4000)
    x = homogeneous_trajectory(A, [1.0, 0.0], t)
    ax.plot(x[:, 0], x[:, 1], color="#c62828", lw=1.6)
    ax.plot([1.0], [0.0], "o", color="#c62828", ms=5)
    ax.plot([0], [0], "k+", ms=10)
    ax.set_xlim(-R, R)
    ax.set_ylim(-R, R)
    ax.set_xlabel("x1  =  y")
    ax.set_ylabel("x2  =  y'")
    ax.set_title(title, fontsize=10)
    ax.grid(True, alpha=0.25)


def draw_integration(ax_resp, ax_err, zeta, wn, dt):
    ax_resp.cla()
    ax_err.cla()
    A, B, C, D = second_order(zeta, wn)
    t_end = float(np.clip(8.0 / max(zeta * wn, 0.05), 4.0, 20.0))
    # exact (fine reference)
    t_fine = np.linspace(0, t_end, 2000)
    _, y_exact = step_response(A, B, C, D, t_fine)
    te, xe = euler_integrate(A, B, dt, t_end)
    tr, xr = rk4_integrate(A, B, dt, t_end)
    ye, yr = xe[:, 0], xr[:, 0]

    ax_resp.plot(t_fine, y_exact, color="#000", lw=2.2, label="exact")
    ax_resp.plot(tr, yr, "o-", color="#2e7d32", ms=3, lw=1, label=f"RK4  (dt={dt:.3f})")
    ax_resp.plot(te, ye, "s-", color="#c62828", ms=3, lw=1, label=f"Euler (dt={dt:.3f})")
    ax_resp.set_ylim(np.min(y_exact) - 0.6, np.max(y_exact) + 0.6)
    ax_resp.set_xlabel("time (s)")
    ax_resp.set_ylabel("output  y")
    ax_resp.set_title("Numerical Integration: Euler vs RK4 vs Exact", fontsize=10)
    ax_resp.legend(fontsize=8, loc="upper right")
    ax_resp.grid(True, alpha=0.25)

    # error vs exact (interpolate exact onto the coarse grids)
    ee = ye - np.interp(te, t_fine, y_exact)
    er = yr - np.interp(tr, t_fine, y_exact)
    ax_err.plot(te, np.abs(ee), color="#c62828", lw=1.4, label="|Euler error|")
    ax_err.plot(tr, np.abs(er), color="#2e7d32", lw=1.4, label="|RK4 error|")
    ax_err.set_xlabel("time (s)")
    ax_err.set_ylabel("abs error")
    ax_err.set_title("Error vs exact", fontsize=10)
    ax_err.legend(fontsize=8)
    ax_err.grid(True, alpha=0.25)


# ----------------------------------------------------------------------------
#  INTERACTIVE APP
# ----------------------------------------------------------------------------
def launch():
    import matplotlib.pyplot as plt
    from matplotlib.widgets import Slider, RadioButtons

    fig = plt.figure(figsize=(14.5, 8.6))
    fig.canvas.manager.set_window_title("State-Space Explorer")
    fig.suptitle("State-Space Explorer  —  parameters, poles, response, phase are one fact viewed many ways",
                 fontsize=12, y=0.985)

    # --- plot axes (right side); we reuse/hide these per mode ---
    ax_a = fig.add_axes([0.36, 0.56, 0.28, 0.34])
    ax_b = fig.add_axes([0.69, 0.56, 0.28, 0.34])
    ax_c = fig.add_axes([0.36, 0.08, 0.28, 0.34])
    ax_d = fig.add_axes([0.69, 0.08, 0.28, 0.34])  # used by integration error

    # --- mode selector ---
    ax_radio = fig.add_axes([0.035, 0.70, 0.20, 0.22])
    ax_radio.set_title("Mode", fontsize=10, loc="left")
    radio = RadioButtons(ax_radio, ("2nd-Order System", "RLC Circuit",
                                    "Integration", "PID Control"))

    # --- build every slider once; show/hide per mode ---
    def mk(y, label, vmin, vmax, vinit, fmt="%.3f"):
        ax = fig.add_axes([0.07, y, 0.17, 0.025])
        return Slider(ax, label, vmin, vmax, valinit=vinit, valfmt=fmt)

    s_zeta = mk(0.60, r"$\zeta$ (damping)", 0.0, 2.0, 0.30, "%.2f")
    s_wn   = mk(0.55, r"$\omega_n$ (rad/s)", 0.5, 10.0, 3.0, "%.2f")
    s_R    = mk(0.46, "R (ohm)", 0.05, 10.0, 0.6, "%.2f")
    s_L    = mk(0.41, "L (H)", 0.01, 1.0, 0.10, "%.3f")
    s_C    = mk(0.36, "C (F)", 0.01, 1.0, 0.10, "%.3f")
    s_dt   = mk(0.27, r"$\Delta t$ (s)", 0.005, 0.5, 0.05, "%.3f")
    s_Kp   = mk(0.18, "Kp", 0.0, 20.0, 5.0, "%.2f")
    s_Ki   = mk(0.13, "Ki", 0.0, 20.0, 1.0, "%.2f")
    s_Kd   = mk(0.08, "Kd", 0.0, 5.0, 0.5, "%.2f")

    all_sliders = [s_zeta, s_wn, s_R, s_L, s_C, s_dt, s_Kp, s_Ki, s_Kd]
    mode_sliders = {
        "2nd-Order System": [s_zeta, s_wn],
        "RLC Circuit":      [s_R, s_L, s_C],
        "Integration":      [s_zeta, s_wn, s_dt],
        "PID Control":      [s_Kp, s_Ki, s_Kd],
    }
    # plant used in PID mode (fixed so the controller is the only variable)
    PID_PLANT = dict(zeta=0.25, wn=4.0)

    info_ax = fig.add_axes([0.035, 0.06, 0.20, 0.30])
    info_ax.axis("off")

    def set_info(lines):
        info_ax.clear()
        info_ax.axis("off")
        info_ax.text(0.0, 1.0, "\n".join(lines), va="top", ha="left",
                     fontsize=8.6, family="monospace",
                     transform=info_ax.transAxes)

    def redraw(_=None):
        mode = radio.value_selected
        for s in all_sliders:
            s.ax.set_visible(s in mode_sliders[mode])

        if mode == "2nd-Order System":
            zeta, wn = s_zeta.val, s_wn.val
            A, B, C, D = second_order(zeta, wn)
            t = time_grid(wn, zeta)
            _, y = step_response(A, B, C, D, t)
            for ax in (ax_a, ax_b, ax_c):
                ax.set_visible(True)
            ax_d.set_visible(False)
            draw_pole_map(ax_a, A)
            draw_step(ax_b, t, y)
            draw_phase(ax_c, A)
            ev = np.linalg.eigvals(A)
            set_info([f"zeta = {zeta:.2f}", f"wn   = {wn:.2f} rad/s",
                      "", "poles:",
                      f"  {ev[0]:.2f}", f"  {ev[1]:.2f}",
                      "", "zeta<1  -> ringing",
                      "zeta=1  -> critically damped",
                      "zeta>1  -> overdamped"])

        elif mode == "RLC Circuit":
            R, L, C_ = s_R.val, s_L.val, s_C.val
            zeta, wn = rlc_to_zeta_wn(R, L, C_)
            A, B, C, D = second_order(zeta, wn)
            t = time_grid(wn, zeta)
            _, y = step_response(A, B, C, D, t)
            for ax in (ax_a, ax_b, ax_c):
                ax.set_visible(True)
            ax_d.set_visible(False)
            draw_pole_map(ax_a, A, "Poles (from R, L, C)")
            draw_step(ax_b, t, y, "Capacitor voltage step response")
            draw_phase(ax_c, A)
            set_info([f"R = {R:.2f} ohm", f"L = {L:.3f} H", f"C = {C_:.3f} F",
                      "", f"wn   = {wn:.2f} rad/s", f"zeta = {zeta:.3f}",
                      "", "lower R -> poles toward",
                      "the imag axis -> ringing",
                      "(your converter bus, exactly)"])

        elif mode == "Integration":
            zeta, wn, dt = s_zeta.val, s_wn.val, s_dt.val
            ax_a.set_visible(True)
            ax_b.set_visible(False)
            ax_c.set_visible(False)
            ax_d.set_visible(True)
            # use the left-top big-ish axes pair: response in ax_a, error in ax_d
            draw_integration(ax_a, ax_d, zeta, wn, dt)
            set_info([f"zeta = {zeta:.2f}", f"wn   = {wn:.2f}",
                      f"dt   = {dt:.3f} s", "",
                      "raise dt and watch the",
                      "red Euler curve drift,",
                      "then go unstable while",
                      "RK4 stays glued to exact.",
                      "", "x_{k+1}=x_k + dt*x_dot"])

        elif mode == "PID Control":
            Kp, Ki, Kd = s_Kp.val, s_Ki.val, s_Kd.val
            zeta, wn = PID_PLANT["zeta"], PID_PLANT["wn"]
            A, B, C, D = pid_closed_loop(zeta, wn, Kp, Ki, Kd)
            t = time_grid(wn, zeta, span=14.0)
            _, y = step_response(A, B, C, D, t)
            ax_a.set_visible(True)
            ax_b.set_visible(True)
            ax_c.set_visible(False)
            ax_d.set_visible(False)
            draw_step(ax_a, t, y, "Closed-loop step (reference = 1)")
            draw_pole_map(ax_b, A, "Closed-loop poles")
            ev = np.linalg.eigvals(A)
            set_info([f"plant: zeta={zeta}, wn={wn}",
                      f"Kp = {Kp:.2f}", f"Ki = {Ki:.2f}", f"Kd = {Kd:.2f}",
                      "", "closed-loop poles:",
                      *[f"  {p:.2f}" for p in ev],
                      "", "Kp: speed/overshoot",
                      "Ki: kills steady error",
                      "Kd: adds damping"])

        fig.canvas.draw_idle()

    for s in all_sliders:
        s.on_changed(redraw)
    radio.on_clicked(redraw)
    redraw()
    plt.show()


if __name__ == "__main__":
    launch()
