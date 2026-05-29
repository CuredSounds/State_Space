# State-Space Learning Companion Apps

This project includes interactive applications in both Python and MATLAB to help visualize core state-space concepts, linear transformations, and system dynamics.

## 🐍 Python App

The Python app provides a comprehensive learning companion with:
- **Core Concepts:** Intuition-to-formalism mappings.
- **Project Roadmap:** A laddered learning path from RC circuits to Inverter PLLs.
- **Interactive Visualizers:** Real-time exploration of linear transformations and state-space trajectories.

### How to Run (Standard App)
1. Ensure you have the required dependencies:
   ```bash
   pip install numpy matplotlib seaborn scipy
   ```
2. Run the main application:
   ```bash
   python main.py
   ```
3. Select **Option 6** from the main menu to access the **Interactive Visualizations**.

### How to Run (Streamlit App - Recommended for Interactivity)
If you have trouble with Matplotlib sliders, use the Streamlit version:
1. Install Streamlit:
   - **Using uv (Recommended):** `uv add streamlit`
   - **Using pip:** `python3 -m pip install streamlit`
2. Run the Streamlit app:
   - `streamlit run streamlit_app.py`
   - **OR** `python3 -m streamlit run streamlit_app.py`
3. This version includes **3D visualizations** for both transformations and system dynamics!

---

## 🏗️ MATLAB App

The MATLAB app (`state_space_app.m`) is a standalone UI providing:
- **Linear Transformation Explorer:** Adjust matrix elements $A$ to see how they transform a grid and basis vectors.
- **System Dynamics Explorer (2D & 3D):** Adjust the $A$ matrix of a system $\dot{x} = Ax$ and watch the time response and phase portrait update instantly. It also calculates and displays eigenvalues in real-time.
- **3D Visualization:** Now includes a dedicated tab for 3D state-space trajectories!

### How to Run
1. Open MATLAB.
2. Navigate to the project directory.
3. Type `state_space_app` in the Command Window and press Enter.
4. Or, open the `state_space_app.m` file and click the **Run** button.

---

## 🧪 Key Visualizations
- **Linear Transformations:** Understand how $a_{11}, a_{12}, a_{21}, a_{22}$ rotate, scale, and shear space.
- **Phase Portraits:** Visualize stability (Stable Focus, Center, Unstable Node) and see how they correspond to eigenvalue locations.
- **Time Response:** See how states $x_1(t)$ and $x_2(t)$ evolve over time.
