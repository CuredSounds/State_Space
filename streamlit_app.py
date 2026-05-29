import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

st.set_page_config(page_title="State-Space Visualizer", layout="wide")

def plot_2d_transformation(A):
    fig, ax = plt.subplots(figsize=(8, 8))
    x = np.linspace(-2, 2, 10)
    y = np.linspace(-2, 2, 10)
    xx, yy = np.meshgrid(x, y)
    points = np.vstack([xx.ravel(), yy.ravel()])
    tpts = A @ points
    
    ax.scatter(xx, yy, alpha=0.3, color="gray", s=10, label="Original")
    ax.scatter(tpts[0], tpts[1], alpha=0.8, color="blue", s=15, label="Transformed")
    
    # Basis vectors
    ax.quiver([0, 0], [0, 0], [1, 0], [0, 1], color=['red', 'green'], scale=1, scale_units='xy', angles='xy', label='Original Basis')
    ax.quiver([0, 0], [0, 0], [A[0,0], A[0,1]], [A[1,0], A[1,1]], color=['darkred', 'darkgreen'], scale=1, scale_units='xy', angles='xy', alpha=0.5, label='Transformed Basis')
    
    ax.set_aspect('equal')
    ax.set_xlim(-5, 5)
    ax.set_ylim(-5, 5)
    ax.axhline(0, color='black', lw=1)
    ax.axvline(0, color='black', lw=1)
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.set_title(f"2D Transformation | Det(A) = {np.linalg.det(A):.2f}")
    ax.legend()
    return fig

def plot_3d_transformation(A):
    fig = plt.figure(figsize=(10, 10))
    ax = fig.add_subplot(111, projection='3d')
    
    # Create a 3D grid
    x, y, z = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 5), np.linspace(-1, 1, 5))
    points = np.vstack([x.ravel(), y.ravel(), z.ravel()])
    tpts = A @ points
    
    ax.scatter(points[0], points[1], points[2], alpha=0.1, color="gray", s=10)
    ax.scatter(tpts[0], tpts[1], tpts[2], alpha=0.6, color="blue", s=20)
    
    # Basis vectors
    origin = np.zeros((3, 3))
    basis = np.eye(3)
    tbasis = A @ basis
    
    colors = ['r', 'g', 'b']
    dark_colors = ['darkred', 'darkgreen', 'darkblue']
    
    for i in range(3):
        ax.quiver(0, 0, 0, basis[0, i], basis[1, i], basis[2, i], color=colors[i], length=1, normalize=True)
        ax.quiver(0, 0, 0, tbasis[0, i], tbasis[1, i], tbasis[2, i], color=dark_colors[i], length=np.linalg.norm(tbasis[:, i]), normalize=True, linestyle='--')

    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_zlim(-3, 3)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    ax.set_title(f"3D Transformation | Det(A) = {np.linalg.det(A):.2f}")
    return fig

def plot_2d_dynamics(A, x0):
    t_span = (0, 20)
    t_eval = np.linspace(0, 20, 1000)
    sol = solve_ivp(lambda t, x: A @ x, t_span, x0, t_eval=t_eval)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Phase portrait
    ax1.plot(sol.y[0], sol.y[1], color='purple', lw=2)
    ax1.scatter([x0[0]], [x0[1]], color='red', label='Start')
    
    # Vector field
    X, Y = np.meshgrid(np.linspace(-3, 3, 15), np.linspace(-3, 3, 15))
    DX = A[0,0]*X + A[0,1]*Y
    DY = A[1,0]*X + A[1,1]*Y
    ax1.quiver(X, Y, DX, DY, color='gray', alpha=0.3)
    
    ax1.set_xlim(-3, 3)
    ax1.set_ylim(-3, 3)
    ax1.set_xlabel('x1')
    ax1.set_ylabel('x2')
    ax1.set_title("Phase Portrait")
    ax1.grid(True)
    
    # Time response
    ax2.plot(sol.t, sol.y[0], label='x1', color='blue')
    ax2.plot(sol.t, sol.y[1], label='x2', color='green')
    ax2.set_xlabel('Time (s)')
    ax2.set_ylabel('States')
    ax2.set_title("Time Response")
    ax2.legend()
    ax2.grid(True)
    
    ev = np.linalg.eigvals(A)
    st.write(f"**Eigenvalues:** {ev[0]:.2f}, {ev[1]:.2f}")
    
    return fig

def plot_3d_dynamics(A, x0):
    t_span = (0, 20)
    t_eval = np.linspace(0, 20, 1000)
    sol = solve_ivp(lambda t, x: A @ x, t_span, x0, t_eval=t_eval)
    
    fig = plt.figure(figsize=(15, 7))
    
    # 3D Trajectory
    ax1 = fig.add_subplot(121, projection='3d')
    ax1.plot(sol.y[0], sol.y[1], sol.y[2], color='purple', lw=2)
    ax1.scatter([x0[0]], [x0[1]], [x0[2]], color='red', s=50)
    ax1.set_xlabel('x1')
    ax1.set_ylabel('x2')
    ax1.set_zlabel('x3')
    ax1.set_title("3D State-Space Trajectory")
    
    # Time response
    ax2 = fig.add_subplot(122)
    ax2.plot(sol.t, sol.y[0], label='x1')
    ax2.plot(sol.t, sol.y[1], label='x2')
    ax2.plot(sol.t, sol.y[2], label='x3')
    ax2.set_xlabel('Time (s)')
    ax2.set_ylabel('States')
    ax2.set_title("Time Response")
    ax2.legend()
    ax2.grid(True)
    
    ev = np.linalg.eigvals(A)
    st.write(f"**Eigenvalues:** {ev[0]:.2f}, {ev[1]:.2f}, {ev[2]:.2f}")
    
    return fig

st.sidebar.title("Navigation")
mode = st.sidebar.radio("Select Visualization", 
    ["2D Transformation", "3D Transformation", "2D Dynamics", "3D Dynamics"])

if mode == "2D Transformation":
    st.header("2D Linear Transformation Explorer")
    col1, col2 = st.columns([1, 2])
    with col1:
        st.write("Adjust Matrix A elements:")
        a11 = st.slider("a11", -2.0, 2.0, 1.0, 0.1)
        a12 = st.slider("a12", -2.0, 2.0, 0.0, 0.1)
        a21 = st.slider("a21", -2.0, 2.0, 0.0, 0.1)
        a22 = st.slider("a22", -2.0, 2.0, 1.0, 0.1)
        A = np.array([[a11, a12], [a21, a22]])
    with col2:
        st.pyplot(plot_2d_transformation(A))

elif mode == "3D Transformation":
    st.header("3D Linear Transformation Explorer")
    col1, col2 = st.columns([1, 2])
    with col1:
        st.write("Adjust Matrix A elements (3x3):")
        a11 = st.slider("a11", -2.0, 2.0, 1.0, 0.1)
        a12 = st.slider("a12", -2.0, 2.0, 0.0, 0.1)
        a13 = st.slider("a13", -2.0, 2.0, 0.0, 0.1)
        a21 = st.slider("a21", -2.0, 2.0, 0.0, 0.1)
        a22 = st.slider("a22", -2.0, 2.0, 1.0, 0.1)
        a23 = st.slider("a23", -2.0, 2.0, 0.0, 0.1)
        a31 = st.slider("a31", -2.0, 2.0, 0.0, 0.1)
        a32 = st.slider("a32", -2.0, 2.0, 0.0, 0.1)
        a33 = st.slider("a33", -2.0, 2.0, 1.0, 0.1)
        A = np.array([[a11, a12, a13], [a21, a22, a23], [a31, a32, a33]])
    with col2:
        st.pyplot(plot_3d_transformation(A))

elif mode == "2D Dynamics":
    st.header("2D System Dynamics Explorer ($\dot{x} = Ax$)")
    col1, col2 = st.columns([1, 2])
    with col1:
        st.write("System Matrix A:")
        k11 = st.slider("a11 ", -5.0, 5.0, -0.5, 0.1)
        k12 = st.slider("a12 ", -5.0, 5.0, -2.0, 0.1)
        k21 = st.slider("a21 ", -5.0, 5.0, 2.0, 0.1)
        k22 = st.slider("a22 ", -5.0, 5.0, -0.5, 0.1)
        A = np.array([[k11, k12], [k21, k22]])
        
        st.write("Initial State x0:")
        x0_1 = st.slider("x1(0)", -3.0, 3.0, 1.0, 0.1)
        x0_2 = st.slider("x2(0)", -3.0, 3.0, 1.0, 0.1)
        x0 = [x0_1, x0_2]
    with col2:
        st.pyplot(plot_2d_dynamics(A, x0))

elif mode == "3D Dynamics":
    st.header("3D System Dynamics Explorer ($\dot{x} = Ax$)")
    col1, col2 = st.columns([1, 2])
    with col1:
        st.write("System Matrix A (3x3):")
        # Pre-set some interesting stable dynamics
        a11 = st.slider("a11  ", -5.0, 5.0, -0.5, 0.1)
        a12 = st.slider("a12  ", -5.0, 5.0, -2.0, 0.1)
        a13 = st.slider("a13  ", -5.0, 5.0, 0.0, 0.1)
        a21 = st.slider("a21  ", -5.0, 5.0, 2.0, 0.1)
        a22 = st.slider("a22  ", -5.0, 5.0, -0.5, 0.1)
        a23 = st.slider("a23  ", -5.0, 5.0, 0.0, 0.1)
        a31 = st.slider("a31  ", -5.0, 5.0, 0.0, 0.1)
        a32 = st.slider("a32  ", -5.0, 5.0, 1.0, 0.1)
        a33 = st.slider("a33  ", -5.0, 5.0, -1.0, 0.1)
        A = np.array([[a11, a12, a13], [a21, a22, a23], [a31, a32, a33]])
        
        st.write("Initial State x0:")
        x0_1 = st.slider("x1(0) ", -3.0, 3.0, 1.0, 0.1)
        x0_2 = st.slider("x2(0) ", -3.0, 3.0, 1.0, 0.1)
        x0_3 = st.slider("x3(0) ", -3.0, 3.0, 1.0, 0.1)
        x0 = [x0_1, x0_2, x0_3]
    with col2:
        st.pyplot(plot_3d_dynamics(A, x0))

st.sidebar.info("Tip: Use the sliders to change matrix elements and watch how the system behavior changes in real-time!")
