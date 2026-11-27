"""Owner-run checks for shape correlation and modal classification."""
import unittest
from scripts.stage4.check_modal_handoff import weighted_mac, weights, translation_xy_fraction


class ModalHandoffTests(unittest.TestCase):
    def test_mac_ignores_sign_and_normalization(self):
        a={1:dict(UX_eig=1.,UY_eig=2.,UZ_eig=0.),2:dict(UX_eig=-1.,UY_eig=3.,UZ_eig=0.)}
        b={i:{v:-7*x for v,x in row.items()} for i,row in a.items()}
        self.assertAlmostEqual(weighted_mac(a,b,{1:.2,2:3.}),1.)

    def test_mac_distinguishes_orthogonal_directions(self):
        a={1:dict(UX_eig=1.,UY_eig=0.,UZ_eig=0.)}
        b={1:dict(UX_eig=0.,UY_eig=1.,UZ_eig=0.)}
        self.assertEqual(weighted_mac(a,b,{1:1.}),0.)
        with self.assertRaises(ValueError):weighted_mac(a,{2:b[1]},{1:1.})

    def test_zero_shape_cannot_match(self):
        a={1:dict(UX_eig=0.,UY_eig=0.,UZ_eig=0.)}
        self.assertIsNone(translation_xy_fraction(a,{1:1.}))
        with self.assertRaises(ValueError):weighted_mac(a,a,{1:1.})

    def test_length_weights_do_not_count_nodes_as_equal_segments(self):
        n={1:dict(X_m=0.,Y_m=0.,Z_m=0.),2:dict(X_m=1.,Y_m=0.,Z_m=0.),3:dict(X_m=4.,Y_m=0.,Z_m=0.)}
        self.assertEqual(weights(n),{1:.5,2:2.,3:1.5})


if __name__=="__main__":unittest.main()
