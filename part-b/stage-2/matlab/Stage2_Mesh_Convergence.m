
%% MECH0074 CW1 - Stage 2
% Mesh convergence study
% 10 m LNG-filled cantilever pipe

clear;
clc;
close all;

%% 1. Import mesh convergence data

T = readtable('mesh analysis.xlsx', ...
    'VariableNamingRule','preserve');

Mode = T{:,1};
F = T{:,2:5};

L = 10;
N = [20,40,80,160];
h = L./N;

%% 2. Normalised frequencies
% The finest mesh is used as the reference.

F_norm = F./F(:,end);

%% 3. Relative frequency change (%)

delta = 100*abs(diff(F,1,2))./F(:,2:end);

max_delta = max(delta,[],1);

%% 4. Export numerical results

Results = table(Mode, ...
    F(:,1),F(:,2),F(:,3),F(:,4), ...
    delta(:,1),delta(:,2),delta(:,3), ...
    'VariableNames', ...
    {'Bending_Mode', ...
    'N20_Hz','N40_Hz','N80_Hz','N160_Hz', ...
    'Change_20_40_pct', ...
    'Change_40_80_pct', ...
    'Change_80_160_pct'});

disp(Results);

writetable(Results,'Stage2_Mesh_Convergence.xlsx');

fprintf('Maximum change 20-40: %.4f%%\n',max_delta(1));
fprintf('Maximum change 40-80: %.4f%%\n',max_delta(2));
fprintf('Maximum change 80-160: %.4f%%\n',max_delta(3));

%% 5. Normalised frequency convergence

figure('Color','w','Position',[100 100 1000 600]);

markers = {'o','s','^','d','v','p'};

hold on;

for n = 1:6
    plot(N,F_norm(n,:), ...
        ['-' markers{n}], ...
        'LineWidth',1.8, ...
        'MarkerSize',7);
end

yline(1,'--k','LineWidth',1.2, ...
    'HandleVisibility','off');

set(gca,'XScale','log');
xticks(N);
xticklabels({'20','40','80','160'});

xlabel('Number of elements');
ylabel('Normalised natural frequency');

title('Mesh Convergence: 10 m Cantilever');

legend('Mode 1','Mode 2','Mode 3', ...
       'Mode 4','Mode 5','Mode 6', ...
       'Location','northeast');

set(gca,'FontName','Arial','FontSize',13);

grid on;
box on;

exportgraphics(gcf, ...
    'Stage2_Normalised_Convergence.png', ...
    'Resolution',300);

%% 6. Relative frequency change

figure('Color','w','Position',[100 100 1000 600]);

b = bar(Mode,delta,'grouped');

b(1).FaceColor = [0.65 0.60 0.75];
b(2).FaceColor = [54 26 84]/255;
b(3).FaceColor = [18 35 158]/255;

hold on;

yline(1,'--r','1% criterion', ...
    'LineWidth',1.5, ...
    'HandleVisibility','off');

xlabel('Bending mode number');
ylabel('Relative frequency change (%)');

title('Mesh Sensitivity of Natural Frequencies');

legend('20 to 40 elements', ...
       '40 to 80 elements', ...
       '80 to 160 elements', ...
       'Location','northwest');

xticks(1:6);
ylim([0 2.1]);

set(gca,'FontName','Arial','FontSize',13);

grid on;
box on;

exportgraphics(gcf, ...
    'Stage2_Mesh_Sensitivity.png', ...
    'Resolution',300);

%% 7. Final mesh assessment

criterion = 1;

if all(delta(:,3) < criterion)
    fprintf('\nAll six bending modes satisfy ');
    fprintf('the %.1f%% convergence criterion.\n',criterion);
    fprintf('Selected mesh size: 0.125 m\n');
else
    fprintf('\nFurther mesh refinement is required.\n');
end

