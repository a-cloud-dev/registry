# a.cloud Official Plugin Registry

Signed 1-click plugin catalog for [a.cloud](https://github.com/a-cloud-dev/a.cloud).

- **Catalog URL**: `https://raw.githubusercontent.com/a-cloud-dev/registry/main/index.json`
- **Detached Signature**: `https://raw.githubusercontent.com/a-cloud-dev/registry/main/index.json.sig`
- **Ed25519 Public Key**: `4fbe307623e688eea1a533d7ec78e674064e54e0e3ce5c3a33103e1392fcad57`

## Published Packages

| Plugin | Version | Category | Min Zone | Runtime |
| --- | --- | --- | --- | --- |
| **TeX** (`tex`) | `1.1.0` | `editors` (`.tex`, `.ltx`) | `public` | `wasm` |
| **References** (`references`) | `1.1.0` | `editors` (`.bib`) | `public` | `wasm` |
| **Graphviz Diagrams** (`diagrams`) | `1.1.0` | `editors` (`.dot`, `.gv`) | `public` | `wasm` |
| **Markdown Pro** (`markdown-pro`) | `1.0.0` | `editors` (`.md`, `.markdown`) | `public` | `wasm` |
| **Paperless-ngx** (`paperless-ngx`) | `1.0.0` | `documents` | `vpn` | `wasm` |
| **GitHub for Projects** (`github-projects`) | `1.0.0` | `developer` | `vpn` | `wasm` |
| **Forms & Surveys** (`forms`) | `1.0.0` | `productivity` | `public` | `wasm` |

All packages and `index.json` are signed with Ed25519. Private signing keys are stored exclusively in GitHub Actions secrets (`REGISTRY_SIGNING_KEY`) and never committed to Git.

## Release review

Every six hours, or on manual dispatch, the import workflow checks the official
plugin releases for new packages and matching SHA-256 files. It validates the
packages and opens a review PR. Enable GitHub Actions pull request creation in
repository settings. Review source, version, permissions and package contents
before merging. Signing runs on main after merge. The import job never receives
the registry signing key.
