function state_space_explorer
% STATE_SPACE_EXPLORER  Interactive visualizer for state-space / control ideas.
%
%   Four tabs, each with live sliders:
%     1. 2nd-Order System   (zeta, omega_n)  -> poles + step + phase portrait
%     2. RLC Circuit        (R, L, C)        -> same three plots, real parts
%     3. Integration        (zeta, wn, dt)   -> Euler vs RK4 vs exact
%     4. PID Control        (Kp, Ki, Kd)     -> closed-loop step + poles
%
%   The point: moving a slider shifts the eigenvalues/poles AND the time
%   response AND the phase portrait together, so you see they are one fact
%   shown three ways.
%
%   Uses base MATLAB only (eig, ode45) -- no Control System Toolbox required.
%   If you DO have the toolbox you can swap in ss/step/pole/lqr; the local
%   functions below show the math those commands hide.
%
%   Usage:  state_space_explorer
%
%   Author: built as a learning tool. Read it, change it, break it.

f = figure('Name','State-Space Explorer','NumberTitle','off', ...
           'Color','w','Position',[80 80 1180 720]);
tg = uitabgroup(f,'Position',[0 0 1 1]);

buildSecondOrderTab(uitab(tg,'Title','2nd-Order System'));
buildRLCTab(uitab(tg,'Title','RLC Circuit'));
buildIntegrationTab(uitab(tg,'Title','Integration'));
buildPIDTab(uitab(tg,'Title','PID Control'));

end % ========================== main =====================================


% -------------------------------------------------------------------------
%  TAB BUILDERS
% -------------------------------------------------------------------------
function buildSecondOrderTab(tab)
    ax1 = axes('Parent',tab,'Position',[0.27 0.57 0.31 0.35]);
    ax2 = axes('Parent',tab,'Position',[0.65 0.57 0.32 0.35]);
    ax3 = axes('Parent',tab,'Position',[0.27 0.10 0.31 0.35]);
    info = uicontrol(tab,'Style','text','Units','normalized', ...
        'Position',[0.65 0.10 0.32 0.35],'BackgroundColor','w', ...
        'HorizontalAlignment','left','FontName','Courier','FontSize',9);

    [sZ, vZ] = addSlider(tab,0.78,'zeta (damping)',0,2,0.30);
    [sW, vW] = addSlider(tab,0.66,'omega_n (rad/s)',0.5,10,3.0);

    function update(~,~)
        zeta = get(sZ,'Value'); wn = get(sW,'Value');
        set(vZ,'String',sprintf('%.2f',zeta));
        set(vW,'String',sprintf('%.2f',wn));
        [A,B,C] = secondOrder(zeta,wn);
        tEnd = simSpan(zeta,wn);
        [t,y] = stepResp(A,B,C,tEnd);
        drawPoleMap(ax1,A,'Poles / Eigenvalues');
        drawStep(ax2,t,y,'Step Response');
        drawPhase(ax3,A);
        ev = eig(A);
        set(info,'String',sprintf([ ...
            'zeta = %.2f\nwn   = %.2f rad/s\n\npoles:\n  %s\n  %s\n\n' ...
            'zeta<1 -> ringing\nzeta=1 -> critically damped\n' ...
            'zeta>1 -> overdamped'], zeta,wn,c2s(ev(1)),c2s(ev(2))));
    end
    set(sZ,'Callback',@update); set(sW,'Callback',@update); update();
end


function buildRLCTab(tab)
    ax1 = axes('Parent',tab,'Position',[0.27 0.57 0.31 0.35]);
    ax2 = axes('Parent',tab,'Position',[0.65 0.57 0.32 0.35]);
    ax3 = axes('Parent',tab,'Position',[0.27 0.10 0.31 0.35]);
    info = uicontrol(tab,'Style','text','Units','normalized', ...
        'Position',[0.65 0.10 0.32 0.35],'BackgroundColor','w', ...
        'HorizontalAlignment','left','FontName','Courier','FontSize',9);

    [sR, vR] = addSlider(tab,0.80,'R (ohm)',0.05,10,0.6);
    [sL, vL] = addSlider(tab,0.68,'L (H)',0.01,1,0.10);
    [sC, vC] = addSlider(tab,0.56,'C (F)',0.01,1,0.10);

    function update(~,~)
        R=get(sR,'Value'); L=get(sL,'Value'); Cc=get(sC,'Value');
        set(vR,'String',sprintf('%.2f',R));
        set(vL,'String',sprintf('%.3f',L));
        set(vC,'String',sprintf('%.3f',Cc));
        [zeta,wn] = rlcToZetaWn(R,L,Cc);
        [A,B,C] = secondOrder(zeta,wn);
        tEnd = simSpan(zeta,wn);
        [t,y] = stepResp(A,B,C,tEnd);
        drawPoleMap(ax1,A,'Poles (from R,L,C)');
        drawStep(ax2,t,y,'Capacitor voltage step');
        drawPhase(ax3,A);
        set(info,'String',sprintf([ ...
            'R = %.2f ohm\nL = %.3f H\nC = %.3f F\n\n' ...
            'wn   = %.2f rad/s\nzeta = %.3f\n\n' ...
            'lower R -> poles toward\nimag axis -> ringing\n' ...
            '(your converter bus)'], R,L,Cc,wn,zeta));
    end
    set(sR,'Callback',@update); set(sL,'Callback',@update);
    set(sC,'Callback',@update); update();
end


function buildIntegrationTab(tab)
    ax1 = axes('Parent',tab,'Position',[0.27 0.15 0.33 0.72]);
    ax2 = axes('Parent',tab,'Position',[0.66 0.15 0.31 0.72]);

    [sZ, vZ] = addSlider(tab,0.78,'zeta',0,2,0.30);
    [sW, vW] = addSlider(tab,0.66,'omega_n',0.5,10,3.0);
    [sD, vD] = addSlider(tab,0.54,'dt (s)',0.005,0.5,0.05);

    function update(~,~)
        zeta=get(sZ,'Value'); wn=get(sW,'Value'); dt=get(sD,'Value');
        set(vZ,'String',sprintf('%.2f',zeta));
        set(vW,'String',sprintf('%.2f',wn));
        set(vD,'String',sprintf('%.3f',dt));
        [A,B,C] = secondOrder(zeta,wn);
        tEnd = min(20,max(4,8/max(zeta*wn,0.05)));
        [tref,yref] = stepResp(A,B,C,tEnd);     % accurate ode45 reference
        tf  = linspace(0,tEnd,2000);
        yex = interp1(tref,yref,tf);            % exact, on a fine grid
        [tEu,Xeu] = eulerInt(A,B,dt,tEnd);
        [tRk,Xrk] = rk4Int(A,B,dt,tEnd);
        yEu=Xeu(:,1); yRk=Xrk(:,1);

        cla(ax1); hold(ax1,'on');
        plot(ax1,tf,yex,'k','LineWidth',2.2);
        plot(ax1,tRk,yRk,'-o','Color',[0.18 0.49 0.20],'MarkerSize',3);
        plot(ax1,tEu,yEu,'-s','Color',[0.78 0.16 0.16],'MarkerSize',3);
        hold(ax1,'off'); grid(ax1,'on');
        ylim(ax1,[min(yex)-0.6 max(yex)+0.6]);
        legend(ax1,{'exact','RK4','Euler'},'Location','northeast');
        xlabel(ax1,'time (s)'); ylabel(ax1,'output y');
        title(ax1,'Euler vs RK4 vs Exact');

        eEu = abs(yEu - interp1(tf,yex,tEu));
        eRk = abs(yRk - interp1(tf,yex,tRk));
        cla(ax2); hold(ax2,'on');
        plot(ax2,tEu,eEu,'Color',[0.78 0.16 0.16],'LineWidth',1.4);
        plot(ax2,tRk,eRk,'Color',[0.18 0.49 0.20],'LineWidth',1.4);
        hold(ax2,'off'); grid(ax2,'on');
        legend(ax2,{'|Euler error|','|RK4 error|'});
        xlabel(ax2,'time (s)'); ylabel(ax2,'abs error');
        title(ax2,'Error vs exact');
    end
    set(sZ,'Callback',@update); set(sW,'Callback',@update);
    set(sD,'Callback',@update); update();
end


function buildPIDTab(tab)
    ax1 = axes('Parent',tab,'Position',[0.27 0.15 0.33 0.72]);
    ax2 = axes('Parent',tab,'Position',[0.66 0.15 0.31 0.72]);
    zeta0 = 0.25; wn0 = 4.0;     % fixed plant

    [sP, vP] = addSlider(tab,0.80,'Kp',0,20,5.0);
    [sI, vI] = addSlider(tab,0.68,'Ki',0,20,1.0);
    [sDd,vDd]= addSlider(tab,0.56,'Kd',0,5,0.5);

    function update(~,~)
        Kp=get(sP,'Value'); Ki=get(sI,'Value'); Kd=get(sDd,'Value');
        set(vP,'String',sprintf('%.2f',Kp));
        set(vI,'String',sprintf('%.2f',Ki));
        set(vDd,'String',sprintf('%.2f',Kd));
        [A,B,C] = pidClosedLoop(zeta0,wn0,Kp,Ki,Kd);
        [t,y] = stepResp(A,B,C,14);
        drawStep(ax1,t,y,'Closed-loop step (ref = 1)');
        drawPoleMap(ax2,A,'Closed-loop poles');
    end
    set(sP,'Callback',@update); set(sI,'Callback',@update);
    set(sDd,'Callback',@update); update();
end


% -------------------------------------------------------------------------
%  GUI HELPER
% -------------------------------------------------------------------------
function [sl, val] = addSlider(parent,y,label,mn,mx,init)
    uicontrol(parent,'Style','text','Units','normalized', ...
        'Position',[0.03 y+0.04 0.18 0.03],'String',label, ...
        'BackgroundColor','w','HorizontalAlignment','left','FontWeight','bold');
    sl = uicontrol(parent,'Style','slider','Units','normalized', ...
        'Position',[0.03 y 0.16 0.035],'Min',mn,'Max',mx,'Value',init);
    val = uicontrol(parent,'Style','text','Units','normalized', ...
        'Position',[0.195 y 0.05 0.035],'String',sprintf('%.2f',init), ...
        'BackgroundColor','w','HorizontalAlignment','left');
end


% -------------------------------------------------------------------------
%  MODEL + MATH  (the part the toolbox would normally hide)
% -------------------------------------------------------------------------
function [A,B,C] = secondOrder(zeta,wn)
    A = [0 1; -wn^2 -2*zeta*wn];
    B = [0; wn^2];
    C = [1 0];
end

function [zeta,wn] = rlcToZetaWn(R,L,C)
    wn   = 1/sqrt(L*C);
    zeta = (R/2)*sqrt(C/L);
end

function [A,B,C] = pidClosedLoop(zeta,wn,Kp,Ki,Kd)
    % states [y, y', integral-of-error]; reference is the input
    A = [ 0,                 1,                          0;
         -wn^2*(1+Kp),      -(2*zeta*wn + wn^2*Kd),      wn^2*Ki;
         -1,                 0,                          0];
    B = [0; wn^2*Kp; 1];
    C = [1 0 0];
end

function tEnd = simSpan(zeta,wn)
    tEnd = min(40, max(4, 8/max(zeta*wn,0.05)));
end

function [t,y] = stepResp(A,B,C,tEnd)
    n = size(A,1);
    [t,X] = ode45(@(tt,x) A*x + B, linspace(0,tEnd,800), zeros(n,1));
    y = (C*X.').';
end

function X = homogTraj(A,x0,tEnd)
    [~,X] = ode45(@(tt,x) A*x, linspace(0,tEnd,4000), x0(:));
end

function [t,X] = eulerInt(A,B,dt,tEnd)
    n = size(A,1); steps = ceil(tEnd/dt);
    t = (0:steps)'*dt; X = zeros(steps+1,n);
    for k=1:steps
        xk = X(k,:)';
        X(k+1,:) = (xk + dt*(A*xk + B))';
    end
end

function [t,X] = rk4Int(A,B,dt,tEnd)
    n = size(A,1); steps = ceil(tEnd/dt);
    t = (0:steps)'*dt; X = zeros(steps+1,n);
    ffun = @(x) A*x + B;
    for k=1:steps
        xk = X(k,:)';
        k1 = ffun(xk); k2 = ffun(xk+0.5*dt*k1);
        k3 = ffun(xk+0.5*dt*k2); k4 = ffun(xk+dt*k3);
        X(k+1,:) = (xk + dt/6*(k1+2*k2+2*k3+k4))';
    end
end


% -------------------------------------------------------------------------
%  PLOTTERS
% -------------------------------------------------------------------------
function drawPoleMap(ax,A,ttl)
    ev = eig(A);
    cla(ax); hold(ax,'on');
    lim = max(1, max(abs(ev))*1.3);
    fill(ax,[-lim*8 0 0 -lim*8],[-lim -lim lim lim], ...
        [0.18 0.49 0.20],'FaceAlpha',0.06,'EdgeColor','none');
    plot(ax,[-lim*8 lim],[0 0],'Color',[0.6 0.6 0.6]);
    plot(ax,[0 0],[-lim lim],'Color',[0.6 0.6 0.6]);
    plot(ax,real(ev),imag(ev),'x','Color',[0.78 0.16 0.16], ...
        'MarkerSize',13,'LineWidth',2.5);
    hold(ax,'off'); grid(ax,'on');
    xlim(ax,[-lim lim*0.4]); ylim(ax,[-lim lim]);
    xlabel(ax,'Real (decay)'); ylabel(ax,'Imag (oscillation)');
    if all(real(ev)<0), tag='STABLE'; else, tag='UNSTABLE'; end
    title(ax,sprintf('%s   [%s]',ttl,tag));
end

function drawStep(ax,t,y,ttl)
    cla(ax); hold(ax,'on');
    plot(ax,t,y,'Color',[0.08 0.40 0.75],'LineWidth',2);
    yss = y(end);
    plot(ax,[t(1) t(end)],[yss yss],'--','Color',[0.6 0.6 0.6]);
    os = max(0,(max(y)-yss)/abs(yss+eps)*100);
    text(ax,0.96,0.06,sprintf('overshoot %.0f%%',os),'Units','normalized', ...
        'HorizontalAlignment','right','BackgroundColor','w','EdgeColor',[0.8 0.8 0.8]);
    hold(ax,'off'); grid(ax,'on');
    xlabel(ax,'time (s)'); ylabel(ax,'output y'); title(ax,ttl);
end

function drawPhase(ax,A)
    cla(ax); hold(ax,'on');
    R = 1.2; g = linspace(-R,R,17); [X1,X2]=meshgrid(g,g);
    U = A(1,1)*X1 + A(1,2)*X2;  V = A(2,1)*X1 + A(2,2)*X2;
    mag = hypot(U,V); mag(mag==0)=1;
    quiver(ax,X1,X2,U./mag,V./mag,0.6,'Color',[0.5 0.65 0.85]);
    X = homogTraj(A,[1;0],30);
    plot(ax,X(:,1),X(:,2),'Color',[0.78 0.16 0.16],'LineWidth',1.6);
    plot(ax,1,0,'o','Color',[0.78 0.16 0.16],'MarkerFaceColor',[0.78 0.16 0.16]);
    plot(ax,0,0,'k+','MarkerSize',10);
    hold(ax,'off'); grid(ax,'on');
    xlim(ax,[-R R]); ylim(ax,[-R R]);
    xlabel(ax,'x1 = y'); ylabel(ax,'x2 = y'''); title(ax,'Phase Portrait (unforced)');
end

function s = c2s(z)
    if imag(z)>=0, sgn='+'; else, sgn='-'; end
    s = sprintf('%.2f %s %.2fj', real(z), sgn, abs(imag(z)));
end
