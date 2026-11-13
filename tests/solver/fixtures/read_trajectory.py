"""Print identifiers, steps and positions from the LAMMPS smoke trajectory."""

import json
import sys

from ovito.io import import_file

pipeline = import_file(sys.argv[1])
frames = []
for index in range(pipeline.source.num_frames):
    data = pipeline.compute(index)
    frames.append(
        {
            "step": data.attributes["Timestep"],
            "ids": data.particles["Particle Identifier"][...].tolist(),
            "xyz": data.particles.positions[...].tolist(),
        }
    )
print(json.dumps(frames))
