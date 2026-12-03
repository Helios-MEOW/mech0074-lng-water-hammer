function loadHistory = map_stage4_pressures(matFile, hydraulicStations_m)
% Sample the supplied Stage 1 field on the original common clock.
% Column j corresponds to hydraulicStations_m(j), in the caller's order.
arguments
    matFile (1,1) string
    hydraulicStations_m (1,:) double {mustBeFinite,mustBeNonempty}
end
field = load(matFile,'x_m','t_s','p_abs_Pa','parameters','case_id','first_nonpositive_sample_s');
assert(all(hydraulicStations_m >= field.x_m(1) & hydraulicStations_m <= field.x_m(end)), ...
    'Hydraulic stations must lie within the supplied reservoir-to-valve field.');

p_abs_Pa = interp1(field.x_m,field.p_abs_Pa.',hydraulicStations_m,'linear').';
loadHistory = struct('case_id',field.case_id,'t_s',field.t_s,'x_m',hydraulicStations_m, ...
    'p_abs_Pa',p_abs_Pa, ...
    'p_transmural_Pa',p_abs_Pa-field.parameters.external_pressure_Pa, ...
    'delta_p_Pa',p_abs_Pa-field.parameters.initial_pressure_Pa, ...
    'first_nonpositive_sample_s',field.first_nonpositive_sample_s);
end
