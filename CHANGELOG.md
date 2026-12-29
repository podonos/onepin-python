# Changelog

All notable changes to this project will be documented in this file.

## [0.18.0](https://github.com/podonos/onepin-python/compare/v0.17.0...v0.18.0) (2026-12-29)


### Features

* **cli:** give every SDK method a CLI command, and let regen autofix keep it that way ([#167](https://github.com/podonos/onepin-python/issues/167)) ([4b60ac6](https://github.com/podonos/onepin-python/commit/4b60ac63427678ae2bf02cbb31cca745d32f8c8a))
* sync SDK to OnePin API v0.41.137 ([#119](https://github.com/podonos/onepin-python/issues/119)) ([e2af8ad](https://github.com/podonos/onepin-python/commit/e2af8ad29c5c49b8dd9a9cae0421143507777bc3))
* sync SDK to OnePin API v0.41.147 ([#128](https://github.com/podonos/onepin-python/issues/128)) ([c999b87](https://github.com/podonos/onepin-python/commit/c999b8794231276b9fd315153190e5cd54344e2d))
* sync SDK to OnePin API v0.41.201 ([#165](https://github.com/podonos/onepin-python/issues/165)) ([cf3e6ec](https://github.com/podonos/onepin-python/commit/cf3e6ec1fb1f6cecc68eaefccf62921f3f559d28))
* sync SDK to OnePin API v0.41.202 ([#166](https://github.com/podonos/onepin-python/issues/166)) ([be2f9c3](https://github.com/podonos/onepin-python/commit/be2f9c3c50f786fbb32ed5da315f1d8589f71667))


### Bug Fixes

* **ci:** push the autofix commit instead of losing it with the runner ([#129](https://github.com/podonos/onepin-python/issues/129)) ([efbc4f9](https://github.com/podonos/onepin-python/commit/efbc4f974d2a8519b721cafb989d180bc6b2ab3b))
* **ci:** run the regen guards, report them on the PR, and autofix CLI drift ([#126](https://github.com/podonos/onepin-python/issues/126)) ([45e9672](https://github.com/podonos/onepin-python/commit/45e96724ab4ffc17fdc44d6f21e1f71206c318cc))
* **ci:** tell a TestPyPI outage apart from a refused artifact ([#130](https://github.com/podonos/onepin-python/issues/130)) ([5f8c053](https://github.com/podonos/onepin-python/commit/5f8c05331687cedffed0c6ac9e97d81b9c338aa9))
* **cli:** send keyword-only SDK params by keyword ([e3c38bf](https://github.com/podonos/onepin-python/commit/e3c38bf0b0da1e37f64e6be2124e14d3b29b3bec))

## [0.17.0](https://github.com/podonos/onepin-python/compare/v0.16.1...v0.17.0) (2026-09-18)


### Features

* **cli:** gate voices list on --buildable, and verify the server honors it ([#115](https://github.com/podonos/onepin-python/issues/115)) ([616a3f1](https://github.com/podonos/onepin-python/commit/616a3f1722c685a902410bcc82d040d4aee7a49b))
* **cli:** reach the providers, account, and run-control endpoints ([#116](https://github.com/podonos/onepin-python/issues/116)) ([3a79160](https://github.com/podonos/onepin-python/commit/3a79160fda7b08f9a438ebfdc0c34e800360c1c8))
* land the regen the CI gate deleted, and expose voices --buildable ([#117](https://github.com/podonos/onepin-python/issues/117)) ([eac9de7](https://github.com/podonos/onepin-python/commit/eac9de73e2d7998caddfcfad28357bdb515ddbb8))

## [0.16.1](https://github.com/podonos/onepin-python/compare/v0.16.0...v0.16.1) (2026-09-17)


### Bug Fixes

* **skill:** play the audio instead of handing over a folder ([#112](https://github.com/podonos/onepin-python/issues/112)) ([505c7e1](https://github.com/podonos/onepin-python/commit/505c7e1decda59bfca6052abb74b7e16f322798b))

## [0.16.0](https://github.com/podonos/onepin-python/compare/v0.15.0...v0.16.0) (2026-09-17)


### Features

* **cli:** audition voices, page every list, and close the SDK flag gap ([#110](https://github.com/podonos/onepin-python/issues/110)) ([3760930](https://github.com/podonos/onepin-python/commit/3760930e85794670f92237ad5aff58e4a2c7c4c4))

## [0.15.0](https://github.com/podonos/onepin-python/compare/v0.14.0...v0.15.0) (2026-09-16)


### Features

* rebuild the agent skill around the speech flow, and repair nodes show ([#107](https://github.com/podonos/onepin-python/issues/107)) ([574df13](https://github.com/podonos/onepin-python/commit/574df131e13dbe54860b1422c96b56de862fa168))

## [0.14.0](https://github.com/podonos/onepin-python/compare/v0.13.0...v0.14.0) (2026-09-15)


### Features

* regenerate SDK [@9f837b2](https://github.com/9f837b2) ([#104](https://github.com/podonos/onepin-python/issues/104)) ([8c3e5e9](https://github.com/podonos/onepin-python/commit/8c3e5e9dae8a08931d9dfd020c760e9c869e5ccf))


### Bug Fixes

* **cli:** derive --node-type choices from generated NodeType ([#103](https://github.com/podonos/onepin-python/issues/103)) ([0b0fcda](https://github.com/podonos/onepin-python/commit/0b0fcda212ae20fb45e0e16a3fa47a15b988e59d))
* **security:** resolve open Dependabot alert ([#101](https://github.com/podonos/onepin-python/issues/101)) ([2bd2966](https://github.com/podonos/onepin-python/commit/2bd2966e769c6c22ce3dc80be6936e794ec4c11c))

## [0.13.0](https://github.com/podonos/onepin-python/compare/v0.12.0...v0.13.0) (2026-07-21)


### Features

* sync SDK to OnePin API v0.41.84 ([#93](https://github.com/podonos/onepin-python/issues/93)) ([51be041](https://github.com/podonos/onepin-python/commit/51be041eec00f6feb5d21719c88c89fc6c842f99))

## [0.12.0](https://github.com/podonos/onepin-python/compare/v0.11.0...v0.12.0) (2026-07-16)


### Features

* add lightweight workflow run steps ([#88](https://github.com/podonos/onepin-python/issues/88)) ([69b22e4](https://github.com/podonos/onepin-python/commit/69b22e475fc375d4696fa3a86d7f170a632d2b62))
* sync SDK to OnePin API v0.41.82 ([#85](https://github.com/podonos/onepin-python/issues/85)) ([c967181](https://github.com/podonos/onepin-python/commit/c9671812ec1907bf9e11c1ee48324bced1db1cd5))
* sync SDK to OnePin API v0.41.83 ([#89](https://github.com/podonos/onepin-python/issues/89)) ([9603910](https://github.com/podonos/onepin-python/commit/9603910c671c9ae777c5677c5f14c92a759f5b8e))


### Bug Fixes

* **cli:** support run-steps SDK method migration ([#87](https://github.com/podonos/onepin-python/issues/87)) ([968747c](https://github.com/podonos/onepin-python/commit/968747c21f0b427963288a82817fbe21a736230b))

## [0.11.0](https://github.com/podonos/onepin-python/compare/v0.10.0...v0.11.0) (2026-07-14)


### Features

* regenerate SDK [@0b38b5c](https://github.com/0b38b5c) ([#82](https://github.com/podonos/onepin-python/issues/82)) ([3589e8b](https://github.com/podonos/onepin-python/commit/3589e8b2a685298dbc7bb31efeef28a017d9c60d))

## [0.10.0](https://github.com/podonos/onepin-python/compare/v0.9.0...v0.10.0) (2026-07-10)


### Features

* **cli:** add run-scoped --script and --source-language to workflows run ([#79](https://github.com/podonos/onepin-python/issues/79)) ([54593f0](https://github.com/podonos/onepin-python/commit/54593f040b21b77ad49d322da7131c37030b7697))

## [0.9.0](https://github.com/podonos/onepin-python/compare/v0.8.3...v0.9.0) (2026-07-09)


### Features

* OnepinClient() with credential auto-resolution ([#77](https://github.com/podonos/onepin-python/issues/77)) ([174685b](https://github.com/podonos/onepin-python/commit/174685b6f5b58416013290ed7b0cbdc2b7f6a3ba))

## [0.8.3](https://github.com/podonos/onepin-python/compare/v0.8.2...v0.8.3) (2026-07-08)


### Bug Fixes

* **fern:** remove invalid pagination key breaking every SDK regen ([#75](https://github.com/podonos/onepin-python/issues/75)) ([c9827a0](https://github.com/podonos/onepin-python/commit/c9827a0bf89f155bfaa19775e7c6622c82d9de54))

## [0.8.2](https://github.com/podonos/onepin-python/compare/v0.8.1...v0.8.2) (2026-07-08)


### Bug Fixes

* **cli:** accept any provider in voices list --provider; docs: 30 TTS models ([#72](https://github.com/podonos/onepin-python/issues/72)) ([3c88600](https://github.com/podonos/onepin-python/commit/3c88600513bc73ae9bc3fb55463d662473ca0c18))

## [0.8.1](https://github.com/podonos/onepin-python/compare/v0.8.0...v0.8.1) (2026-07-07)


### Bug Fixes

* **cli:** unwrap .data list envelopes in pager output ([7086729](https://github.com/podonos/onepin-python/commit/70867293ef63dc3b4e7747aa2e222e627268624e))
* **fern:** enable pagination in python-sdk generator config ([107f35c](https://github.com/podonos/onepin-python/commit/107f35c661815d1eb154077ef1f020f8a2888425))

## [0.8.0](https://github.com/podonos/onepin-python/compare/v0.7.1...v0.8.0) (2026-07-03)


### Features

* sync SDK to OnePin API v0.40.2 ([#64](https://github.com/podonos/onepin-python/issues/64)) ([aa97888](https://github.com/podonos/onepin-python/commit/aa97888912968233d7b8278a5e028789d15ef281))
* sync SDK to OnePin API v0.40.3 ([#66](https://github.com/podonos/onepin-python/issues/66)) ([2f2e765](https://github.com/podonos/onepin-python/commit/2f2e7652d49fd266ba50ede69669196f3e254659))
* sync SDK to OnePin API v0.41.33 ([#70](https://github.com/podonos/onepin-python/issues/70)) ([394f488](https://github.com/podonos/onepin-python/commit/394f488ea3cfcae0b60d5d6a87f4ff06c9beb08d))


### Bug Fixes

* **ci:** make PyPI promote idempotent for already-published versions ([#67](https://github.com/podonos/onepin-python/issues/67)) ([9acc656](https://github.com/podonos/onepin-python/commit/9acc656075c4ab37342d99405b9e12debae3aa64))
* **ci:** regenerate SDK from public-spec.yaml, add narrowing guard ([#69](https://github.com/podonos/onepin-python/issues/69)) ([76a0b71](https://github.com/podonos/onepin-python/commit/76a0b71893b02defdab9fb41fea3c42d842d4578))

## [0.7.1](https://github.com/podonos/onepin-python/compare/v0.7.0...v0.7.1) (2026-06-22)


### Bug Fixes

* **cli:** correct dead api-key dashboard url and align brand to Onepin ([#61](https://github.com/podonos/onepin-python/issues/61)) ([ffd5649](https://github.com/podonos/onepin-python/commit/ffd5649c50b0982b68b232d9c51e28afa483cfeb))

## [0.7.0](https://github.com/podonos/onepin-python/compare/v0.6.0...v0.7.0) (2026-06-19)


### Features

* SDK version-compat gate, health version surface, upgrade nudge ([#52](https://github.com/podonos/onepin-python/issues/52)) ([e61a07d](https://github.com/podonos/onepin-python/commit/e61a07d289073104a086ed6aec6161a6169f829a))
* sync SDK to OnePin API v0.38.12 ([#54](https://github.com/podonos/onepin-python/issues/54)) ([0338590](https://github.com/podonos/onepin-python/commit/0338590eb1439b8e4051dd506da479d6b1317cab))

## [0.6.0](https://github.com/podonos/onepin-python/compare/v0.5.0...v0.6.0) (2026-06-15)


### Features

* regenerate SDK from API spec [@9fe47587946f7ab984ac1dd701c85c15c368a67](https://github.com/9fe47587946f7ab984ac1dd701c85c15c368a67)c (spec v0.37.7) ([#43](https://github.com/podonos/onepin-python/issues/43)) ([f429244](https://github.com/podonos/onepin-python/commit/f4292440ac7481a07a2ef8670b6a88ecb8ad0791))

## [0.5.0](https://github.com/podonos/onepin-python/compare/v0.4.0...v0.5.0) (2026-06-09)


### Features

* **ci:** self-generate the SDK in-repo via Fern + .fernignore ([#30](https://github.com/podonos/onepin-python/issues/30)) ([16ebc24](https://github.com/podonos/onepin-python/commit/16ebc246a43387bef0e968c5584a6d046aba8a3d))

## [0.4.0](https://github.com/podonos/onepin-python/compare/v0.3.0...v0.4.0) (2026-06-05)


### Features

* **cli:** cross-tool onepin agent skill + skill install command ([#31](https://github.com/podonos/onepin-python/issues/31)) ([3ce5dba](https://github.com/podonos/onepin-python/commit/3ce5dba7b6a97dffb00374b5a5031a46abac1c6d))


### Bug Fixes

* **sdk:** correct list pagination `has_next` to stop at the last page ([#29](https://github.com/podonos/onepin-python/issues/29)) ([a53e37e](https://github.com/podonos/onepin-python/commit/a53e37e09f43370023351ab8814bf7ce786a7e1c))

## [0.3.0](https://github.com/podonos/onepin-python/compare/v0.2.0...v0.3.0) (2026-06-02)


### Features

* **cli:** full command surface over the Fern SDK ([#24](https://github.com/podonos/onepin-python/issues/24)) ([162d805](https://github.com/podonos/onepin-python/commit/162d8054323c2c72d50c0a62cff9f8f181f767b6))


### Bug Fixes

* **publish:** scope attestation verify to --repo, not --owner ([a1ea74c](https://github.com/podonos/onepin-python/commit/a1ea74c10ad40a1af11cfe17b8e679634ec43138))
* **release:** anchor release-please at the 0.2.0 commit ([#22](https://github.com/podonos/onepin-python/issues/22)) ([ca2dc22](https://github.com/podonos/onepin-python/commit/ca2dc22e82e5f3f4ae62ddf5d39271bb492ed8df))


### Documentation

* add AGENTS.md and Claude Code hooks ([#6](https://github.com/podonos/onepin-python/issues/6)) ([0551199](https://github.com/podonos/onepin-python/commit/05511993a6b58d31664a619da9c069d4eab0f6ec))
* add community health files ([#15](https://github.com/podonos/onepin-python/issues/15)) ([3da0abf](https://github.com/podonos/onepin-python/commit/3da0abf48dbf6beffe35817869d9594a9be70db4))

## [0.2.0](https://github.com/podonos/onepin-python/compare/onepin-v0.1.0...onepin-v0.2.0) (2026-05-28)


### Features

* **cli:** implement auth commands and package smoke fixes ([dbc49d8](https://github.com/podonos/onepin-python/commit/dbc49d809382aa3424b283084a0a3cfe5be6a571))


### Bug Fixes

* **ci:** decouple from Fern-overwritten __init__.py + scope pytest ([f034d45](https://github.com/podonos/onepin-python/commit/f034d456e3bd9d82597567897104e5422d510483))
* **cli:** move __version__ to onepin._cli (avoid Fern __init__.py overwrite) ([09a778c](https://github.com/podonos/onepin-python/commit/09a778ca9baa3e7f30164ecfdd5dee15d8045932))
* **cli:** respect HOME on Windows credentials path ([14e7519](https://github.com/podonos/onepin-python/commit/14e7519ae947d1a80651324cb9dc0399ba73c856))
