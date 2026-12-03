function result = solve_water_hammer(cfg, nCells, courant, endTime_s)
% Linear, lossless reservoir-pipe-valve MOC. Pressure matrix is time-by-x.
arguments
    cfg (1,1) struct
    nCells (1,1) double {mustBeInteger,mustBePositive}
    courant (1,1) double {mustBePositive,mustBeFinite}
    endTime_s (1,1) double {mustBePositive,mustBeFinite}
end
assert(courant <= 1, 'Courant number must be <= 1 for characteristic interpolation.');
validateattributes([cfg.length_m cfg.density_kg_m3 cfg.wave_speed_m_s ...
    cfg.initial_pressure_Pa cfg.closure_time_s], {'double'}, {'positive','finite'});
validateattributes(cfg.initial_velocity_m_s, {'double'}, {'scalar','finite','nonnegative'});

dx_m = cfg.length_m / nCells;
dt_s = courant * dx_m / cfg.wave_speed_m_s;
x_m = (0:nCells) * dx_m;
% Snap a near-grid endpoint to avoid creating a roundoff-sized final step.
nSteps = floor(endTime_s / dt_s + 8*eps(endTime_s / dt_s));
t_s = (0:nSteps).' * dt_s;
if endTime_s - t_s(end) > 8*eps(endTime_s)
    t_s(end+1,1) = endTime_s;
else
    t_s(end) = endTime_s;
end

% Use perturbations from the steady initial state, in pressure units.
% w+ = p' + Z*u' moves downstream; w- = p' - Z*u' moves upstream.
impedance = cfg.density_kg_m3 * cfg.wave_speed_m_s;
wPlus = zeros(1,nCells+1);
wMinus = wPlus;
p_abs_Pa = zeros(numel(t_s),nCells+1);
p_abs_Pa(1,:) = cfg.initial_pressure_Pa;
valve_velocity_m_s = zeros(size(t_s));
reservoir_velocity_m_s = zeros(size(t_s));
valve_velocity_m_s(1) = cfg.initial_velocity_m_s;
reservoir_velocity_m_s(1) = cfg.initial_velocity_m_s;
imposedValveVelocity = cfg.initial_velocity_m_s * max(1 - t_s/cfg.closure_time_s, 0);

for k = 2:numel(t_s)
    stepCourant = courant;
    if k > nSteps+1
        stepCourant = (t_s(k)-t_s(k-1)) * cfg.wave_speed_m_s / dx_m;
    end
    wPlus(2:end) = (1-stepCourant)*wPlus(2:end) + stepCourant*wPlus(1:end-1);
    wMinus(1:end-1) = (1-stepCourant)*wMinus(1:end-1) + stepCourant*wMinus(2:end);
    wPlus(1) = -wMinus(1);  % p'(0,t) = 0.
    valveVelocityPerturbation = imposedValveVelocity(k) - cfg.initial_velocity_m_s;
    wMinus(end) = wPlus(end) - 2*impedance*valveVelocityPerturbation;

    p_abs_Pa(k,:) = cfg.initial_pressure_Pa + (wPlus + wMinus)/2;
    valve_velocity_m_s(k) = cfg.initial_velocity_m_s + (wPlus(end)-wMinus(end))/(2*impedance);
    reservoir_velocity_m_s(k) = cfg.initial_velocity_m_s + (wPlus(1)-wMinus(1))/(2*impedance);
end

result = struct('x_m',x_m, 't_s',t_s, 'p_abs_Pa',p_abs_Pa, ...
    'valve_velocity_m_s',valve_velocity_m_s, ...
    'reservoir_velocity_m_s',reservoir_velocity_m_s, ...
    'dx_m',dx_m, 'dt_s',dt_s, 'courant',courant, 'parameters',cfg);
end
