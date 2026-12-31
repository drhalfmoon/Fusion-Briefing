"""Realistic nuclear fusion & plasma physics seed papers and mock triage outputs."""

from datetime import datetime, timedelta, timezone
from typing import Any


def get_seed_papers(reference_time: datetime | None = None) -> list[dict[str, Any]]:
    now = reference_time or datetime.now(timezone.utc)
    return [
        {
            "canonical_id": "arxiv:2612.04182",
            "doi": None,
            "arxiv_id": "2612.04182",
            "title": "Differentiable Quasisymmetry Optimization of Compact High-Field Stellarators with Coupled Coil-Force Constraints",
            "authors": ["E. Rodriguez", "M. Landreman", "A. Knieps", "S. Lazerson"],
            "abstract": (
                "We present an end-to-end differentiable stellarator optimization framework coupling "
                "near-axis expansion warm starts with adjoint-based 3D MHD equilibrium gradients in DESC "
                "and SIMSOPT. By embedding filamentary electromagnetic coil-force and HTS strain-limit "
                "constraints directly into the objective Hessian, we discover a compact two-field-period "
                "quasi-axisymmetric configuration achieving <0.4% effective ripple at beta=4.5% while "
                "reducing peak inter-coil Lorentz loads by 38%. Nonlinear GENE-3D gyrokinetic simulations "
                "confirm a 2.1x reduction in ITG heat flux relative to baseline NCSX-class equilibria."
            ),
            "source_journal": "arXiv (physics.plasm-ph)",
            "published_at": now - timedelta(hours=5),
            "url": "https://arxiv.org/abs/2612.04182",
            "mock_triage": {
                "stage1_tier": "breakthrough_candidate",
                "stage1_rationale": "Introduces an end-to-end differentiable adjoint framework jointly optimizing plasma quasisymmetry and HTS coil Lorentz loads, validated with nonlinear 3D gyrokinetics.",
                "significance_score": 9,
                "is_highlight": True,
                "categories": ["Stellarator Optimization", "Novel Theory & Methods"],
                "headline": "End-to-end differentiable adjoint framework co-optimizes compact stellarator quasisymmetry and HTS coil loads with 2.1x lower ITG heat flux.",
                "executive_summary": (
                    "Designing twisty 'stellarator' fusion reactors normally requires solving the physics of the "
                    "hot fuel first and then struggling to engineer superconducting magnets that can withstand "
                    "extreme electromagnetic forces. This work introduces a unified mathematical optimization "
                    "method—similar to automatic differentiation used in modern AI—that designs the plasma "
                    "and magnet structure simultaneously, cutting peak structural magnet forces by 38% while "
                    "more than doubling thermal insulation. For DOE leadership, this directly addresses one of "
                    "the largest cost and engineering-feasibility barriers on the path to compact fusion pilot plants."
                ),
                "why_it_matters": (
                    "Simultaneously satisfying magnetic confinement quality and high-temperature superconductor "
                    "mechanical limits has been a major bottleneck for compact stellarator reactor design. "
                    "Eliminating the traditional two-stage plasma-then-coil decoupling unlocks dramatically "
                    "cheaper, more buildable high-field stellarator magnets."
                ),
                "technical_summary": (
                    "The authors couple near-axis expansion warm starts with exact adjoint gradients from DESC "
                    "and SIMSOPT, embedding filamentary coil-force and HTS strain limits into the optimization "
                    "Hessian. The resulting two-field-period quasi-axisymmetric equilibrium reaches <0.4% "
                    "effective ripple at beta=4.5% with 38% lower peak Lorentz loads. Subsequent nonlinear "
                    "GENE-3D gyrokinetic runs verify a 2.1x drop in ion-temperature-gradient heat transport "
                    "compared to NCSX-class reference designs."
                ),
                "codes_or_devices": ["DESC", "SIMSOPT", "GENE-3D", "NCSX"],
            },
        },
        {
            "canonical_id": "doi:10.1088/1741-4326/ad9412",
            "doi": "10.1088/1741-4326/ad9412",
            "arxiv_id": None,
            "title": "Structure-Preserving Neural Operator Surrogates for Real-Time Gyrokinetic Turbulent Transport in Burning Tokamak Plasmas",
            "authors": ["J. Citrin", "K. L. van de Plassche", "N. Howard", "P. Rodriguez-Fernandez"],
            "abstract": (
                "We introduce GyroNO, a physics-informed Fourier neural operator trained on 180,000 "
                "nonlinear CGYRO and TGLF-SAT3 flux-tube simulations spanning SPARC and ITER burning-plasma "
                "regimes. By enforcing ambipolarity, Onsager symmetry near marginality, and exact critical "
                "gradient thresholds via architectural inductive biases, GyroNO predicts multi-channel "
                "electron/ion heat and particle fluxes with <3.8% median error in 0.4 milliseconds per "
                "radial profile—enabling closed-loop whole-device transport control and uncertainty-aware "
                "discharge trajectory optimization."
            ),
            "source_journal": "Nuclear Fusion",
            "published_at": now - timedelta(hours=9),
            "url": "https://doi.org/10.1088/1741-4326/ad9412",
            "mock_triage": {
                "stage1_tier": "breakthrough_candidate",
                "stage1_rationale": "Achieves sub-millisecond gyrokinetic turbulent transport surrogates with hard physical conservation laws enforced architecturally for SPARC/ITER burning plasmas.",
                "significance_score": 9,
                "is_highlight": True,
                "categories": ["AI/ML & Surrogates", "Transport & Turbulence", "Exascale & Digital Twins"],
                "headline": "Physics-constrained neural operator predicts nonlinear gyrokinetic transport profiles in 0.4 ms with <3.8% error for SPARC and ITER.",
                "executive_summary": (
                    "Predicting how heat escapes a fusion reactor normally demands thousands of hours on "
                    "supercomputers, making it far too slow for real-time reactor control. Researchers built "
                    "a physics-informed AI model—trained on 180,000 high-fidelity simulations with fundamental "
                    "conservation laws hard-wired into its architecture—that delivers comparable predictions "
                    "in less than half a millisecond with under 4% error. This is a flagship demonstration of "
                    "DOE's AI-for-Science vision, turning offline supercomputing physics into real-time digital "
                    "twin controls for next-generation burning-plasma facilities."
                ),
                "why_it_matters": (
                    "Full nonlinear gyrokinetic simulations require thousands of GPU-hours, making them "
                    "impossible to run inside real-time plasma control loops or rapid scenario design. "
                    "Embedding ambipolarity and critical-gradient physics directly into a neural operator "
                    "bridges first-principles turbulence theory and real-time digital twins for burning plasmas."
                ),
                "technical_summary": (
                    "GyroNO uses a structure-preserving Fourier neural operator trained across 180,000 CGYRO "
                    "and TGLF-SAT3 flux-tube evaluations covering SPARC and ITER operating spaces. Hard "
                    "architectural constraints enforce ambipolarity, Onsager symmetry near marginal stability, "
                    "and critical gradient stiffness, achieving sub-4% median flux error at 0.4 ms latency "
                    "per radial profile for closed-loop whole-device modeling."
                ),
                "codes_or_devices": ["CGYRO", "TGLF-SAT3", "SPARC", "ITER"],
            },
        },
        {
            "canonical_id": "doi:10.1103/PhysRevLett.137.245001",
            "doi": "10.1103/PhysRevLett.137.245001",
            "arxiv_id": None,
            "title": "Self-Consistent Kinetic-MHD Simulation of Runaway Electron Avalanche Suppression via Shattered Pellet Injection and Resonant Magnetic Perturbations",
            "authors": ["C. Liu", "M. Hoelzl", "E. Nardon", "A. Matsuyama"],
            "abstract": (
                "Using a newly coupled JOREK-DREAM kinetic-MHD framework with self-consistent runaway "
                "electron current feedback, we demonstrate a synergistic disruption mitigation regime "
                "combining dual-stage neon/deuterium shattered pellet injection (SPI) with n=1 resonant "
                "magnetic perturbations (RMPs). Stochastic field-line transport induced during the thermal "
                "quench deconfines seed relativistic electrons before secondary knock-on avalanching can "
                "establish a >2 MA runaway beam in ITER-scale 15 MA discharges, reducing peak localized "
                "first-wall energy deposition by 74%."
            ),
            "source_journal": "Physical Review Letters",
            "published_at": now - timedelta(hours=14),
            "url": "https://doi.org/10.1103/PhysRevLett.137.245001",
            "mock_triage": {
                "stage1_tier": "breakthrough_candidate",
                "stage1_rationale": "First self-consistent coupled kinetic-MHD demonstration (JOREK-DREAM) of runaway avalanche suppression at ITER 15 MA scale using combined SPI and RMPs.",
                "significance_score": 8,
                "is_highlight": True,
                "categories": ["Disruptions & Runaway Electrons", "MHD & Stability"],
                "headline": "Coupled JOREK-DREAM kinetic-MHD simulations show dual-stage SPI plus n=1 RMPs suppress runaway electron avalanches at ITER 15 MA scale.",
                "executive_summary": (
                    "A major safety and engineering risk in large donut-shaped fusion reactors (tokamaks) is a "
                    "sudden loss of plasma confinement that can accelerate electrons to relativistic speeds, "
                    "forming a high-energy beam capable of damaging the reactor wall. By coupling two "
                    "specialized multiphysics codes for the first time at full ITER scale, this study shows "
                    "that firing frozen gas pellets while applying gentle magnetic ripples disperses those "
                    "electrons before they can multiply—cutting peak wall heating by 74%. This provides "
                    "high-confidence computational validation to de-risk disruption protection systems for ITER "
                    "and future U.S. fusion pilot plants."
                ),
                "why_it_matters": (
                    "Unmitigated multi-mega-ampere runaway electron beams pose an existential threat to "
                    "plasma-facing components in reactor-scale tokamaks like ITER and SPARC. Demonstrating "
                    "a self-consistent mitigation pathway that cuts localized wall heating by 74% directly "
                    "de-risks disruption mitigation system engineering."
                ),
                "technical_summary": (
                    "The authors couple the 3D nonlinear extended-MHD code JOREK with the kinetic runaway "
                    "solver DREAM, retaining full runaway current back-reaction on magnetic topology. "
                    "Applying dual-stage Ne/D2 shattered pellet injection alongside n=1 RMPs sustains "
                    "stochastic field lines through the thermal quench, flushing seed electrons before "
                    "avalanche multiplication can exceed 2 MA in 15 MA ITER scenarios."
                ),
                "codes_or_devices": ["JOREK", "DREAM", "ITER"],
            },
        },
        {
            "canonical_id": "arxiv:2612.03914",
            "doi": None,
            "arxiv_id": "2612.03914",
            "title": "Exascale GPU-Native Whole-Device Gyrokinetic-MHD Coupling for Edge Localized Mode Crash Dynamics",
            "authors": ["C. S. Chang", "S. Ku", "R. Hager", "J. Dominski"],
            "abstract": (
                "We report strong-scaling performance and physics results from an exascale-coupled "
                "XGC-NIMSTELL workflow running across 32,768 GPUs on Frontier. By introducing an "
                "asynchronous GPU-direct field-exchange layer and mixed-precision particle pushing, "
                "the coupled kinetic-edge/extended-MHD system resolves pedestal peeling-ballooning crash "
                "filaments alongside kinetic divertor heat-flux footprints in NSTX-U and DIII-D equilibria, "
                "revealing a 22% broadening of the scrape-off layer width driven by non-local kinetic "
                "ion orbit loss."
            ),
            "source_journal": "arXiv (physics.plasm-ph)",
            "published_at": now - timedelta(hours=18),
            "url": "https://arxiv.org/abs/2612.03914",
            "mock_triage": {
                "stage1_tier": "breakthrough_candidate",
                "stage1_rationale": "Demonstrates GPU-native exascale kinetic-MHD coupling on 32,768 Frontier GPUs uncovering a 22% kinetic SOL broadening mechanism during ELM crashes.",
                "significance_score": 8,
                "is_highlight": True,
                "categories": ["Exascale & Digital Twins", "MHD & Stability", "Transport & Turbulence"],
                "headline": "Exascale XGC-NIMSTELL coupling on 32,768 GPUs reveals 22% scrape-off layer broadening from non-local ion orbit loss during ELM crashes.",
                "executive_summary": (
                    "Managing intense exhaust heat on a fusion reactor's inner walls is one of the toughest "
                    "materials-and-physics challenges in fusion energy, and simpler fluid models have long "
                    "disagreed on how concentrated that heat will be. Using 32,768 GPUs on Oak Ridge's Frontier "
                    "exascale supercomputer, this team linked a full particle-level edge simulation with a "
                    "macroscopic magnetic-instability code and discovered that particle orbits naturally spread "
                    "the exhaust footprint 22% wider than previously thought. For Office of Science leadership, "
                    "this demonstrates direct mission payoff from exascale investments by narrowing engineering "
                    "margins for reactor exhaust components."
                ),
                "why_it_matters": (
                    "Divertor heat-flux width is one of the highest-leverage uncertainties in fusion power "
                    "plant exhaust design. Resolving both nonlinear MHD ELM filaments and full kinetic "
                    "divertor transport simultaneously at exascale shows that purely fluid models may "
                    "overestimate peak transient divertor loads."
                ),
                "technical_summary": (
                    "Using an asynchronous GPU-direct coupler and mixed-precision PIC kernels on Frontier, "
                    "the team couples total-f gyrokinetic edge code XGC with extended-MHD solver NIMSTELL. "
                    "Applied to NSTX-U and DIII-D pedestal equilibria, the simulations capture peeling-ballooning "
                    "filamentation concurrently with kinetic divertor footprints, showing non-local ion orbit "
                    "loss broadens the scrape-off layer width by 22%."
                ),
                "codes_or_devices": ["XGC", "NIMSTELL", "Frontier", "NSTX-U", "DIII-D"],
            },
        },
        {
            "canonical_id": "doi:10.1063/5.0241890",
            "doi": "10.1063/5.0241890",
            "arxiv_id": None,
            "title": "Symplectic Variational Integrators for Guiding-Center Motion in Perturbed 3D Toroidal Magnetic Fields",
            "authors": ["J. W. Burby", "H. Qin", "M. Kraus"],
            "abstract": (
                "We derive a family of arbitrary-order non-canonical symplectic integrators for "
                "guiding-center trajectories in general non-axisymmetric toroidal equilibria with "
                "time-dependent electromagnetic perturbations. Using discrete exterior calculus on "
                "flux-aligned spline meshes, the scheme eliminates secular energy and toroidal momentum "
                "drift over 10^7 bounce periods while achieving a 6.4x speedup over implicit midpoint "
                "reference solvers in Wendelstein 7-X alpha-particle confinement benchmarks."
            ),
            "source_journal": "Physics of Plasmas",
            "published_at": now - timedelta(hours=21),
            "url": "https://doi.org/10.1063/5.0241890",
            "mock_triage": {
                "stage1_tier": "standard",
                "stage1_rationale": "Strong geometric-numerical method paper delivering arbitrary-order symplectic guiding-center integration with 6.4x speedup on W7-X benchmarks.",
                "significance_score": 7,
                "is_highlight": False,
                "categories": ["Novel Theory & Methods", "Stellarator Optimization"],
                "headline": "Arbitrary-order non-canonical symplectic integrators eliminate secular drift over 10^7 bounce periods with 6.4x speedup in W7-X benchmarks.",
                "executive_summary": (
                    "To ensure fusion-generated helium nuclei stay trapped long enough to heat the fuel, "
                    "scientists must track virtual particles through millions of complex orbits without "
                    "accumulating small numerical rounding errors. This paper introduces a new geometric "
                    "integration algorithm that strictly preserves energy and momentum over ten million orbits "
                    "while running 6.4 times faster than standard methods. It represents a clean applied-math "
                    "advance—aligned with ASCR/FES partnerships—that speeds up reactor design verification "
                    "while improving physical fidelity."
                ),
                "why_it_matters": (
                    "Long-time fast-ion and alpha-particle confinement studies in 3D stellarators require "
                    "integrating trajectories over millions of bounce orbits without numerical dissipation. "
                    "This geometric integrator accelerates energetic-particle loss assessments while "
                    "preserving Hamiltonian invariants."
                ),
                "technical_summary": (
                    "The authors formulate non-canonical symplectic variational integrators using discrete "
                    "exterior calculus on flux-aligned spline grids for perturbed 3D toroidal fields. "
                    "Benchmarks of alpha-particle confinement in Wendelstein 7-X show zero secular energy "
                    "or momentum drift across 10^7 bounce periods and a 6.4x runtime speedup relative to "
                    "standard implicit midpoint schemes."
                ),
                "codes_or_devices": ["W7-X"],
            },
        },
        {
            "canonical_id": "doi:10.1017/S0022377826000841",
            "doi": "10.1017/S0022377826000841",
            "arxiv_id": None,
            "title": "Analytical Dispersion Relation for Kinetic Ballooning Modes in Negative Triangularity Tokamak Pedestals",
            "authors": ["A. Marinoni", "O. Sauter", "S. Coda", "G. Merlo"],
            "abstract": (
                "We derive a tractable gyrokinetic dispersion relation for kinetic ballooning modes "
                "(KBMs) in strongly shaped negative-triangularity (delta < 0) tokamak equilibria using "
                "Miller-extended local geometry. The analytical threshold reproduces linear GENE "
                "eigenvalue calculations within 8% across TCV and DIII-D negative-triangularity "
                "parameter scans and clarifies why access to the second stability region is closed "
                "at negative delta, naturally preventing H-mode pedestal formation."
            ),
            "source_journal": "Journal of Plasma Physics",
            "published_at": now - timedelta(hours=26),
            "url": "https://doi.org/10.1017/S0022377826000841",
            "mock_triage": {
                "stage1_tier": "standard",
                "stage1_rationale": "Clean analytical gyrokinetic KBM dispersion theory explaining second-stability closure in negative triangularity tokamaks.",
                "significance_score": 7,
                "is_highlight": False,
                "categories": ["MHD & Stability", "Novel Theory & Methods"],
                "headline": "Analytical gyrokinetic KBM dispersion relation explains closure of second stability in negative-triangularity tokamaks within 8% of GENE.",
                "executive_summary": (
                    "Flipping the cross-sectional D-shape of a fusion plasma backward ('negative triangularity') "
                    "is an emerging reactor concept that naturally avoids violent edge bursts while easing "
                    "exhaust heat loads. The authors derived a compact pen-and-paper formula that accurately "
                    "predicts the pressure limit of these plasmas within 8% of supercomputer simulations. "
                    "Having a fast, reliable analytical rule allows reactor designers to screen thousands of "
                    "pilot-plant concepts rapidly before committing heavy HPC resources."
                ),
                "why_it_matters": (
                    "Negative-triangularity tokamaks offer an attractive ELM-free reactor operating regime "
                    "with favorable divertor geometry. A closed-form stability criterion enables rapid "
                    "scoping of reactor edge pressure limits without running expensive linear gyrokinetics."
                ),
                "technical_summary": (
                    "Using Miller-extended local equilibrium geometry, the authors obtain an analytical "
                    "gyrokinetic dispersion relation for kinetic ballooning modes at delta < 0. Validation "
                    "against linear GENE scans of TCV and DIII-D equilibria shows 8% threshold agreement "
                    "and quantifies the geometric closure of the second-stability window."
                ),
                "codes_or_devices": ["GENE", "TCV", "DIII-D"],
            },
        },
        {
            "canonical_id": "doi:10.1088/1741-4326/ad93ee",
            "doi": "10.1088/1741-4326/ad93ee",
            "arxiv_id": None,
            "title": "Parametric Scan of Impurity Seeding Ratios on Radiative Divertor Detachment in EAST Long-Pulse Discharges",
            "authors": ["G. S. Xu", "L. Wang", "J. B. Liu", "X. Z. Gong"],
            "abstract": (
                "We perform a systematic SOLPS-ITER parameter scan of neon and argon seeding rates "
                "for EAST upper-tungsten divertor geometries under 10 MW heating power. Increasing "
                "the neon-to-deuterium puffing ratio from 1.2% to 2.8% lowers outer target electron "
                "temperatures below 4 eV while maintaining core Zeff < 1.9, consistent with recent "
                "long-pulse H-mode experimental observations."
            ),
            "source_journal": "Nuclear Fusion",
            "published_at": now - timedelta(hours=31),
            "url": "https://doi.org/10.1088/1741-4326/ad93ee",
            "mock_triage": {
                "stage1_tier": "incremental",
                "stage1_rationale": "Routine SOLPS-ITER parameter scan for EAST impurity seeding without new theoretical or algorithmic advances.",
                "significance_score": 5,
                "is_highlight": False,
                "categories": ["Transport & Turbulence"],
                "headline": "SOLPS-ITER parameter scan maps neon and argon seeding ratios for radiative detachment in EAST 10 MW discharges.",
                "executive_summary": (
                    "Injecting trace amounts of noble gases like neon into a reactor's exhaust region helps "
                    "radiate heat away harmlessly before it strikes tungsten walls. This study uses an "
                    "established boundary-modeling code to map practical gas-injection recipes for the EAST "
                    "superconducting tokamak, matching experimental trends. While useful for near-term "
                    "experimental operations, it is an incremental parameter study rather than a new theoretical "
                    "or computational breakthrough."
                ),
                "why_it_matters": (
                    "Quantifying detachment operating windows for tungsten divertors supports long-pulse "
                    "experimental planning on EAST. However, the methodology follows established SOLPS-ITER "
                    "modeling workflows with incremental impact on broader fusion theory."
                ),
                "technical_summary": (
                    "SOLPS-ITER 2D fluid-neutral simulations scan Ne/D2 and Ar/D2 seeding ratios in the "
                    "EAST upper-tungsten divertor at 10 MW input power. A 2.8% neon ratio achieves outer "
                    "target Te < 4 eV with core Zeff remaining below 1.9, matching experimental trends."
                ),
                "codes_or_devices": ["SOLPS-ITER", "EAST"],
            },
        },
        {
            "canonical_id": "doi:10.1063/5.0241102",
            "doi": "10.1063/5.0241102",
            "arxiv_id": None,
            "title": "Sensitivity of Tearing Mode Onset to Equilibrium Grid Resolution in Cylindrical M3D-C1 Benchmarks",
            "authors": ["R. K. Patel", "S. C. Jardin", "N. Ferraro"],
            "abstract": (
                "We examine numerical convergence of linear and weakly nonlinear (m=2, n=1) tearing "
                "mode growth rates across radial and poloidal mesh refinements in M3D-C1 for a "
                "standard cylindrical safety-factor profile. Higher-order C1 finite elements reduce "
                "required radial zones by 35% at Lundquist number S=10^7 compared to standard "
                "piecewise-linear discretizations."
            ),
            "source_journal": "Physics of Plasmas",
            "published_at": now - timedelta(hours=37),
            "url": "https://doi.org/10.1063/5.0241102",
            "mock_triage": {
                "stage1_tier": "incremental",
                "stage1_rationale": "Useful numerical convergence benchmark in cylindrical geometry for M3D-C1, representing incremental verification rather than a major breakthrough.",
                "significance_score": 4,
                "is_highlight": False,
                "categories": ["MHD & Stability"],
                "headline": "Cylindrical M3D-C1 benchmark quantifies radial mesh savings from C1 finite elements for tearing modes at S=10^7.",
                "executive_summary": (
                    "Large-scale fusion simulation codes require routine verification to ensure grid resolution "
                    "does not skew predictions of magnetic instabilities. Here, researchers benchmarked how "
                    "smoother finite-element meshes reduce computational grid requirements by 35% in an "
                    "idealized cylindrical test case. This provides helpful software quality assurance for "
                    "existing simulation users, though it represents routine verification rather than a major "
                    "scientific advance."
                ),
                "why_it_matters": (
                    "Establishing mesh convergence rules at high Lundquist numbers helps MHD code users "
                    "avoid numerical dissipation artifacts in resistive stability studies. The findings are "
                    "primarily a practical verification reference for existing M3D-C1 workflows."
                ),
                "technical_summary": (
                    "The authors benchmark linear and weakly nonlinear (2,1) tearing mode growth rates "
                    "in cylindrical geometry using M3D-C1 up to S=10^7. Higher-order C1 finite elements "
                    "cut required radial resolution by 35% relative to piecewise-linear elements."
                ),
                "codes_or_devices": ["M3D-C1"],
            },
        },
    ]
