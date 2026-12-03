function tests = test_closure_profiles
% Local boundary-law verification only; no hydraulic or structural validation.
tests = functiontests(localfunctions);
end

function setupOnce(testCase)
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
testCase.TestData.originalPath = path;
addpath(fullfile(root,'src','hydraulics'));
end

function teardownOnce(testCase)
path(testCase.TestData.originalPath);
end

function testEndpointsMonotonicityAndShape(testCase)
[names, parameters] = cases();
u0 = 1.5; tc = 0.02;
t = [-tc, linspace(0,tc,1001), 2*tc];
for k = 1:numel(names)
    [u,du] = closure_profile(t,u0,tc,names(k),parameters{k});
    verifyEqual(testCase,u([1,2,end-1,end]),[u0,u0,0,0],'AbsTol',1e-13);
    verifyLessThanOrEqual(testCase,max(diff(u)),1e-13);
    verifyGreaterThanOrEqual(testCase,min(u),-1e-13);
    verifyLessThanOrEqual(testCase,max(u),u0+1e-13);
    verifyEqual(testCase,du([1,end-1,end]),[0,0,0],'AbsTol',1e-13);
    columnU = closure_profile(t.',u0,tc,names(k),parameters{k});
    verifyEqual(testCase,columnU,u.','AbsTol',1e-13);
end
end

function testDerivativeAgainstFiniteDifferences(testCase)
[names, parameters] = cases();
u0 = 1.5; tc = 0.02;
t = tc .* [0.13,0.27,0.61,0.83]; % away from all slope discontinuities
h = 1e-7 * tc;
for k = 1:numel(names)
    [~,du] = closure_profile(t,u0,tc,names(k),parameters{k});
    plus = closure_profile(t+h,u0,tc,names(k),parameters{k});
    minus = closure_profile(t-h,u0,tc,names(k),parameters{k});
    verifyEqual(testCase,(plus-minus)/(2*h),du,'AbsTol',3e-6);
end
end

function testTotalVelocityChangeByQuadrature(testCase)
[names, parameters] = cases();
u0 = 1.5; tc = 0.02;
for k = 1:numel(names)
    change = integral(@(t) deceleration(t,u0,tc,names(k),parameters{k}), ...
        0,tc,'Waypoints',0.4*tc,'AbsTol',1e-11,'RelTol',1e-11);
    verifyEqual(testCase,change,u0,'AbsTol',1e-9);
end
end

function testAnalyticalPeakDoesNotDependOnSampling(testCase)
% The endpoints of a cubic profile miss its entire acceleration peak.
[~,du,info] = closure_profile([0,0.02],1.5,0.02,"cubic");
verifyEqual(testCase,du,[0,0],'AbsTol',1e-13);
verifyEqual(testCase,info.peak_deceleration_m_s2,112.5,'AbsTol',1e-12);
[~,duMid] = closure_profile(0.01,1.5,0.02,"cubic");
verifyEqual(testCase,-duMid,info.peak_deceleration_m_s2,'AbsTol',1e-12);
[~,duCos,infoCos] = closure_profile(0.01,1.5,0.02,"cosine");
verifyEqual(testCase,-duCos,infoCos.peak_deceleration_m_s2,'AbsTol',1e-12);
end

function testTwoStageContinuityAndRightHandDerivative(testCase)
p = struct('switch_fraction',0.4,'velocity_fraction',0.3);
u0 = 1.5; tc = 0.02; knot = 0.4*tc;
h = 1e-10*tc;
[u,du] = closure_profile([knot-h,knot,knot+h],u0,tc,"two_stage",p);
verifyEqual(testCase,u,[0.45,0.45,0.45],'AbsTol',4e-10);
verifyEqual(testCase,du,[-131.25,-37.5,-37.5],'AbsTol',1e-11);
[~,duEnds] = closure_profile([0,tc],u0,tc,"two_stage",p);
verifyEqual(testCase,duEnds,[-131.25,0],'AbsTol',1e-11);
end

function testIntegralAndThroughputDistinction(testCase)
[names, parameters] = cases();
u0 = 1.5; tc = 0.02;
% Independent geometric areas under each normalized velocity curve:
% three symmetric reference laws = 1/2; demonstration two-stage = 0.35.
expectedMean = [0.5,0.5,0.5,0.35];
for k = 1:numel(names)
    displacement = integral(@(t) closure_profile(t,u0,tc,names(k),parameters{k}), ...
        0,tc,'Waypoints',0.4*tc,'AbsTol',1e-12,'RelTol',1e-11);
    [~,~,info] = closure_profile(0,u0,tc,names(k),parameters{k});
    verifyEqual(testCase,displacement,u0*tc*expectedMean(k),'AbsTol',1e-10);
    verifyEqual(testCase,displacement,info.velocity_time_integral_m,'AbsTol',1e-10);
end
end

function testDimensionlessScaling(testCase)
[names, parameters] = cases();
xi = [-0.1,0,0.2,0.6,1,1.2];
for k = 1:numel(names)
    [uA,dA] = closure_profile(xi,1,1,names(k),parameters{k});
    [uB,dB] = closure_profile(4*xi,3,4,names(k),parameters{k});
    verifyEqual(testCase,uB,3*uA,'AbsTol',1e-12);
    verifyEqual(testCase,dB,0.75*dA,'AbsTol',1e-12);
end
end

function testImpossibleAndLimitingDecelerationBounds(testCase)
% Dimensionless examples, not proposed actuator data.
alpha = [0.25,0.5,0.75];
impossible = two_stage_feasible_region(alpha,1,1,0.9);
verifyFalse(testCase,any(impossible.has_feasible_beta));
limiting = two_stage_feasible_region(alpha,1,1,1);
verifyTrue(testCase,all(limiting.has_feasible_beta));
verifyEqual(testCase,limiting.velocity_fraction_min,1-alpha.','AbsTol',1e-14);
verifyEqual(testCase,limiting.velocity_fraction_max,1-alpha.','AbsTol',1e-14);
end

function testFeasibleEnvelopeAndViolation(testCase)
r = two_stage_feasible_region(0.5,1,1,1.5);
verifyEqual(testCase,r.velocity_fraction_min,0.25,'AbsTol',1e-14);
verifyEqual(testCase,r.velocity_fraction_max,0.75,'AbsTol',1e-14);
for beta = [0.25,0.75]
    p = struct('switch_fraction',0.5,'velocity_fraction',beta);
    [~,~,info] = closure_profile(0,1,1,"two_stage",p);
    verifyEqual(testCase,info.peak_deceleration_m_s2,1.5,'AbsTol',1e-14);
end
p = struct('switch_fraction',0.5,'velocity_fraction',0.2);
[~,~,info] = closure_profile(0,1,1,"two_stage",p);
verifyGreaterThan(testCase,info.peak_deceleration_m_s2,1.5);
end

function testEqualThroughputTwoStageReducesToLinear(testCase)
t = linspace(0,1,81);
linear = closure_profile(t,1,1,"linear");
for alpha = [0.25,0.5,0.75]
    p = struct('switch_fraction',alpha,'velocity_fraction',1-alpha);
    [u,~,info] = closure_profile(t,1,1,"two_stage",p);
    verifyEqual(testCase,u,linear,'AbsTol',1e-13);
    verifyEqual(testCase,info.mean_velocity_fraction_during_closure,0.5, ...
        'AbsTol',1e-14);
end
end

function testUnresolvedLimitAndInvalidParametersRejected(testCase)
verifyError(testCase,@() two_stage_feasible_region(0.5,1,1,[]), ...
    'stage1:MissingDecelerationLimit');
verifyError(testCase,@() closure_profile(0,1,1,"unknown"),'stage1:InvalidProfile');
verifyError(testCase,@() closure_profile(0,1,1,"two_stage"), ...
    'stage1:InvalidParameters');
verifyError(testCase,@() closure_profile(0,1,1,"linear",struct('extra',1)), ...
    'stage1:InvalidParameters');
bad = [0,0.5; 1,0.5; 0.5,0; 0.5,1; NaN,0.5; 0.5,Inf];
for k = 1:size(bad,1)
    p = struct('switch_fraction',bad(k,1),'velocity_fraction',bad(k,2));
    verifyError(testCase,@() closure_profile(0,1,1,"two_stage",p), ...
        'stage1:InvalidParameters');
end
end

function [names, parameters] = cases()
names = ["linear","cubic","cosine","two_stage"];
parameters = {struct(),struct(),struct(), ...
    struct('switch_fraction',0.4,'velocity_fraction',0.3)};
end

function a = deceleration(t,u0,tc,kind,parameters)
[~,du] = closure_profile(t,u0,tc,kind,parameters);
a = -du;
end
