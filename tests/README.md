# Tests

Run `python3 -m unittest discover -s tests -v` or `python -m pytest` from the repository root. Current tests cover the supplied source snapshot, corruption detection and shell launcher contracts using a stub executable. They do not run LAMMPS, OVITO, Abaqus or ANSYS.

Add scientific tests with each implementation: independent theoretical values, invalid inputs, physical balances, convergence and regressions. Put required licensed integration tests behind explicit pytest solver markers and document how to run them. Skipped solver tests are not passed solver validation. No numerical solver exists yet.
