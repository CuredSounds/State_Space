import sys
import os
import numpy as np
import visualizer

class StateSpaceApp:
    def __init__(self):
        self.concepts = [
            {"intuition": "Vectors that keep their direction", "formal": "Eigenvalues / eigenvectors", "importance": "The eigenvalues of A are the system's stability and natural response. Negative real parts -> stable. Imaginary parts -> oscillation."},
            {"intuition": "Does the car ring or settle smoothly?", "formal": "Poles & damping ratio", "importance": "Same thing as eigenvalues, viewed from the transfer-function side. Q factor is damping ratio."},
            {"intuition": "Each subsystem only needs the info relevant to its job", "formal": "Controllability & observability", "importance": "Controllability = can inputs steer every state? Observability = can sensors reconstruct every state?"},
            {"intuition": "Sensors don't give the state directly; the controller fuses them", "formal": "State estimation / Kalman filter", "importance": "The formal machinery for turning noisy measurements into a best-guess state vector."},
            {"intuition": "The car computes a rotation of its velocity vector (nonlinear)", "formal": "Linearization (Taylor / Jacobian)", "importance": "Linearize around an operating point to use clean linear-algebra tools. The bridge concept."},
            {"intuition": "x(t+dt) = x(t) + x_dot*dt", "formal": "Discretization / numerical integration", "importance": "Euler is crude. RK4 and zero-order-hold discretization are what real controllers run."},
            {"intuition": "The exact closed-form solution", "formal": "Matrix exponential e^At and Laplace transform", "importance": "Solution of a linear system and the s-domain you live in via Bode plots."}
        ]

        self.projects = [
            {"id": 0, "title": "RC circuit step response", "subtitle": "Hello, State-Space", "math": "First-order ODE, Euler update", "payoff": "Watch numerical curve drift off vs analytical solution."},
            {"id": 1, "title": "RLC circuit as a two-state system", "subtitle": "Two-state system + RK4", "math": "2-state A/B form, eigenvalues, RK4", "payoff": "Eigenvalues match damping/ringing intuition."},
            {"id": 2, "title": "DC motor position control", "subtitle": "PID Control", "math": "Closed-loop feedback, P/I/D terms", "payoff": "Feel the tradeoffs of tuning P, I, and D."},
            {"id": 3, "title": "Buck/Boost converter", "subtitle": "Averaged model", "math": "Linearization, Transfer functions", "payoff": "Years of hardware intuition convert into closed-form understanding."},
            {"id": 4, "title": "Inverted pendulum", "subtitle": "The rite of passage", "math": "Jacobian, Controllability, LQR", "payoff": "Design where the closed-loop eigenvalues go."},
            {"id": 5, "title": "Vehicle bicycle model", "subtitle": "Path tracking", "math": "Nonlinear kinematics, Pure Pursuit/Stanley", "payoff": "Build the car steering controller from the conversation."},
            {"id": 6, "title": "Kalman filter", "subtitle": "State estimation from noisy data", "math": "Predict/update cycle, sensor fusion", "payoff": "Filter cuts through real measurement noise."},
            {"id": 7, "title": "Capstone: Inverter PLL", "subtitle": "Mastery", "math": "dq transform, cascaded loops", "payoff": "The thing you troubleshoot at work becomes mathematical."}
        ]

        self.math_plan = [
            {"phase": 1, "name": "Linear Algebra", "focus": "Vectors, Matrices, Eigenvalues, SVD"},
            {"phase": 2, "name": "Calculus", "focus": "Derivatives, Partials, Taylor series, Linearization"},
            {"phase": 3, "name": "Differential Equations", "focus": "ODEs, Matrix form, Matrix exponential, Laplace"},
            {"phase": 4, "name": "Control Theory", "focus": "Stability, Controllability, PID, LQR, Kalman"},
            {"phase": 5, "name": "Numerical Methods", "focus": "Euler, RK4, Discretization"}
        ]

    def clear_screen(self):
        if os.name == 'nt':
            os.system('cls')
        else:
            # ANSI escape sequence to clear screen and move cursor to (1,1)
            # \033[H move cursor to home, \033[2J clear entire screen
            sys.stdout.write("\033[H\033[2J")
            sys.stdout.flush()

    def main_menu(self):
        while True:
            self.clear_screen()
            print("========================================")
            print("   STATE-SPACE LEARNING COMPANION")
            print("========================================")
            print("1. Core Concepts (Intuition -> Formal)")
            print("2. State-Space Thinking Primer")
            print("3. Project Roadmap (Learning-by-Project)")
            print("4. Math Lesson Plan (Structured Path)")
            print("5. Curated Resources")
            print("6. Interactive Visualizations")
            print("7. Quiz Me!")
            print("8. Exit")
            print("========================================")
            choice = input("Select an option: ")

            if choice == '1':
                self.show_concepts()
            elif choice == '2':
                self.show_primer()
            elif choice == '3':
                self.show_projects()
            elif choice == '4':
                self.show_math_plan()
            elif choice == '5':
                self.show_resources()
            elif choice == '6':
                self.show_visualizations()
            elif choice == '7':
                self.quiz()
            elif choice == '8':
                print("Happy learning! See you in state-space.")
                break
            else:
                input("Invalid choice. Press Enter to continue...")

    def show_resources(self):
        self.clear_screen()
        print("--- CURATED RESOURCES ---")
        resources = [
            ("3Blue1Brown - Essence of Linear Algebra", "YouTube - Essential visual intuition first."),
            ("Steve Brunton - Control Bootcamp", "YouTube - Engineering-oriented derivations with code."),
            ("Brian Douglas - Control Systems Videos", "YouTube - Intuition-first explanations of PID, Bode, etc."),
            ("Astrom & Murray - Feedback Systems", "Free PDF - Canonical reference text."),
            ("Gilbert Strang - MIT 18.06 Linear Algebra", "MIT OCW - The gold standard for depth."),
            ("python-control library", "pip install control - Essential tool for Python simulations.")
        ]
        for title, desc in resources:
            print(f"\n* {title}")
            print(f"  {desc}")
        input("\nPress Enter to return to menu...")

    def show_primer(self):
        self.clear_screen()
        print("--- STATE-SPACE THINKING PRIMER ---")
        primer = [
            ("The State", "The minimum set of numbers needed to describe what a system is doing RIGHT NOW."),
            ("State Vector", "Bundling all state variables into a single column vector."),
            ("Calculus", "The glue that makes the system move correctly through time (Rates of change)."),
            ("Linear Algebra", "The language that structures the system (Matrices, transformations)."),
            ("Numerical Integration", "The difference between 'teleporting' and 'driving' the system."),
            ("Stacked State-Spaces", "Actuators have their own state-spaces embedded inside the system state-space.")
        ]
        for title, desc in primer:
            print(f"\n>> {title}")
            print(f"   {desc}")
        
        print("\nUnified Framework: Linear algebra describes the state; calculus describes how it changes;")
        print("control theory chooses the inputs that make the state evolve toward the goal.")
        input("\nPress Enter to return to menu...")

    def show_concepts(self):
        self.clear_screen()
        print("--- CORE CONCEPTS: INTUITION TO FORMALISM ---")
        for i, c in enumerate(self.concepts):
            print(f"\n[{i+1}] You intuited: {c['intuition']}")
            print(f"    Formal Name : {c['formal']}")
            print(f"    Why it matters: {c['importance']}")
        input("\nPress Enter to return to menu...")

    def show_projects(self):
        while True:
            self.clear_screen()
            print("--- PROJECT ROADMAP ---")
            for p in self.projects:
                print(f"Project {p['id']}: {p['title']} ({p['subtitle']})")
            
            choice = input("\nEnter Project ID for details (or 'b' to go back): ")
            if choice.lower() == 'b':
                break
            try:
                pid = int(choice)
                if 0 <= pid < len(self.projects):
                    p = self.projects[pid]
                    self.clear_screen()
                    print(f"--- Project {p['id']}: {p['title']} ---")
                    print(f"Subtitle: {p['subtitle']}")
                    print(f"\nThe Math it forces: {p['math']}")
                    print(f"The Payoff moment : {p['payoff']}")
                    input("\nPress Enter to go back to projects list...")
                else:
                    input("Invalid Project ID. Press Enter...")
            except ValueError:
                input("Invalid input. Press Enter...")

    def show_math_plan(self):
        self.clear_screen()
        print("--- FORMAL MATH LESSON PLAN ---")
        for m in self.math_plan:
            print(f"\nPhase {m['phase']}: {m['name']}")
            print(f"Focus: {m['focus']}")
        input("\nPress Enter to return to menu...")

    def show_visualizations(self):
        while True:
            self.clear_screen()
            print("--- INTERACTIVE VISUALIZATIONS ---")
            print("1. Linear Transformation: Rotation (Static)")
            print("2. Linear Transformation: Scaling (Static)")
            print("3. Linear Transformation: Shear (Static)")
            print("4. State-Space Trajectory: Stable Focus (Static)")
            print("5. [INTERACTIVE] Linear Transformation Explorer")
            print("6. [INTERACTIVE] State-Space Dynamics Explorer")
            print("7. [NEW] Launch Streamlit App (Instructions)")
            print("8. Back to Main Menu")
            print("----------------------------------")
            choice = input("Select a visualization: ")

            if choice == '1':
                theta = np.pi/4
                rot = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
                visualizer.plot_transformation(rot, "Rotation by 45 degrees")
            elif choice == '2':
                scaling = np.array([[1.5, 0], [0, 0.5]])
                visualizer.plot_transformation(scaling, "Scaling (X*1.5, Y*0.5)")
            elif choice == '3':
                shear = np.array([[1, 1], [0, 1]])
                visualizer.plot_transformation(shear, "Shear Transformation")
            elif choice == '4':
                A = np.array([[-0.5, -2], [2, -0.5]])
                visualizer.plot_state_space_trajectory(A, title="Stable Focus (Spiral)")
            elif choice == '5':
                print("\n[Status] Opening Linear Transformation Explorer...")
                visualizer.interactive_transformation()
            elif choice == '6':
                print("\n[Status] Opening State-Space Dynamics Explorer...")
                visualizer.interactive_trajectory()
            elif choice == '7':
                self.clear_screen()
                print("--- STREAMLIT APP INSTRUCTIONS ---")
                print("\nFor a more robust and 3D-capable interactive experience,")
                print("we recommend running the Streamlit app.")
                print("\nSince you are using 'uv', use this command:")
                print("   uv add streamlit")
                print("\nIf you are using standard Python/pip, try:")
                print("   python3 -m pip install streamlit")
                print("\nThen run the app:")
                print("   streamlit run streamlit_app.py")
                print("   OR")
                print("   python3 -m streamlit run streamlit_app.py")
                print("\nThis app includes 3D Transformation and 3D Dynamics explorers!")
                input("\nPress Enter to return...")
            elif choice == '8':
                break
            else:
                input("Invalid choice. Press Enter...")

    def quiz(self):
        import random
        self.clear_screen()
        print("--- QUICK QUIZ ---")
        print("Match the intuition to the formal concept name.")
        
        sample = random.sample(self.concepts, 1)[0]
        print(f"\nIntuition: \"{sample['intuition']}\"")
        
        # Give 3 choices
        choices = [sample['formal']]
        others = [c['formal'] for c in self.concepts if c['formal'] != sample['formal']]
        choices.extend(random.sample(others, 2))
        random.shuffle(choices)

        for i, c in enumerate(choices):
            print(f"{i+1}. {c}")
        
        ans = input("\nYour answer (number): ")
        try:
            if choices[int(ans)-1] == sample['formal']:
                print("\nCORRECT! Exactly.")
                print(f"Importance: {sample['importance']}")
            else:
                print(f"\nNot quite. The correct answer is: {sample['formal']}")
        except:
            print("\nInvalid input.")
        
        input("\nPress Enter to return to menu...")

if __name__ == "__main__":
    app = StateSpaceApp()
    app.main_menu()
