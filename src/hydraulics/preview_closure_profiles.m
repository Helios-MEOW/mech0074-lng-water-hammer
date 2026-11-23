function [summary, outDir] = preview_closure_profiles(runId)
%PREVIEW_CLOSURE_PROFILES Local diagnostic plots of the boundary laws only.
% From the repository root:
%   addpath('src/hydraulics')
%   [summary, outDir] = preview_closure_profiles('profiles-01')
% Reads the given u0, tc and diameter from the benchmark specification.
% Reads profile parameters and any explicit deceleration cap from closure-study.json.
% Writes fresh outputs and input/source snapshots under runs/stage1/<runId>.
% Does not solve pressure, run tests, perform optimisation, or access the network.

if nargin ~= 1 || ~(ischar(runId) && isrow(runId)) && ...
        ~(isstring(runId) && isscalar(runId))
    error('stage1:InvalidRunId', 'Supply one run ID, for example profiles-01.');
end
runId = char(runId);
if isempty(regexp(runId, '^[A-Za-z0-9][A-Za-z0-9_-]*$', 'once'))
    error('stage1:InvalidRunId', 'Use letters, digits, underscores and hyphens.');
end
sourceDir = fileparts(mfilename('fullpath'));
repoRoot = fileparts(fileparts(sourceDir));
studyPath = fullfile(repoRoot, 'configs','stage1','closure-study.json');
study = jsondecode(fileread(studyPath));
if ~strcmp(study.benchmark_specification, ...
        'configs/stage1/benchmark-specification.json')
    error('stage1:UnsupportedSpecification', ...
        'This increment uses configs/stage1/benchmark-specification.json.');
end
if ~isequal(study.constraints.monotonic_velocity,true) || ...
        ~isequal(study.constraints.same_initial_velocity_and_closure_time,true) || ...
        ~isequal(study.constraints.equal_closure_throughput,false)
    error('stage1:UnsupportedConstraints', ...
        'This preview requires monotonic fixed-duration closure without equal-throughput enforcement.');
end
benchmarkPath = fullfile(repoRoot,study.benchmark_specification);
benchmark = jsondecode(fileread(benchmarkPath));
u0 = benchmark.given.initial_velocity_m_s;
tc = benchmark.given.valve_closure_time_s;
diameter = benchmark.given.pipe_inner_diameter_m;
validateattributes(diameter, {'double'}, {'real','finite','scalar','positive'});
n = study.preview.samples_during_closure;
validateattributes(n, {'double'}, {'real','finite','scalar','integer','>=',3});
cap = study.constraints.max_deceleration_m_s2;
if ~isempty(cap)
    validateattributes(cap, {'double'}, {'real','finite','scalar','nonnegative'});
    if isempty(study.constraints.max_deceleration_basis) || ...
            strlength(strtrim(string(study.constraints.max_deceleration_basis))) == 0
        error('stage1:MissingLimitBasis', ...
            'Record the source or hypothetical basis of the deceleration limit.');
    end
end
names = [string(study.reference_profiles(:)); "two_stage"];
parameters = cell(numel(names), 1);
for k = 1:numel(names)
    parameters{k} = struct();
end
parameters{end} = study.illustrative_two_stage;
% Include exact transition times as well as points outside the closure interval.
t = unique([-0.05*tc; linspace(0,tc,n).'; ...
    parameters{end}.switch_fraction*tc; 1.05*tc]);
velocity = zeros(numel(t),numel(names));
deceleration = velocity;
peak = zeros(numel(names),1);
factor = peak;
meanFraction = peak;
throughput = peak;
constraintStatus = repmat("unassessed_no_limit", numel(names), 1);
area = pi * diameter^2 / 4;
for k = 1:numel(names)
    [velocity(:,k), derivative, info] = closure_profile( ...
        t,u0,tc,names(k),parameters{k});
    deceleration(:,k) = -derivative;
    peak(k) = info.peak_deceleration_m_s2;
    factor(k) = info.peak_deceleration_factor;
    meanFraction(k) = info.mean_velocity_fraction_during_closure;
    throughput(k) = area * info.velocity_time_integral_m;
    if ~isempty(cap)
        if peak(k) <= cap
            constraintStatus(k) = "within_stated_cap";
        else
            constraintStatus(k) = "exceeds_stated_cap";
        end
    end
end
summary = table(names, factor, peak, meanFraction, throughput, constraintStatus, ...
    'VariableNames', {'profile','peak_deceleration_factor', ...
    'peak_deceleration_m_s2','mean_velocity_fraction','closure_throughput_m3', ...
    'deceleration_constraint_status'});

outDir = fullfile(repoRoot,'runs','stage1',runId);
if exist(outDir,'file') ~= 0
    error('stage1:ExistingRun', 'Choose a new run ID; existing output is preserved.');
end
[ok,message] = mkdir(outDir);
if ~ok
    error('stage1:OutputDirectory', '%s', message);
end
% Snapshot the inputs and implementation even if the working tree is dirty.
snapshotPaths = {'configs/stage1/benchmark-specification.json', ...
    'configs/stage1/closure-study.json', ...
    'src/hydraulics/closure_profile.m', ...
    'src/hydraulics/two_stage_feasible_region.m', ...
    'src/hydraulics/preview_closure_profiles.m'};
for k = 1:numel(snapshotPaths)
    target = fullfile(outDir,'snapshot',snapshotPaths{k});
    mkdir(fileparts(target));
    copyfile(fullfile(repoRoot,snapshotPaths{k}),target);
end
previousDirectory = pwd;
restoreDirectory = onCleanup(@() cd(previousDirectory));
cd(repoRoot);
[commitExit,commitText] = system('git rev-parse HEAD');
[statusExit,statusText] = system('git status --porcelain');
clear restoreDirectory
manifest = struct('status',"started; completion not recorded", ...
    'run_id',string(runId),'scope',"boundary kinematics only", ...
    'created_local',string(datetime('now','Format','yyyy-MM-dd HH:mm:ss')), ...
    'matlab_version',string(version),'platform',string(computer), ...
    'git_commit_command_exit',commitExit,'git_commit',strtrim(string(commitText)), ...
    'git_status_command_exit',statusExit,'git_status',string(statusText), ...
    'inputs_and_source',"snapshot/", ...
    'test_status',"not run by this preview", ...
    'hydraulic_status',"not implemented in this increment", ...
    'optimisation_status',"not performed", ...
    'deceleration_limit_m_s2',cap, ...
    'deceleration_limit_basis',study.constraints.max_deceleration_basis);
write_text(fullfile(outDir,'manifest.json'),jsonencode(manifest,'PrettyPrint',true));

writetable(summary,fullfile(outDir,'profile_summary.csv'));
history = table(repelem(names,numel(t)), repmat(t,numel(names),1), ...
    velocity(:), deceleration(:), ...
    'VariableNames',{'profile','time_s','velocity_m_s','deceleration_m_s2'});
writetable(history,fullfile(outDir,'profile_histories.csv'));
if ~isempty(cap)
    region = two_stage_feasible_region( ...
        study.preview.switch_fractions_for_feasibility, u0,tc,cap);
    writetable(region,fullfile(outDir,'two_stage_feasible_region.csv'));
end

fig = figure('Name','Closure-profile boundary kinematics','Color','w');
layout = tiledlayout(fig,2,1);
colours = lines(numel(names));
ax1 = nexttile(layout);
hold(ax1,'on');
ax2 = nexttile(layout);
hold(ax2,'on');
for k = 1:numel(names)
    plot(ax1,t,velocity(:,k),'LineWidth',1.4,'Color',colours(k,:), ...
        'DisplayName',names(k));
    if any(names(k) == ["linear","two_stage"])
        stairs(ax2,t,deceleration(:,k),'LineWidth',1.4,'Color',colours(k,:), ...
            'DisplayName',names(k));
    else
        plot(ax2,t,deceleration(:,k),'LineWidth',1.4,'Color',colours(k,:), ...
            'DisplayName',names(k));
    end
end
ylabel(ax1,'Valve fluid velocity [m/s]');
xlabel(ax1,'Time [s]');
ylabel(ax2,'Deceleration -du/dt [m/s^2]');
xlabel(ax2,'Time [s]');
grid(ax1,'on'); grid(ax2,'on');
legend(ax1,'show','Interpreter','none','Location','best');
title(layout,'Prescribed boundary laws: no pressure solution');
if ~isempty(cap)
    yline(ax2,cap,'k--','Stated deceleration cap','HandleVisibility','off');
end
exportgraphics(fig,fullfile(outDir,'closure_profiles.png'),'Resolution',180);
manifest.status = "completed boundary preview; tests and hydraulics not run";
manifest.outputs = ["profile_summary.csv","profile_histories.csv", ...
    "closure_profiles.png"];
if ~isempty(cap)
    manifest.outputs(end+1) = "two_stage_feasible_region.csv";
end
write_text(fullfile(outDir,'manifest.json'),jsonencode(manifest,'PrettyPrint',true));
disp(summary);
fprintf('Boundary preview saved to %s\n',outDir);
end

function write_text(path, content)
[fid,message] = fopen(path,'w');
if fid < 0
    error('stage1:OutputFile', 'Cannot write %s: %s',path,message);
end
closeFile = onCleanup(@() fclose(fid));
fprintf(fid,'%s\n',content);
end
