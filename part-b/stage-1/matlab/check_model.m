function check_model()
% Step 1 acceptance: steady state, boundary conditions and a travelling ramp.
cfg = benchmark_parameters();
quiet = cfg;
quiet.initial_velocity_m_s = 0;
still = solve_water_hammer(quiet, 40, 0.6, 0.1);
assert(all(still.p_abs_Pa == quiet.initial_pressure_Pa,'all'), ...
    'A quiescent pipe must remain in equilibrium.');

sol = solve_water_hammer(cfg, 100, 1, 0.25);
expectedVelocity = cfg.initial_velocity_m_s * max(1-sol.t_s/cfg.closure_time_s,0);
assert(all(sol.p_abs_Pa(1,:) == cfg.initial_pressure_Pa));
assert(all(sol.p_abs_Pa(:,1) == cfg.initial_pressure_Pa));
assert(max(abs(sol.valve_velocity_m_s-expectedVelocity)) < 1e-12);

% Before the reservoir reflection, the pressure at 50 m is the delayed
% (and scaled) valve ramp obtained directly from the acoustic equations.
x = 50;
beforeReturn = sol.t_s < (cfg.length_m+x)/cfg.wave_speed_m_s;
delay_s = (cfg.length_m-x)/cfg.wave_speed_m_s;
fractionClosed = min(max((sol.t_s(beforeReturn)-delay_s)/cfg.closure_time_s,0),1);
expected = cfg.initial_pressure_Pa + ...
    cfg.density_kg_m3*cfg.wave_speed_m_s*cfg.initial_velocity_m_s*fractionClosed;
assert(max(abs(sol.p_abs_Pa(beforeReturn,51)-expected)) < 1e-7, ...
    'Upstream-travelling compression at 50 m does not match the delayed ramp.');
fprintf('STEP 1 PASS: equilibrium, fixed reservoir, linear valve velocity and delayed compression.\n');
end
