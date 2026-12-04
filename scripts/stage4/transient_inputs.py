"""Owner-local illustrative acoustics and force mapping; no ANSYS launch."""
from __future__ import annotations
import math

DIRECTIONS = ((1.,-1.,0.),(-1.,1.,0.),(1.,1.,0.),(-1.,-1.,0.))


def closure_deficit(t, closure, velocity):
    return velocity*min(1.,max(0.,t/closure))


def exact_pressure_increment(x, t, length, speed, density, velocity, closure):
    """Independent delayed-wave series for the linear lossless reservoir/valve problem."""
    if not 0 <= x <= length or closure <= 0 or speed <= 0:
        raise ValueError("invalid acoustic reference inputs")
    result=0.
    for k in range(max(0,math.ceil(speed*max(t,0.)/(2*length))+1)):
        delay_a=((2*k+1)*length-x)/speed
        delay_b=((2*k+1)*length+x)/speed
        result += (-1.)**k*(closure_deficit(t-delay_a,closure,velocity)-
                           closure_deficit(t-delay_b,closure,velocity))
    return density*speed*result


def moc(network, cells, closure, duration, stations):
    """CFL=1 characteristic transport; uniform initial pressure; no friction/cavitation."""
    L=network['length_reservoir_to_valve_m'];c=network['wave_speed_m_s']
    rho=network['density_kg_m3'];u0=network['initial_velocity_m_s']
    p0=network['initial_internal_absolute_pressure_Pa']
    values=(L,c,rho,p0,closure,duration)
    if cells<2 or any(not math.isfinite(v) or v<=0 for v in values) or not math.isfinite(u0) or u0<0:
        raise ValueError('invalid hydraulic inputs')
    if any(not math.isfinite(x) or not 0<=x<=L for x in stations):raise ValueError('station outside hydraulic network')
    dx=L/cells;dt=dx/c;Z=rho*c
    steps=math.ceil(duration/dt-1e-12)
    wp=[0.]*(cells+1);wm=[0.]*(cells+1)
    ts=[];sampled=[];valve=[];minimum=p0;first_nonpositive=None;max_reference_error=0.
    probes=[]
    for x in stations:
        i=min(cells-1,int(x/dx));probes.append((i,x/dx-i))
    for k in range(steps+1):
        t=k*dt
        if k:
            wp=[0.]+wp[:-1];wm=wm[1:]+[0.]
            wp[0]=-wm[0]
            wm[-1]=wp[-1]+2*Z*closure_deficit(t,closure,u0)
        field=[.5*(a+b) for a,b in zip(wp,wm)]
        sampled.append([field[i]*(1-f)+field[i+1]*f for i,f in probes]);ts.append(t)
        valve.append(field[-1])
        if t<=duration+1e-12:
            pmin=p0+min(field);minimum=min(minimum,pmin)
            if pmin<=0 and first_nonpositive is None:first_nonpositive=t
            for x,value in zip(stations,sampled[-1]):
                ref=exact_pressure_increment(x,t,L,c,rho,u0,closure)
                max_reference_error=max(max_reference_error,abs(value-ref))
    scale=Z*u0
    relative=max_reference_error/scale if scale else max_reference_error
    if relative>0.01:
        raise ValueError(f'acoustic reference mismatch exceeds 1% of Joukowsky scale: {relative:.6g}')
    return dict(time_s=ts,pressure_increment_Pa=sampled,valve_increment_Pa=valve,
        summary=dict(cells=cells,dx_m=dx,dt_s=dt,courant=1.,closure_s=closure,
        duration_requested_s=duration,final_sample_s=ts[-1],stations_m=stations,
        minimum_network_absolute_Pa=minimum,first_nonpositive_absolute_s=first_nonpositive,
        exact_reference_max_error_Pa=max_reference_error,reference_error_over_Joukowsky=relative,
        Joukowsky_scale_Pa=scale,fundamental_Hz=c/(4*L),period_s=4*L/c,
        model_scope='formal single-phase lossless illustration; positivity alone does not establish LNG phase stability'))


def bend_geometry(spec, network):
    r=1.4;leg=spec['leg_m'];top=4.;n=spec['narc']
    nl=round(leg/spec['maxel_m']);nt=round(top/spec['maxel_m'])
    local=[math.pi*r/4,leg+3*math.pi*r/4,leg+top+5*math.pi*r/4,2*leg+top+7*math.pi*r/4]
    loop=2*leg+top+2*math.pi*r;offset=(network['length_reservoir_to_valve_m']-loop)/2
    if offset<0:raise ValueError('loop does not fit in illustrative network')
    nodes=[1+n//2,1+n+nl+n//2,1+2*n+nl+nt+n//2,1+3*n+2*nl+nt+n//2]
    return [dict(bend=i+1,node=node,local_arc_s_m=s,network_s_m=offset+s,direction=DIRECTIONS[i])
            for i,(node,s) in enumerate(zip(nodes,local))]


def rayleigh(zeta, f_low, f_high):
    if not 0<zeta<1 or not 0<f_low<f_high:raise ValueError('invalid damping calibration')
    a=2*math.pi*f_low;b=2*math.pi*f_high
    return 2*zeta*a*b/(a+b),2*zeta/(a+b)


def uniform_load_balance(nodes, bends, area):
    force=[0.,0.,0.];moment=[0.,0.,0.]
    for b in bends:
        r=[nodes[b['node']][x] for x in ('X_m','Y_m','Z_m')]
        f=[area*x for x in b['direction']]
        force=[a+b for a,b in zip(force,f)]
        m=(r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0])
        moment=[a+b for a,b in zip(moment,m)]
    if max(map(abs,force))>1e-10 or max(map(abs,moment))>1e-7:
        raise ValueError('uniform unit-pressure bend loads fail global force/moment balance')
    return dict(pressure_increment_Pa=1.,force_N=force,moment_Nm=moment)
