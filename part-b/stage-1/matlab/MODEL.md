# Stage 1 hydraulic model

Source — *MECH0074 Coursework Assessment Brief*, 2026/27, pp. 3–4. The pressure benchmark is a straight 100 m, constant-area pipe with $x = 0$ at the reservoir and $x = L$ at the downstream valve. Positive velocity points towards the valve. The specified monitoring stations are 10, 25, 50 and 100 m.

| Input | Value |
| --- | ---: |
| Pipe length $L$ | 100 m |
| LNG density $\rho$ | 455 kg/m³ |
| LNG bulk sound speed $c$ | 1100 m/s |
| Initial velocity $u_0$ | 1.5 m/s |
| Initial absolute pressure $p_0$ | 0.700 MPa |
| External absolute pressure $p_{ext}$ | 0.101325 MPa |
| Linear velocity closure time $t_c$ | 0.020 s |
| Inner / outer diameter | 0.79394 / 0.813 m |

## Equations and boundary conditions

The linear acoustic equations in pressure and velocity are

$$
\frac{\partial p}{\partial t}+\rho c^2\frac{\partial u}{\partial x}=0,
\qquad
\frac{\partial u}{\partial t}+\frac{1}{\rho}\frac{\partial p}{\partial x}=0.
$$

Initially $p(x,0)=p_0$ and $u(x,0)=u_0$.
The upstream reservoir fixes $p(0,t)=p_0$.
At the valve $u(L,t)=u_0\max(1-t/t_c,0)$.
The pressure at the valve and the velocity at the reservoir follow from the characteristics.

Let $p'=p-p_0$, $u'=u-u_0$ and $Z=\rho c$. The invariants $w_+=p'+Zu'$ and $w_-=p'-Zu'$ travel with speeds $+c$ and $-c$, respectively. At the reservoir set $w_+=-w_-$. At the valve set $w_-=w_+-2Z[u(L,t)-u_0]$. Recover $p=p_0+(w_++w_-)/2$. With Courant number $c\Delta t/\Delta x=1$, each characteristic foot lies at an adjacent old node. Below 1, interpolate the old invariant linearly along the grid cell.

## Assumptions and limits

- The reservoir is a fixed-pressure boundary. The valve is a prescribed velocity boundary and remains fully closed after 20 ms. The linear law applies to velocity.
- The benchmark starts after cooldown. The pressure-wave equations assume one homogeneous liquid, constant density and wave speed, a horizontal pipe, and negligible friction and mean-flow advection. The velocity-to-wave-speed ratio is about 0.00136.
- The model uses the supplied bulk sound speed as the benchmark propagation speed. Wall compliance, two-way fluid–structure interaction and cavitation are omitted. The constant area cancels in the acoustic equations written in velocity form. The inside diameter remains available for force transfer in Stage 4.
- The external pressure is used in structural pressure differences. The hydraulic solver carries absolute internal pressure.
- The reflected rarefaction can drive this ideal model below the liquid's bubble-point pressure. A negative absolute pressure is a definite failure of the single-phase assumption. The raw result is kept for mathematical verification and its use in coupling must be identified as an idealized teaching calculation.
