# ANSYS Fluent 2022 R1 integration

This starter version does not yet launch Fluent or modify SAT geometry. A SAT file is typically an exported geometry, not by itself a parametric model.

To automate the loop, first establish:
1. A source CAD model/script in which amplitude, channel width, channel height and wavelength are editable parameters.
2. The CAD export step that produces a new SAT for each parameter set.
3. The Fluent 2022 R1 mesh, materials, boundary conditions, thermal loading and convergence settings.
4. A results export containing pressure drop and the agreed thermal metrics.
5. A reliable mapping from each case ID to its input parameters and result row.

After these are supplied, implement a version-compatible Fluent journal/automation interface. Do not assume a current PyFluent API is compatible with Fluent 2022 R1.
