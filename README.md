# Visual Analysis Workflow

**Preserve the work. Examine its construction. Measure what can be measured. Keep interpretation accountable to evidence.**

A human-assisted research workflow for the analysis, preservation and controlled reconstruction of visual expression. It brings artistic examination and deterministic image measurement together without treating either as a substitute for the other.

**Status:** Private development — research preview candidate. No public release, production qualification or independent acceptance is claimed.

## What is here

| Research area | Available material |
| --- | --- |
| Visual methodology | Seventeen-stage operational specification, research projection and examination framework |
| Source registration | Prototype for encoded and decoded image identity, preservation and provenance |
| Bounded recovery | Prototype for verifying and recovering explicitly identified payloads |
| Spatial analysis | Prototype instruments for coordinate systems, raster measurement, color representation and mask geometry |
| Worked study | Source-bound descriptive examination, measurements and raster atlas; release review required |

```text
Preserved source
      |
      +--> Registration and provenance
      |
      +--> Artistic examination
      |
      +--> Deterministic measurement
                 |
                 v
       Evidence-bound description
                 |
      +----------+----------+
      |                     |
  Preservation        Controlled reconstruction
```

The diagram is a conceptual orientation, not an executable controller.

## Begin examining

- [Operational specification](specifications/VISUAL_WORKFLOW.md) and [structured representation](specifications/VISUAL_WORKFLOW.json)
- [Foundational research projection](research/RESEARCH_TRANCHE_01.md)
- [Source registration instrument](instruments/source-registration/README.md)
- [Bounded recovery instrument](instruments/bounded-recovery/README.md)
- [Spatial instruments](instruments/spatial-analysis/README.md)
- [Programming profile](governance/PROGRAMMING_PROFILE.md)

Each instrument has its own implementation, tests and scope. The specification is not an executable visual recognition engine. The examination controller and independent acceptance remain outstanding.

## Qualification and publication

Historical local qualification reported 81 tests per Python mode across the three instrument groups. Those are inherited results, not fresh tests of this transferred revision. The executable implementations and worked study now exist in the repository.

See [publication preparation](documentation/PUBLICATION_PREPARATION.md) for the current release boundary and blockers. The [original project status](PROJECT_STATUS.md), [transfer notes](documentation/TRANSFER_NOTES.md) and transfer manifest remain preserved as historical evidence.

Actual artistic fingerprints and restricted source corpora remain withheld unless expressly released. Worked-study asset admission and public visibility remain separate release gates.

## License and permitted use

**All rights reserved — private use, redistribution permitted.** See [LICENSE.md](LICENSE.md). Artwork and study material are for private use. Visual fingerprints are for private fidelity testing of synthetic derivative works, not original works. Redistribution of expressly released materials is permitted under the accompanying notice; unpublished sources and proprietary fingerprint records are not automatically admitted.

The [Graphic Media collection](https://github.com/dastardlyrat/workflows/tree/6296d94a1b9550eea64c4d3ca4135ec75bad6511/graphic-media) remains a separate resource; reuse through qualified adapters.
