# State-Space Explorer

An interactive sandbox for the concepts in the State-Space learning path. Drag a
slider and watch the **eigenvalues/poles**, the **time response**, and the
**phase portrait** all move together — because they're one fact viewed three ways.

Two equivalent apps are included:

- `state_space_explorer.py`  — Python (numpy + scipy + matplotlib)
- `state_space_explorer.m`   — MATLAB (base MATLAB only; **no toolbox needed**)

Both implement the same four modes and the same hand-written math, so you can
read one against the other.

---

## Running it

### Python
```bash
pip install numpy scipy matplotlib
python state_space_explorer.py
```
A window opens with a **Mode** selector (radio buttons) on the left and the
relevant sliders beneath it.

### MATLAB
```matlab
>> state_space_explorer
```
A window opens with the four modes as **tabs**. Each tab has its own sliders.
Runs on plain MATLAB — `eig` and `ode45` are all it needs. If you have the
Control System Toolbox, the local functions show you exactly what
`ss`, `step`, `pole`, and `place`/`lqr` are doing under the hood.

---

## The four modes, and what each one is teaching

### 1. 2nd-Order System  (sliders: ζ, ωₙ)
The canonical view. A standard second-order system
$\ddot y + 2\zeta\omega_n\dot y + \omega_n^2 y = \omega_n^2 u$, shown three ways:

- **Pole map** — the eigenvalues of `A`. Watch them as you change ζ: at ζ<1
  they're a complex-conjugate pair (oscillation); at ζ=1 they collide on the
  real axis (critically damped); at ζ>1 they split into two real poles
  (overdamped). The green region is the stable left-half plane.
- **Step response** — overshoot and ringing appear exactly when the poles
  develop an imaginary part. The overshoot % and settling time are annotated.
- **Phase portrait** — the unforced flow `x' = Ax`. A stable spiral for the
  underdamped case, a clean node for the overdamped case. The red curve is a
  trajectory decaying to the origin.

**Try:** start at ζ=0.3 and drag ζ up to 1.5. Watch the poles slide onto the
real axis, the ringing vanish, and the spiral straighten into a node — all at
once. That simultaneity is the whole point.

### 2. RLC Circuit  (sliders: R, L, C)
The same system, but parameterized by real components — series RLC, output
across the capacitor, with $\omega_n = 1/\sqrt{LC}$ and $\zeta = \tfrac{R}{2}\sqrt{C/L}$.

**Try:** drop R toward zero and watch the poles march toward the imaginary axis
as the response rings harder. That is precisely the underdamped bus you've seen
ring after a load step on a converter — now you can see *why*, in the pole map.

### 3. Integration  (sliders: ζ, ωₙ, Δt)
Euler vs RK4 vs the exact solution, on the same system. The black curve is
exact; green is RK4; red is Euler.

**Try:** start at Δt=0.05 (everything overlaps), then drag Δt up. Euler drifts
first, then overshoots, then — for a lightly damped system — goes unstable and
blows up, while RK4 stays glued to the exact curve. This is the live version of
Project 0's "teleporting vs. driving" lesson, and it shows why real controllers
care about step size and integrator choice.

### 4. PID Control  (sliders: Kp, Ki, Kd)
A PID loop wrapped around a fixed plant (ζ=0.25, ωₙ=4). You see the closed-loop
step response and the closed-loop pole locations.

**Try:**
- Raise **Kp** alone: faster, but more overshoot, and the poles move toward the
  imaginary axis.
- Add **Ki**: any steady-state offset gets driven to zero, but too much can add
  oscillation (a pole creeps toward instability).
- Add **Kd**: damping — the poles pull back left and overshoot drops.

This is the interactive answer to your own question from the conversation:
*"how much voltage does the actuator need to tickle it to the target state?"* —
the PID loop computes that correction every step, and you're tuning how it does it.

---

## How this maps to the learning path

| App mode | Learning-path project | Math phase it makes concrete |
| --- | --- | --- |
| 2nd-Order System | Project 1 (RLC, eigenvalues) | Phase 1.5 eigenvalues, Phase 3 ODE response |
| RLC Circuit | Project 1 / Project 3 | Phase 1.5, Phase 3.5 (poles = eigenvalues) |
| Integration | Project 0 (RC, Euler) | Phase 5 numerical methods |
| PID Control | Project 2 (DC motor PID) | Phase 4.4 feedback, 4.2 stability |

---

## Reading the code as a learning artifact

The math is deliberately written out by hand rather than hidden behind toolbox
calls, so the files double as worked examples:

- `second_order` / `secondOrder` — building the `A`, `B`, `C` matrices.
- `rlc_to_zeta_wn` — the physical-to-canonical parameter map.
- `pid_closed_loop` — how a controller augments the state (note the extra
  integrator state) and reshapes `A`.
- `euler_integrate` / `rk4_integrate` — the integrators, step by step.

Change them. Add a third state. Swap the plant. Break it and fix it — that's the
fastest way to make this stuff yours.

---

## Ideas for where to take it next

- Add a **Bode plot** panel (frequency response) to the 2nd-order mode — it'll
  connect directly to the filter/Bode intuition you already have.
- Add an **LQR** mode for Project 4 (needs solving the Riccati equation;
  `scipy.linalg.solve_continuous_are` in Python, or the Control System Toolbox
  `lqr` in MATLAB).
- Feed in **real logged data** (OBD-II, IMU) and add a **Kalman filter** view for
  Project 6.
