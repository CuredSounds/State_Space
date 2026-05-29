import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.widgets import Slider, Button

def setup_style():
    sns.set_theme(style="whitegrid")
    plt.rcParams['figure.figsize'] = (10, 8)
    
    # Check for interactive backend
    import matplotlib
    backend = matplotlib.get_backend()
    if backend.lower() == 'agg':
        print("\n" + "!"*50)
        print("WARNING: Matplotlib 'Agg' backend detected.")
        print("This backend is non-interactive and cannot display windows.")
        print("Try installing PyQt5 or running in a different environment.")
        print("!"*50 + "\n")

def plot_transformation(matrix, title="Linear Transformation"):
    setup_style()
    fig, ax = plt.subplots()
    
    # Original grid points
    x = np.linspace(-2, 2, 10)
    y = np.linspace(-2, 2, 10)
    xx, yy = np.meshgrid(x, y)
    points = np.vstack([xx.ravel(), yy.ravel()])
    
    # Transform points
    transformed_points = matrix @ points
    tx, ty = transformed_points
    
    # Plot original points
    ax.scatter(xx, yy, alpha=0.3, label="Original", color="gray", s=10)
    
    # Plot transformed points
    ax.scatter(tx, ty, alpha=0.8, label="Transformed", color="blue", s=15)
    
    # Plot basis vectors
    v1 = np.array([1, 0])
    v2 = np.array([0, 1])
    tv1 = matrix @ v1
    tv2 = matrix @ v2
    
    ax.arrow(0, 0, v1[0], v1[1], head_width=0.1, color='red', label='Original Basis X', zorder=5)
    ax.arrow(0, 0, v2[0], v2[1], head_width=0.1, color='green', label='Original Basis Y', zorder=5)
    ax.arrow(0, 0, tv1[0], tv1[1], head_width=0.1, color='darkred', ls='--', label='Transformed Basis X', zorder=5)
    ax.arrow(0, 0, tv2[0], tv2[1], head_width=0.1, color='darkgreen', ls='--', label='Transformed Basis Y', zorder=5)

    ax.set_aspect('equal')
    ax.axhline(0, color='black', lw=1)
    ax.axvline(0, color='black', lw=1)
    ax.set_title(title)
    ax.legend()
    plt.tight_layout()
    print(f"\n[Visualizer] Displaying: {title}")
    plt.show(block=True)

def interactive_transformation():
    setup_style()
    fig, ax = plt.subplots(figsize=(10, 9))
    plt.subplots_adjust(bottom=0.25)
    
    x = np.linspace(-2, 2, 10)
    y = np.linspace(-2, 2, 10)
    xx, yy = np.meshgrid(x, y)
    points = np.vstack([xx.ravel(), yy.ravel()])
    
    original_scatter = ax.scatter(xx, yy, alpha=0.3, color="gray", s=10, label="Original")
    transformed_scatter = ax.scatter(xx, yy, alpha=0.8, color="blue", s=15, label="Transformed")
    
    arr_v1 = ax.arrow(0, 0, 1, 0, head_width=0.1, color='red', label='Basis X')
    arr_v2 = ax.arrow(0, 0, 0, 1, head_width=0.1, color='green', label='Basis Y')
    arr_tv1 = ax.arrow(0, 0, 1, 0, head_width=0.1, color='darkred', ls='--')
    arr_tv2 = ax.arrow(0, 0, 0, 1, head_width=0.1, color='darkgreen', ls='--')

    ax.set_aspect('equal')
    ax.set_xlim(-5, 5)
    ax.set_ylim(-5, 5)
    ax.axhline(0, color='black', lw=1)
    ax.axvline(0, color='black', lw=1)
    ax.legend([original_scatter, transformed_scatter], ["Original", "Transformed"])

    ax_a11 = plt.axes([0.15, 0.15, 0.3, 0.03])
    ax_a12 = plt.axes([0.15, 0.10, 0.3, 0.03])
    ax_a21 = plt.axes([0.6, 0.15, 0.3, 0.03])
    ax_a22 = plt.axes([0.6, 0.10, 0.3, 0.03])

    s_a11 = Slider(ax_a11, 'a11', -2.0, 2.0, valinit=1.0)
    s_a12 = Slider(ax_a12, 'a12', -2.0, 2.0, valinit=0.0)
    s_a21 = Slider(ax_a21, 'a21', -2.0, 2.0, valinit=0.0)
    s_a22 = Slider(ax_a22, 'a22', -2.0, 2.0, valinit=1.0)

    # Plotting setup
    ax.clear()
    ax.axhline(0, color='black', lw=1)
    ax.axvline(0, color='black', lw=1)
    ax.set_aspect('equal')
    ax.set_xlim(-5, 5)
    ax.set_ylim(-5, 5)
    ax.scatter(xx, yy, alpha=0.3, color="gray", s=10)
    t_scatter = ax.scatter(xx, yy, alpha=0.8, color="blue", s=15)
    
    q_orig = ax.quiver([0, 0], [0, 0], [1, 0], [0, 1], color=['red', 'green'], scale=1, scale_units='xy', angles='xy')
    q_trans = ax.quiver([0, 0], [0, 0], [1, 0], [0, 1], color=['darkred', 'darkgreen'], scale=1, scale_units='xy', angles='xy', alpha=0.5)

    def update_q(val):
        A = np.array([[s_a11.val, s_a12.val], [s_a21.val, s_a22.val]])
        tpts = A @ points
        t_scatter.set_offsets(tpts.T)
        q_trans.set_UVC([A[0,0], A[0,1]], [A[1,0], A[1,1]])
        ax.set_title(f"Linear Transformation | Det(A) = {np.linalg.det(A):.2f}")
        fig.canvas.draw_idle()

    # Call it once to initialize
    update_q(None)

    s_a11.on_changed(update_q)
    s_a12.on_changed(update_q)
    s_a21.on_changed(update_q)
    s_a22.on_changed(update_q)
    
    # Keep references to sliders to prevent garbage collection
    fig._sliders = [s_a11, s_a12, s_a21, s_a22]
    
    print("\n[Visualizer] Starting Interactive Transformation Explorer...")
    plt.show(block=True)

def plot_state_space_trajectory(A, initial_state=[1, 1], t_span=(0, 10), title="State-Space Trajectory"):
    setup_style()
    from scipy.integrate import solve_ivp
    
    def system(t, x):
        return A @ x
    
    t_eval = np.linspace(t_span[0], t_span[1], 1000)
    sol = solve_ivp(system, t_span, initial_state, t_eval=t_eval)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # State Space Plot (x1 vs x2)
    ax1.plot(sol.y[0], sol.y[1], color='purple', lw=2)
    ax1.scatter(initial_state[0], initial_state[1], color='red', label='Start')
    ax1.set_xlabel('State x1 (Position)')
    ax1.set_ylabel('State x2 (Velocity)')
    ax1.set_title(f'Phase Portrait: {title}')
    ax1.grid(True)
    ax1.legend()
    
    # Time Domain Plot
    ax2.plot(sol.t, sol.y[0], label='x1 (Position)', color='blue')
    ax2.plot(sol.t, sol.y[1], label='x2 (Velocity)', color='green')
    ax2.set_xlabel('Time (s)')
    ax2.set_ylabel('States')
    ax2.set_title('Time Response')
    ax2.grid(True)
    ax2.legend()
    
    plt.tight_layout()
    print(f"\n[Visualizer] Displaying: {title}")
    plt.show(block=True)

def interactive_trajectory():
    setup_style()
    from scipy.integrate import solve_ivp
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 8))
    plt.subplots_adjust(bottom=0.3)
    
    t_span = (0, 10)
    t_eval = np.linspace(0, 10, 500)
    x0 = [1, 1]
    
    ax_a11 = plt.axes([0.15, 0.15, 0.3, 0.03])
    ax_a12 = plt.axes([0.15, 0.10, 0.3, 0.03])
    ax_a21 = plt.axes([0.6, 0.15, 0.3, 0.03])
    ax_a22 = plt.axes([0.6, 0.10, 0.3, 0.03])

    s_a11 = Slider(ax_a11, 'a11', -5.0, 5.0, valinit=-0.5)
    s_a12 = Slider(ax_a12, 'a12', -5.0, 5.0, valinit=-2.0)
    s_a21 = Slider(ax_a21, 'a21', -5.0, 5.0, valinit=2.0)
    s_a22 = Slider(ax_a22, 'a22', -5.0, 5.0, valinit=-0.5)

    line_phase, = ax1.plot([], [], color='purple', lw=2)
    start_point = ax1.scatter([x0[0]], [x0[1]], color='red')
    
    line_x1, = ax2.plot([], [], label='x1 (Position)', color='blue')
    line_x2, = ax2.plot([], [], label='x2 (Velocity)', color='green')
    
    ax1.set_xlim(-3, 3)
    ax1.set_ylim(-3, 3)
    ax1.set_xlabel('x1')
    ax1.set_ylabel('x2')
    ax1.grid(True)
    
    ax2.set_xlim(0, 10)
    ax2.set_ylim(-5, 5)
    ax2.set_xlabel('Time (s)')
    ax2.legend()
    ax2.grid(True)

    # Background vector field
    X, Y = np.meshgrid(np.linspace(-3, 3, 15), np.linspace(-3, 3, 15))
    q_field = ax1.quiver(X, Y, np.zeros_like(X), np.zeros_like(Y), color='gray', alpha=0.3)

    def update(val):
        A = np.array([[s_a11.val, s_a12.val], [s_a21.val, s_a22.val]])
        sol = solve_ivp(lambda t, x: A @ x, t_span, x0, t_eval=t_eval)
        
        line_phase.set_data(sol.y[0], sol.y[1])
        line_x1.set_data(sol.t, sol.y[0])
        line_x2.set_data(sol.t, sol.y[1])
        
        DX = A[0,0]*X + A[0,1]*Y
        DY = A[1,0]*X + A[1,1]*Y
        q_field.set_UVC(DX, DY)
        
        ev = np.linalg.eigvals(A)
        ev_str = ", ".join([f"{e.real:.2f}{e.imag:+.2f}j" if np.iscomplex(e) else f"{e.real:.2f}" for e in ev])
        ax1.set_title(f"Phase Portrait | Eigs: {ev_str}")
        fig.canvas.draw_idle()

    s_a11.on_changed(update)
    s_a12.on_changed(update)
    s_a21.on_changed(update)
    s_a22.on_changed(update)
    
    # Keep references to sliders to prevent garbage collection
    fig._sliders = [s_a11, s_a12, s_a21, s_a22]
    
    update(None)
    print("\n[Visualizer] Starting Interactive Dynamics Explorer...")
    plt.show(block=True)

if __name__ == "__main__":
    # Test
    rot = np.array([[np.cos(np.pi/4), -np.sin(np.pi/4)], [np.sin(np.pi/4), np.cos(np.pi/4)]])
    plot_transformation(rot, "Rotation by 45 degrees")
