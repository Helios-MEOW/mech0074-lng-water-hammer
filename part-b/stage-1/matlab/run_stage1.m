function run_stage1(outputDir)
% Reproduce the complete benchmark and run the four workflow checks in order.
arguments
    outputDir (1,1) string = fullfile(fileparts(mfilename('fullpath')),'outputs')
end
check_model();
sol = run_benchmark(outputDir);
validate_benchmark(sol,outputDir);

% Reopen the delivered MAT and CSVs and exercise the Stage 4 interface.
mapped = map_stage4_pressures(fullfile(outputDir,'pressure_field_5s.mat'), ...
    [sol.parameters.stations_m 22.125]);
for duration = [1 5]
    exported = readtable(fullfile(outputDir,sprintf('pressure_histories_%ds.csv',duration)));
    use = mapped.t_s<=duration;
    assert(height(exported)==nnz(use));
    assert(max(abs(exported.t_s-mapped.t_s(use)))<1e-12);
    assert(max(abs(exported{:,2:end}-mapped.p_abs_Pa(use,1:4)),[],'all')<1e-6);
end
% 22.125 m is midway between the 22.00 m and 22.25 m grid nodes.
left = find(sol.x_m==22,1);
assert(max(abs(mapped.p_abs_Pa(:,5)-mean(sol.p_abs_Pa(:,left:left+1),2))) < 1e-8);
assert(mapped.first_nonpositive_sample_s==sol.first_nonpositive_sample_s);
assert(all(mapped.delta_p_Pa(1,:)==0));
assert(all(mapped.p_transmural_Pa(1,:)== ...
    sol.parameters.initial_pressure_Pa-sol.parameters.external_pressure_Pa));
fprintf('STEP 4 PASS: CSV/MAT agreement, station interpolation and pressure conventions.\n');

% Separate illustrative estimate from Lecture 6 v7, slide 39.
cfg = sol.parameters;
thickness_m = (cfg.outside_diameter_m-cfg.inside_diameter_m)/2;
youngsModulus_Pa = 213.233e9;  % CW1 cold 304 stainless, p. 4.
compliantSpeed = (1/cfg.wave_speed_m_s^2 + ...
    cfg.density_kg_m3*cfg.inside_diameter_m/(thickness_m*youngsModulus_Pa))^(-0.5);
fprintf('Separate thin-wall estimate: a = %.2f m/s; rise = %.3f kPa; f1 = %.3f Hz.\n', ...
    compliantSpeed,cfg.density_kg_m3*compliantSpeed*cfg.initial_velocity_m_s/1000, ...
    compliantSpeed/(4*cfg.length_m));
fprintf('Runtime: %s (%s).\n',version,computer);
end
