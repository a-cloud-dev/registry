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
