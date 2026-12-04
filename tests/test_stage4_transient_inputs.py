"""Owner-run physics checks for illustrative pressure histories and bend mapping."""
import math
import unittest
from scripts.stage4.transient_inputs import moc,exact_pressure_increment,rayleigh,uniform_load_balance,bend_geometry


class TransientInputTests(unittest.TestCase):
    def network(self,u=1.5):
        return dict(length_reservoir_to_valve_m=100.,wave_speed_m_s=1100.,
            density_kg_m3=455.,initial_velocity_m_s=u,initial_internal_absolute_pressure_Pa=700000.)

    def test_zero_velocity_has_no_pressure_transient(self):
        h=moc(self.network(0.),40,.02,.1,[10.,50.,100.])
        self.assertTrue(all(v==0. for row in h['pressure_increment_Pa'] for v in row))

    def test_valve_joukowsky_plateau_before_reflection(self):
        h=moc(self.network(),100,.02,.1,[100.]);z=455.*1100.*1.5
        plateau=[row[0] for t,row in zip(h['time_s'],h['pressure_increment_Pa']) if .03<t<.1]
        self.assertTrue(plateau)
        for value in plateau:self.assertAlmostEqual(value,z,places=6)

    def test_reference_reservoir_and_valve_reflection_signs(self):
        args=(100.,1100.,455.,1.5,.02)
        for t in (.01,.1,.3,.6):self.assertAlmostEqual(exact_pressure_increment(0.,t,*args),0.)
        self.assertAlmostEqual(exact_pressure_increment(100.,.1,*args),455.*1100.*1.5)
        self.assertAlmostEqual(exact_pressure_increment(100.,.25,*args),-455.*1100.*1.5)

    def test_no_signal_before_first_arrival_at_grid_station(self):
        h=moc(self.network(),100,.02,.12,[50.])
        for t,row in zip(h['time_s'],h['pressure_increment_Pa']):
            if t<50/1100.-1e-12:self.assertAlmostEqual(row[0],0.,places=8)

    def test_nonpositive_absolute_pressure_is_flagged_not_clipped(self):
        h=moc(self.network(),100,.02,.3,[100.])
        self.assertLess(h['summary']['minimum_network_absolute_Pa'],0.)
        self.assertIsNotNone(h['summary']['first_nonpositive_absolute_s'])
        self.assertLess(min(row[0]+700000. for row in h['pressure_increment_Pa']),0.)

    def test_rayleigh_hits_both_target_ratios(self):
        alpha,beta=rayleigh(.01,7.,80.)
        for f in (7.,80.):
            w=2*math.pi*f
            self.assertAlmostEqual(alpha/(2*w)+beta*w/2,.01)

    def test_uniform_bend_pressure_has_zero_global_wrench(self):
        r=1.4;leg=6.;top=4.;a=r/math.sqrt(2)
        spec=dict(leg_m=leg,narc=32,maxel_m=.25)
        bends=bend_geometry(spec,self.network())
        xy=[(a,r-a),(2*r-a,r+leg+a),(2*r+top+a,r+leg+a),(4*r+top-a,r-a)]
        nodes={b['node']:dict(X_m=x,Y_m=y,Z_m=0.) for b,(x,y) in zip(bends,xy)}
        balance=uniform_load_balance(nodes,bends,.5)
        for value in balance['force_N']+balance['moment_Nm']:self.assertAlmostEqual(value,0.)


if __name__=='__main__':unittest.main()
