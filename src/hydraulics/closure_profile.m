function [u, du_dt, info] = closure_profile(t, u0, tc, kind, parameters)
%CLOSURE_PROFILE Prescribed cross-section-mean fluid velocity at a valve.
% SI inputs: t [s], u0 [m/s] > 0, tc [s] > 0.
% kind: "linear", "cubic", "cosine" or "two_stage".
% two_stage requires switch_fraction and velocity_fraction in parameters.
% These are fluid-velocity laws, not valve-opening or actuator laws.
% At derivative jumps, du_dt is the RIGHT-HAND derivative:
% linear/two_stage start decelerating at t=0; all laws have du_dt=0 at tc.
% info contains analytical quantities, independent of the sampling of t.
% See docs/part-b/stage-1/closure-profile-study.tex.
%
% Prepared for owner-run local verification. No hydraulic PDE is solved here.

if nargin < 5
    parameters = struct();
end
validateattributes(t, {'double'}, {'real','finite','vector','nonempty'}, ...
    mfilename, 't');
validateattributes(u0, {'double'}, {'real','finite','scalar','positive'}, ...
    mfilename, 'u0');
validateattributes(tc, {'double'}, {'real','finite','scalar','positive'}, ...
    mfilename, 'tc');
if ~(ischar(kind) && isrow(kind)) && ~(isstring(kind) && isscalar(kind))
    error('stage1:InvalidProfile', 'kind must be one profile name.');
end
kind = string(kind);
if ~any(kind == ["linear","cubic","cosine","two_stage"])
    error('stage1:InvalidProfile', 'Unknown profile name: %s.', kind);
end
if ~isstruct(parameters) || ~isscalar(parameters)
    error('stage1:InvalidParameters', 'parameters must be a scalar struct.');
end
fields = fieldnames(parameters);
if kind == "two_stage"
    required = {'switch_fraction'; 'velocity_fraction'};
    if ~isequal(sort(fields), sort(required))
        error('stage1:InvalidParameters', ...
            'two_stage requires exactly switch_fraction and velocity_fraction.');
    end
    alpha = parameters.switch_fraction;
    beta = parameters.velocity_fraction;
    if ~isa(alpha,'double') || ~isscalar(alpha) || ~isreal(alpha) || ...
            ~isfinite(alpha) || alpha <= 0 || alpha >= 1 || ...
            ~isa(beta,'double') || ~isscalar(beta) || ~isreal(beta) || ...
            ~isfinite(beta) || beta <= 0 || beta >= 1
        error('stage1:InvalidParameters', ...
            'Require 0 < switch_fraction < 1 and 0 < velocity_fraction < 1.');
    end
elseif ~isempty(fields)
    error('stage1:InvalidParameters', ...
        'Parameters are accepted only for the two_stage profile.');
end

xi = min(max(t ./ tc, 0), 1);
switch kind
    case "linear"
        g = 1 - xi;
        dg = -ones(size(t));
        peakFactor = 1;
        meanFraction = 0.5;
    case "cubic"
        % Factored form avoids cancellation near complete closure.
        g = (1 - xi).^2 .* (1 + 2 .* xi);
        dg = -6 .* xi .* (1 - xi);
        peakFactor = 1.5;
        meanFraction = 0.5;
    case "cosine"
        g = (1 + cos(pi .* xi)) ./ 2;
        dg = -(pi / 2) .* sin(pi .* xi);
        peakFactor = pi / 2;
        meanFraction = 0.5;
    case "two_stage"
        % Compare dimensional times so the specified knot uses its right slope.
        left = t < alpha * tc;
        g = beta .* (1 - xi) ./ (1 - alpha);
        dg = -(beta / (1 - alpha)) .* ones(size(t));
        g(left) = 1 - (1 - beta) .* xi(left) ./ alpha;
        dg(left) = -(1 - beta) / alpha;
        peakFactor = max((1 - beta) / alpha, beta / (1 - alpha));
        meanFraction = (alpha + beta) / 2;
end

u = u0 .* g;
du_dt = (u0 / tc) .* dg;
u(t < 0) = u0;
u(t >= tc) = 0;
du_dt(t < 0 | t >= tc) = 0;

info = struct();
info.kind = kind;
info.parameters = parameters;
info.peak_deceleration_factor = peakFactor;
info.peak_deceleration_m_s2 = (u0 / tc) * peakFactor;
info.mean_velocity_fraction_during_closure = meanFraction;
info.velocity_time_integral_m = u0 * tc * meanFraction;
info.derivative_convention = "right-hand at slope discontinuities";
info.status = "analytical boundary-law quantities; no pressure solution";
end
