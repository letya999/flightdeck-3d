# Changelog

## Unreleased

### Added

- A continuous bending mesh for articulated parts and pose checks for seams and surface contact during transitions and holds.

- A repeatable clock for actions while a cue is held, available to ambient-enabled scenes as `frame.holdSeconds`.

- A GitHub Pages gallery served from `demo/` in this repository. The gallery contains the Almaty terrain tour, the 30-scene sound presentation, and an original illustrated lighthouse story.

- English and Russian quick starts with rendered frames from all three bundled demos.
- Contributor guidance, security policy, and CI for the builder, player, browser checks, and production gates.

### Fixed

- `studio.py shot` accepts relative project paths and waits for asynchronous scenes under the offline content security policy.
- `studio.py doctor` checks for a browser using the same discovery path as rehearsal.
- Standalone HTML carries the Flightdeck MIT notice alongside bundled dependency and asset notices.
- The gate regression runs against portable synthetic data on a fresh checkout.
- The default `presentations/` directory is ignored by Git.
