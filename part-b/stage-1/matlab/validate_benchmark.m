function validate_benchmark(sol,outputDir)
% Step 3: theoretical metrics, full-waveform check and resolution studies.
cfg = sol.parameters;
t = sol.t_s;
p0 = cfg.initial_pressure_Pa;
deltaP = cfg.density_kg_m3 * cfg.wave_speed_m_s * cfg.initial_velocity_m_s;
travelTime = cfg.length_m / cfg.wave_speed_m_s;
theoryPeriod = 4 * travelTime;
valvePressure = sol.p_abs_Pa(:,end);
beforeReturn = t < 2*travelTime;
rise = max(valvePressure(beforeReturn))-p0;

% A common ramp marker cancels the half-closure time in travel estimates.
valveHalf = firstUpcrossing(t,valvePressure,p0+deltaP/2);
stations = cfg.stations_m(1:end-1);
stationDelays = zeros(numel(stations),1);
for k = 1:numel(stations)
    index = round(stations(k)/sol.dx_m)+1;
    stationDelays(k) = firstUpcrossing(t,sol.p_abs_Pa(:,index),p0+deltaP/2) - valveHalf;
end
% Pressure is constant at the reservoir, so use its flow reversal marker.
reservoirDelay = firstUpcrossing(t,-sol.reservoir_velocity_m_s,0) - valveHalf;
riseTimes = upcrossings(t,valvePressure,p0);
riseTimes = riseTimes(riseTimes > cfg.closure_time_s);
assert(numel(riseTimes) >= 8,'The 5 s series should resolve multiple same-phase crossings.');
period = median(diff(riseTimes));
[frequency_Hz, amplitude_Pa, peakFrequency_Hz, peakAmplitude_Pa] = spectrum(t,valvePressure);

metric = ["Initial valve surge";"One-way travel to reservoir"; ...
    compose("One-way travel to x = %g m",stations(:)); ...
    "Valve oscillation period";"Dominant valve frequency (FFT)"];
unit = ["Pa";"s";repmat("s",numel(stations),1);"s";"Hz"];
theory = [deltaP;travelTime;(cfg.length_m-stations(:))/cfg.wave_speed_m_s; ...
    theoryPeriod;1/theoryPeriod];
simulation = [rise;reservoirDelay;stationDelays;period;peakFrequency_Hz(1)];
relative_error_pct = 100*abs(simulation-theory)./abs(theory);
metrics = table(metric,unit,theory,simulation,relative_error_pct);

% Independent reflected-wave formula, evaluated on a common output grid.
commonX = sol.x_m;
commonT = t(t<=1);
reference = analyticalPressure(cfg,commonT,commonX);
baseError = sol.p_abs_Pa(1:numel(commonT),:) - reference;
assert(max(abs(baseError),[],'all') < 1e-5,'Baseline waveform disagrees with the exact solution.');
assert(all(relative_error_pct(1:end-1) < 0.01) && relative_error_pct(end)<0.5, ...
    'Benchmark metrics exceed verification tolerances.');

cells = [20 40 80 160 320 400];
mesh = resolutionStudy(cfg,cells,ones(size(cells)),commonT,commonX,reference,deltaP);
courant = [1 0.75 0.50 0.25];
time = resolutionStudy(cfg,100*ones(size(courant)),courant,commonT,commonX,reference,deltaP);
assert(mesh.rms_error_pct(end-1)<0.1 && mesh.rms_error_pct(end)<0.01);
assert(mesh.rms_error_pct(end) < mesh.rms_error_pct(1));
assert(time.rms_error_pct(end) > time.rms_error_pct(1));

[minimumAtTime,minXAtTime] = min(sol.p_abs_Pa,[],2);
[minimumPa,minTimeIndex] = min(minimumAtTime);
minXIndex = minXAtTime(minTimeIndex);
firstNonpositive = find(any(sol.p_abs_Pa<=0,2),1);
assert(~isempty(firstNonpositive),'The benchmark rarefaction should expose the single-phase limit.');
candidates = find(sol.p_abs_Pa(firstNonpositive,:)<=0);
before = sol.p_abs_Pa(firstNonpositive-1,candidates);
after = sol.p_abs_Pa(firstNonpositive,candidates);
fraction = before./(before-after);
[firstNonpositiveEstimate_s,i] = min(t(firstNonpositive-1) + ...
    fraction*(t(firstNonpositive)-t(firstNonpositive-1)));
onsetStation = candidates(i);
physics = table(minimumPa,t(minTimeIndex),sol.x_m(minXIndex),max(valvePressure), ...
    t(firstNonpositive), sol.x_m(onsetStation), firstNonpositiveEstimate_s, ...
    max(abs(baseError),[],'all'), 'VariableNames', ...
    {'min_p_abs_Pa','earliest_minimum_sample_s','x_at_earliest_minimum_m', ...
    'max_valve_p_abs_Pa','first_nonpositive_sample_s','earliest_zero_crossing_x_m', ...
    'interpolated_earliest_zero_crossing_s','max_baseline_exact_error_Pa'});
% Peak positions come from the spectrum. Odd quarter-wave modes are theory.
oddMode = (1:2:(2*numel(peakFrequency_Hz)-1)).';
harmonics = table(oddMode,oddMode/theoryPeriod,peakFrequency_Hz(:),peakAmplitude_Pa(:), ...
    'VariableNames',{'odd_mode','theory_frequency_Hz','fft_frequency_Hz','fft_amplitude_Pa'});
assert(all(abs(harmonics.theory_frequency_Hz-harmonics.fft_frequency_Hz)<0.1), ...
    'Dominant peaks do not follow the predicted odd quarter-wave modes.');

writetable(metrics,fullfile(outputDir,'validation.csv'));
writetable(physics,fullfile(outputDir,'physical_limits.csv'));
writetable(harmonics,fullfile(outputDir,'forcing_frequencies.csv'));
writetable(mesh,fullfile(outputDir,'mesh_refinement.csv'));
writetable(time,fullfile(outputDir,'time_step_sensitivity.csv'));
plotVerification(sol,reference,commonT,frequency_Hz,amplitude_Pa,harmonics,outputDir);
plotResolution(mesh,time,outputDir);
disp(metrics);
disp(mesh);
disp(time);
fprintf('STEP 3 PASS: acoustic verification and resolution checks.\n');
end

function p = analyticalPressure(cfg,t,x)
% Reflection series for a finite linear velocity ramp and fixed reservoir.
tau = cfg.length_m / cfg.wave_speed_m_s;
leftGoingTime = t(:) - (cfg.length_m-x)/cfg.wave_speed_m_s;
rightGoingTime = t(:) - (cfg.length_m+x)/cfg.wave_speed_m_s;
p = zeros(size(leftGoingTime));
for reflection = 0:floor(t(end)/(2*tau))
    delay = 2*reflection*tau;
    leftRamp = min(max((leftGoingTime-delay)/cfg.closure_time_s,0),1);
    rightRamp = min(max((rightGoingTime-delay)/cfg.closure_time_s,0),1);
    p = p + (-1)^reflection*(leftRamp-rightRamp);
end
p = cfg.initial_pressure_Pa + ...
    cfg.density_kg_m3*cfg.wave_speed_m_s*cfg.initial_velocity_m_s*p;
end

function tCross = firstUpcrossing(t,y,threshold)
crossings = upcrossings(t,y,threshold);
assert(~isempty(crossings),'No rising crossing of the selected level.');
tCross = crossings(1);
end

function crossings = upcrossings(t,y,threshold)
idx = find(y(1:end-1)<=threshold & y(2:end)>threshold);
crossings = t(idx) + (threshold-y(idx)).*(t(idx+1)-t(idx))./(y(idx+1)-y(idx));
end

function [f,amp,peakF,peakAmp] = spectrum(t,p)
use = t>=0.1;
t = t(use);
assert(max(abs(diff(t)-mean(diff(t))))<1e-11,'FFT requires uniform sampling.');
p = p(use);
n = numel(p);
window = 0.5-0.5*cos(2*pi*(0:n-1)'/(n-1));
nFFT = 2^nextpow2(8*n);
transformed = fft(window.*(p-sum(p.*window)/sum(window)),nFFT);
amp = 2*abs(transformed(1:nFFT/2+1))/sum(window);
amp([1 end]) = amp([1 end])/2;
df = 1/(mean(diff(t))*nFFT);
f = (0:nFFT/2)'*df;

idx = find(amp(2:end-1)>amp(1:end-2) & amp(2:end-1)>=amp(3:end)) + 1;
idx = idx(f(idx)>1 & f(idx)<30);
[~,rank] = sort(amp(idx),'descend');
assert(numel(idx)>=5,'Expected at least five spectral peaks.');
idx = sort(idx(rank(1:5)));
left = log(amp(idx-1));
center = log(amp(idx));
right = log(amp(idx+1));
offset = 0.5*(left-right)./(left-2*center+right);
peakF = f(idx)+offset*df;
peakAmp = exp(center-0.25*(left-right).*offset);
end

function study = resolutionStudy(cfg,cells,courant,t,x,reference,scale)
nCells = cells(:);
courant = courant(:);
dx_m = zeros(size(nCells));
dt_s = dx_m;
rms_error_pct = dx_m;
max_error_pct = dx_m;
for k = 1:numel(nCells)
    test = solve_water_hammer(cfg,nCells(k),courant(k),t(end));
    interpolant = griddedInterpolant({test.t_s,test.x_m},test.p_abs_Pa,'linear','none');
    err_pct = 100*(interpolant({t,x})-reference)/scale;
    assert(all(isfinite(err_pct),'all'),'Common pressure grid must be within every run.');
    dx_m(k) = test.dx_m;
    dt_s(k) = test.dt_s;
    rms_error_pct(k) = sqrt(mean(err_pct.^2,'all'));
    max_error_pct(k) = max(abs(err_pct),[],'all');
end
study = table(nCells,dx_m,dt_s,courant,rms_error_pct,max_error_pct);
end

function plotVerification(sol,reference,referenceT,f,amp,harmonics,outputDir)
fig = figure('Visible','off','Color','white','Position',[100 100 1160 820]);
tiles = tiledlayout(fig,2,1,'TileSpacing','compact','Padding','compact');
navy = [0.09 0.30 0.48];
orange = [0.78 0.30 0.11];
ax = nexttile(tiles);
hold(ax,'on');
use = sol.t_s<=0.65;
moc = plot(ax,sol.t_s(use),sol.p_abs_Pa(use,end)/1e6,'Color',navy,'LineWidth',2.4);
exact = plot(ax,referenceT,reference(:,end)/1e6,'--','Color',orange,'LineWidth',1.25);
yline(ax,0,':','Color',[0.54 0.21 0.17]);
xlim(ax,[0 0.65]);
ylim(ax,[-0.13 1.64]);
title(ax,'Valve waveform and exact reflected-wave solution');
xlabel(ax,'Time since closure began (s)');
ylabel(ax,'Absolute pressure (MPa)');
legend(ax,[moc exact],{'MOC','Exact waveform'},'Location','northeast');
grid(ax,'on');
ax.FontSize = 12;

ax = nexttile(tiles);
hold(ax,'on');
plot(ax,f,amp/1e6,'Color',navy,'LineWidth',1.8);
scatter(ax,harmonics.fft_frequency_Hz,harmonics.fft_amplitude_Pa/1e6,42,orange,'filled');
for k = 1:height(harmonics)
    text(ax,harmonics.fft_frequency_Hz(k),harmonics.fft_amplitude_Pa(k)/1e6+0.047, ...
        sprintf('%.2f Hz',harmonics.fft_frequency_Hz(k)),'HorizontalAlignment','center', ...
        'FontSize',11,'Color',[0.33 0.14 0.08]);
end
xlim(ax,[0 29]);
ylim(ax,[0 max(amp)/1e6*1.16]);
title(ax,'Valve pressure spectrum from the 5 s run');
xlabel(ax,'Frequency (Hz)');
ylabel(ax,'Pressure amplitude (MPa)');
grid(ax,'on');
ax.FontSize = 12;
exportgraphics(fig,fullfile(outputDir,'benchmark_verification.png'),'Resolution',220);
close(fig);
end

function plotResolution(mesh,time,outputDir)
fig = figure('Visible','off','Color','white','Position',[100 100 1180 500]);
tiles = tiledlayout(fig,1,2,'TileSpacing','compact','Padding','compact');
ax = nexttile(tiles);
plotErrors(ax,mesh.dx_m,mesh,1e-5);
xlabel(ax,'Grid spacing, \Deltax (m)');
title(ax,'Grid refinement at Courant number 1');
set(ax,'XScale','log','XDir','reverse');
ax.XTick = sort(mesh.dx_m);
ax.XTickLabel = compose('%g',ax.XTick);
ax.XTickLabelRotation = 28;
xlim(ax,[0.20 6]);

ax = nexttile(tiles);
plotErrors(ax,time.dt_s*1000,time,0);
xlabel(ax,'Time step, \Deltat (ms)');
title(ax,'Time-step sensitivity at \Deltax = 1 m');
set(ax,'XDir','reverse');
ax.XTick = sort(time.dt_s*1000);
ax.XTickLabel = compose('%.3f',ax.XTick);
ylim(ax,[0.035 100]);
legend(ax,'Location','southeast');
title(tiles,'Pressure error against the exact solution over 0–1 s','FontSize',16);
ylabel(tiles,'Error as percentage of Joukowsky rise');
exportgraphics(fig,fullfile(outputDir,'resolution_sensitivity.png'),'Resolution',220);
close(fig);
end

function plotErrors(ax,x,study,displayFloor)
% The production case is exact to roundoff. Keep log-scale values visible.
rms = semilogy(ax,x,max(study.rms_error_pct,displayFloor),'-o','LineWidth',1.8, ...
    'Color',[0.09 0.30 0.48],'MarkerFaceColor',[0.09 0.30 0.48]);
hold(ax,'on');
maximum = semilogy(ax,x,max(study.max_error_pct,displayFloor),'-s','LineWidth',1.6, ...
    'Color',[0.71 0.32 0.14],'MarkerFaceColor',[0.71 0.32 0.14]);
if displayFloor > 0
    yline(ax,displayFloor,':','Roundoff display floor','LabelVerticalAlignment','top', ...
        'Color',[0.35 0.39 0.42]);
    ylim(ax,[displayFloor/2 100]);
end
legend(ax,[rms maximum],{'RMS','Maximum'},'Location','southwest');
grid(ax,'on');
ax.FontSize = 11;
ax.YMinorGrid = 'off';
end
