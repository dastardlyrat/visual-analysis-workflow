# Visual Expression, Analysis and Preservation Workflow

**Research tranche 01 — Foundational disciplines and corpus verification**

**Status:** Research draft; non-canonical; read-only source examination.

[ BALANCE HELD ]

The objective is substantially broader than image recognition or style extraction. We are developing a comprehensive visual investigation system capable of describing, decomposing, measuring, comparing, authenticating and preserving artistic expression.

It should ultimately be capable of studying an artwork without reducing that artwork to its subject matter, pixel statistics or an AI-generated description.

The principal research sequence is:

1. Visual artistic expression.
2. Visual vocabulary and descriptive language.
3. Visual grammar and compositional syntax.
4. Structural and mathematical analysis.
5. Artistic and stylistic fingerprinting.
6. Forensic investigation.
7. Digital and artistic preservation.
8. Controlled reconstruction and independent validation.

Corpus-specific baseline and fingerprint evidence withheld from this repository projection.

## 2. Existing Dastardlyrat infrastructure

The preceding research tranche identified the following components in the public [Dastardlyrat Workflows repository](https://github.com/dastardlyrat/workflows) for potential reuse.

| Existing component | Application to this project |
|---|---|
| Forensic Image Reconstruction | Raster decomposition and recoverable source archives |
| Kondar Forensic Study | Detailed landmark and regional examination |
| Kondar Fidelity Verifier | Source-specific feature preservation |
| Same-View Fidelity Workflow | Redraw comparison and regression detection |
| African Grey Study | Multiple viewpoints, masks and isolated subjects |
| Data Acquisition | Acquisition records and provenance |
| Knowledge Core | File identity and cataloguing |
| Omnifact | Artifact lifecycle and recovery evidence |
| Three-Structure Generative Build | Governed construction and independent acceptance |

The preceding research reported 39 regions and 24 landmarks in the Kondar study and ten named features with positive and negative controls in its fidelity verifier. It also reported that the generic silhouette detector assumes a dominant connected subject on a near-white or transparent background. These repository-specific details are retained as prior findings, pending direct re-verification; they are not fresh implementation qualification.

Darker and more complex compositions require additional segmentation methods and testing. Existing components should be integrated through adapters where appropriate rather than reinvented.

## 3. Research domain I — Visual artistic expression

Begin with the language of art itself, not computer vision. The Getty's formal analysis methodology distinguishes visual elements from principles of organization. Art-historical analysis additionally distinguishes visible properties from their effects and cultural significance.

### 3.1 The visual lexicon

The following is a proposed initial taxonomy for a much larger controlled visual vocabulary.

| Family | Descriptive elements |
|---|---|
| Point | Position, concentration, isolation, aggregation |
| Line | Weight, direction, curvature, continuity, taper |
| Shape | Geometric, organic, angular, irregular |
| Form | Volume, mass, convexity, concavity |
| Space | Depth, overlap, positive and negative space |
| Value | Lightness, darkness, tonal separation |
| Color | Hue, chroma, saturation, temperature |
| Texture | Roughness, smoothness, granularity, irregularity |
| Edge | Hard, soft, lost, found, broken |
| Surface | Reflective, matte, translucent, opaque |
| Scale | Relative size, absolute size, exaggeration |
| Gesture | Directional movement, implied action, tension |
| Mark | Stroke, dot, hatch, stipple, wash, incision |
| Boundary | Enclosure, interruption, emergence, transition |
| Void | Emptiness, isolation, opening, visual pause |

Each descriptor should eventually have a machine-readable definition, recognition criteria, exclusions, related descriptors and evidence requirements. This becomes the visual equivalent of a lexical compendium.

### 3.2 Visual grammar

Kress and van Leeuwen's *Reading Images: The Grammar of Visual Design* provides a foundation for investigating how images organize and communicate meaning through representation, composition and viewer relationships.

Develop an analogous computational grammar without assuming images obey the same rules as natural language.

```text
ADJACENCY       CONTAINMENT      OVERLAP
                                 ___ ___
 (A) (B)        +-------+       /   X   \
                |  (A)  |       \___X___/
                +-------+

REPETITION      CONVERGENCE      DOMINANCE

 | | | |         \  |  /           ( O )
                  \ | /         .        .
                   \|/
```

Other grammatical constructions include interruption, symmetry, asymmetry, opposition, alignment, divergence, gradation, alternation, enclosure, occlusion, articulation and counterbalance.

An image should eventually be representable as a network of visual elements and relationships, not merely a sequence of descriptive adjectives.

### 3.3 Visual cadence, meter and register

These are research analogies from linguistic and musical analysis. Computational definitions require qualification.

| Concept | Proposed visual interpretation |
|---|---|
| Cadence | Sequence of visual emphasis and relaxation |
| Meter | Recurring spatial intervals and proportional patterns |
| Rhythm | Repetition and variation of visual features |
| Register | Degree of abstraction, realism, refinement or stylization |
| Accent | Local interruption of a dominant visual pattern |
| Pause | Negative space or reduced visual complexity |
| Phrase | Coherent grouping of interacting visual elements |
| Counterpoint | Multiple independently organized visual patterns |
| Motif | Recurring identifiable construction |
| Signature | Repeated combination of distinctive artistic decisions |

```text
Regular meter:       |   |   |   |   |   |
Variable cadence:    . | ||     .  |||    .
Accent and pause:    | | | ||| |          | | |
```

Illustrative patterns, not corpus measurements. The distinction between meter and cadence may be valuable in studying repeated armor segments, musculature, architecture, hatching and ornamental details.

### 3.4 Meaning and interpretation

Preserve the distinction between observable construction and attributed meaning.

| Level | Question |
|---|---|
| Descriptive | What is visibly present? |
| Structural | How are the elements organized? |
| Expressive | What perceptual effect does the arrangement support? |
| Iconographic | What recognizable symbols or motifs occur? |
| Iconological | What cultural or historical meaning can be supported? |
| Intentional | What evidence exists of the artist's intended meaning? |

Panofsky's iconographic methodology and Getty's cataloguing categories provide foundations for this separation.

A skull-shaped breastplate may be directly observable. Whether it signifies mortality, military rank, religious devotion or intimidation requires additional evidence. The system must not silently convert description into interpretation.

## 4. Research domain II — Structural and computational analysis

Whole-image statistics alone cannot distinguish an artist's treatment of anatomy from their treatment of armor, landscapes or backgrounds.

### 4.1 Decomposition hierarchy

```text
                         COMPLETE ARTWORK
                                |
                +---------------+---------------+
                |                               |
       compositional structure          represented subjects
                |                               |
          spatial regions                anatomical components
                |                               |
         local arrangements              construction details
                |                               |
                +---------------+---------------+
                                |
                    primitive visual marks
                                |
                         pixel substrate
```

Every decomposition retains a reference to its parent structure and original coordinates. A shoulder plate, for example, belongs simultaneously to the represented figure, material construction, silhouette and composition. A simple hierarchy is insufficient; a relational graph is also required.

### 4.2 Analytical instrument families

Proposed instruments, not implemented components.

| Instrument | Analytical responsibility |
|---|---|
| Raster analyzer | Dimensions, channels, bit depth and pixel distribution |
| Tonal analyzer | Luminance, contrast, gradients and value grouping |
| Chromatic analyzer | Palette, chromatic relationships and accent placement |
| Contour analyzer | External outlines and internal boundaries |
| Stroke analyzer | Direction, width, taper, curvature and density |
| Spatial analyzer | Position, separation, overlap and enclosure |
| Geometric analyzer | Angles, ratios, axes and intersections |
| Morphological analyzer | Shape construction and structural variation |
| Texture analyzer | Local frequency, orientation and surface regularity |
| Anatomical analyzer | Landmarks, proportions and articulation |
| Gesture analyzer | Pose, directional flow and implied weight distribution |
| Material analyzer | Depicted surfaces, transitions and layering |
| Lighting analyzer | Apparent illumination, shadows and highlights |
| Perspective analyzer | Projection, convergence and foreshortening |
| Composition analyzer | Balance, emphasis, hierarchy and framing |
| Rhythm analyzer | Spatial repetitions and intervals |
| Motif analyzer | Repeated visual constructions |
| Relationship analyzer | Graph of interacting visual elements |

Where a conventional deterministic program can perform the operation reliably, it should do so without employing a generative model.

### 4.3 Mathematical methods requiring investigation

| Method | Intended application |
|---|---|
| Connected-component analysis | Isolated shapes and regions |
| Skeletonization | Centerlines and structural topology |
| Distance transforms | Thickness and internal shape distances |
| Fourier analysis | Periodicity and spatial frequency |
| Wavelet decomposition | Multiscale texture and directional features |
| Gabor filters | Orientation-sensitive patterns |
| Hu moments | Shape comparison under defined transformations |
| Curvature analysis | Contour construction |
| Local binary patterns | Local texture descriptors |
| Graph analysis | Relationships between visual structures |
| Procrustes analysis | Corresponding landmark configurations |
| Spatial autocorrelation | Repetition and clustering |
| Principal component analysis | Exploratory feature variation |

Siwei Lyu, Daniel Rockmore and Hany Farid published *A Digital Technique for Art Authentication* (2004), using multiscale wavelet statistics to compare artworks. Subsequent research has investigated extraction and statistical characterization of brushstroke features.

These methods are relevant, but applicability to high-resolution original artwork does not establish validity for compressed synthetic derivatives.

## 5. Research domain III — Anatomical and constructive analysis

Separate body frame and build from broader compositional observations. Extend that distinction into a dedicated subsystem rather than ordinary object detection.

```text
                         ( O )  cranial frame
                           |
            shoulder  o----+----o  shoulder
                     /   thorax  \
             elbow  o      |      o  elbow
                    |    waist    |
                    |      |      |
                         pelvis
                       o-------o
                       |       |
                 knee  o       o  knee
                       |       |
                ankle  o       o  ankle
```

Conceptual anatomical registration model, not a measurement of an artwork.

Independently represent skeletal frame, muscular construction, apparent mass distribution, bodily proportions, articulation, gesture, posture, support, occlusion, clothing, accessories and attached equipment.

Extend this treatment to nonhuman anatomy: nonstandard limb counts, wings, tails, exoskeletons and hybrid constructions.

**The critical distinction is between anatomical structure and projected silhouette.** A large shoulder guard may produce a broad silhouette without establishing a broad skeletal frame.

### View-dependent evidence

Anatomical measurements require explicit qualification for frontal, rear, profile, three-quarter, elevated and foreshortened views.

Unobservable anatomy remains unobservable in the record. A reconstruction may represent missing anatomy, but cannot retroactively turn reconstruction into source evidence.

## 6. Research domain IV — Visual forensic analysis

Establish distinct fingerprints rather than one universal fingerprint.

| Fingerprint | What it describes |
|---|---|
| Binary | Exact encoded file identity |
| Raster | Decoded image identity under specified conditions |
| Perceptual | Approximate visual similarity |
| Structural | Contours, landmarks and relationships |
| Chromatic | Palette and spatial color distribution |
| Anatomical | Body construction and visible proportions |
| Compositional | Spatial arrangement and emphasis |
| Execution | Observable strokes, marks and rendering characteristics |
| Motif | Repeated design constructions |
| Stylistic | Population of recurring artistic characteristics |
| Provenance | Documented acquisition and transformation history |
| Fidelity | Preservation of specified features across derivatives |

SWGDE's forensic image analysis guidelines distinguish authentication, content analysis, photographic comparison and measurement. They emphasize reproducible procedures, evidence management, verification and documented analytical methods.

### 6.1 Corpus-specific examination withheld

The original private corpus measurements are not included in this projection.

### 6.2 Golden geometry research

The golden angle is approximately 137.508 degrees.

```text
phi   = (1 + sqrt(5)) / 2
theta = 360 degrees * (1 - 1/phi)
      = approximately 137.508 degrees
```

```text
Golden angle                     Golden-section grid

 A                               +------------------+
  \                              |      |    |      |
   \ 137.508 deg                 |------+----+------|
    B----------C                 |      |    |      |
                                 |------+----+------|
                                 |      |    |      |
                                 +------------------+
                                  0   .382 .618    1
```

Future geometry research must include comparative controls for golden-section intersections, rule-of-thirds intersections, bilateral symmetry, rectangular and triangular constructions, perpendicular relationships and alternative angular distributions.

Exploratory landmark angles do not establish deliberate golden-angle composition or a statistically meaningful stylistic signature. Independent landmark selection, comparison distributions and controls for multiple testing are necessary.

### 6.3 Fingerprint qualification

A stylistic fingerprint must demonstrate repeatability across observations, resilience to specified transformations, discrimination against unrelated works, sensitivity to deliberate feature removal, resistance to compression artifacts and separation of repeated subject matter from repeated artistic technique.

A collection of related derivative images cannot be treated as independent examples of an artist's original execution.

## 7. Research domain V — Artistic and digital preservation

Preservation requires independent forms of continuity.

```text
+--------------------------------------------------+
| Binary preservation: exact source bytes          |
+--------------------------------------------------+
| Raster preservation: decoded visual information   |
+--------------------------------------------------+
| Structural preservation: forms and relationships |
+--------------------------------------------------+
| Artistic preservation: expression and technique   |
+--------------------------------------------------+
| Contextual preservation: history and provenance   |
+--------------------------------------------------+
```

Preserving file bytes is necessary for exact recovery but does not guarantee correct appearance across future rendering environments. Preserving appearance does not necessarily retain working methods, layered source material or historical context.

### External preservation standards

| Standard or framework | Research application |
|---|---|
| [FADGI Technical Guidelines](https://www.digitizationguidelines.gov/guidelines/digitize-technical.html) | Faithful digitization and image quality |
| [NDSA Levels of Digital Preservation](https://www.ndsa.org/publications/levels-of-digital-preservation/) | Storage, integrity and preservation maturity |
| [PREMIS 3.0](https://loc.gov/standards/premis/v3/) | Preservation objects, events, agents and rights |
| [Library of Congress Recommended Formats](https://www.loc.gov/preservation/resources/rfs/stillimg.html) | Sustainable still-image formats |
| [W3C Web Annotation](https://www.w3.org/TR/annotation-model/) | Structured region-specific annotations |
| [C2PA Content Credentials](https://spec.c2pa.org/specifications/specifications/2.4/explainer/Explainer.html) | Recorded and cryptographically bound provenance assertions |

These standards supply compatible reference concepts, not automatic certification of the proposed workflow.

Original files must remain unaltered in the preservation archive. Creating a lossless PNG or TIFF derivative cannot restore information previously discarded by JPEG compression. Preserve original names and record independently detected file formats.

### Preservation architecture

The original, measurements, interpretation and reconstructed forms must remain separately recoverable.

```text
canonical source
    |
    +-- exact binary archive
    +-- decoded raster representation
    +-- technical metadata
    +-- visual annotations
    +-- structural decomposition
    +-- artistic descriptions
    +-- forensic findings
    +-- stylistic fingerprints
    +-- derived reconstructions
    +-- validation records
```

No reconstruction replaces the canonical source.

## 8. Proposed master workflow

Initial architecture. Component names and boundaries are proposed synthesis.

```text
                         source acquisition
                                  |
                        preservation hardwall
                                  |
                         source registration
                                  |
          +-----------------------+-----------------------+
          |                       |                       |
     formal analysis      computational analysis      interpretation
          |                       |                       |
       structure              measurements              meaning
          |                       |                       |
          +-----------------------+-----------------------+
                                  |
                         evidence integration
                                  |
                        independent validation
                                  |
          +-----------------------+-----------------------+
          |                       |                       |
      preservation            fingerprint           reconstruction
```

Analytical and interpretive branches remain distinguishable throughout integration.

### 8.1 Proposed research directory structure

```text
visual-workflow/
|
+-- research/
|   +-- artistic-expression/
|   +-- visual-lexicon/
|   +-- visual-grammar/
|   +-- perception/
|   +-- mathematical-analysis/
|   +-- forensic-methodology/
|   +-- preservation-standards/
|
+-- specifications/
|   +-- descriptor-registry/
|   +-- relationship-registry/
|   +-- measurement-contracts/
|   +-- evidence-contracts/
|
+-- instruments/
|   +-- raster/
|   +-- geometry/
|   +-- color/
|   +-- contour/
|   +-- anatomy/
|   +-- texture/
|   +-- composition/
|   +-- comparative/
|
+-- fingerprinting/
+-- preservation/
+-- reconstruction/
+-- validation/
+-- orchestration/
+-- fixtures/
+-- studies/
    +-- p.l.s.syn.01/
```

Individual instruments remain independently callable, replaceable and testable. Glue and adapters connect existing components before redundant implementations are developed.

## 9. Development sequence

| Tranche | Research objective | Status |
|---|---|---|
| 01 | Foundational research and corpus verification | Initial pass complete |
| 02 | Comprehensive visual vocabulary compendium | Next |
| 03 | Visual grammar and relational ontology | Planned |
| 04 | Artistic construction and anatomy | Planned |
| 05 | Mathematical instruments and feature extraction | Planned |
| 06 | Comparative analysis and visual stylometry | Planned |
| 07 | Forensic methodology and evidence qualification | Planned |
| 08 | Preservation and recovery architecture | Planned |
| 09 | Reconstruction and fidelity testing | Planned |
| 10 | Integrated workflow and adversarial qualification | Planned |

## 10. Governing design principle

The generative system should assist recognition, semantic description and interpretation, but should not possess exclusive responsibility for measurements, evidence preservation or validation.

Progressively transfer repeatable operations into deterministic instruments, leaving generative assistance for operations that genuinely require it. Replace unnecessary generative computation with conventional programs and governed expert systems.

**Current hardwall:** Research and read-only examination. No repository modifications, publication, source-image modifications or implementation qualification. Proposed taxonomy and architecture are not canonical.

The next research tranche should build an extensive **visual lexical atlas**: a controlled vocabulary connecting artistic description to observable features, structural relationships, measurement methods and evidentiary limitations. This atlas provides the descriptive foundation for subsequent research.

## 11. Reference notes and rendering limitations

The following named research references are carried forward from the preceding research response. Its ephemeral citation identifiers have not been converted into invented URLs. Direct links explicitly available in that response are preserved above. Repository-specific findings and reference details require re-verification before formal publication.

- Getty: formal analysis, elements of art, principles of design and categories for the description of works of art.
- Gunther Kress and Theo van Leeuwen: *Reading Images: The Grammar of Visual Design*.
- Erwin Panofsky: iconographic and iconological methodology.
- Siwei Lyu, Daniel Rockmore and Hany Farid: *A Digital Technique for Art Authentication* (2004).
- Scientific Working Group on Digital Evidence (SWGDE): forensic image analysis guidelines.
- Dastardlyrat Workflows: https://github.com/dastardlyrat/workflows

The document uses portable Markdown tables and fenced ASCII diagrams instead of interactive visualizations. No executable workflow is embedded. Original source and fingerprint were examined read-only in the original research tranche. This edited repository projection withholds corpus-specific evidence.
