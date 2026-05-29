classdef state_space_app < matlab.apps.AppBase

    % Properties permissions can be (Access = public) or (Access = private)
    properties (Access = public)
        UIFigure      matlab.ui.Figure
        TabGroup      matlab.ui.container.TabGroup
        TransTab      matlab.ui.container.Tab
        DynamicsTab   matlab.ui.container.Tab
        Dynamics3DTab matlab.ui.container.Tab
        
        % Transformation Tab Components
        TransAxes     matlab.ui.control.UIAxes
        A11Slider     matlab.ui.control.Slider
        A12Slider     matlab.ui.control.Slider
        A21Slider     matlab.ui.control.Slider
        A22Slider     matlab.ui.control.Slider
        
        % Dynamics Tab Components
        DynAxes       matlab.ui.control.UIAxes
        PhaseAxes     matlab.ui.control.UIAxes
        K11Slider     matlab.ui.control.Slider
        K12Slider     matlab.ui.control.Slider
        K21Slider     matlab.ui.control.Slider
        K22Slider     matlab.ui.control.Slider

        % Dynamics 3D Tab Components
        Dyn3DAxes     matlab.ui.control.UIAxes
        M11Slider     matlab.ui.control.Slider
        M12Slider     matlab.ui.control.Slider
        M13Slider     matlab.ui.control.Slider
        M21Slider     matlab.ui.control.Slider
        M22Slider     matlab.ui.control.Slider
        M23Slider     matlab.ui.control.Slider
        M31Slider     matlab.ui.control.Slider
        M32Slider     matlab.ui.control.Slider
        M33Slider     matlab.ui.control.Slider
    end

    methods (Access = private)

        function updateTransformation(app)
            A = [app.A11Slider.Value app.A12Slider.Value; ...
                 app.A21Slider.Value app.A22Slider.Value];
            
            [X, Y] = meshgrid(linspace(-2, 2, 10), linspace(-2, 2, 10));
            pts = [X(:)'; Y(:)'];
            tpts = A * pts;
            
            cla(app.TransAxes);
            hold(app.TransAxes, 'on');
            scatter(app.TransAxes, pts(1,:), pts(2,:), 10, [0.7 0.7 0.7], 'filled', 'MarkerFaceAlpha', 0.3);
            scatter(app.TransAxes, tpts(1,:), tpts(2,:), 15, [0 0.447 0.741], 'filled');
            
            % Basis vectors
            quiver(app.TransAxes, 0, 0, 1, 0, 0, 'r', 'LineWidth', 2);
            quiver(app.TransAxes, 0, 0, 0, 1, 0, 'g', 'LineWidth', 2);
            quiver(app.TransAxes, 0, 0, A(1,1), A(2,1), 0, 'r--', 'LineWidth', 2);
            quiver(app.TransAxes, 0, 0, A(1,2), A(2,2), 0, 'g--', 'LineWidth', 2);
            
            app.TransAxes.XLim = [-5 5];
            app.TransAxes.YLim = [-5 5];
            grid(app.TransAxes, 'on');
            title(app.TransAxes, sprintf('Linear Transformation\nDet(A) = %.2f', det(A)));
        end

        function updateDynamics(app)
            A = [app.K11Slider.Value app.K12Slider.Value; ...
                 app.K21Slider.Value app.K22Slider.Value];
            
            tspan = [0 10];
            x0 = [1; 1];
            [t, x] = ode45(@(t, x) A*x, tspan, x0);
            
            % Time domain
            cla(app.DynAxes);
            plot(app.DynAxes, t, x(:,1), 'LineWidth', 2, 'DisplayName', 'x1');
            hold(app.DynAxes, 'on');
            plot(app.DynAxes, t, x(:,2), 'LineWidth', 2, 'DisplayName', 'x2');
            title(app.DynAxes, 'Time Response');
            xlabel(app.DynAxes, 'Time (s)');
            ylabel(app.DynAxes, 'States');
            legend(app.DynAxes, 'show');
            grid(app.DynAxes, 'on');
            
            % Phase portrait
            cla(app.PhaseAxes);
            plot(app.PhaseAxes, x(:,1), x(:,2), 'm', 'LineWidth', 2);
            hold(app.PhaseAxes, 'on');
            scatter(app.PhaseAxes, x0(1), x0(2), 'red', 'filled');
            
            % Eigenvalues
            ev = eig(A);
            title(app.PhaseAxes, sprintf('Phase Portrait\nEig: %.2f + %.2fi, %.2f + %.2fi', ...
                real(ev(1)), imag(ev(1)), real(ev(2)), imag(ev(2))));
            xlabel(app.PhaseAxes, 'x1');
            ylabel(app.PhaseAxes, 'x2');
            grid(app.PhaseAxes, 'on');
            
            % Add vector field
            [X, Y] = meshgrid(linspace(-2, 2, 10), linspace(-2, 2, 10));
            DX = A(1,1)*X + A(1,2)*Y;
            DY = A(2,1)*X + A(2,2)*Y;
            quiver(app.PhaseAxes, X, Y, DX, DY, 1.5, 'Color', [0.5 0.5 0.5]);
            app.PhaseAxes.XLim = [-3 3];
            app.PhaseAxes.YLim = [-3 3];
        end

        function updateDynamics3D(app)
            A = [app.M11Slider.Value app.M12Slider.Value app.M13Slider.Value; ...
                 app.M21Slider.Value app.M22Slider.Value app.M23Slider.Value; ...
                 app.M31Slider.Value app.M32Slider.Value app.M33Slider.Value];
            
            tspan = [0 15];
            x0 = [1; 1; 1];
            [t, x] = ode45(@(t, x) A*x, tspan, x0);
            
            cla(app.Dyn3DAxes);
            plot3(app.Dyn3DAxes, x(:,1), x(:,2), x(:,3), 'LineWidth', 2);
            hold(app.Dyn3DAxes, 'on');
            scatter3(app.Dyn3DAxes, x0(1), x0(2), x0(3), 'red', 'filled');
            
            ev = eig(A);
            title(app.Dyn3DAxes, sprintf('3D Phase Trajectory\nEigs: %.2f, %.2f, %.2f', ...
                real(ev(1)), real(ev(2)), real(ev(3))));
            xlabel(app.Dyn3DAxes, 'x1');
            ylabel(app.Dyn3DAxes, 'x2');
            zlabel(app.Dyn3DAxes, 'x3');
            grid(app.Dyn3DAxes, 'on');
            view(app.Dyn3DAxes, 3);
        end
    end

    % App initialization and construction
    methods (Access = public)

        % Construct app
        function app = state_space_app
            % Create UIFigure and components
            app.UIFigure = uifigure('Name', 'State-Space Learning Companion', 'Position', [100 100 800 600]);
            app.TabGroup = uitabgroup(app.UIFigure, 'Position', [0 0 800 600]);
            
            % Transformation Tab
            app.TransTab = uitab(app.TabGroup, 'Title', 'Linear Transformations');
            app.TransAxes = uiaxes(app.TransTab, 'Position', [50 150 400 400]);
            
            uilabel(app.TransTab, 'Position', [500 450 100 22], 'Text', 'Matrix A:');
            app.A11Slider = uislider(app.TransTab, 'Position', [500 400 250 3], 'Limits', [-2 2], 'Value', 1, 'ValueChangedFcn', @(src,event) updateTransformation(app));
            app.A12Slider = uislider(app.TransTab, 'Position', [500 350 250 3], 'Limits', [-2 2], 'Value', 0, 'ValueChangedFcn', @(src,event) updateTransformation(app));
            app.A21Slider = uislider(app.TransTab, 'Position', [500 300 250 3], 'Limits', [-2 2], 'Value', 0, 'ValueChangedFcn', @(src,event) updateTransformation(app));
            app.A22Slider = uislider(app.TransTab, 'Position', [500 250 250 3], 'Limits', [-2 2], 'Value', 1, 'ValueChangedFcn', @(src,event) updateTransformation(app));
            
            uilabel(app.TransTab, 'Position', [470 400 20 22], 'Text', 'a11');
            uilabel(app.TransTab, 'Position', [470 350 20 22], 'Text', 'a12');
            uilabel(app.TransTab, 'Position', [470 300 20 22], 'Text', 'a21');
            uilabel(app.TransTab, 'Position', [470 250 20 22], 'Text', 'a22');

            % Dynamics Tab
            app.DynamicsTab = uitab(app.TabGroup, 'Title', 'System Dynamics');
            app.DynAxes = uiaxes(app.DynamicsTab, 'Position', [50 320 350 250]);
            app.PhaseAxes = uiaxes(app.DynamicsTab, 'Position', [50 50 350 250]);
            
            uilabel(app.DynamicsTab, 'Position', [450 500 100 22], 'Text', 'Matrix A:');
            app.K11Slider = uislider(app.DynamicsTab, 'Position', [500 450 250 3], 'Limits', [-5 5], 'Value', -0.5, 'ValueChangedFcn', @(src,event) updateDynamics(app));
            app.K12Slider = uislider(app.DynamicsTab, 'Position', [500 400 250 3], 'Limits', [-5 5], 'Value', -2, 'ValueChangedFcn', @(src,event) updateDynamics(app));
            app.K21Slider = uislider(app.DynamicsTab, 'Position', [500 350 250 3], 'Limits', [-5 5], 'Value', 2, 'ValueChangedFcn', @(src,event) updateDynamics(app));
            app.K22Slider = uislider(app.DynamicsTab, 'Position', [500 300 250 3], 'Limits', [-5 5], 'Value', -0.5, 'ValueChangedFcn', @(src,event) updateDynamics(app));
            
            uilabel(app.DynamicsTab, 'Position', [470 450 20 22], 'Text', 'a11');
            uilabel(app.DynamicsTab, 'Position', [470 400 20 22], 'Text', 'a12');
            uilabel(app.DynamicsTab, 'Position', [470 350 20 22], 'Text', 'a21');
            uilabel(app.DynamicsTab, 'Position', [470 300 20 22], 'Text', 'a22');
            
            % Dynamics 3D Tab
            app.Dynamics3DTab = uitab(app.TabGroup, 'Title', '3D Dynamics');
            app.Dyn3DAxes = uiaxes(app.Dynamics3DTab, 'Position', [50 100 400 400]);
            
            uilabel(app.Dynamics3DTab, 'Position', [500 530 100 22], 'Text', 'Matrix A (3x3):');
            app.M11Slider = uislider(app.Dynamics3DTab, 'Position', [500 480 250 3], 'Limits', [-2 2], 'Value', -0.5, 'ValueChangedFcn', @(src,event) updateDynamics3D(app));
            app.M12Slider = uislider(app.Dynamics3DTab, 'Position', [500 430 250 3], 'Limits', [-2 2], 'Value', -2, 'ValueChangedFcn', @(src,event) updateDynamics3D(app));
            app.M13Slider = uislider(app.Dynamics3DTab, 'Position', [500 380 250 3], 'Limits', [-2 2], 'Value', 0, 'ValueChangedFcn', @(src,event) updateDynamics3D(app));
            app.M21Slider = uislider(app.Dynamics3DTab, 'Position', [500 330 250 3], 'Limits', [-2 2], 'Value', 2, 'ValueChangedFcn', @(src,event) updateDynamics3D(app));
            app.M22Slider = uislider(app.Dynamics3DTab, 'Position', [500 280 250 3], 'Limits', [-2 2], 'Value', -0.5, 'ValueChangedFcn', @(src,event) updateDynamics3D(app));
            app.M23Slider = uislider(app.Dynamics3DTab, 'Position', [500 230 250 3], 'Limits', [-2 2], 'Value', 0, 'ValueChangedFcn', @(src,event) updateDynamics3D(app));
            app.M31Slider = uislider(app.Dynamics3DTab, 'Position', [500 180 250 3], 'Limits', [-2 2], 'Value', 0, 'ValueChangedFcn', @(src,event) updateDynamics3D(app));
            app.M32Slider = uislider(app.Dynamics3DTab, 'Position', [500 130 250 3], 'Limits', [-2 2], 'Value', 1, 'ValueChangedFcn', @(src,event) updateDynamics3D(app));
            app.M33Slider = uislider(app.Dynamics3DTab, 'Position', [500 80 250 3], 'Limits', [-2 2], 'Value', -1, 'ValueChangedFcn', @(src,event) updateDynamics3D(app));

            uilabel(app.Dynamics3DTab, 'Position', [470 480 20 22], 'Text', 'a11');
            uilabel(app.Dynamics3DTab, 'Position', [470 430 20 22], 'Text', 'a12');
            uilabel(app.Dynamics3DTab, 'Position', [470 380 20 22], 'Text', 'a13');
            uilabel(app.Dynamics3DTab, 'Position', [470 330 20 22], 'Text', 'a21');
            uilabel(app.Dynamics3DTab, 'Position', [470 280 20 22], 'Text', 'a22');
            uilabel(app.Dynamics3DTab, 'Position', [470 230 20 22], 'Text', 'a23');
            uilabel(app.Dynamics3DTab, 'Position', [470 180 20 22], 'Text', 'a31');
            uilabel(app.Dynamics3DTab, 'Position', [470 130 20 22], 'Text', 'a32');
            uilabel(app.Dynamics3DTab, 'Position', [470 80 20 22], 'Text', 'a33');

            % Initialize plots
            updateTransformation(app);
            updateDynamics(app);
            updateDynamics3D(app);
        end
    end
end
