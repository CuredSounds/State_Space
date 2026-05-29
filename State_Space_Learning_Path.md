# State-Space → Control Theory: A Learning Path & Math Plan

*A continuation of the State-Space conversation. This picks up exactly where that thread left off — the point where the roadmap was offered but never built.*

---

## How to read this document

There are three parts, and they're meant to run **in parallel**, not in sequence:

1. **Part I — Suggestions & the concepts you've already half-discovered.** The names for the things your intuition kept circling, and what's worth filling in next.
2. **Part II — A learning-by-project path.** Seven projects + a capstone, laddered from "a single resistor and capacitor" up to a grid-tied inverter. Each one introduces new math *only when a project forces you to need it.*
3. **Part III — A formal math lesson plan.** The structured curriculum — linear algebra, calculus, differential equations, control — calibrated to skip what you already know and spend time on the bridge from intuition to formalism.

The fastest way to learn this is to start Project 0 today and start the Phase 1 math reading this week. The project gives the math a reason to exist; the math makes the next project possible. They feed each other.

---

# Part I — Suggestions & the Concepts You've Already Half-Discovered

## The single most useful reframe: you already think in state-space

The conversation treated the autonomous car as the entry point. But the most powerful learning lever you have is that **your day job is state-space control.** You just call the variables by their electrical names.

A three-phase UPS, a boost PFC stage, an inverter — every one of these is a system of capacitor voltages and inductor currents evolving in time under a control input (the switching duty cycle / gate drive). That is *literally* $\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}$. The DC-bus regulation loop, the inner current loop, the PLL locking to the grid — those are PID and state-feedback controllers. When you've watched a converter's bus voltage ring after a load step, you've watched eigenvalues with too little damping.

So the move isn't "learn control theory from scratch." It's **"attach the math vocabulary to systems you can already feel."** That's a much shorter path, and it's why the project ladder below ends in power electronics rather than starting somewhere foreign.

## The concepts the conversation set you up for but never named

The thread gave you excellent intuition and then kept saying "we could go deeper into..." Here are the specific named ideas hiding behind that intuition — these are your highest-value next targets:

| You intuited... | The formal name | Why it matters |
| --- | --- | --- |
| "Vectors that keep their direction" ($Av = \lambda v$) | **Eigenvalues / eigenvectors** | The eigenvalues of $A$ *are* the system's stability and natural response. Negative real parts → stable. Imaginary parts → oscillation. This is the single highest-leverage concept on the list. |
| "Does the car ring or settle smoothly?" | **Poles & damping ratio** | Same thing as eigenvalues, viewed from the transfer-function side. You already know this from filter and pickup-resonance work — Q factor *is* damping ratio. |
| "Each subsystem only needs the info relevant to its job" | **Controllability & observability** | Controllability = can my inputs actually steer every state? Observability = can my sensors actually reconstruct every state? These tell you whether a problem is even solvable before you tune anything. |
| "Sensors don't give the state directly; the controller fuses them" | **State estimation / Kalman filter** | The formal machinery for turning noisy measurements into a best-guess state vector. |
| "The car computes a rotation of its velocity vector" but the real model was nonlinear | **Linearization (Taylor / Jacobian)** | Real systems ($\dot\psi = \frac{v}{L}\tan\delta$) are nonlinear. We linearize around an operating point to use all the clean linear-algebra tools. This is *the* bridge concept. |
| "$\mathbf{x}(t+\Delta t) = \mathbf{x}(t) + \dot{\mathbf{x}}\Delta t$" | **Discretization / numerical integration** | Euler is the crude version. RK4 and zero-order-hold discretization are what real controllers run. |
| (Not yet introduced) | **Matrix exponential $e^{At}$ and the Laplace transform** | The exact closed-form solution of a linear system, and the $s$-domain you already half-live in via Bode plots. |

If you only chase one thing from this table, chase **eigenvalues**. Everything in stability and control hangs off them.

## Resources, curated to how you actually learn

You learn visually and from-the-hardware-up, so this list is ordered for *you*, not for a math major:

- **3Blue1Brown — *Essence of Linear Algebra*** (YouTube, ~3 hrs total). Watch this first, before any textbook. It builds exactly the geometric "matrix = transformation" intuition the conversation was reaching for, but rigorously and visually.
- **Steve Brunton — *Control Bootcamp*** (YouTube series). This is the one tailored to you: an engineering professor deriving state-space, controllability, LQR, and Kalman filters with MATLAB/Python code. Start it after Project 1.
- **Brian Douglas — control systems videos** (YouTube / "Control System Lectures"). Short, intuition-first explanations of PID, poles, Bode, and the Kalman filter. Great for filling a single gap on demand.
- **Åström & Murray — *Feedback Systems*** (free legal PDF from Caltech). The reference text. Engineering-oriented, not proof-heavy. Use as a lookup, not a cover-to-cover read.
- **Gilbert Strang — MIT 18.06 *Linear Algebra*** (MIT OpenCourseWare, free). The canonical linear algebra course if you want depth on Phase 1. Strang's eigenvalue and SVD lectures are the gold standard.
- **Python tools:** `numpy` + `scipy` + `matplotlib` for everything, and **`python-control`** (`pip install control`) — it gives you `ss()`, `lqr()`, `place()`, `forced_response()` so you can build state-space models in a few lines. Your Ryzen rig and existing MATLAB/Simulink license are both massively overpowered for this; the limiting resource is reps, not compute.

A nice bonus: **eigenvalues, gradients, and SVD are exactly the same tools you need for the Math-for-ML track.** Linearization Jacobians are the same partial-derivative machinery as backprop; PCA *is* the eigen-decomposition of a covariance matrix. So this plan and the ML-math plan share most of Phase 1 and Phase 2 — you're doing double duty.

---

# Part II — The Learning-by-Project Path

Each project is small enough to finish in a sitting or two, and each one is chosen because it forces exactly one new piece of math. Build them in `python` (Jupyter notebooks are ideal). The rule: **don't read the math for a project until the project makes you want it.**

### Dependency map

```
Project 0  RC circuit          → first-order ODE, Euler
Project 1  RLC circuit         → 2-state A/B form, eigenvalues, RK4
Project 2  DC motor + PID      → feedback, error, tuning
Project 3  Buck/Boost (avg)    → linearization, transfer functions   [your wheelhouse]
Project 4  Inverted pendulum   → controllability, LQR, pole placement [the rite of passage]
Project 5  Bicycle model       → nonlinear kinematics, path tracking  [closes the original car thread]
Project 6  Kalman filter       → state estimation from noisy sensors
Capstone   Inverter PLL        → dq transform, cascaded loops         [your expertise, made mathematical]
```

---

### Project 0 — RC circuit step response *(the "Hello, State-Space")*

**Build:** Simulate a resistor + capacitor charging from a step voltage, in pure Python, using only $i = C\frac{dv}{dt}$.

**The math it forces:** A first-order ODE, the derivative *as* the rate of change, and the Euler update $v_{k+1} = v_k + \dot v_k \Delta t$.

**The payoff moment:** Plot your Euler result against the analytical solution $v(t) = V_s(1 - e^{-t/RC})$. Watch them overlap. Then crank $\Delta t$ up and watch your numerical curve drift off — you've just *seen* numerical integration error with your own eyes. This is the entire conversation's "teleporting vs. driving" idea, rendered as a plot you made.

You know RC cold, which is the point: the system is trivial so 100% of your attention goes to the *method*.

---

### Project 1 — RLC circuit as a two-state system + RK4

**Build:** Add an inductor. Now state is $\mathbf{x} = [v_C, \; i_L]^T$. Write it as $\dot{\mathbf{x}} = A\mathbf{x} + B u$, build the $A$ and $B$ matrices by hand from KVL/KCL, and simulate with both Euler and RK4.

**The math it forces:** Turning a second-order system into two first-order equations, your first real $A$/$B$ matrices, and **eigenvalues**.

**The payoff moment:** Compute `numpy.linalg.eig(A)`. The eigenvalues' real parts tell you the decay; the imaginary parts tell you the ringing frequency. Sweep $R$ from large to small and watch the eigenvalues move from the real axis (overdamped) toward the imaginary axis (underdamped, ringing). **This is the same Q-factor / damping story you already know from resonance and pickup design — now you see it living in the matrix.** Connecting those two facts is the moment state-space stops being abstract.

---

### Project 2 — DC motor position control with PID

**Build:** Model a DC motor with state $\mathbf{x} = [i, \; \omega]^T$ (armature current, shaft speed), input $V$. Then wrap a **PID** controller around it to drive the shaft to a target angle.

**The math it forces:** Closed-loop feedback, the error signal, and what the P, I, and D terms each physically do.

**The payoff moment:** This directly answers your own question from the conversation — *"how much voltage does the actuator need to tickle it to the target state?"* The PID loop computes exactly that, every time step. Detune it on purpose: too much P → overshoot and ringing; add D → it settles; add I → it kills steady-state error but can wind up. You'll feel the tradeoffs in a way no equation conveys.

---

### Project 3 — Buck/Boost converter, averaged model *(your wheelhouse)*

**Build:** State-space *averaged* model of a switching converter — state $[v_{out}, \; i_L]$, control input = duty cycle $d$. Derive the small-signal model and find the control-to-output transfer function.

**The math it forces:** **Linearization** (the converter is nonlinear because $d$ multiplies states), and the **transfer function / Bode** view.

**The payoff moment:** This is your job, written as math. The right-half-plane zero in a boost converter — the reason its control loop is genuinely hard to compensate — falls directly out of this model. Every loop-compensation decision you've seen made on a Vertiv board has a home in this one derivation. This is where your years of hardware intuition convert into closed-form understanding, and it's why I put a power-electronics example this early instead of saving it.

---

### Project 4 — Inverted pendulum + LQR *(the rite of passage)*

**Build:** Cart-pole. Linearize the (very nonlinear) equations about the upright position, check controllability, then design a **Linear Quadratic Regulator** with `control.lqr()` to balance it.

**The math it forces:** Linearization via the Jacobian, the **controllability matrix**, and **optimal state feedback** (the $Q$ and $R$ cost matrices, the Riccati equation — which `python-control` solves for you).

**The payoff moment:** This is the canonical control problem for a reason. You'll *design* where the closed-loop eigenvalues go — literally choosing the system's stability. Tuning $Q$ vs. $R$ is choosing "aggressive correction" vs. "gentle, low-effort correction," and you'll watch the pendulum's behavior change as you trade them off. After this, "place the poles in the left-half plane" stops being jargon.

---

### Project 5 — Vehicle bicycle model + path tracking *(closes the original thread)*

**Build:** The exact kinematic bicycle model from your conversation ($\dot x = v\cos\psi$, etc.). Implement a **Pure Pursuit** or **Stanley** controller to follow a waypoint path.

**The math it forces:** Working with a genuinely nonlinear model, and geometric path-tracking control.

**The payoff moment:** You'll have built the self-driving-car steering controller that started the whole conversation. Watching your simulated car smoothly track a curve — *driving, not teleporting* — closes the loop on the original intuition.

---

### Project 6 — Kalman filter on real, noisy data

**Build:** Log real data you can collect — OBD-II speed/RPM from your Tacoma via `python-OBD`, or IMU data off the Raspberry Pi — then run a Kalman filter to estimate the true state from the noisy measurements.

**The math it forces:** The predict/update cycle, and how the filter optimally blends "what my model predicts" with "what my noisy sensor says."

**The payoff moment:** This is the formal version of *"sensors don't give you the state directly — the controller fuses them."* Plot raw vs. filtered signal. Watching the filter cut through real measurement noise on data *you* logged is genuinely satisfying, and it ties straight into your automotive-ML diagnostics interest.

---

### Capstone — Single-phase inverter current loop + PLL *(your expertise, made mathematical)*

**Build:** Model a grid-following inverter: a current control loop feeding the grid, plus a **Phase-Locked Loop** that locks to grid phase. Use the dq transform to turn AC quantities into DC-like states you can regulate.

**The math it forces:** Everything above, plus the dq (Park) transform and **cascaded control loops** (a fast inner current loop inside a slower outer loop).

**The payoff moment:** A PLL is a control loop. The dq frame is a change of basis (linear algebra!). The current regulator is state feedback. Inverter dynamics are $\dot{\mathbf{x}} = A\mathbf{x} + Bu$. When you can model the thing you troubleshoot at work from first principles — when the megawatt hardware and the math finally become the same object in your head — you'll have arrived. This is the project where your day job becomes your proof of mastery.

---

# Part III — The Formal Math Lesson Plan

This is the structured curriculum behind the projects. It's deliberately calibrated to your background: you have an EMEC degree and strong signal-processing foundations, so it spends almost no time on mechanics you already own (basic trig, algebra, Ohm's law) and concentrates on the **bridge from intuition to formal control math.** Each module lists *what*, *why it matters here*, and *what to actually do.*

A reasonable cadence: **one module every 1–2 weeks, ~3–5 focused hours each**, interleaved with the projects. Don't binge — control math rewards spaced repetition because the same objects (eigenvalues, the $A$ matrix) keep reappearing in new costumes.

---

## Phase 1 — Linear Algebra *(the structure of the system)*

> Primary resource: 3Blue1Brown *Essence of Linear Algebra* for intuition; Strang 18.06 for depth.

**1.1 — Vectors, vector spaces, linear combinations, span, basis**
- *Why:* The state vector lives in a vector space. "Basis" is what's really happening when you do a dq transform or change coordinates.
- *Do:* Be able to explain why $\{(1,0),(0,1)\}$ and $\{(1,1),(1,-1)\}$ are both valid bases for the plane.

**1.2 — Matrices as linear transformations; matrix-vector product**
- *Why:* This is the insight the conversation kept reaching for — *the matrix is the transformation, not a box of numbers.* Columns = where the basis vectors land.
- *Do:* By hand, work out where a rotation matrix sends $(1,0)$ and $(0,1)$. Confirm it matches the geometry.

**1.3 — Matrix multiplication as composition; non-commutativity**
- *Why:* $AB$ means "do $B$, then $A$." Cascaded transformations (and cascaded control loops) are matrix products.

**1.4 — Determinant, rank, null space, column space**
- *Why:* Rank and null space are *literally* where controllability and observability live. The determinant tells you invertibility (can you undo the transformation?).
- *Do:* For a singular matrix, find a nonzero vector it maps to zero. That vector is in the null space.

**1.5 — Eigenvalues & eigenvectors** ⭐ *(the highest-value module on the list)*
- *Why:* $Av = \lambda v$ — the directions a transformation only stretches, never rotates. For a dynamic system $\dot{\mathbf{x}} = A\mathbf{x}$, **the eigenvalues of $A$ are the entire stability story.** Negative real part = decays = stable. Imaginary part = oscillates. This is the payoff that makes everything downstream make sense.
- *Do:* Compute eigenvalues for your RLC $A$ matrix (Project 1) and connect their location to the ringing you observe.

**1.6 — Diagonalization & the matrix exponential $e^{At}$**
- *Why:* $e^{At}$ is the *exact* closed-form solution to $\dot{\mathbf{x}} = A\mathbf{x}$. Diagonalizing $A$ via its eigenvectors is what makes that computable. This is the deep "why" behind why eigenvalues govern the response.

**1.7 — Singular Value Decomposition (SVD)** *(bonus — pure ML overlap)*
- *Why:* Not strictly needed for intro control, but it's the backbone of PCA, dimensionality reduction, and least squares. Doing it here means it's done for your ML-math track too.

---

## Phase 2 — Calculus *(how the system changes)*

You already have the core intuition ("the derivative is the rate of change"). This phase formalizes just enough to read and manipulate the equations, plus the two multivariable tools control actually needs.

**2.1 — The derivative as instantaneous rate of change**
- *Why:* This is the $\dot{\mathbf{x}}$ in every equation. You have the intuition; pin down the notation.
- *Do:* Confirm you can read $\dot\psi = \frac{v}{L}\tan\delta$ out loud as "the rate of change of heading equals..."

**2.2 — Differentiation rules (product, chain) — read-only fluency**
- *Why:* You need to *read* these, not become a calculus competitor. The chain rule is what the Jacobian generalizes.

**2.3 — Partial derivatives & the gradient**
- *Why:* Systems have many states; the rate of change of one state depends on all of them. Partials are how you express that. The gradient is also the central object in ML optimization — double duty again.

**2.4 — Taylor series & linearization** ⭐ *(the bridge concept)*
- *Why:* Real systems are nonlinear (converters, pendulums, the bicycle model). We approximate them as linear *near an operating point* using a first-order Taylor expansion — the **Jacobian** $\frac{\partial f}{\partial x}$ becomes your $A$ matrix. This is the single move that lets you use all of Phase 1 on real hardware. Without it, "state-space" stays a toy.
- *Do:* Linearize the boost converter (Project 3) and the pendulum (Project 4) about their operating points by hand.

**2.5 — Integrals as accumulation**
- *Why:* The flip side of the derivative; the "I" term in PID is an integral; numerical integration is approximate integration. Conceptual fluency is enough.

---

## Phase 3 — Differential Equations *(systems in motion)*

This phase is where Phase 1 and Phase 2 fuse into the actual state-space equation.

**3.1 — What an ODE is; first- vs. second-order; initial conditions**
- *Why:* Every dynamic system is an ODE. Your RC circuit is first-order; your RLC is second-order.

**3.2 — Linear constant-coefficient ODEs & the characteristic equation**
- *Why:* The roots of the characteristic equation **are the eigenvalues again**, arriving from a different door. Seeing that they're the same thing is a key "click" moment.

**3.3 — Systems of ODEs → matrix form $\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}$**
- *Why:* This *is* the state-space equation. Everything in the conversation was building toward writing systems in this single form.

**3.4 — Solution via the matrix exponential; stability from eigenvalue real parts**
- *Why:* Closes the loop: the solution is $\mathbf{x}(t) = e^{At}\mathbf{x}_0 + (\text{input term})$, and stability is "do all eigenvalues have negative real parts?"

**3.5 — Laplace transform & transfer functions** ⭐ *(your home turf)*
- *Why:* The $s$-domain. You already live here whenever you read a Bode plot or design a filter. Formalizing it connects your existing frequency-domain instincts to the time-domain state-space picture — *poles in the $s$-plane are the eigenvalues of $A$.* The two worldviews are one world.
- *Do:* Take the RLC transfer function, find its poles, and confirm they equal the eigenvalues from Project 1.

---

## Phase 4 — Control Theory *(the goal)*

> Primary resource: Brunton *Control Bootcamp* + Brian Douglas for gaps. Åström & Murray as the reference.

**4.1 — Open-loop vs. closed-loop; feedback; the error signal**
- *Why:* The fundamental idea: measure, compare to target, correct, repeat.

**4.2 — Stability via poles / eigenvalues**
- *Why:* The whole game in one sentence: keep the closed-loop eigenvalues in the left-half plane.

**4.3 — Controllability & observability**
- *Why:* The pre-flight check. Controllability: can my inputs reach every state? Observability: can my sensors reconstruct every state? These answer "is this even solvable?" before you spend time tuning. (This is the formal version of the conversation's "each subsystem needs the relevant information.")

**4.4 — PID control**
- *Why:* The workhorse. Intuitive, tunable, everywhere — including inside your UPS. You'll have already felt it in Project 2.

**4.5 — State feedback & pole placement**
- *Why:* Choosing the closed-loop eigenvalues directly. `control.place()`. This is "I decide where the poles go."

**4.6 — Linear Quadratic Regulator (LQR)**
- *Why:* Optimal state feedback — instead of hand-placing poles, you specify a cost ($Q$, $R$) and the math finds the best gains. Project 4.

**4.7 — Observers & the Kalman filter**
- *Why:* When you can't measure every state, you *estimate* it. The Kalman filter is the optimal estimator under noise. Project 6.

**4.8 — Model Predictive Control (MPC)**
- *Why:* The big one from the autonomous-vehicle conversation. Optimize control inputs over a future horizon, every step, respecting constraints. Capstone-level; understand it conceptually first.

---

## Phase 5 — Numerical Methods *(making it actually run)*

Short phase, but it's what turns equations into running code and running controllers.

**5.1 — Euler integration & its error**
- *Why:* The simplest integrator — $\mathbf{x}_{k+1} = \mathbf{x}_k + \dot{\mathbf{x}}_k\Delta t$, straight from the conversation. You'll have already seen it break in Project 0.

**5.2 — Runge–Kutta (RK4)**
- *Why:* The standard accurate integrator. Why it's so much better than Euler for the same step size.

**5.3 — Discretization & zero-order hold; discrete-time state-space**
- *Why:* Real controllers run at a fixed sample rate, so the continuous model $\dot{\mathbf{x}} = A\mathbf{x} + Bu$ becomes a discrete one $\mathbf{x}_{k+1} = A_d\mathbf{x}_k + B_d u_k$. This is the gap between "the math" and "code running on a real DSP at 20 kHz" — i.e., between the textbook and the gate-drive controller you already work next to.

---

## Suggested 6-month rhythm

This is a guide, not a cage — adjust to your life and the woodlot and everything else competing for the weekends.

| Months | Math focus | Project focus |
| --- | --- | --- |
| **1** | 3B1B *Essence of LA* + Phase 1.1–1.4 | Project 0 (RC) |
| **2** | Phase 1.5–1.6 (eigenvalues, $e^{At}$) | Project 1 (RLC) |
| **3** | Phase 2 (calculus, esp. 2.4 linearization) | Project 2 (DC motor PID) |
| **4** | Phase 3 (ODEs, Laplace) + start Brunton | Project 3 (buck/boost) |
| **5** | Phase 4.1–4.6 (stability, controllability, LQR) | Project 4 (pendulum) + Project 5 (bicycle) |
| **6** | Phase 4.7–4.8 (Kalman, MPC) + Phase 5 | Project 6 (Kalman) → Capstone (inverter) |

---

## One closing note

You said in the conversation that you "need to understand what the math *is* and what it's *doing*, and the engineering terminology, so I can ask the right questions." That instinct is the entire reason this will work. The math here is not a wall to climb before you're allowed to understand systems — it's a vocabulary for the systems you already understand. You've spent years building physical intuition for power electronics; this plan just hands you the words for what your hands already know.

Start with Project 0 and the 3Blue1Brown series. The first time your Euler simulation drifts off the analytical curve, you'll have your first real "I see it now" — and from there it compounds.
