# Changelog

Changes made before this repository was re-created cite pull request and issue numbers of the former, non-public repository.

## [2.2.0](https://github.com/medhdj/PACT/compare/v2.1.1...v2.2.0) (2026-12-28)


### Features

* agents leave feedback about PACT ([#56](https://github.com/medhdj/PACT/issues/56)) ([f74b44f](https://github.com/medhdj/PACT/commit/f74b44f27174702e42593be35b43b12aca714d7e))
* keep COST.md up to date at each turn end ([#60](https://github.com/medhdj/PACT/issues/60)) ([a2e06d4](https://github.com/medhdj/PACT/commit/a2e06d477ed7fba18e5579d77a99e6fe7adcc45a))
* one name and one place for each work file ([#52](https://github.com/medhdj/PACT/issues/52)) ([f3a6b24](https://github.com/medhdj/PACT/commit/f3a6b2448cedc4cee936e413cd1bda3257b04777))
* write the cost of a work folder to COST.md ([#58](https://github.com/medhdj/PACT/issues/58)) ([2c662f8](https://github.com/medhdj/PACT/commit/2c662f866f603c5e6de85f6ccb0adeb49d39f72b))

## [2.1.1](https://github.com/medhdj/PACT/compare/v2.1.0...v2.1.1) (2026-12-26)


### Bug Fixes

* **metrics:** price new models from their family instead of zero ([#49](https://github.com/medhdj/PACT/issues/49)) ([9924a9a](https://github.com/medhdj/PACT/commit/9924a9aaa1b0943eeb8e49e73e7a9ea930addced))

## [2.1.0](https://github.com/medhdj/PACT/compare/v2.0.0...v2.1.0) (2026-12-10)


### Features

* size warnings in pact doctor ([#39](https://github.com/medhdj/PACT/issues/39)) ([0e35d3e](https://github.com/medhdj/PACT/commit/0e35d3e903328ca8665a58c94c4a35ce78b313ac))

## [2.0.0](https://github.com/medhdj/PACT/compare/v1.0.0...v2.0.0) (2026-12-06)


### ⚠ BREAKING CHANGES

* structured, validated config block in PROFILE; existing PROFILEs must add the pact block (`pact doctor` suggests it)

### Features

* **roles:** setup role that fills the project profile ([#50](https://github.com/medhdj/PACT/issues/50)) ([95f08d3](https://github.com/medhdj/PACT/commit/95f08d345eff871cdf4954634a2cd1ca8add079e))


### Bug Fixes

* **core:** one worktree on its own branch per task ([#52](https://github.com/medhdj/PACT/issues/52)) ([3368aea](https://github.com/medhdj/PACT/commit/3368aea472b5286f8e366d01855f60b20770dbb7))
* **guard:** catch merge and release commands of other forges ([#51](https://github.com/medhdj/PACT/issues/51)) ([e2655d5](https://github.com/medhdj/PACT/commit/e2655d5e44b7de93d29ccab010d606c9eaaac1f6))
* **guard:** MCP write tools without a known verb ask ([#41](https://github.com/medhdj/PACT/issues/41)) ([5852f4d](https://github.com/medhdj/PACT/commit/5852f4d8a63a0169f6c4e17738fe27435e4b2833))
* **guard:** secret check ignores quoted text, checks every heredoc ([#38](https://github.com/medhdj/PACT/issues/38)) ([17a4694](https://github.com/medhdj/PACT/commit/17a46945f6dd31ac15f7f0fffabe30cf29a5d271))
* **guard:** stack-neutral default secret files ([#39](https://github.com/medhdj/PACT/issues/39)) ([3ad0af9](https://github.com/medhdj/PACT/commit/3ad0af93095577398fe8e6d9108ef20f5f8f782e))
* **install:** uninstall leaves the agents as they were ([#56](https://github.com/medhdj/PACT/issues/56)) ([7b5e35e](https://github.com/medhdj/PACT/commit/7b5e35e4b90733e8328d54a35a53e9eb7dcf159a))
* **roles:** decide trust before any setup in external review ([#32](https://github.com/medhdj/PACT/issues/32)) ([da5e643](https://github.com/medhdj/PACT/commit/da5e643cb65f4098070e413534fe0418746deecc))
* **roles:** no local run on an untrusted change in bugfix ([#42](https://github.com/medhdj/PACT/issues/42)) ([d6fc47b](https://github.com/medhdj/PACT/commit/d6fc47b1e7161337867d82bde3be6c398a6c45cc))


### Performance Improvements

* **install:** lighter role launches, verifiers told to write their report ([#36](https://github.com/medhdj/PACT/issues/36)) ([9e731bf](https://github.com/medhdj/PACT/commit/9e731bf6aa7f4adc83322b768dff8435bc4ca604))


### Documentation

* fix references ([#20](https://github.com/medhdj/PACT/issues/20)) ([9f6cd90](https://github.com/medhdj/PACT/commit/9f6cd9040679bde9c380613aaf678a7af0788fe3))

## 1.0.0 (2026-11-24)

First tagged release: the method (CORE, MANIFEST, roles, templates), orchestration adapters (Orca,
manual), and the `pact` tooling for Claude Code and Codex (install, guardrails, commit guard, cost
metrics). See the [release notes](https://github.com/medhdj/PACT/releases/tag/v1.0.0).
