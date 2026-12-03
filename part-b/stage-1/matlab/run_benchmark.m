function longRun = run_benchmark(outputDir)
% Step 2: execute the 1 s and 5 s benchmark, check it, then export raw data.
arguments
    outputDir (1,1) string = fullfile(fileparts(mfilename('fullpath')),'outputs')
end
cfg = benchmark_parameters();
nCells = 400;
shortRun = solve_water_hammer(cfg,nCells,1,1);
longRun = solve_water_hammer(cfg,nCells,1,5);
stationIndices = round(cfg.stations_m / longRun.dx_m) + 1;
assert(isequal(shortRun.x_m(stationIndices),cfg.stations_m));
assert(shortRun.t_s(end) == 1 && longRun.t_s(end) == 5);
assert(isequal(size(longRun.p_abs_Pa),[numel(longRun.t_s),nCells+1]));
assert(all(isfinite(longRun.p_abs_Pa),'all') && all(diff(longRun.t_s)>0));
assert(isequal(shortRun.t_s,longRun.t_s(1:numel(shortRun.t_s))));
assert(isequal(shortRun.p_abs_Pa,longRun.p_abs_Pa(1:numel(shortRun.t_s),:)));
assert(all(longRun.p_abs_Pa(:,1) == cfg.initial_pressure_Pa));
assert(all(abs(longRun.valve_velocity_m_s(longRun.t_s>=cfg.closure_time_s)) < 1e-12));
assert(max(longRun.p_abs_Pa(:,end)) > cfg.initial_pressure_Pa);

if ~isfolder(outputDir)
    mkdir(outputDir);
end
writeStationCSV(shortRun,stationIndices,fullfile(outputDir,'pressure_histories_1s.csv'));
writeStationCSV(longRun,stationIndices,fullfile(outputDir,'pressure_histories_5s.csv'));
longRun.case_id = 'CW1_100m_ideal_single_phase_benchmark';
longRun.pressure_convention = 'Absolute internal pressure in Pa, without clipping';
firstNonpositive = find(any(longRun.p_abs_Pa<=0,2),1);
longRun.first_nonpositive_sample_s = NaN;
if ~isempty(firstNonpositive)
    longRun.first_nonpositive_sample_s = longRun.t_s(firstNonpositive);
end
save(fullfile(outputDir,'pressure_field_5s.mat'),'-struct','longRun','-v7');
plotHistories(shortRun,stationIndices,outputDir);
plotSchematic(cfg,outputDir);

fprintf('STEP 2 PASS: independent 1 s run matches the start of the 5 s full field (%d times x %d nodes).\n', ...
    numel(longRun.t_s),numel(longRun.x_m));
if ~isempty(firstNonpositive)
    fprintf('Physical limitation: min p_abs = %.2f Pa, first p_abs <= 0 at %.9f s.\n', ...
        min(longRun.p_abs_Pa,[],'all'),longRun.t_s(firstNonpositive));
end
end

function writeStationCSV(sol,idx,destination)
stationData = array2table([sol.t_s sol.p_abs_Pa(:,idx)],'VariableNames', ...
    {'t_s','p_abs_10m_Pa','p_abs_25m_Pa','p_abs_50m_Pa','p_abs_100m_Pa'});
writetable(stationData,destination);
end

function plotHistories(sol,idx,outputDir)
cfg = sol.parameters;
fig = figure('Visible','off','Color','white','Position',[100 100 1140 710]);
tiles = tiledlayout(fig,2,2,'Padding','compact','TileSpacing','compact');
navy = [0.09 0.30 0.48];
red = [0.64 0.17 0.10];
for k = 1:numel(idx)
    ax = nexttile(tiles);
    hold(ax,'on');
    yline(ax,cfg.initial_pressure_Pa/1e6,':','Color',[0.45 0.51 0.57]);
    yline(ax,0,'--','Color',red);
    plot(ax,sol.t_s,sol.p_abs_Pa(:,idx(k))/1e6,'Color',navy,'LineWidth',1.8);
    xlim(ax,[0 1]);
    ylim(ax,[-0.16 1.61]);
    yticks(ax,0:0.5:1.5);
    grid(ax,'on');
    ax.FontSize = 12;
    if idx(k) == numel(sol.x_m)
        title(ax,sprintf('Valve  |  x = %g m',cfg.length_m));
    else
        title(ax,sprintf('x = %g m from reservoir',sol.x_m(idx(k))));
    end
end
title(tiles,'LNG pressure histories after valve closure','FontSize',18);
xlabel(tiles,'Time since closure began (s)','FontSize',13);
ylabel(tiles,'Absolute internal pressure (MPa)','FontSize',13);
exportgraphics(fig,fullfile(outputDir,'pressure_histories_1s.png'),'Resolution',220);
close(fig);
end

function plotSchematic(cfg,outputDir)
fig = figure('Visible','off','Color','white','Position',[100 100 1120 320]);
ax = axes(fig,'Position',[0.05 0.08 0.9 0.82]);
hold(ax,'on');
navy = [0.09 0.30 0.48];
orange = [0.70 0.24 0.11];
plot(ax,[0 cfg.length_m],[0 0],'-','Color',navy,'LineWidth',3);
scatter(ax,cfg.stations_m(1:end-1),zeros(1,numel(cfg.stations_m)-1),55,navy,'filled');
scatter(ax,[0 cfg.length_m],[0 0],92,navy,'s','filled');
for x = [0 cfg.stations_m]
    text(ax,x,-0.18,sprintf('%g m',x),'HorizontalAlignment','center','FontSize',12);
end
text(ax,0,0.20,{'Reservoir','Fixed absolute pressure'}, ...
    'HorizontalAlignment','center','FontSize',12);
text(ax,cfg.length_m,0.20,{'Downstream valve','20 ms linear velocity closure'}, ...
    'HorizontalAlignment','center','FontSize',12);
plot(ax,[37 58 NaN 56 58 56],[0.39 0.39 NaN 0.43 0.39 0.35], ...
    'Color',navy,'LineWidth',1.7);
text(ax,47.5,0.54,'Initial LNG flow','HorizontalAlignment','center','Color',navy,'FontSize',12);
plot(ax,[76 55 NaN 57 55 57],[-0.40 -0.40 NaN -0.36 -0.40 -0.44], ...
    'Color',orange,'LineWidth',1.7);
text(ax,65.5,-0.57,'First compression wave','HorizontalAlignment','center', ...
    'Color',orange,'FontSize',12);
xlim(ax,[-13 cfg.length_m+13]);
ylim(ax,[-0.72 0.72]);
axis(ax,'off');
exportgraphics(fig,fullfile(outputDir,'benchmark_schematic.png'),'Resolution',220);
close(fig);
end
