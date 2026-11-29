%% MECH0074 CW1 - Stage 2
% Euler-Bernoulli analytical verification
% LNG-filled cantilever pipe

clear;
clc;
close all;

%% 1. Input parameters (SI units)

Do = 0.813;          % Outer diameter (m)
Di = 0.79394;        % Inner diameter (m)
E = 213.233e9;       % Young's modulus (Pa)
rho_s = 8000;        % Steel density (kg/m^3)
rho_f = 455;         % LNG density (kg/m^3)

L = [4, 10, 20];     % Pipe lengths (m)

%% 2. Cross-sectional properties

t = (Do-Di)/2;

As = pi/4*(Do^2-Di^2);
Af = pi/4*Di^2;

I = pi/64*(Do^4-Di^4);

ms = rho_s*As;
mf = rho_f*Af;

m = ms+mf;

%% 3. Cantilever eigenvalues
% Characteristic equation:
% cos(lambda)*cosh(lambda) = -1

lambda = zeros(6,1);

for n = 1:6
    lambda(n) = fzero( ...
        @(x) cos(x)*cosh(x)+1, ...
        (n-0.5)*pi);
end

%% 4. Euler-Bernoulli natural frequencies

f_EB = zeros(6,3);

for j = 1:length(L)
    for n = 1:6
        f_EB(n,j) = lambda(n)^2/(2*pi*L(j)^2) ...
                    *sqrt(E*I/m);
    end
end

%% 5. Display section properties

fprintf('Wall thickness = %.6f m\n',t);
fprintf('Steel area = %.8f m^2\n',As);
fprintf('LNG area = %.8f m^2\n',Af);
fprintf('Second moment of area = %.8f m^4\n',I);
fprintf('Steel mass per unit length = %.6f kg/m\n',ms);
fprintf('LNG mass per unit length = %.6f kg/m\n',mf);
fprintf('Total mass per unit length = %.6f kg/m\n',m);

%% 6. Results table

Mode = (1:6)';

Results = table(Mode,lambda, ...
    f_EB(:,1),f_EB(:,2),f_EB(:,3), ...
    'VariableNames', ...
    {'Mode','Eigenvalue','L4m_Hz','L10m_Hz','L20m_Hz'});

disp(Results);

%% 7. Export numerical results

writetable(Results,'EB_Analytical_Frequencies.xlsx');

%% 8. Plot analytical frequencies

figure('Color','w');

plot(Mode,f_EB(:,1),'-o','LineWidth',1.5);
hold on;
plot(Mode,f_EB(:,2),'-s','LineWidth',1.5);
plot(Mode,f_EB(:,3),'-^','LineWidth',1.5);

xlabel('Bending mode number');
ylabel('Natural frequency (Hz)');
legend('L = 4 m','L = 10 m','L = 20 m', ...
       'Location','northwest');

xticks(1:6);
grid on;
box on;

exportgraphics(gcf,'EB_Analytical_Frequencies.png', ...
               'Resolution',300);


%% 9. FEA frequencies for the 10 m cantilever
% Element size: 0.125 m
% Number of elements: 80
% Element type: BEAM188

f_FEA_10m = [
    5.508;
    32.56;
    84.16;
    149.79;
    224.03;
    303.06
];

% Extract analytical frequencies for L = 10 m

f_EB_10m = f_EB(:,2);

%% 10. Relative frequency error

error_pct = 100*(f_FEA_10m-f_EB_10m)./f_EB_10m;

abs_error = abs(error_pct);

MAPE = mean(abs_error);

%% 11. Comparison table

Comparison = table(Mode,f_EB_10m,f_FEA_10m,error_pct, ...
    'VariableNames', ...
    {'Bending_Mode','EB_Hz','FEA_Hz','Relative_Error_pct'});

disp(Comparison);

fprintf('Mean absolute percentage error = %.2f%%\n',MAPE);

writetable(Comparison,'Stage2_10m_Comparison.xlsx');

%% 12. Frequency comparison

figure('Color','w','Position',[100 100 950 550]);

b = bar(Mode,[f_EB_10m,f_FEA_10m], ...
    'grouped','BarWidth',0.8);

% UCL-inspired colours
b(1).FaceColor = [54 26 84]/255;
b(2).FaceColor = [18 35 158]/255;

xlabel('Bending mode number');
ylabel('Natural frequency (Hz)');

title('Natural Frequency Comparison: 10 m Cantilever');

legend('Euler-Bernoulli','FEA (BEAM188)', ...
    'Location','northwest');

xticks(1:6);

set(gca,'FontName','Aptos','FontSize',14);

grid on;
box on;

exportgraphics(gcf, ...
    'Stage2_10m_Frequency_Comparison.png', ...
    'Resolution',300);

%% 13. Relative frequency error

figure('Color','w','Position',[100 100 950 550]);

plot(Mode,error_pct,'-o', ...
    'Color',[54 26 84]/255, ...
    'LineWidth',2, ...
    'MarkerSize',8, ...
    'MarkerFaceColor',[54 26 84]/255);

hold on;

yline(0,'--k','LineWidth',1);

for n = 1:6
    text(Mode(n),error_pct(n)-1.2, ...
        sprintf('%.2f%%',error_pct(n)), ...
        'HorizontalAlignment','center', ...
        'FontSize',12);
end

xlabel('Bending mode number');
ylabel('Relative frequency error (%)');

title('Deviation from Euler-Bernoulli Theory');

xticks(1:6);
xlim([0.6 6.4]);
ylim([min(error_pct)-5 5]);

set(gca,'FontName','Aptos','FontSize',14);

grid on;
box on;

exportgraphics(gcf, ...
    'Stage2_10m_Relative_Error.png', ...
    'Resolution',300);
