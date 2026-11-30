

%% MECH0074 CW1 - Stage 2
% Euler-Bernoulli analytical verification
% Corrected FEA results for 4 m, 10 m and 20 m

clear;
clc;
close all;

%% 1. Plot formatting

set(groot,'defaultAxesFontName','Times New Roman');
set(groot,'defaultTextFontName','Times New Roman');
set(groot,'defaultLegendFontName','Times New Roman');
set(groot,'defaultAxesFontSize',14);

%% 2. Input parameters (SI units)

Do = 0.813;
Di = 0.79394;

E = 213.233e9;

rho_s = 8000;
rho_f = 455;

L = [4,10,20];
h = 0.125;

Mode = (1:6)';

%% 3. Cross-sectional properties

t = (Do-Di)/2;

As = pi/4*(Do^2-Di^2);
Af = pi/4*Di^2;

I = pi/64*(Do^4-Di^4);

ms = rho_s*As;
mf = rho_f*Af;

m = ms+mf;

M_LNG = mf*L;

fprintf('Wall thickness = %.6f m\n',t);
fprintf('Steel area = %.8f m^2\n',As);
fprintf('LNG area = %.8f m^2\n',Af);
fprintf('Second moment of area = %.8f m^4\n',I);
fprintf('Steel line mass = %.6f kg/m\n',ms);
fprintf('LNG line mass = %.6f kg/m\n',mf);
fprintf('Combined line mass = %.6f kg/m\n',m);

Mass_Table = table(L',M_LNG', ...
    'VariableNames', ...
    {'Length_m','LNG_Total_Mass_kg'});

disp(Mass_Table);

%% 4. Cantilever eigenvalues

lambda = zeros(6,1);

for n = 1:6
    lambda(n) = fzero( ...
        @(x) cos(x)*cosh(x)+1, ...
        (n-0.5)*pi);
end

%% 5. Euler-Bernoulli analytical frequencies

f_EB = lambda.^2/(2*pi) ...
    * sqrt(E*I/m)./(L.^2);

Results = table(Mode,lambda, ...
    f_EB(:,1),f_EB(:,2),f_EB(:,3), ...
    'VariableNames', ...
    {'Mode','Eigenvalue', ...
    'L4m_Hz','L10m_Hz','L20m_Hz'});

disp(Results);

writetable(Results,'EB_Analytical_Frequencies.xlsx');

%% 6. Import corrected FEA data

T = readtable('4m-10m-20m.xlsx', ...
    'Sheet',1, ...
    'VariableNamingRule','preserve');

Mode_FEA = T{:,1};
f_FEA = T{:,2:4};

% Check data integrity

assert(isequal(size(f_FEA),[6,3]), ...
    'Expected six bending modes and three lengths.');

assert(isequal(Mode_FEA,Mode), ...
    'Incorrect bending mode sequence.');

assert(all(isfinite(f_FEA(:))), ...
    'Missing or invalid frequency data.');

assert(all(f_FEA(:)>0), ...
    'Natural frequencies must be positive.');

assert(all(all(diff(f_FEA,1,1)>0)), ...
    'Check bending mode identification.');

assert(all(all(diff(f_FEA,1,2)<0)), ...
    'Check cross-length frequency consistency.');

%% 7. Relative frequency deviation

error_pct = 100*(f_FEA-f_EB)./f_EB;

MAPE = mean(abs(error_pct),1);

%% 8. Complete frequency comparison table

Comparison = table(Mode, ...
    f_EB(:,1),f_FEA(:,1),error_pct(:,1), ...
    f_EB(:,2),f_FEA(:,2),error_pct(:,2), ...
    f_EB(:,3),f_FEA(:,3),error_pct(:,3), ...
    'VariableNames', ...
    {'Bending_Mode', ...
    'EB_4m_Hz','FEA_4m_Hz','Error_4m_pct', ...
    'EB_10m_Hz','FEA_10m_Hz','Error_10m_pct', ...
    'EB_20m_Hz','FEA_20m_Hz','Error_20m_pct'});

disp(Comparison);

writetable(Comparison, ...
    'Stage2_All_Lengths_Comparison.xlsx');

%% 9. Representative 10 m comparison table

Comparison_10m = table(Mode, ...
    f_EB(:,2),f_FEA(:,2),error_pct(:,2), ...
    'VariableNames', ...
    {'Bending_Mode','EB_Hz', ...
    'FEA_Hz','Relative_Error_pct'});

writetable(Comparison_10m, ...
    'Stage2_10m_Comparison.xlsx');

%% 10. Error summary

Summary = table(L', ...
    (L/Do)', ...
    MAPE', ...
    'VariableNames', ...
    {'Length_m','Length_Diameter_Ratio','MAPE_pct'});

disp(Summary);

writetable(Summary,'Stage2_Error_Summary.xlsx');


%% 11. Analytical frequency plot for all lengths

figure('Color','w','Position',[100 100 950 550]);

plot(Mode,f_EB(:,1),'-o','LineWidth',1.8);
hold on;

plot(Mode,f_EB(:,2),'-s','LineWidth',1.8);
plot(Mode,f_EB(:,3),'-^','LineWidth',1.8);

xlabel('Bending mode number');
ylabel('Natural frequency (Hz)');

title('Euler-Bernoulli Analytical Frequencies');

legend('L = 4 m','L = 10 m','L = 20 m', ...
    'Location','northwest');

xticks(1:6);
xlim([0.8 6.2]);

set(gca,'FontName','Times New Roman','FontSize',14);

grid on;
box on;

exportgraphics(gcf, ...
    'EB_Analytical_Frequencies.png', ...
    'Resolution',300);

%% 12. FEA vs Euler-Bernoulli comparison
% Generate individual comparison plots for 4 m, 10 m and 20 m

for j = 1:length(L)

    figure('Color','w', ...
        'Position',[100 100 950 550]);

    b = bar(Mode,[f_EB(:,j),f_FEA(:,j)], ...
        'grouped','BarWidth',0.8);

    b(1).FaceColor = [54 26 84]/255;
    b(2).FaceColor = [18 35 158]/255;

    xlabel('Bending mode number');
    ylabel('Natural frequency (Hz)');

    title(sprintf( ...
        'Natural Frequency Comparison: %g m Cantilever', ...
        L(j)));

    legend('Euler-Bernoulli','FEA (BEAM188)', ...
        'Location','northwest');

    xticks(1:6);

    set(gca,'FontName','Times New Roman', ...
        'FontSize',14);

    grid on;
    box on;

    exportgraphics(gcf, ...
        sprintf('Stage2_%gm_Frequency_Comparison.png',L(j)), ...
        'Resolution',300);

end

%% 13. Relative frequency deviation for each length
% Generate individual deviation plots for 4 m, 10 m and 20 m

for j = 1:length(L)

    figure('Color','w', ...
        'Position',[100 100 950 550]);

    e = error_pct(:,j);

    plot(Mode,e,'-o', ...
        'Color',[54 26 84]/255, ...
        'LineWidth',2, ...
        'MarkerSize',8, ...
        'MarkerFaceColor',[54 26 84]/255);

    hold on;

    yline(0,'--k','LineWidth',1);

    % Adjust label spacing for each frequency range

    offset = max(0.4, ...
        0.035*(max(e)-min(e)));

    for n = 1:6

        text(Mode(n),e(n)-offset, ...
            sprintf('%.2f%%',e(n)), ...
            'HorizontalAlignment','center', ...
            'VerticalAlignment','top', ...
            'FontName','Times New Roman', ...
            'FontSize',12);

    end

    xlabel('Bending mode number');
    ylabel('Relative frequency deviation (%)');

    title(sprintf( ...
        'Deviation from Euler-Bernoulli Theory: %g m', ...
        L(j)));

    xticks(1:6);
    xlim([0.6 6.4]);

    ylim([min([e;0])-3*offset, ...
          max([e;0])+3*offset]);

    set(gca,'FontName','Times New Roman', ...
        'FontSize',14);

    grid on;
    box on;

    exportgraphics(gcf, ...
        sprintf('Stage2_%gm_Relative_Error.png',L(j)), ...
        'Resolution',300);

end

%% 14. Combined relative deviation for all lengths

figure('Color','w','Position',[100 100 950 550]);

plot(Mode,error_pct(:,1),'-o', ...
    'Color',[54 26 84]/255, ...
    'LineWidth',2, ...
    'MarkerSize',8);

hold on;

plot(Mode,error_pct(:,2),'-s', ...
    'Color',[18 35 158]/255, ...
    'LineWidth',2, ...
    'MarkerSize',8);

plot(Mode,error_pct(:,3),'-^', ...
    'Color',[0.10 0.55 0.45], ...
    'LineWidth',2, ...
    'MarkerSize',8);

yline(0,'--k', ...
    'LineWidth',1, ...
    'HandleVisibility','off');

xlabel('Bending mode number');
ylabel('Relative frequency deviation (%)');

title('Deviation from Euler-Bernoulli Theory');

legend('L = 4 m','L = 10 m','L = 20 m', ...
    'Location','southwest');

xticks(1:6);
xlim([0.8 6.2]);

ylim([min(error_pct(:))-5, ...
      max(5,max(error_pct(:))+5)]);

set(gca,'FontName','Times New Roman', ...
    'FontSize',14);

grid on;
box on;

exportgraphics(gcf, ...
    'Stage2_All_Lengths_Relative_Error.png', ...
    'Resolution',300);

%% 15. Final numerical summary

fprintf('\nFinal frequency comparison:\n');

for j = 1:length(L)

    fprintf(['Length = %g m: ', ...
        'Mode 1 deviation = %.2f%%, ', ...
        'Mode 6 deviation = %.2f%%, ', ...
        'MAPE = %.2f%%\n'], ...
        L(j),error_pct(1,j), ...
        error_pct(6,j),MAPE(j));

end

fprintf('\nAll results saved to current directory.\n');


