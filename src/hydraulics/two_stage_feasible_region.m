function region = two_stage_feasible_region(alpha, u0, tc, maxDeceleration)
%TWO_STAGE_FEASIBLE_REGION Exact bounds on intermediate velocity fraction.
% alpha: column or row of switch-time fractions, each strictly between 0 and 1.
% maxDeceleration [m/s^2] must be supplied explicitly; [] is unresolved.
% Intersect the returned interval with 0 < beta < 1: endpoints 0 and 1
% are excluded so closure begins at t=0 and first completes at t=tc.
% Rows with has_feasible_beta=false have no admissible intermediate velocity.
% B = maxDeceleration * tc/u0 is a dimensionless design constraint.
% B<1 admits no monotonic full closure. B=1 admits only linear closure.
% This function describes kinematic admissibility, not pressure safety.

validateattributes(alpha, {'double'}, ...
    {'real','finite','vector','nonempty','>',0,'<',1}, mfilename, 'alpha');
validateattributes(u0, {'double'}, {'real','finite','scalar','positive'}, ...
    mfilename, 'u0');
validateattributes(tc, {'double'}, {'real','finite','scalar','positive'}, ...
    mfilename, 'tc');
if isempty(maxDeceleration)
    error('stage1:MissingDecelerationLimit', ...
        'Specify a justified or explicitly hypothetical deceleration limit.');
end
validateattributes(maxDeceleration, {'double'}, ...
    {'real','finite','scalar','nonnegative'}, mfilename, 'maxDeceleration');

alpha = alpha(:);
B = maxDeceleration * tc / u0;
betaLower = max(0, 1 - B .* alpha);
betaUpper = min(1, B .* (1 - alpha));
% Express the equality case identically to avoid round-off between two forms.
if B == 1
    betaLower = 1 - alpha;
    betaUpper = betaLower;
end
hasFeasibleBeta = betaLower <= betaUpper & betaUpper > 0 & betaLower < 1;
region = table(alpha, betaLower, betaUpper, hasFeasibleBeta, ...
    repmat(B, size(alpha)), ...
    'VariableNames', {'switch_fraction','velocity_fraction_min', ...
    'velocity_fraction_max','has_feasible_beta','deceleration_bound_factor'});
end
